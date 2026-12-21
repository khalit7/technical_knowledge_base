"""The app, version v1 (lesson 1): the whole backend in one file, data kept in memory (lost on restart).
Users, conversations, messages, credits, and a reply from the model streamed back token by token.
Run: MODEL_URL=http://127.0.0.1:58090 uvicorn app:app --port 58080"""
import hashlib
import hmac
import json
import os

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

SECRET = os.environ.get("SECRET", "world-secret-not-for-production")
MODEL_URL = os.environ.get("MODEL_URL", "http://127.0.0.1:58090")
app = FastAPI(title="The app, v1")
users, conversations, messages = {}, {}, {}   # id -> user; id -> conversation; conversation id -> list of messages


def token_for(uid):
    return f"{uid}." + hmac.new(SECRET.encode(), str(uid).encode(), hashlib.sha256).hexdigest()[:24]


def need_user(authorization):
    tok = (authorization or "").removeprefix("Bearer ")
    uid = tok.partition(".")[0]
    if not uid.isdigit() or int(uid) not in users or not hmac.compare_digest(token_for(int(uid)), tok):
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
    uid = len(users) + 1
    users[uid] = {"id": uid, "name": body.name, "credits": 100}
    return {"id": uid, "token": token_for(uid), "credits": 100}


@app.post("/v1/conversations", status_code=201)
async def create_conversation(body: NewConversation, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    cid = len(conversations) + 1
    conversations[cid] = {"id": cid, "user_id": uid, "title": body.title}
    messages[cid] = []
    return {"id": cid, "title": body.title}


@app.get("/v1/conversations/{cid}/messages")
async def read_messages(cid: int, limit: int = 20, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    if cid not in conversations or conversations[cid]["user_id"] != uid:
        raise HTTPException(404, "no such conversation")
    return {"conversation_id": cid, "messages": messages[cid][-limit:]}


@app.post("/v1/conversations/{cid}/messages")
async def send_message(cid: int, body: NewMessage, authorization: str | None = Header(None)):
    uid = need_user(authorization)
    if cid not in conversations or conversations[cid]["user_id"] != uid:
        raise HTTPException(404, "no such conversation")
    if users[uid]["credits"] < 1:
        raise HTTPException(402, "not enough credits")
    users[uid]["credits"] -= 1
    messages[cid].append({"role": "user", "content": body.content})
    history = messages[cid][-10:]

    async def events():
        pieces = []
        async with httpx.AsyncClient(base_url=MODEL_URL, timeout=None) as client:
            req = {"model": "stub", "messages": history, "max_tokens": body.max_tokens, "stream": True}
            async with client.stream("POST", "/v1/chat/completions", json=req) as r:
                async for line in r.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        piece = json.loads(line[6:])["choices"][0]["delta"].get("content")
                        if piece:
                            pieces.append(piece)
                            yield "data: " + json.dumps({"token": piece}) + "\n\n"
        messages[cid].append({"role": "assistant", "content": "".join(pieces)})
        yield "event: done\ndata: " + json.dumps({"tokens": len(pieces)}) + "\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
