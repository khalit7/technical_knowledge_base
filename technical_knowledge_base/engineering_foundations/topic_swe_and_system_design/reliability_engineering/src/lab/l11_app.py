"""Lesson 11's app: the course's app (v3) unchanged, with a limit on the requests in progress of each kind around it.
Mounted into the app container by l11.yaml and started as uvicorn l11_app:app. The limits are off until POST /lab/limits
sets them, so one container serves every run."""
import json
import os
import time

from chatapp import db, resilience

if os.environ.get("L11_BREAKER", "fixed") == "fixed":     # the corrected breaker and error list (l11_resilience.py)
    import l11_resilience as fixed
    resilience.call, resilience.Breaker = fixed.call, fixed.Breaker
    chat = fixed.patched_main()
    chat.ModelClient = fixed.Client
else:
    import chatapp.main as chat
chat_app = chat.app
TRACE = {}                                                # POST /lab/trace starts it: what each database attempt did


async def traced_read(pool, conversation_id, user_id, limit, slow_ms=0):
    """db.recent_messages, with pool.fetch written out (it is these two lines in asyncpg) so that both can be timed."""
    t0, got = time.perf_counter(), None
    TRACE["attempts"] += 1
    ok = False
    try:
        async with pool.acquire() as conn:
            got = time.perf_counter()
            q = (db.RECENT_SLOW, conversation_id, user_id, limit, slow_ms) if slow_ms else (db.RECENT, conversation_id, user_id, limit)
            rows = await conn.fetch(*q)
        ok = True
        return [{"id": r["id"], "role": r["role"], "content": r["content"], "tokens": r["tokens"],
                 "created_at": r["created_at"].isoformat()} for r in reversed(rows)]
    finally:
        if got:
            k = "ok" if ok else "cut"
            TRACE[k] += 1
            TRACE[k + "_held_ms"].append(round((time.perf_counter() - got) * 1000, 1))
            TRACE[k + "_waited_ms"].append(round((got - t0) * 1000, 1))


def kind_of(scope):
    if scope["type"] != "http" or not scope["path"].endswith("/messages"):
        return None
    return {"POST": "send", "GET": "read"}.get(scope["method"])


async def answer(send, status, body, headers=()):
    data = json.dumps(body).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(data)).encode()), *headers]})
    await send({"type": "http.response.body", "body": data})


class Limit:
    """At most limits[kind] requests of a kind in progress; one more is refused at once with 503."""

    def __init__(self, app, limits):
        self.app, self.limits, self.open, self.refused = app, limits, {}, {}

    async def __call__(self, scope, receive, send):
        kind = kind_of(scope)
        if scope.get("path") == "/lab/limits":
            return await self.lab(scope, receive, send)
        if scope.get("path") == "/lab/trace":
            if scope["method"] == "POST":
                TRACE.update(attempts=0, ok=0, cut=0, ok_held_ms=[], ok_waited_ms=[], cut_held_ms=[], cut_waited_ms=[])
                db.recent_messages = traced_read
            return await answer(send, 200, TRACE)
        if kind not in self.limits:
            return await self.app(scope, receive, send)
        if self.open.get(kind, 0) >= self.limits[kind]:
            self.refused[kind] = self.refused.get(kind, 0) + 1
            return await answer(send, 503, {"error": "busy, try again"}, [(b"retry-after", b"1")])
        self.open[kind] = self.open.get(kind, 0) + 1
        try:
            await self.app(scope, receive, send)      # returns when the whole reply has been sent
        finally:
            self.open[kind] -= 1

    async def lab(self, scope, receive, send):
        if scope["method"] == "POST":
            m = await receive()
            self.limits = json.loads(m.get("body") or b"{}")
            self.refused = {}
        await answer(send, 200, {"limits": self.limits, "open": self.open, "refused": self.refused})


app = Limit(chat_app, {})


SPENT = {"accept_s": 0.0, "accept_errors": 0}


def watch_accept(stop_at_error):
    """Python 3.12's asyncio takes waiting connections in a loop of up to 2,048 (uvicorn's queue length). At the open-files
    limit each accept() fails, and the loop does not stop at the first failure: it logs every one of them and sets a timer
    for each. This times that loop and counts the failures; with stop_at_error it adds the missing `return`."""
    import asyncio.selector_events as ev
    import inspect
    import textwrap
    src = textwrap.dedent(inspect.getsource(ev.BaseSelectorEventLoop._accept_connection))
    if stop_at_error:
        old = "ssl_shutdown_timeout)\n            else:\n                raise"
        assert src.count(old) == 1
        src = src.replace(old, "ssl_shutdown_timeout)\n                return\n            else:\n                raise")
    exec(src, ev.__dict__, ns := {})
    fn, handler = ns["_accept_connection"], ev.BaseSelectorEventLoop.call_exception_handler

    def accept(*a, **k):
        t = time.perf_counter()
        try:
            return fn(*a, **k)
        finally:
            SPENT["accept_s"] += time.perf_counter() - t

    def counted(self, ctx):
        SPENT["accept_errors"] += "out of system resource" in ctx.get("message", "")
        return handler(self, ctx)
    ev.BaseSelectorEventLoop._accept_connection, ev.BaseSelectorEventLoop.call_exception_handler = accept, counted


def sample():
    """L11_SAMPLE=1: once a second, in the container's log: requests in progress by kind, database connections free, the
    share of the app's core in use, and the seconds and failures of the accept loop."""
    t, c, s = time.perf_counter(), time.process_time(), dict(SPENT)
    while True:
        time.sleep(1)
        t2, c2, s2 = time.perf_counter(), time.process_time(), dict(SPENT)
        pool = chat.state.get("pool")
        print(json.dumps({"open": app.open, "db_free": pool.get_idle_size() if pool else None, "cpu": round((c2 - c) / (t2 - t), 2),
                          **{k: round((s2[k] - s[k]) / (t2 - t), 3) for k in s2}}), flush=True)
        t, c, s = t2, c2, s2


if os.environ.get("L11_SAMPLE"):
    import threading
    watch_accept(os.environ["L11_SAMPLE"] == "return")
    threading.Thread(target=sample, daemon=True).start()
