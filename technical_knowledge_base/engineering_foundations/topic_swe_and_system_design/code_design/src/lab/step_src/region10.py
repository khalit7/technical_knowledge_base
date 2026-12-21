# What a failed model call raises: the errors a retry may fix, and the ones that end the call (the breaker's refusal).
MODEL_ERRORS = (ModelError, OSError, asyncio.TimeoutError, ConnectionError)


async def release_key(conn, user_id, key):
    """Forget a claimed idempotency key, so a retry with the same key runs again instead of getting 409."""
    await conn.execute("DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", user_id, key)


def current_user(authorization: str | None = Header(None)) -> int:
    """The caller's user id, or 401. A FastAPI dependency: FastAPI calls it, and hands its result to the handler."""
    return need_user(authorization)


def model_policy(request):
    """The defences around the model call (deadline, retries, breaker), from the lab knobs; all off by default."""
    return R.Policy(timeout_ms=knob(request, "model_timeout_ms", 0.0), retries=int(knob(request, "model_retries", 0)),
                    backoff_ms=knob(request, "backoff_ms", 0.0), budget=bool(knob(request, "budget", 0, int)),
                    breaker=bool(knob(request, "model_breaker", 0, int)))


@dataclass
class Event:
    """One thing a reply sends: a token, then "done" (the stored result) or "error" (the turn was cancelled)."""
    kind: str
    data: dict


class Turn:
    """One message's turn, from the credit it spends to the reply it is owed. The only code that spends, refunds,
    claims or releases anything for a message: open() runs the first transaction; events() calls the model and yields
    the reply, then stores it, or cancels the turn (credit refunded, key released) and yields an error."""

    def __init__(self, pool, timer, uid, cid, key):
        self.pool, self.timer, self.uid, self.cid, self.key = pool, timer, uid, cid, key
        self.msg_id = self.history = self.replay = None   # replay: the stored response, when this request repeats one
        self.ttft = 0.0                                    # seconds to the first token

    @classmethod
    async def open(cls, pool, timer, uid, cid, content, key):
        """One transaction: check the conversation is the caller's, claim the idempotency key, spend credits, store the
        message (and its outbox event), read the history. All of it happens or none of it. Raises 404, 409 or 402."""
        turn = cls(pool, timer, uid, cid, key)
        with timer.part("db"):
            async with pool.acquire() as conn, conn.transaction():
                if await db.owner_of(conn, cid) != uid:
                    raise HTTPException(404, "no such conversation")
                if key and not await db.claim_idempotency_key(conn, uid, key):
                    stored = await db.stored_response(conn, uid, key)
                    if stored is None:
                        raise HTTPException(409, "a request with this Idempotency-Key is still in progress")
                    turn.replay = json.loads(stored)
                    return turn
                if await db.spend_credits(conn, uid, S.cost_per_message) is None:
                    raise HTTPException(402, "not enough credits")
                turn.msg_id = await db.add_message(conn, cid, "user", content, len(content.split()))
                if S.outbox:
                    await db.write_outbox(conn, "messages", json.dumps({"id": turn.msg_id, "conversation_id": cid, "role": "user"}))
                turn.history = await db.history(conn, cid, S.history)
        M.CREDITS.inc(S.cost_per_message)
        if state["cache"] is not None:
            await state["cache"].invalidate(f"conv:{cid}:recent:20")
        return turn

    async def events(self, max_tokens, policy):
        """Call the model, outside any transaction, and yield the reply as events: tokens, then done or error."""
        t_model = time.perf_counter()
        try:
            (first, rest, self.ttft), _ = await R.call(lambda: state["model"].first_token(self.history, max_tokens),
                                                       policy, state["model_breaker"], state["model_budget"],
                                                       on_attempt=lambda: M.MODEL_CALLS.labels("attempt").inc(),
                                                       retry_on=MODEL_ERRORS)
        except (*MODEL_ERRORS, R.BreakerOpen) as e:
            M.MODEL_CALLS.labels("failed").inc()
            self.timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            await self.cancel()
            yield Event("error", {"error": f"model unavailable: {type(e).__name__}"})
            return
        pieces = [first]
        yield Event("token", {"token": first})
        async for p in rest:
            pieces.append(p)
            yield Event("token", {"token": p})
        self.timer.parts["model"] += (time.perf_counter() - t_model) * 1000
        yield Event("done", await self.save("".join(pieces), len(pieces)))

    async def cancel(self):
        """No reply: give the credits back, and forget the idempotency key so a retry can try again."""
        with self.timer.part("db"):
            async with self.pool.acquire() as conn, conn.transaction():
                await db.refund_credits(conn, self.uid, S.cost_per_message)
                if self.key:
                    await release_key(conn, self.uid, self.key)

    async def save(self, text, ntok):
        """The second transaction: store the reply, and the response an idempotency key will replay."""
        with self.timer.part("db"):
            async with self.pool.acquire() as conn, conn.transaction():
                rid = await db.add_message(conn, self.cid, "assistant", text, ntok)
                result = {"message_id": self.msg_id, "reply_id": rid, "reply": text, "tokens": ntok}
                if self.key:
                    await db.store_response(conn, self.uid, self.key, json.dumps(result))
        M.MODEL_TOKENS.inc(ntok)
        return result


async def whole_reply(turn, events):
    """A reply sent whole (stream=false): the stored result, or 503 if the turn ended in an error."""
    async for ev in events:
        last = ev
    if last.kind == "error":
        finish("send", 503, turn.timer)
        return JSONResponse(last.data, 503, headers={"Server-Timing": turn.timer.header()})
    resp = JSONResponse(last.data)
    resp.headers["Server-Timing"] = turn.timer.header() + f", model_first_token;dur={turn.ttft * 1000:.3f}"
    finish("send", 200, turn.timer)
    return resp


async def sse(turn, events):
    """A streamed reply as Server-Sent Events: one data line per token, then a done (or error) event."""
    async for ev in events:
        if ev.kind == "token":
            yield "data: " + json.dumps(ev.data) + "\n\n"
        elif ev.kind == "error":
            finish("send", 503, turn.timer)
            yield "event: error\ndata: " + json.dumps(ev.data) + "\n\n"
        else:
            split = turn.timer.split()
            split["model_first_token"] = round(turn.ttft * 1000, 3)
            finish("send", 200, turn.timer)
            # A streamed reply's headers leave before the model has finished, so its timing split rides in the last event.
            yield "event: done\ndata: " + json.dumps({**{k: ev.data[k] for k in ("message_id", "reply_id", "tokens")},
                                                      "timing": split}) + "\n\n"


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, body: NewMessage, request: Request, uid: int = Depends(current_user),
                       idempotency_key: str | None = Header(None)):
    timer = Timer()
    turn = await Turn.open(state["pool"], timer, uid, cid, body.content, idempotency_key)
    if turn.replay is not None:
        return JSONResponse(turn.replay, headers={"Idempotent-Replayed": "true"})
    events = turn.events(body.max_tokens or S.max_tokens, model_policy(request))
    first = await anext(events)     # the first token, or an error: before it, nothing has been sent, so 503 is possible
    if first.kind == "error" or not body.stream:
        return await whole_reply(turn, prepend(first, events))
    return StreamingResponse(sse(turn, prepend(first, events)), media_type="text/event-stream",
                             headers={"Cache-Control": "no-store"})


async def prepend(first, events):
    """The events again, with the one already read put back in front."""
    yield first
    async for ev in events:
        yield ev
