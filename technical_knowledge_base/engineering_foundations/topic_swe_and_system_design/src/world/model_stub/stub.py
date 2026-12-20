"""The model stub: an OpenAI-style chat completion server that streams a fixed text at set timings, so every lab is
reproducible on the CPU. It waits a first-token delay, then sends one token every per-token interval.

Default timings come from the inference course's measured desk (Qwen2.5-7B-Instruct in vLLM on one RTX 5090, one user,
a 512-token prompt and 256 output tokens): first token 35.1 ms (numbers.json key vllm.one.ttft_ms.median) and 9.73 ms per
output token (vllm.one.tpot_ms.median), read 2026-12-20. With CURVE=vllm7b the timings follow that desk's closed-loop
sweep instead: first token and time per token grow with the number of streams in flight (table USERS below).

Failure modes (for lessons 7, 11 and 13), set with POST /admin/mode {"mode": ..., ...} or the MODE variable:
  normal          as above
  slow            every timing multiplied by slow_factor (default 10)
  hang            accept the request, then send nothing (until the client gives up, or hang_s, default 600 s)
  fail            answer 500 at once; with fail_rate below 1, only that fraction of requests fails
  cut             stream after_tokens tokens (default 20), then drop the connection mid-reply
Run: uvicorn stub:app --port 58090 (world README, "The model stub")."""
import asyncio
import json
import os
import random
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest
from starlette.responses import Response

TTFT_MS = float(os.environ.get("TTFT_MS", "35.1"))
TPOT_MS = float(os.environ.get("TPOT_MS", "9.73"))
DEFAULT_MAX_TOKENS = int(os.environ.get("MAX_TOKENS", "256"))
CURVE = os.environ.get("CURVE", "flat")          # flat | vllm7b
# The inference desk's sweep (runs/vllm_sweep.json there; medians of 3): users in flight -> (first token ms, ms per token).
USERS = [(1, 35.147, 9.713), (4, 135.862, 9.922), (16, 306.315, 11.67), (64, 397.678, 18.329), (256, 636.98, 60.189)]
TEXT = ("Measure first, then change one thing at a time and measure again. A queue grows when work arrives faster than "
        "it leaves, and it grows long before the server is fully busy. Every box in a system exists because something "
        "broke without it, and every box costs latency, money or consistency. ").split()

MODE = {"mode": os.environ.get("MODE", "normal"), "slow_factor": 10.0, "fail_rate": 1.0, "hang_s": 600.0,
        "after_tokens": 20}
ACTIVE = Gauge("stub_streams_in_flight", "replies being streamed")
REQS = Counter("stub_requests_total", "requests by outcome", ["outcome"])
TOKENS = Counter("stub_tokens_total", "tokens sent")
app = FastAPI(title="model stub")
active = {"n": 0}


def timings(users):
    """(first token ms, ms per token) for this many streams in flight."""
    if CURVE != "vllm7b":
        return TTFT_MS, TPOT_MS
    u = max(1, users)
    for (u0, f0, t0), (u1, f1, t1) in zip(USERS, USERS[1:]):
        if u <= u1:
            w = (u - u0) / (u1 - u0)
            return f0 + w * (f1 - f0), t0 + w * (t1 - t0)
    return USERS[-1][1], USERS[-1][2]


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/admin/mode")
async def get_mode():
    return {**MODE, "ttft_ms": TTFT_MS, "tpot_ms": TPOT_MS, "curve": CURVE}


@app.post("/admin/mode")
async def set_mode(request: Request):
    body = await request.json()
    unknown = set(body) - set(MODE)
    if unknown or body.get("mode", "normal") not in ("normal", "slow", "hang", "fail", "cut"):
        return JSONResponse({"error": f"bad mode or keys {sorted(unknown)}"}, 400)
    MODE.update(body)
    return MODE


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    n_out = int(body.get("max_tokens") or DEFAULT_MAX_TOKENS)
    mode = MODE["mode"]
    if mode == "fail" and random.random() < float(MODE["fail_rate"]):
        REQS.labels("failed").inc()
        return JSONResponse({"error": {"message": "stub: injected failure", "type": "server_error"}}, 500)
    factor = float(MODE["slow_factor"]) if mode == "slow" else 1.0
    rid = f"chatcmpl-stub-{time.time_ns()}"
    model = body.get("model", "stub")

    def chunk(delta, finish=None):
        return "data: " + json.dumps({"id": rid, "object": "chat.completion.chunk", "model": model,
                                      "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}) + "\n\n"

    async def tokens():
        """Yield (index, text) on schedule: token k is due at start + first-token delay + k x per-token interval."""
        active["n"] += 1
        ACTIVE.set(active["n"])
        try:
            ttft, tpot = timings(active["n"])
            start = time.perf_counter()
            if mode == "hang":
                await asyncio.sleep(float(MODE["hang_s"]))
                return
            for k in range(n_out):
                due = start + (ttft + k * tpot) * factor / 1000
                d = due - time.perf_counter()
                if d > 0:
                    await asyncio.sleep(d)
                if mode == "cut" and k >= int(MODE["after_tokens"]):
                    raise ConnectionResetError("stub: injected cut")
                yield k, TEXT[k % len(TEXT)] + " "
        finally:
            active["n"] -= 1
            ACTIVE.set(active["n"])

    if not body.get("stream"):
        text = "".join([t async for _, t in tokens()])
        REQS.labels("ok").inc()
        TOKENS.inc(n_out)
        return {"id": rid, "object": "chat.completion", "model": model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "length"}],
                "usage": {"prompt_tokens": 0, "completion_tokens": n_out, "total_tokens": n_out}}

    async def sse():
        yield chunk({"role": "assistant"})
        sent = 0
        async for _, t in tokens():
            sent += 1
            TOKENS.inc()
            yield chunk({"content": t})
        REQS.labels("ok" if mode != "hang" else "hung").inc()
        yield chunk({}, "length")
        yield "data: [DONE]\n\n"

    return StreamingResponse(sse(), media_type="text/event-stream")
