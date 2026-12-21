"""Lesson 1's concurrency lab: the same request written five ways, so one server can be measured as one-at-a-time,
threads, async, async with a blocking call, and async with the blocking call moved to a thread.
Each /wait request waits 100 ms (asyncio.sleep in the async handlers, time.sleep in the others), standing in for the
model call, so the numbers show the server's way of waiting and nothing else; each /call request makes the real call to
the model stub (the course world's stand-in model, set to answer in 100 ms) through httpx; each /cpu request burns a
fixed amount of pure-Python CPU work. Every answer reports the handler's own start and end (wall clock, shared with
the host) and the process id, so the generator can split a request's time into waiting for its turn and running.
Run in the world's image (swe-world-app:1, FastAPI 0.118, uvicorn 0.37, AnyIO 4.16, httpx 0.28.1); see lab.yaml.
Env: STUB (the stub's URL), THREADS (AnyIO's thread limit for plain def handlers; default 40), WORK (loop size)."""
import os
import threading
import time
from contextlib import asynccontextmanager

import asyncio

import anyio
import httpx

if os.environ.get("NODELAY") == "1":
    # uvicorn --workers binds its own socket as socket.socket(family=...), so proto is 0 and asyncio's _set_nodelay
    # (which requires proto == IPPROTO_TCP) never sets TCP_NODELAY on the accepted connections: Nagle's algorithm then
    # holds the body that h11 writes after the headers until the client's delayed ACK, about 40 ms. This drops the
    # proto test, so each worker's connections get TCP_NODELAY as a single uvicorn process's do.
    import socket
    import asyncio.base_events as _be

    def _nodelay(sock):
        if sock.family in {socket.AF_INET, socket.AF_INET6} and sock.type == socket.SOCK_STREAM:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    _be._set_nodelay = _nodelay
from fastapi import FastAPI

STUB = os.environ.get("STUB", "http://stub:8000")
THREADS = int(os.environ.get("THREADS", "40"))
WAIT = float(os.environ.get("WAIT_S", "0.1"))
WORK = int(os.environ.get("WORK", "170000"))   # loop size of the CPU work (fixed work, not a time: see burn)
BODY = {"model": "stub", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 1, "stream": False}
local = threading.local()
state = {}


@asynccontextmanager
async def lifespan(app):
    anyio.to_thread.current_default_thread_limiter().total_tokens = THREADS
    state["limit"] = anyio.to_thread.current_default_thread_limiter().total_tokens
    state["client"] = httpx.AsyncClient(base_url=STUB, timeout=120,
                                        limits=httpx.Limits(max_connections=None, max_keepalive_connections=1000))
    yield
    await state["client"].aclose()


app = FastAPI(lifespan=lifespan)


def blocking_client():
    """One synchronous client per thread (a thread-safe way to share connections)."""
    if not hasattr(local, "c"):
        local.c = httpx.Client(base_url=STUB, timeout=120)
    return local.c


def call_model_blocking():
    return blocking_client().post("/v1/chat/completions", json=BODY).status_code


def burn():
    """Fixed CPU work in pure Python (it holds the GIL the whole time). A loop that ran until a clock said 5 ms had passed
    would be wrong here: under the GIL two threads would both see their 5 ms pass while sharing one core."""
    s = 0
    for i in range(WORK):
        s += i * i
    return s


def out(t0, kind):
    return {"t_start": t0, "t_end": time.time(), "pid": os.getpid(), "kind": kind,
            "limit": state["limit"]}


@app.get("/healthz")
async def healthz():
    return {"ok": True, "pid": os.getpid()}


@app.get("/wait/def")                  # plain def: FastAPI runs it in a thread from AnyIO's pool (THREADS of them)
def wait_def():
    t0 = time.time()
    time.sleep(WAIT)
    return out(t0, "def")


@app.get("/wait/async")                # async def with an await: the event loop serves others while this one waits
async def wait_async():
    t0 = time.time()
    await asyncio.sleep(WAIT)
    return out(t0, "async")


@app.get("/wait/blocking")             # async def with a blocking call inside: the loop is stuck for the whole wait
async def wait_blocking():
    t0 = time.time()
    time.sleep(WAIT)
    return out(t0, "blocking")


@app.get("/wait/offload")              # the fix: the blocking call moved to a thread, awaited
async def wait_offload():
    t0 = time.time()
    await anyio.to_thread.run_sync(time.sleep, WAIT)
    return out(t0, "offload")


@app.get("/call/def")                  # the real call to the model stub, blocking client, in a thread
def call_def():
    t0 = time.time()
    call_model_blocking()
    return out(t0, "call_def")


@app.get("/call/async")                # the real call to the model stub, httpx's async client, awaited
async def call_async():
    t0 = time.time()
    (await state["client"].post("/v1/chat/completions", json=BODY)).raise_for_status()
    return out(t0, "call_async")


@app.get("/cpu/async")
async def cpu_async():
    t0 = time.time()
    burn()
    return out(t0, "cpu_async")


@app.get("/cpu/def")
def cpu_def():
    t0 = time.time()
    burn()
    return out(t0, "cpu_def")


@app.get("/reply/whole")               # the model's whole reply, returned only when it is complete (no streaming)
async def reply_whole(max_tokens: int = 256):
    t0 = time.time()
    r = await state["client"].post("/v1/chat/completions", json={**BODY, "max_tokens": max_tokens})
    return {**out(t0, "whole"), "content": r.json()["choices"][0]["message"]["content"]}
