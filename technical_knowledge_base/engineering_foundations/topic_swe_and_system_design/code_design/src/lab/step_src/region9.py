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
class Turn:
    """One message's turn: who sent it, where, its idempotency key, and what the first transaction made."""
    uid: int
    cid: int
    key: str | None
    msg_id: int | None = None
    history: list | None = None
    replay: dict | None = None      # the stored response, when this request repeats an earlier one
    t_model: float = 0.0            # when the model call started (for the timing split)
    ttft: float = 0.0               # seconds to the first token


async def open_turn(pool, timer, uid, cid, content, key):
    """One transaction: check the conversation is the caller's, claim the idempotency key, spend credits, store the
    message (and its outbox event), read the history. Either all of it happens or none of it. Raises 404, 409 or 402."""
    turn = Turn(uid, cid, key)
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


async def cancel_turn(pool, timer, turn):
    """No reply: give the credits back, and forget the idempotency key so a retry can try again."""
    with timer.part("db"):
        async with pool.acquire() as conn, conn.transaction():
            await db.refund_credits(conn, turn.uid, S.cost_per_message)
            if turn.key:
                await release_key(conn, turn.uid, turn.key)


async def save_reply(pool, timer, turn, text, ntok):
    """The second transaction: store the reply, and the response an idempotency key will replay."""
    timer.parts["model"] += (time.perf_counter() - turn.t_model) * 1000
    with timer.part("db"):
        async with pool.acquire() as conn, conn.transaction():
            rid = await db.add_message(conn, turn.cid, "assistant", text, ntok)
            result = {"message_id": turn.msg_id, "reply_id": rid, "reply": text, "tokens": ntok}
            if turn.key:
                await db.store_response(conn, turn.uid, turn.key, json.dumps(result))
    M.MODEL_TOKENS.inc(ntok)
    return result


@dataclass
class Event:
    """One thing a reply sends: a token, then "done" (the stored result)."""
    kind: str
    data: dict


async def reply_events(pool, timer, turn, first, rest):
    """The one path every reply takes, streamed or whole: its tokens as they arrive, then the reply stored."""
    pieces = [first]
    yield Event("token", {"token": first})
    async for p in rest:
        pieces.append(p)
        yield Event("token", {"token": p})
    yield Event("done", await save_reply(pool, timer, turn, "".join(pieces), len(pieces)))


async def whole_reply(timer, turn, events):
    """A reply sent whole (stream=false): wait for the last event, answer with the stored result."""
    async for ev in events:
        last = ev
    resp = JSONResponse(last.data)
    resp.headers["Server-Timing"] = timer.header() + f", model_first_token;dur={turn.ttft * 1000:.3f}"
    finish("send", 200, timer)
    return resp


async def sse(timer, turn, events):
    """A streamed reply as Server-Sent Events: one data line per token, then the done event."""
    async for ev in events:
        if ev.kind == "token":
            yield "data: " + json.dumps(ev.data) + "\n\n"
            continue
        split = timer.split()
        split["model_first_token"] = round(turn.ttft * 1000, 3)
        finish("send", 200, timer)
        # A streamed reply's headers leave before the model has finished, so its timing split rides in the last event.
        yield "event: done\ndata: " + json.dumps({**{k: ev.data[k] for k in ("message_id", "reply_id", "tokens")},
                                                  "timing": split}) + "\n\n"


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, body: NewMessage, request: Request, uid: int = Depends(current_user),
                       idempotency_key: str | None = Header(None)):
    timer = Timer()
    pool = state["pool"]
    turn = await open_turn(pool, timer, uid, cid, body.content, idempotency_key)
    if turn.replay is not None:
        return JSONResponse(turn.replay, headers={"Idempotent-Replayed": "true"})
    hist = turn.history

    # 2. The model call, outside any transaction (never hold a database connection while waiting on a model).
    policy = model_policy(request)
    max_tokens = body.max_tokens or S.max_tokens
    turn.t_model = time.perf_counter()
    try:
        (first, rest, ttft), _ = await R.call(lambda: state["model"].first_token(hist, max_tokens), policy,
                                              state["model_breaker"], state["model_budget"],
                                              on_attempt=lambda: M.MODEL_CALLS.labels("attempt").inc(),
                                              retry_on=MODEL_ERRORS)
    except (*MODEL_ERRORS, R.BreakerOpen) as e:
        M.MODEL_CALLS.labels("failed").inc()
        timer.parts["model"] += (time.perf_counter() - turn.t_model) * 1000
        await cancel_turn(pool, timer, turn)
        finish("send", 503, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, 503, headers={"Server-Timing": timer.header()})

    turn.ttft = ttft
    events = reply_events(pool, timer, turn, first, rest)
    if not body.stream:
        return await whole_reply(timer, turn, events)
    return StreamingResponse(sse(timer, turn, events), media_type="text/event-stream", headers={"Cache-Control": "no-store"})
