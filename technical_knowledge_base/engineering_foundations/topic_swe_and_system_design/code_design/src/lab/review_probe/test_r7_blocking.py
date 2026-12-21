"""Review lab, diff 7, measured on the app: the diff replaces the model client's streamed async call with a plain
synchronous HTTP call (httpx.post) inside the async first_token. Ten messages sent at once, the stub's first token set to
200 ms, and one health check sent while they wait: how long do they take with the app's client and with the diff's?
Writes ../runs/l4_review7.json. Run with STEP=10 (conftest.py), three repeats inside the test."""
import asyncio
import json
import time
from pathlib import Path
from statistics import median

import httpx

from tests_v1.test_send import new_user

OUT = Path(__file__).resolve().parents[2] / "runs" / "l4_review7.json"


class DiffClient:
    """The diff under review: one blocking POST for the whole reply, then the reply split into words."""

    def __init__(self, base_url, model_name):
        self.base_url, self.model_name = base_url, model_name

    async def first_token(self, messages, max_tokens):
        t0 = time.perf_counter()
        r = httpx.post(self.base_url + "/v1/chat/completions", timeout=30,             # blocks the event loop
                       json={"model": self.model_name, "messages": messages, "max_tokens": max_tokens, "stream": False})
        words = r.json()["choices"][0]["message"]["content"].split(" ")

        async def rest():
            for w in words[1:]:
                yield w + " "
        return words[0] + " ", rest(), time.perf_counter() - t0


def burst(base, users, n=10):
    async def go():
        async with httpx.AsyncClient(base_url=base, timeout=30) as c:
            async def send(h, cid):
                await c.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 5, "stream": False})

            async def health():
                await asyncio.sleep(0.05)              # sent while the ten wait for the model
                t = time.perf_counter()
                await c.get("/healthz")
                return time.perf_counter() - t
            t0 = time.perf_counter()
            res = await asyncio.gather(health(), *[send(h, cid) for _, h, cid in users[:n]])
            return time.perf_counter() - t0, res[0]
    return asyncio.run(go())


def test_r7_blocking_call(stack, client):
    base, stub, mod = stack
    stub.TTFT_MS = 200.0
    users = [new_user(client) for _ in range(10)]
    app_client = mod.state["model"]
    out = {}
    try:
        for name, model in (("app_client", app_client), ("diff_blocking", DiffClient(app_client.http.base_url.__str__().rstrip("/"), app_client.model_name))):
            mod.state["model"] = model
            reps = [burst(base, users) for _ in range(3)]
            out[name] = {"total_s_median": round(median(r[0] for r in reps), 3), "health_s_median": round(median(r[1] for r in reps), 3),
                         "total_s_repeats": [round(r[0], 3) for r in reps], "health_s_repeats": [round(r[1], 3) for r in reps]}
    finally:
        mod.state["model"] = app_client
        stub.TTFT_MS = 0.0
    out.update(n=10, stub_first_token_ms=200, date=time.strftime("%Y-%m-%d"),
               setup="the app copy at step 10 served by uvicorn (one event loop) on 127.0.0.1, the stub likewise, "
                     "Postgres 17.6 in a container; ten whole-reply messages sent at once, a /healthz 50 ms later")
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    assert out["diff_blocking"]["total_s_median"] > 3 * out["app_client"]["total_s_median"]
