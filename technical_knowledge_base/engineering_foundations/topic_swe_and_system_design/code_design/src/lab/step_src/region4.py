# What a failed model call raises: the errors a retry may fix, and the ones that end the call (the breaker's refusal).
MODEL_ERRORS = (ModelError, OSError, asyncio.TimeoutError, ConnectionError)


async def release_key(conn, user_id, key):
    """Forget a claimed idempotency key, so a retry with the same key runs again instead of getting 409."""
    await conn.execute("DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", user_id, key)


def model_policy(request):
    """The defences around the model call (deadline, retries, breaker), from the lab knobs; all off by default."""
    return R.Policy(timeout_ms=knob(request, "model_timeout_ms", 0.0), retries=int(knob(request, "model_retries", 0)),
                    backoff_ms=knob(request, "backoff_ms", 0.0), budget=bool(knob(request, "budget", 0, int)),
                    breaker=bool(knob(request, "model_breaker", 0, int)))


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, body: NewMessage, request: Request, authorization: str | None = Header(None),
                       idempotency_key: str | None = Header(None)):
    timer = Timer()
    uid = need_user(authorization)
    pool = state["pool"]
    # 1. One transaction: check the conversation is the caller's, claim the idempotency key, spend credits, store the
    #    message (and its outbox event). Either all of it happens or none of it.
    with timer.part("db"):
        async with pool.acquire() as conn, conn.transaction():
            if await db.owner_of(conn, cid) != uid:
                raise HTTPException(404, "no such conversation")
            if idempotency_key and not await db.claim_idempotency_key(conn, uid, idempotency_key):
                stored = await db.stored_response(conn, uid, idempotency_key)
                if stored is None:
                    raise HTTPException(409, "a request with this Idempotency-Key is still in progress")
                return JSONResponse(json.loads(stored), headers={"Idempotent-Replayed": "true"})
            if await db.spend_credits(conn, uid, S.cost_per_message) is None:
                raise HTTPException(402, "not enough credits")
            msg_id = await db.add_message(conn, cid, "user", body.content, len(body.content.split()))
            if S.outbox:
                await db.write_outbox(conn, "messages", json.dumps({"id": msg_id, "conversation_id": cid, "role": "user"}))
            hist = await db.history(conn, cid, S.history)
    M.CREDITS.inc(S.cost_per_message)
    if state["cache"] is not None:
        await state["cache"].invalidate(f"conv:{cid}:recent:20")

    # 2. The model call, outside any transaction (never hold a database connection while waiting on a model).
    policy = model_policy(request)
    max_tokens = body.max_tokens or S.max_tokens
    t_model = time.perf_counter()
    try:
        (first, rest, ttft), _ = await R.call(lambda: state["model"].first_token(hist, max_tokens), policy,
                                              state["model_breaker"], state["model_budget"],
                                              on_attempt=lambda: M.MODEL_CALLS.labels("attempt").inc(),
                                              retry_on=MODEL_ERRORS)
    except (*MODEL_ERRORS, R.BreakerOpen) as e:
        # No reply: give the credits back, and forget the idempotency key so a retry can try again.
        M.MODEL_CALLS.labels("failed").inc()
        timer.parts["model"] += (time.perf_counter() - t_model) * 1000
        with timer.part("db"):
            async with pool.acquire() as conn, conn.transaction():
                await db.refund_credits(conn, uid, S.cost_per_message)
                if idempotency_key:
                    await release_key(conn, uid, idempotency_key)
        finish("send", 503, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, 503, headers={"Server-Timing": timer.header()})

    async def save(text, ntok):
        timer.parts["model"] += (time.perf_counter() - t_model) * 1000
        with timer.part("db"):
            async with pool.acquire() as conn, conn.transaction():
                rid = await db.add_message(conn, cid, "assistant", text, ntok)
                result = {"message_id": msg_id, "reply_id": rid, "reply": text, "tokens": ntok}
                if idempotency_key:
                    await db.store_response(conn, uid, idempotency_key, json.dumps(result))
        M.MODEL_TOKENS.inc(ntok)
        return result

    if not body.stream:
        pieces = [first] + [p async for p in rest]
        result = await save("".join(pieces), len(pieces))
        resp = JSONResponse(result)
        resp.headers["Server-Timing"] = timer.header() + f", model_first_token;dur={ttft * 1000:.3f}"
        finish("send", 200, timer)
        return resp

    async def events():
        pieces = [first]
        yield "data: " + json.dumps({"token": first}) + "\n\n"
        async for p in rest:
            pieces.append(p)
            yield "data: " + json.dumps({"token": p}) + "\n\n"
        result = await save("".join(pieces), len(pieces))
        split = timer.split()
        split["model_first_token"] = round(ttft * 1000, 3)
        finish("send", 200, timer)
        # A streamed reply's headers leave before the model has finished, so its timing split rides in the last event.
        yield "event: done\ndata: " + json.dumps({**{k: result[k] for k in ("message_id", "reply_id", "tokens")},
                                                  "timing": split}) + "\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})
