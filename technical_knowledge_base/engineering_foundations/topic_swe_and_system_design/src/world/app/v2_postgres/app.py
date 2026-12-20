"""The app, version v2 (lesson 2): v1 with its data in Postgres (tables in ../schema.sql), one connection pool,
and the message, its credits and its reply each written in a transaction.
Run: DSN=postgresql://app:app@127.0.0.1:55432/app MODEL_URL=http://127.0.0.1:58090 uvicorn app:app --port 58080"""
import hashlib
import hmac
import json
import os
from contextlib import asynccontextmanager

import asyncpg
import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

SECRET = os.environ.get("SECRET", "world-secret-not-for-production")
MODEL_URL = os.environ.get("MODEL_URL", "http://127.0.0.1:58090")
DSN = os.environ.get("DSN", "postgresql://app:app@127.0.0.1:55432/app")
db = {}


@asynccontextmanager
async def lifespan(app):
    db["pool"] = await asyncpg.create_pool(DSN, min_size=10, max_size=10)
    db["model"] = httpx.AsyncClient(base_url=MODEL_URL, timeout=None)
    yield
    await db["model"].aclose()
    await db["pool"].close()


app = FastAPI(title="The app, v2", lifespan=lifespan)


def token_for(uid):
    return f"{uid}." + hmac.new(SECRET.encode(), str(uid).encode(), hashlib.sha256).hexdigest()[:24]


def need_user(authorization):
    tok = (authorization or "").removeprefix("Bearer ")
    uid = tok.partition(".")[0]
    if not uid.isdigit() or not hmac.compare_digest(token_for(int(uid)), tok):
        raise HTTPException(401, "missing or bad token")
    return int(uid)


class NewUser(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class NewConversation(BaseModel):
    title: str = "New conversation"


class NewMessage(BaseModel):
    content: str = Field(min_length=1, max_length=8000)
    max_tokens: int = Field(default=256, ge=1, le=4096)


@app.post("/v1/users", status_code=201)
async def create_user(body: NewUser):
    async with db["pool"].acquire() as conn, conn.transaction():
        uid = await conn.fetchval("INSERT INTO users (name) VALUES ($1) RETURNING id", body.name)
        await conn.execute("INSERT INTO credits (user_id, balance) VALUES ($1, 100)", uid)
    return {"id": uid, "token": token_for(uid), "credits": 100}


@app.post("/v1/conversations", status_code=201)
async def create_conversation(body: NewConversation, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    cid = await db["pool"].fetchval("INSERT INTO conversations (user_id, title) VALUES ($1, $2) RETURNING id", uid, body.title)
    return {"id": cid, "title": body.title}


@app.get("/v1/conversations/{cid}/messages")
async def read_messages(cid: int, limit: int = 20, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    rows = await db["pool"].fetch(
        "SELECT m.id, m.role, m.content FROM messages m JOIN conversations c ON c.id = m.conversation_id "
        "WHERE m.conversation_id = $1 AND c.user_id = $2 ORDER BY m.id DESC LIMIT $3", cid, uid, limit)
    if not rows:
        raise HTTPException(404, "no such conversation")
    return {"conversation_id": cid, "messages": [dict(r) for r in reversed(rows)]}


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, body: NewMessage, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    async with db["pool"].acquire() as conn, conn.transaction():
        if await conn.fetchval("SELECT user_id FROM conversations WHERE id = $1", cid) != uid:
            raise HTTPException(404, "no such conversation")
        left = await conn.fetchval(
            "UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1 RETURNING balance", uid)
        if left is None:
            raise HTTPException(402, "not enough credits")
        await conn.execute("INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', $2)", cid, body.content)
        rows = await conn.fetch("SELECT role, content FROM messages WHERE conversation_id = $1 ORDER BY id DESC LIMIT 10", cid)
    history = [dict(r) for r in reversed(rows)]

    async def events():
        pieces = []
        req = {"model": "stub", "messages": history, "max_tokens": body.max_tokens, "stream": True}
        async with db["model"].stream("POST", "/v1/chat/completions", json=req) as r:
            async for line in r.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    piece = json.loads(line[6:])["choices"][0]["delta"].get("content")
                    if piece:
                        pieces.append(piece)
                        yield "data: " + json.dumps({"token": piece}) + "\n\n"
        await db["pool"].execute("INSERT INTO messages (conversation_id, role, content, tokens) VALUES ($1, 'assistant', $2, $3)",
                                 cid, "".join(pieces), len(pieces))
        yield "event: done\ndata: " + json.dumps({"tokens": len(pieces)}) + "\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
