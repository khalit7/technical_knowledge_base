"""Three small checks in one process, no Docker; prints, and writes ../runs/l11_checks.json.
  trial      the breaker's trial ended in every way, with the course's breaker and the corrected one
  leave      a user leaves before the reply has started, and after: when does the server notice?
  deadline   the code of Advanced A5 against a server that sends its reply in pieces
python -B l11_checks.py (httpx, fastapi, uvicorn, prometheus_client, asyncpg)"""
import asyncio
import importlib.metadata as md
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../../src/world/app/v3")]
import httpx  # noqa: E402
import l11_resilience as F  # noqa: E402
import uvicorn  # noqa: E402
from chatapp import resilience as R  # noqa: E402
from chatapp.model_client import ModelClient, ModelError  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.responses import StreamingResponse  # noqa: E402

WORLD_LIST = (ModelError, OSError, asyncio.TimeoutError, ConnectionError)       # chatapp/main.py


async def trial():
    policy, out = R.Policy(timeout_ms=100, breaker=True), {}

    async def silent():
        await asyncio.sleep(99)

    async def bug():
        raise KeyError("choices")

    async def good():
        return "reply"

    def refusing(client, status):
        return client("http://model", "main", transport=httpx.MockTransport(lambda r: httpx.Response(status, json={"error": "no"})))

    def empty(client):
        return client("http://model", "main", transport=httpx.MockTransport(lambda r: httpx.Response(200, text="data: [DONE]\n\n")))

    for which, breaker, call, client, listed in (("course", R.Breaker, R.call, ModelClient, WORLD_LIST),
                                                 ("corrected", F.Breaker, F.call, F.Client, F.FAILED)):
        dead = client("http://127.0.0.1:9", "main")
        cases = {"a reply": good, "silence": silent, "refused connection": lambda: dead.first_token([], 5), "a bug": bug, "cancelled": silent, "status 400": lambda: refusing(client, 400).first_token([], 5), "no token": lambda: empty(client).first_token([], 5)}
        out[which] = {}
        for name, fn in cases.items():
            b, budget = breaker("model", open_s=0.05), R.RetryBudget()
            for _ in range(5):
                b.failure()
            await asyncio.sleep(0.06)
            t = asyncio.create_task(call(fn, policy, b, budget, retry_on=listed))
            await asyncio.sleep(0.02)
            if name == "cancelled":
                t.cancel()
            await asyncio.gather(t, return_exceptions=True)
            await asyncio.sleep(0.3)                                         # the dependency is well by now
            try:
                got = (await call(good, policy, b, budget, retry_on=listed))[0]
            except R.BreakerOpen:
                got = "refused"
            out[which][name] = got
        b, n = breaker("model"), 0                                           # a dead model from the start
        for _ in range(8):
            try:
                await call(lambda: dead.first_token([], 5), policy, b, R.RetryBudget(), retry_on=listed)
            except R.BreakerOpen:
                n += 1
            except Exception:
                pass
        out[which]["dead model, 8 calls: refused by the breaker"] = n
        for status in (400, 401, 408, 429, 500, 503):                        # a model that is up and answers this status
            b, n, c = breaker("model"), 0, refusing(client, status)
            for _ in range(8):
                try:
                    await call(lambda: c.first_token([], 5), policy, b, R.RetryBudget(), retry_on=listed)
                except R.BreakerOpen:
                    n += 1
                except (ModelError, F.Rejected):
                    pass
            out[which][f"status {status}, 8 calls: refused by the breaker"] = n
        b, n, c = breaker("model"), 0, empty(client)
        for _ in range(8):
            try:
                await call(lambda: c.first_token([], 5), policy, b, R.RetryBudget(), retry_on=listed)
            except R.BreakerOpen:
                n += 1
            except ModelError:
                pass
        out[which]["an answer without a token, 8 calls: refused by the breaker"] = n
        # a call cancelled in its backoff while another call is the trial: is a third one let in beside the trial?
        slow = R.Policy(timeout_ms=5000, retries=1, backoff_ms=60_000, breaker=True)
        b = breaker("model", threshold=2, open_s=0.05)

        async def fail():
            raise ModelError("x")
        first = asyncio.create_task(call(fail, slow, b, R.RetryBudget(), retry_on=listed))
        await asyncio.sleep(0.01)
        await asyncio.gather(call(fail, policy, b, R.RetryBudget(), retry_on=listed), return_exceptions=True)       # opens it
        await asyncio.sleep(0.06)
        other = asyncio.create_task(call(silent, R.Policy(timeout_ms=5000, breaker=True), b, R.RetryBudget(), retry_on=listed))
        await asyncio.sleep(0.01)
        first.cancel()
        await asyncio.gather(first, return_exceptions=True)
        out[which]["cancelled in backoff: the other call is still the only trial"] = b.trial and not b.allow()
        other.cancel()
        await asyncio.gather(other, return_exceptions=True)
    return out


async def leave():
    app, seen = FastAPI(), {}

    @app.post("/before")
    async def before():
        await asyncio.sleep(2)
        return 1

    @app.post("/after")
    async def after():
        async def g():
            yield "a"
            await asyncio.sleep(2)
            yield "b"
        return StreamingResponse(g())

    async def outer(scope, receive, send):
        t = time.perf_counter()
        try:
            await app(scope, receive, send)
        finally:
            if scope["type"] == "http":
                seen[scope["path"]] = round(time.perf_counter() - t, 1)
    srv = uvicorn.Server(uvicorn.Config(outer, port=18913, log_level="critical"))
    t = asyncio.create_task(srv.serve())
    await asyncio.sleep(0.5)
    for p in ("/before", "/after"):
        try:
            async with asyncio.timeout(0.3), httpx.AsyncClient() as c, c.stream("POST", "http://127.0.0.1:18913" + p) as r:
                async for _ in r.aiter_bytes():
                    pass
        except TimeoutError:
            pass
        await asyncio.sleep(2.2)
    srv.should_exit = True
    await t
    return {"the user left after": 0.3, "the server's work ended after": seen, **{k: md.version(k) for k in ("uvicorn", "starlette")}}


# --- the code of Advanced A5
client = httpx.AsyncClient(timeout=httpx.Timeout(2.0, connect=0.5))


async def post_by(url, body, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("past the deadline")
    async with asyncio.timeout(remaining):
        return await client.post(url, json=body)
# ---


async def deadline():
    async def pieces(r, w):
        try:
            await r.readuntil(b"\r\n\r\n")
            w.write(b"HTTP/1.1 200 OK\r\nContent-Length: 10\r\n\r\n")
            for _ in range(10):
                await asyncio.sleep(0.2)
                w.write(b"x")
                await w.drain()
        except OSError:
            pass
        w.close()
    srv = await asyncio.start_server(pieces, "127.0.0.1", 0)
    url, out = f"http://127.0.0.1:{srv.sockets[0].getsockname()[1]}/", {}
    t = time.monotonic()
    await client.post(url, json={}, timeout=0.5)
    out["httpx timeout=0.5: the call took"] = round(time.monotonic() - t, 2)
    for left in (0.5, -1, 5):
        t = time.monotonic()
        try:
            await post_by(url, {}, t + left)
            r = "reply"
        except TimeoutError:
            r = "TimeoutError"
        out[f"post_by, {left} s left"] = [r, round(time.monotonic() - t, 2)]
    srv.close()
    return out


async def main():
    out = {"trial": await trial(), "leave": await leave(), "deadline": await deadline()}
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(HERE, "../runs/l11_checks.json"), "w"), indent=1)


asyncio.run(main())
