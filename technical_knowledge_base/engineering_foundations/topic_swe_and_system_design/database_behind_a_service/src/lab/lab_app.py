"""Lesson 2's lab variant of the app: the app's own tables, SQL and pool (asyncpg, a pool of POOL connections, 10 by
default), with the handlers written in the ways lesson 2 compares, chosen per request by a query parameter. It runs in
the course world's image (swe-world-app:1), mounted by src/lab/l2.yaml beside the world's core stack; the world's app
(v3) is not changed. Every route is a lab route: none of this is how the app itself is written (that is v2 and v3).

  POST /lab/spend/{uid}?mode=...        spend one credit of user uid
       naive         one transaction: SELECT the balance, check it in Python, UPDATE balance = <value read> - 1
       forupdate     the same, but the SELECT takes the row's lock (SELECT ... FOR UPDATE)
       atomic        one statement: UPDATE ... SET balance = balance - 1 WHERE balance >= 1 (the app's way)
       serializable  the naive transaction at isolation level SERIALIZABLE, retried on a serialization failure
                     (SQLSTATE 40001) up to 20 times, with a random pause of 0 to 2 ms before each retry
       Answers 200 {"balance", "retries"} when charged, 402 when the balance is too low, 409 when retries ran out.
  POST /lab/balance/{uid}?set=n         set a user's balance (lab setup)
  POST /lab/send/{cid}?uid=u&tx=0|1     spend one credit of user u, then store a message in conversation cid;
       tx=0 runs the two statements one after the other, each committed on its own (autocommit);
       tx=1 runs them in one transaction. A cid with no conversation makes the INSERT fail on the foreign key.
  GET  /v1/conversations/{cid}/messages?conn=pool|new&slow_ms=..&acquire_timeout_ms=..
       the app's read (its RECENT query), with the connection borrowed from the pool (conn=pool) or opened for this
       request and closed after it (conn=new); slow_ms adds pg_sleep inside the query, so the connection is held that
       long; acquire_timeout_ms gives up waiting for a pooled connection after that long (503). Server-Timing reports
       acquire (waiting for a connection, or opening one) and query separately.
  POST /v1/conversations/{cid}/messages?hold=0|1
       a message with a whole (not streamed) reply from the model stub: spend, store, read the history; call the
       model; store the reply. hold=0 borrows a connection twice, around the model call (the app's way); hold=1 keeps
       one connection and one open transaction from the first statement to the last, model call included."""
import asyncio
import hashlib
import hmac
import os
import random
import time
from contextlib import asynccontextmanager

import asyncpg
import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

SECRET = os.environ.get("SECRET", "world-secret-not-for-production")
DSN = os.environ.get("DSN", "postgresql://app:app@pg:5432/app")
MODEL_URL = os.environ.get("MODEL_URL", "http://stub:8000")
POOL = int(os.environ.get("POOL", "10"))
S = {}

# The app's read path, exactly as chatapp/db.py writes it.
RECENT = """
SELECT m.id, m.role, m.content, m.tokens, m.created_at
FROM messages m JOIN conversations c ON c.id = m.conversation_id
WHERE m.conversation_id = $1 AND c.user_id = $2
ORDER BY m.id DESC LIMIT $3"""
RECENT_SLOW = """
SELECT m.id, m.role, m.content, m.tokens, m.created_at
FROM messages m JOIN conversations c ON c.id = m.conversation_id, pg_sleep($4::float / 1000)
WHERE m.conversation_id = $1 AND c.user_id = $2
ORDER BY m.id DESC LIMIT $3"""


@asynccontextmanager
async def lifespan(app):
    S["pool"] = await asyncpg.create_pool(DSN, min_size=POOL, max_size=POOL)
    S["model"] = httpx.AsyncClient(base_url=MODEL_URL, timeout=None)
    yield
    await S["model"].aclose()
    await S["pool"].close()


app = FastAPI(title="lesson 2 lab variant of the app", lifespan=lifespan)


def token_for(uid):
    return f"{uid}." + hmac.new(SECRET.encode(), str(uid).encode(), hashlib.sha256).hexdigest()[:24]


def need_user(authorization):
    tok = (authorization or "").removeprefix("Bearer ")
    uid = tok.partition(".")[0]
    if not uid.isdigit() or not hmac.compare_digest(token_for(int(uid)), tok):
        raise HTTPException(401, "missing or bad token")
    return int(uid)


@app.get("/readyz")
async def readyz():
    await S["pool"].fetchval("SELECT 1")
    return {"ready": True}


@app.post("/lab/balance/{uid}")
async def set_balance(uid: int, set: int):
    await S["pool"].execute("UPDATE credits SET balance = $2 WHERE user_id = $1", uid, set)
    return {"user_id": uid, "balance": set}


class OutOfRetries(Exception):
    pass


async def spend_once(conn, uid, mode):
    """One attempt. Returns the new balance, or None if the balance was too low."""
    if mode == "atomic":
        return await conn.fetchval(
            "UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1 RETURNING balance", uid)
    lock = " FOR UPDATE" if mode == "forupdate" else ""
    iso = "serializable" if mode == "serializable" else "read_committed"
    async with conn.transaction(isolation=iso):
        bal = await conn.fetchval("SELECT balance FROM credits WHERE user_id = $1" + lock, uid)
        if bal < 1:
            return None
        await conn.execute("UPDATE credits SET balance = $2 WHERE user_id = $1", uid, bal - 1)
        return bal - 1


@app.post("/lab/spend/{uid}")
async def spend(uid: int, mode: str = "naive"):
    if mode not in ("naive", "forupdate", "atomic", "serializable"):
        raise HTTPException(422, "mode")
    retries = 0
    async with S["pool"].acquire() as conn:
        while True:
            try:
                left = await spend_once(conn, uid, mode)
                break
            except asyncpg.SerializationError:
                if mode != "serializable" or retries >= 20:
                    return JSONResponse({"error": "gave up", "retries": retries}, 409)
                retries += 1
                await asyncio.sleep(random.random() * 0.002)
    if left is None:
        return JSONResponse({"error": "not enough credits", "retries": retries}, 402)
    return {"balance": left, "retries": retries}


@app.post("/lab/send/{cid}")
async def send_broken(cid: int, uid: int, tx: int = 1):
    async def body(conn):
        await conn.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1", uid)
        await conn.execute("INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', 'hello')", cid)
    try:
        async with S["pool"].acquire() as conn:
            if tx:
                async with conn.transaction():
                    await body(conn)
            else:
                await body(conn)
    except asyncpg.ForeignKeyViolationError:
        return JSONResponse({"error": "no such conversation"}, 404)
    return {"stored": True}


@app.get("/v1/conversations/{cid}/messages")
async def read_messages(cid: int, conn: str = "pool", slow_ms: float = 0.0, acquire_timeout_ms: float = 0.0,
                        limit: int = 20, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    sql, args = (RECENT_SLOW, (cid, uid, limit, slow_ms)) if slow_ms else (RECENT, (cid, uid, limit))
    t0 = time.perf_counter()
    if conn == "new":
        c = await asyncpg.connect(DSN)
        t1 = time.perf_counter()
        try:
            rows = await c.fetch(sql, *args)
        finally:
            await c.close()
    else:
        try:
            cm = S["pool"].acquire(timeout=acquire_timeout_ms / 1000 if acquire_timeout_ms else None)
            c = await cm.__aenter__()
        except asyncio.TimeoutError:
            t1 = time.perf_counter()
            return JSONResponse({"error": "no database connection free"}, 503,
                                headers={"Server-Timing": f"acquire;dur={(t1 - t0) * 1000:.3f}"})
        t1 = time.perf_counter()
        try:
            rows = await c.fetch(sql, *args)
        finally:
            await cm.__aexit__(None, None, None)
    t2 = time.perf_counter()
    if not rows:
        raise HTTPException(404, "no such conversation")
    return JSONResponse({"conversation_id": cid, "messages": [{"id": r["id"], "role": r["role"]} for r in reversed(rows)]},
                        headers={"Server-Timing": f"acquire;dur={(t1 - t0) * 1000:.3f}, query;dur={(t2 - t1) * 1000:.3f}"})


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, request: Request, hold: int = 0, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    content = (await request.json()).get("content", "hello")
    pool = S["pool"]

    async def first(conn):
        if await conn.fetchval("SELECT user_id FROM conversations WHERE id = $1", cid) != uid:
            raise HTTPException(404, "no such conversation")
        if await conn.fetchval("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1 "
                               "RETURNING balance", uid) is None:
            raise HTTPException(402, "not enough credits")
        await conn.execute("INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', $2)", cid, content)
        rows = await conn.fetch("SELECT role, content FROM messages WHERE conversation_id = $1 ORDER BY id DESC LIMIT 10", cid)
        return [dict(r) for r in reversed(rows)]

    async def model(history):
        r = await S["model"].post("/v1/chat/completions", json={"model": "stub", "messages": history, "stream": False})
        return r.json()["choices"][0]["message"]["content"]

    async def last(conn, text):
        await conn.execute("INSERT INTO messages (conversation_id, role, content, tokens) VALUES ($1, 'assistant', $2, $3)",
                           cid, text, len(text.split()))

    t0 = time.perf_counter()
    if hold:
        async with pool.acquire() as conn, conn.transaction():
            t_acq = time.perf_counter()
            text = await model(await first(conn))
            await last(conn, text)
    else:
        async with pool.acquire() as conn, conn.transaction():
            t_acq = time.perf_counter()
            hist = await first(conn)
        text = await model(hist)
        async with pool.acquire() as conn, conn.transaction():
            await last(conn, text)
    return JSONResponse({"tokens": len(text.split())},
                        headers={"Server-Timing": f"acquire;dur={(t_acq - t0) * 1000:.3f}, "
                                                  f"total;dur={(time.perf_counter() - t0) * 1000:.3f}"})
