"""Lesson 13's app: the course's app (v3) with a second model provider behind its model call. Off until
POST /lab/l13 {"fallback": true}. Mounted into the app container by l13.yaml: uvicorn l13_app:app."""
import asyncio
import importlib.util
import logging
import os
import sys
import time

from fastapi import Request

from chatapp import resilience as R
from chatapp.model_client import ModelClient, ModelError


# Lesson 11's call behind a breaker, as its section 5 prints it
class Rejected(Exception):                 # a 4xx: the model is well, our request was wrong
    pass


async def check(response):                 # httpx calls this for every answer
    s = response.status_code
    if 400 <= s < 500 and s not in (408, 429):
        raise Rejected(s)


class Client(ModelClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.http.event_hooks = {"response": [check]}

    async def first_token(self, messages, max_tokens):
        try:
            first, rest, seconds = await super().first_token(messages, max_tokens)
        except Rejected:
            raise
        except Exception as e:             # whatever else went wrong before the first token
            raise ModelError(repr(e)) from e
        if not first:
            raise ModelError("the reply ended without a token")
        return first, rest, seconds


FAILED = (ModelError, asyncio.TimeoutError)


async def guarded(breaker, call, limit=2.0):
    if not breaker.allow():                # open, or a trial is under way
        raise R.BreakerOpen(breaker.name)
    trial = breaker.trial                  # is this call the trial?
    try:
        result = await asyncio.wait_for(call(), limit)
    except FAILED:
        breaker.failure()                  # counts it; a failed trial opens the breaker again
        raise
    except BaseException:                  # cancelled, or our own mistake: says nothing about the model
        if trial:
            breaker.trial = False          # give the place back: the next call is the trial
        raise
    breaker.success()                      # closes it
    return result


log = logging.getLogger("model")


def patched_main():
    """The course's app with lesson 11's two changes (its lab/l11_resilience.py): the list of errors that give the credit
    back has Rejected too, and a Rejected is answered 500, not 503 (a 503 invites a retry that fails the same way)."""
    spec = importlib.util.find_spec("chatapp.main")
    src = open(spec.origin).read()
    for a, b in (("ConnectionError, R.BreakerOpen) as e:", "ConnectionError, R.BreakerOpen, R.Rejected) as e:"),
                 ('''        finish("send", 503, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, 503,''',
                  '''        status = 500 if isinstance(e, R.Rejected) else 503
        finish("send", status, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, status,''')):
        assert src.count(a) == 1
        src = src.replace(a, b)
    R.Rejected = Rejected
    main = importlib.util.module_from_spec(spec)
    sys.modules["chatapp.main"] = main
    exec(compile(src, spec.origin, "exec"), main.__dict__)
    return main


chat = patched_main()
app = chat.app
LAB = {"fallback": False, "prompt_chars": [], "second": 0, "main_calls": []}
MAIN = {"stub": chat.S.model_url, "refused": "http://127.0.0.1:9", "dns": "http://nope.invalid:8000", "drop": "http://127.0.0.1:9100", "empty": "http://127.0.0.1:9101"}


class Logged:
    """For the lab only: when each call to the main provider began and how it ended."""

    def __init__(self, client):
        self.client = client

    async def first_token(self, messages, max_tokens):
        row = [round(time.time(), 3), None, "running"]
        LAB["main_calls"].append(row)
        try:
            res = await self.client.first_token(messages, max_tokens)
            row[2] = "ok"
            return res
        except (ModelError, Rejected) as e:
            row[2] = "error" if isinstance(e, ModelError) else "rejected"
            raise
        except asyncio.CancelledError:
            row[2] = "cancelled"               # by the 2 s deadline
            raise
        finally:
            row[1] = round(time.time(), 3)

    async def aclose(self):
        await self.client.aclose()


async def hang_up(r, w):
    """A provider that takes the request and closes the connection before any answer."""
    await r.read(100)
    w.close()


async def no_token(r, w):
    """A provider that answers 200 and ends the stream without a single token."""
    await r.read(65536)
    w.write(b"HTTP/1.1 200 OK\r\ncontent-type: text/event-stream\r\nconnection: close\r\n\r\ndata: [DONE]\n\n")
    await w.drain()
    w.close()


class TwoModels:
    def __init__(self, main, second):
        self.main, self.second = main, second
        self.breaker = R.Breaker("model")

    async def first_token(self, messages, max_tokens):
        LAB["prompt_chars"].append(sum(len(m["content"]) for m in messages))
        if not LAB["fallback"]:
            return await self.main.first_token(messages, max_tokens)
        try:
            return await guarded(
                self.breaker, lambda: self.main.first_token(
                    messages, max_tokens), 2.0)
        except Rejected as e:
            log.error("main provider refused us: %s", e)
            if e.args[0] not in (401, 402, 403, 404):
                raise             # malformed: wrong for both
        except (*FAILED, R.BreakerOpen):
            pass
        LAB["second"] += 1
        try:
            return await asyncio.wait_for(self.second.first_token(
                messages, max_tokens), 2.0)
        except Rejected as e:
            log.error("second provider refused us: %s", e)
            raise

    async def aclose(self):
        await self.main.aclose()
        await self.second.aclose()


@app.post("/lab/l13")
async def lab(request: Request):
    body = await request.json()
    LAB.update(fallback=bool(body.get("fallback")), prompt_chars=[], second=0, main_calls=[])
    main = body.get("main", "stub")
    if main == "drop" and "drop" not in chat.state:
        chat.state["drop"] = await asyncio.start_server(hang_up, "127.0.0.1", 9100)
    if main == "empty" and "empty" not in chat.state:
        chat.state["empty"] = await asyncio.start_server(no_token, "127.0.0.1", 9101)
    chat.state["model"] = TwoModels(Logged(Client(MAIN[main], "main")), Client(os.environ["SECOND_URL"], "second"))
    return LAB


@app.get("/lab/l13")
async def seen():
    return LAB
