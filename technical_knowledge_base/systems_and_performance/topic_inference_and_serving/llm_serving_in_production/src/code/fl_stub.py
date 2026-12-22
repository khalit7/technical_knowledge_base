"""fl_stub.py: a stand-in for vLLM on the CPU, only to test fl_router, fl_client and fl_run without a GPU (no number from it is used).
usage: python fl_stub.py --port 8011"""
import argparse, asyncio, json, random, signal
from aiohttp import web
p = argparse.ArgumentParser(); p.add_argument("--port", type=int); a, _ = p.parse_known_args(); N = {"run": 0, "q": 0, "h": 0, "gen": 0}


async def comp(req):
    b = await req.json(); r = web.StreamResponse(); await r.prepare(req); N["run"] += 1; N["q"] += len(b["prompt"])
    try:
        await asyncio.sleep(.03)
        for i in range(b["max_tokens"]):
            await r.write(b"data: " + json.dumps({"choices": [{"text": "x", "token_ids": [random.randrange(1000, 9999)], "finish_reason": None}]}).encode() + b"\n\n"); N["gen"] += 1
            await asyncio.sleep(.01)
        await r.write(b"data: [DONE]\n\n")
    finally:
        N["run"] -= 1
    return r


async def met(req):
    return web.Response(text=f'vllm:num_requests_running{{engine="0"}} {N["run"]}\nvllm:num_requests_waiting{{engine="0"}} 0\nvllm:kv_cache_usage_perc{{engine="0"}} 0.1\nvllm:prefix_cache_queries_total{{engine="0"}} {N["q"]}\nvllm:prefix_cache_hits_total{{engine="0"}} 0\nvllm:prompt_tokens_total{{engine="0"}} {N["q"]}\nvllm:generation_tokens_total{{engine="0"}} {N["gen"]}\n')


async def ok(req):
    return web.Response(text="ok")
app = web.Application(client_max_size=2**26); app.router.add_post("/v1/completions", comp); app.router.add_get("/metrics", met); app.router.add_get("/health", ok); app.router.add_post("/reset_prefix_cache", ok)
for x in ("sleep", "wake_up"):
    app.router.add_post("/" + x, ok)
web.run_app(app, host="127.0.0.1", port=a.port, print=None, access_log=None, shutdown_timeout=0)
