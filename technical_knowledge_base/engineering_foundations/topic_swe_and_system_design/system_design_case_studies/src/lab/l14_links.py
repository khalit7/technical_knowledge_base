"""Lesson 14's link shortener, beside the app: FastAPI and Postgres. The page prints parts of this file (between the # page: marks).
Version 1 counts each click in the redirect; version 2 counts in memory and writes once a second; version 3 is version 2 with
the URL looked up in Redis first. POST /lab {"version": n} switches (for the runs only)."""
import asyncio
import os
import secrets
import string
from collections import Counter
from contextlib import asynccontextmanager

import asyncpg
import redis.asyncio as aredis
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

LAB = {"version": 1, "flushes": 0, "failed": 0}
state = {}


@asynccontextmanager
async def lifespan(app):
    state["pool"] = await asyncpg.create_pool(os.environ["DSN"], min_size=10, max_size=10)
    state["redis"] = aredis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    # page: stop
    # inside lifespan(app), the function that FastAPI runs around the life of the service
    state["stopping"] = False
    writer = asyncio.create_task(write_every_second())
    yield                       # the service runs; at a stop, open requests end first
    state["stopping"] = True
    await writer                # its last second, and a write that is under way
    await write_counts()        # the clicks counted since that write began
    # page: end
    await state["pool"].close()


app = FastAPI(lifespan=lifespan)


@app.get("/lab")
async def lab():
    return LAB


@app.post("/lab")
async def set_lab(request: Request):
    LAB.update(await request.json())
    return LAB


# page: create
ALPHABET = string.digits + string.ascii_letters   # 62 characters

class NewLink(BaseModel):
    url: HttpUrl   # anything else: FastAPI answers 422

@app.post("/links", status_code=201)
async def create(link: NewLink):
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(7))
        stored = await state["pool"].fetchval(
            "INSERT INTO links (code, url) VALUES ($1, $2) "
            "ON CONFLICT (code) DO NOTHING RETURNING code",
            code, str(link.url))
        if stored:
            return {"code": code}
# page: end


# page: v1
async def follow_v1(code):
    url = await state["pool"].fetchval(
        "UPDATE links SET clicks = clicks + 1 WHERE code = $1 "
        "RETURNING url", code)
    if url is None:
        raise HTTPException(404)
    return RedirectResponse(url, status_code=302)
# page: end


# page: v2
clicks = Counter()   # code -> clicks not written yet

async def follow_v2(code):
    url = await state["pool"].fetchval(
        "SELECT url FROM links WHERE code = $1", code)
    if url is None:
        raise HTTPException(404)
    clicks[code] += 1
    return RedirectResponse(url, status_code=302)

async def write_every_second():
    while not state["stopping"]:
        await asyncio.sleep(1)
        await write_counts()

async def write_counts():
    batch = sorted(clicks.items())
    clicks.clear()
    try:
        await state["pool"].executemany(
            "UPDATE links SET clicks = clicks + $2 WHERE code = $1",
            batch)
    except Exception:
        clicks.update(dict(batch))   # not stored: add them back
# page: end


async def follow_v3(code):
    url = await state["redis"].get("url:" + code)
    if url is None:
        url = await state["pool"].fetchval("SELECT url FROM links WHERE code = $1", code)
        if url is None:
            raise HTTPException(404)
        await state["redis"].set("url:" + code, url, ex=3600)
    clicks[code] += 1
    return RedirectResponse(url, status_code=302)


@app.get("/{code}")
async def follow(code: str):
    return await (follow_v1, follow_v2, follow_v3)[LAB["version"] - 1](code)
