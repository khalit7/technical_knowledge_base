"""Lesson 11's corrected breaker. The course's (chatapp/resilience.py) gives its trial's place back only after a success
or an error on the caller's list. A trial that ends any other way (one of httpx's own errors, a cancelled call, a bug)
keeps the place, and the breaker refuses for ever. And httpx's errors, among them a refused connection, are on no list, so a
dead model is never counted. Here: Client turns every error before the first token into ModelError (the same class as in
lesson 13), except a 4xx other than 408 and 429, which is our own mistake (Rejected, not counted and not retried); and
call() releases its own trial, never another call's, however it ends. l11_app.py puts both into the app (L11_BREAKER=world leaves
the app as it is)."""
import asyncio
import importlib.util
import random
import sys

from chatapp import metrics as M, resilience as R
from chatapp.model_client import ModelClient, ModelError


class Rejected(Exception):
    """The model answered 4xx: it is well, our request was wrong. Not a failure of the dependency, so it is not a
    ModelError and no breaker counts it. The app must catch it by name (patched_main): refund, free the key, answer 500."""


async def check(r):
    if 400 <= r.status_code < 500 and r.status_code not in (408, 429):
        raise Rejected(f"model answered {r.status_code}")


class Client(ModelClient):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.http.event_hooks = {"response": [check]}

    async def first_token(self, messages, max_tokens):
        try:
            first, rest, seconds = await super().first_token(messages, max_tokens)
        except Rejected:
            raise
        except Exception as e:
            raise ModelError(repr(e)) from e
        if not first:
            raise ModelError("the reply ended without a token")
        return first, rest, seconds


def patched_main():
    """chatapp.main with two lines changed: its error list also has Rejected, and a Rejected is answered 500, not 503 (a 503
    invites a retry, and the same request would be rejected again)."""
    spec = importlib.util.find_spec("chatapp.main")
    src = open(spec.origin).read()
    for a, b in (("except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, R.BreakerOpen) as e:",
                  "except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, R.BreakerOpen, R.Rejected) as e:"),
                 ("""        finish("send", 503, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, 503,""",
                  """        status = 500 if isinstance(e, R.Rejected) else 503
        finish("send", status, timer)
        return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, status,""")):
        assert src.count(a) == 1
        src = src.replace(a, b)
    R.Rejected = Rejected
    main = importlib.util.module_from_spec(spec)
    sys.modules["chatapp.main"] = main
    exec(compile(src, spec.origin, "exec"), main.__dict__)
    return main


FAILED = (ModelError, asyncio.TimeoutError)


class Breaker(R.Breaker):
    def release(self):
        """The trial ended without an answer about the dependency: the next call becomes the trial."""
        self.trial = False


async def call(fn, policy, breaker, budget, on_attempt=None, retry_on=(Exception,)):
    """resilience.call, with one change: whatever way an attempt ends, a trial gives its place back."""
    if policy.breaker and not breaker.allow():
        M.BREAKER_REJECTED.labels(breaker.name).inc()
        raise R.BreakerOpen(breaker.name)
    trial = policy.breaker and breaker.trial              # allow() has just made this call the trial: nobody else is let in
    budget.deposit()
    attempt = 0
    while True:
        attempt += 1
        if on_attempt:
            on_attempt()
        try:
            coro = fn()
            res = await (asyncio.wait_for(coro, policy.timeout_ms / 1000) if policy.timeout_ms else coro)
            if policy.breaker:
                breaker.success()
            return res, attempt
        except BaseException as e:                        # failed, or cancelled, or an error we did not expect
            failed = isinstance(e, retry_on)
            if policy.breaker and failed:
                breaker.failure()
            elif trial:
                breaker.release()
            if not failed:
                raise
            last = e
        if attempt > policy.retries:
            raise last
        if policy.budget and not budget.withdraw():
            M.RETRIES_DENIED.labels(breaker.name).inc()
            raise last
        if policy.breaker and not breaker.allow():
            M.BREAKER_REJECTED.labels(breaker.name).inc()
            raise last
        trial = policy.breaker and breaker.trial
        M.RETRIES.labels(breaker.name).inc()
        if policy.backoff_ms:
            try:
                await asyncio.sleep(random.uniform(0, policy.backoff_ms * 2 ** (attempt - 1)) / 1000)
            except BaseException:                         # cancelled while waiting
                if trial:
                    breaker.release()
                raise
