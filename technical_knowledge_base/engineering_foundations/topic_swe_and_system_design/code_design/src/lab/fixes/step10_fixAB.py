"""The app (v3): a chat product's backend. Users have credits; each message they send costs credits, is stored, and
gets a reply from the model, streamed back token by token. Run: uvicorn chatapp.main:app (world README, "The app").

Routes
  POST /v1/users                              create a user (100 credits), returns its token
  POST /v1/conversations                      start a conversation
  GET  /v1/conversations/{id}/messages        the latest messages (the read path every load test uses)
  POST /v1/conversations/{id}/messages        send a message; the reply streams back (or comes whole with stream=false)
  GET  /v1/me/credits                         the caller's balance
  GET  /healthz, /readyz, /metrics            liveness, readiness (the database answers), Prometheus metrics
Lab knobs (query string, only while LAB_KNOBS=1; the world README lists them): burn_ms, db_slow_ms, cache, cache_mode,
ttl, timeout_ms, retries, backoff_ms, budget, breaker, read_from, model_timeout_ms, model_retries, model_breaker."""
import asyncio
import json
import logging
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass

import asyncpg
import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field

from chatapp import db, metrics as M, resilience as R, telemetry
from chatapp.auth import make_token, user_from_token
from chatapp.config import Settings
from chatapp.model_client import ModelClient, ModelError
from chatapp.timing import Timer

S = Settings()
log = logging.getLogger("chat-app")
state = {}
DB_ERRORS = (asyncio.TimeoutError, OSError, asyncpg.PostgresError, asyncpg.InterfaceError)


@asynccontextmanager
async def lifespan(app):
    state["pool"], state["replica"] = await db.make_pools(S)
    state["model"] = ModelClient(S.model_url, S.model_name, transport=getattr(app.state, "model_transport", None))
    state["cache"] = None
    if S.redis_url:
        import redis.asyncio as redis
        from chatapp.cache import Cache
        state["cache"] = Cache(redis.from_url(S.redis_url))
    reset_defences()
    yield
    await state["model"].aclose()
    await state["pool"].close()
    if state["replica"]:
        await state["replica"].close()


def reset_defences():
    state["db_breaker"], state["db_budget"] = R.Breaker("db"), R.RetryBudget()
    state["model_breaker"], state["model_budget"] = R.Breaker("model"), R.RetryBudget()


app = FastAPI(title="The app", lifespan=lifespan)
telemetry.setup(app, S.service_name)


def knob(request: Request, name, default, cast=float):
    """A lab knob from the query string, or its default when knobs are off."""
    if not S.lab_knobs:
        return default
    v = request.query_params.get(name)
    return default if v is None else cast(v)


def finish(route, status, timer, response=None):
    split = timer.split()
    M.REQUESTS.labels(route, str(status)).observe(split["total"] / 1000)
    if response is not None:
        response.headers["Server-Timing"] = timer.header()
    if S.log_requests:
        log.warning(json.dumps({"route": route, "status": status, **split}))


def need_user(authorization):
    uid = user_from_token(S.secret, authorization)
    if uid is None:
        raise HTTPException(401, "missing or bad token")
    return uid


def burn(ms):
    """Busy work that holds the event loop (lab knob burn_ms): with one worker the app becomes one first-come
    first-served server whose service time we set, which is what lesson 5's queueing curves need."""
    end = time.perf_counter() + ms / 1000
    while time.perf_counter() < end:
        pass


class NewUser(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class NewConversation(BaseModel):
    title: str = Field(default="New conversation", max_length=200)


class NewMessage(BaseModel):
    content: str = Field(min_length=1, max_length=8000)
    max_tokens: int | None = Field(default=None, ge=1, le=4096)
    stream: bool = True


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/readyz")
async def readyz():
    try:
        await asyncio.wait_for(state["pool"].fetchval("SELECT 1"), 1.0)
    except Exception:
        return JSONResponse({"ready": False}, status_code=503)
    return {"ready": True}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/lab/reset")
async def lab_reset():
    if not S.lab_knobs:
        raise HTTPException(404)
    reset_defences()
    return {"reset": True}


@app.post("/v1/users", status_code=201)
async def create_user(body: NewUser):
    async with state["pool"].acquire() as conn, conn.transaction():
        uid = await conn.fetchval("INSERT INTO users (name) VALUES ($1) RETURNING id", body.name)
        await conn.execute("INSERT INTO credits (user_id, balance) VALUES ($1, 100)", uid)
    return {"id": uid, "token": make_token(S.secret, uid), "credits": 100}


@app.post("/v1/conversations", status_code=201)
async def create_conversation(body: NewConversation, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    cid = await state["pool"].fetchval(
        "INSERT INTO conversations (user_id, title) VALUES ($1, $2) RETURNING id", uid, body.title)
    return {"id": cid, "title": body.title}


@app.get("/v1/me/credits")
async def my_credits(authorization: str | None = Header(None)):
    uid = need_user(authorization)
    return {"balance": await state["pool"].fetchval("SELECT balance FROM credits WHERE user_id = $1", uid)}


@app.get("/v1/conversations/{cid}/messages")
async def read_messages(cid: int, request: Request, response: Response, limit: int = 20,
                        authorization: str | None = Header(None)):
    timer = Timer()
    uid = need_user(authorization)
    limit = max(1, min(limit, 100))
    slow = knob(request, "db_slow_ms", 0.0)
    pool = state["replica"] if knob(request, "read_from", "primary", str) == "replica" and state["replica"] else state["pool"]
    target = "replica" if pool is state["replica"] else "primary"
    policy = R.Policy(timeout_ms=knob(request, "timeout_ms", 0.0), retries=int(knob(request, "retries", 0)),
                      backoff_ms=knob(request, "backoff_ms", 0.0), budget=bool(knob(request, "budget", 0, int)),
                      breaker=bool(knob(request, "breaker", 0, int)))

    async def load():
        with timer.part("db"):
            rows, _ = await R.call(lambda: db.recent_messages(pool, cid, uid, limit, slow), policy,
                                   state["db_breaker"], state["db_budget"],
                                   on_attempt=lambda: M.DB_QUERIES.labels("read", target).inc(), retry_on=DB_ERRORS)
        return rows

    try:
        cache = state["cache"]
        if cache is not None and knob(request, "cache", 0, int):
            key = f"conv:{cid}:recent:{limit}"
            t, db_before = time.perf_counter(), timer.parts["db"]
            rows, how = await cache.get_or_load(key, int(knob(request, "ttl", 30)), load,
                                                knob(request, "cache_mode", "none", str))
            # cache time = time inside the cache layer that was not the database read it may have made
            timer.parts["cache"] += (time.perf_counter() - t) * 1000 - (timer.parts["db"] - db_before)
            response.headers["X-Cache"] = how
        else:
            rows = await load()
    except R.BreakerOpen:
        finish("read", 503, timer)
        return JSONResponse({"error": "database unavailable (breaker open)"}, 503, headers={"Server-Timing": timer.header()})
    except DB_ERRORS as e:
        M.DB_ERRORS.labels("read", type(e).__name__).inc()
        finish("read", 504, timer)
        return JSONResponse({"error": f"database failed: {type(e).__name__}"}, 504, headers={"Server-Timing": timer.header()})
    if not rows:
        # either an empty conversation or not this user's: say 404 for both, so ids cannot be probed
        finish("read", 404, timer)
        raise HTTPException(404, "no such conversation")
    b = knob(request, "burn_ms", 0.0)
    if b:
        burn(b)
    finish("read", 200, timer, response)
    return {"conversation_id": cid, "messages": rows}


# What a failed model call raises: the errors a retry may fix, and the ones that end the call (the breaker's refusal).
MODEL_ERRORS = (ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError)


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
            if not first:                                   # the model ended without a single token
                raise ModelError("the model sent no token")
            pieces = [first]
            yield Event("token", {"token": first})
            async for p in rest:
                pieces.append(p)
                yield Event("token", {"token": p})
        except (*MODEL_ERRORS, R.BreakerOpen) as e:
            M.MODEL_CALLS.labels("failed").inc()
            self.timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            await self.cancel()
            yield Event("error", {"error": f"model unavailable: {type(e).__name__}"})
            return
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
