"""Section 5's code in one process, no docker: the breaker's test call ends in every way it can. Prints, and writes
../runs/l13_breaker.json. python3 -B l13_breaker_check.py (needs httpx, prometheus_client, fastapi, asyncpg)."""
import asyncio
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world/app/v3"))
sys.path.insert(0, HERE)
import httpx  # noqa: E402
import l13_app as L  # noqa: E402                                 # the page's code, as it is, on the course's app with lesson 11's two changes
from l13_app import Client, ModelError, R, TwoModels  # noqa: E402

L.LAB["fallback"] = True
LOGGED = []
L.log.addFilter(lambda rec: LOGGED.append(rec.getMessage()))      # counted, not printed


class Second:
    async def first_token(self, m, n):
        return "second", None, 0


class Fake:
    def __init__(self, do):
        self.do = do

    async def first_token(self, m, n):
        return await self.do()


async def ok():
    return "main", None, 0


async def silent():
    await asyncio.sleep(99)


async def bug():
    raise KeyError("choices")


def http(handler):
    c = Client("http://main", "main", transport=httpx.MockTransport(handler))
    return c


async def through_the_app(models):
    """One POST to the app's own message route. Only its database calls are faked; they count what they are asked to do."""
    did = {"spend": 0, "refund": 0, "key freed": 0}

    class Conn:
        def transaction(self):
            return self

        def acquire(self):
            return self

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def execute(self, sql, *a):
            did["key freed"] += sql.startswith("DELETE FROM idempotency_keys")

    def fake(value, name=None):
        async def f(*a, **k):
            if name:
                did[name] += 1
            return value
        return f
    db, chat = L.chat.db, L.chat
    db.owner_of, db.claim_idempotency_key, db.add_message, db.history, db.write_outbox = fake(1), fake(True), fake(1), fake([]), fake(None)
    db.spend_credits, db.refund_credits = fake(1, "spend"), fake(1, "refund")
    chat.need_user = lambda a: 1
    chat.state.update(pool=Conn(), cache=None, model=models, model_breaker=R.Breaker("app"), model_budget=R.RetryBudget())
    LOGGED.clear()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(chat.app), base_url="http://app") as c:
        r = await c.post("/v1/conversations/1/messages", json={"content": "hi"}, headers={"idempotency-key": "k"})
    return {"status": r.status_code, "credits_taken": did["spend"], "credits_back": did["refund"], "key_freed": did["key freed"], "log": list(LOGGED)}


async def main():
    async def hang_up(r, w):
        await r.read(100)
        w.close()
    srv = await asyncio.start_server(hang_up, "127.0.0.1", 0)
    port = srv.sockets[0].getsockname()[1]
    sse = lambda t: httpx.Response(200, text=t)
    cases = {"a reply": Fake(ok), "silence": Fake(silent), "status 500": http(lambda r: httpx.Response(500)),
             **{f"status {s}": http(lambda r, s=s: httpx.Response(s)) for s in (400, 401, 402, 408, 422, 429)},
             "connection refused": Client("http://127.0.0.1:9", "main"), "name not found": Client("http://nope.invalid", "main"),
             "dropped before the answer": Client(f"http://127.0.0.1:{port}", "main"),
             "a 200 that ends without a token": http(lambda r: sse("data: [DONE]\n\n")), "a 200 with an empty body": http(lambda r: sse("")),
             "an answer that is no JSON": http(lambda r: sse("data: <html>\n\n")), "a bug outside Client": Fake(bug)}
    out = {}
    for name, m in list(cases.items()) + [("cancelled from outside", Fake(silent))]:
        t = TwoModels(m, Second())
        for _ in range(5):
            t.breaker.failure()
        t.breaker.open_until = time.monotonic() - 0.01            # 2 s have passed: the next call is the test
        task = asyncio.create_task(t.first_token([], 5))
        if name.startswith("cancelled"):
            await asyncio.sleep(0.05)
            task.cancel()
        try:
            got = (await task)[0]
        except BaseException as e:
            got = type(e).__name__
        await asyncio.sleep(max(0, t.breaker.open_until - time.monotonic()) + 0.02 if t.breaker.open_until else 0)
        out[name] = {"user_gets": got, "main_tried_again_later": t.breaker.allow()}
        print(name, out[name])
    # eight calls in a row that end the same way, from a closed breaker: what the user gets, and does the breaker open?
    row = {}
    for name in ("status 400", "status 422", "status 401", "status 402", "status 403", "status 404", "status 408", "status 429", "status 500", "a 200 that ends without a token"):
        calls = []

        def answer(r, name=name, calls=calls):
            calls.append(1)
            return sse("data: [DONE]\n\n") if name.startswith("a 200") else httpx.Response(int(name[-3:]))
        t, users = TwoModels(http(answer), Second()), []
        LOGGED.clear()
        for _ in range(8):
            try:
                users.append((await t.first_token([], 5))[0])
            except Exception as e:
                users.append(type(e).__name__)
        assert len(set(users)) == 1
        row[name] = {"user_gets": users[0], "calls_to_main": len(calls), "breaker_open": time.monotonic() < t.breaker.open_until, "log_lines": len(LOGGED)}
        print("8 x", name, row[name])
    # the whole route of the app, with the database faked: what the user gets, and is the credit given back once?
    app = {}
    down = lambda: http(lambda r: httpx.Response(500))
    refuses = lambda s: http(lambda r: httpx.Response(s))
    for s in (400, 422):
        app[f"main {s}"] = await through_the_app(TwoModels(refuses(s), Second()))
    for s in (400, 401, 402, 403, 404, 422, 429, 500):
        app[f"main 500, second {s}"] = await through_the_app(TwoModels(down(), refuses(s)))
    app["main 401, second 401"] = await through_the_app(TwoModels(refuses(401), refuses(401)))
    for k, v in app.items():
        print("app:", k, v)
    # two calls at once when a test is due: one is the test, the other goes to the second provider; a late call that ends
    # while the test runs does not take the test's place away
    go = asyncio.Event()

    async def wait():
        await go.wait()
        return "main", None, 0
    t = TwoModels(Fake(wait), Second())
    late = asyncio.create_task(t.first_token([], 5))              # began while the breaker was closed
    await asyncio.sleep(0.01)
    for _ in range(5):
        t.breaker.failure()
    t.breaker.open_until = time.monotonic() - 0.01
    two = [asyncio.create_task(t.first_token([], 5)) for _ in range(2)]
    await asyncio.sleep(0.05)
    late.cancel()
    await asyncio.sleep(0.01)
    third = (await t.first_token([], 5))[0]                       # the test is still running
    go.set()
    row["two at once"] = {"users_get": [(await x)[0] for x in two], "a third, after a late call was cancelled": third, "closed_after": t.breaker.allow() and not t.breaker.trial}
    print(row["two at once"])
    json.dump({"test_call": out, "eight_in_a_row": row, "through_the_app": app}, open(os.path.join(HERE, "../runs/l13_breaker.json"), "w"), indent=1)


asyncio.run(main())
