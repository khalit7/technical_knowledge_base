"""l7_lib.py: lesson 7's helpers on top of the world's harness (../../src/world/serve_lib.py, imported read-only).

Run every script with the vLLM venv's Python (~/kb_data/inference/venv/bin/python) under the bench lock:
    KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l7 $P code/l7_trade.py
Results go to this page's src/runs/ (never to the world's runs/), each file under 900 KB.

What is here:
  * save(name, data): src/runs/<name>.json with the environment recorded;
  * gap_report(run): from a run kept with keep_tokens, per stream the first-token time, the longest gap and the gaps over
    50 / 100 / 200 ms; then the run's p99 gap, longest gap, the share of streams that ever waited over 100 ms;
  * plain(srv, reqs, concurrency): a non-streaming client over /v1/completions that records, per request, the prompt
    length, the cached prompt tokens the engine reports (vLLM: --enable-prompt-tokens-details; SGLang:
    --enable-cache-report), the send and finish times;
  * chat_ids(...): the 7B's chat template turned into token ids piece by piece, so a prompt is exact to the token.
"""
import asyncio, json, os, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S  # noqa: E402

RUNS = os.path.normpath(os.path.join(HERE, "..", "runs"))
M = S.MODEL_7B


def save(name, data):
    os.makedirs(RUNS, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data
    s = json.dumps(data, indent=1, default=str)
    if len(s) > 900_000:
        raise ValueError(f"{name}: {len(s)} bytes, over the size rule")
    p = os.path.join(RUNS, name + ".json")
    with open(p, "w") as f:
        f.write(s)
    print("saved", p, f"({len(s) // 1024} KiB)", flush=True)


def gap_report(run):
    """Per-stream and run-level gap numbers from a run made with keep_tokens=True; drops the per-token data."""
    streams = []
    for r in run.pop("requests", []):
        c = r.get("chunks_ms") or []
        if r.get("error") or len(c) < 2:
            continue
        gaps = [b[0] - a[0] for a, b in zip(c, c[1:])]
        streams.append({"ttft_ms": c[0][0] - r["sent_ms"], "max_gap_ms": max(gaps), "n_gaps": len(gaps),
                        "over50": sum(g > 50 for g in gaps), "over100": sum(g > 100 for g in gaps),
                        "over200": sum(g > 200 for g in gaps),
                        # where in its stream the longest gap fell (1 = between token 1 and token 2)
                        "max_gap_at": gaps.index(max(gaps)) + 1, "sent_ms": r["sent_ms"],
                        "max_gap_after2_ms": max(gaps[1:]) if len(gaps) > 1 else None})
    n = len(streams)
    if not n:
        return {}
    allmax = sorted(s["max_gap_ms"] for s in streams)
    rep = {"streams": n,
           "share_streams_gap_over_100": sum(s["over100"] > 0 for s in streams) / n,
           "share_streams_gap_over_200": sum(s["over200"] > 0 for s in streams) / n,
           "gaps_over_100_per_stream": statistics.fmean(s["over100"] for s in streams),
           "gaps_over_50_per_stream": statistics.fmean(s["over50"] for s in streams),
           "longest_gap_ms": allmax[-1], "median_stream_longest_gap_ms": statistics.median(allmax),
           "longest_gap_at_token": max(streams, key=lambda s: s["max_gap_ms"])["max_gap_at"],
           # the longest gap that is NOT between token 1 and 2 (the first-wave artefact the world found)
           "longest_gap_after_token2_ms": max((s["max_gap_after2_ms"] or 0) for s in streams),
           "ttft_ms_median": statistics.median(s["ttft_ms"] for s in streams)}
    run["gap_report"] = rep
    run["streams"] = [{k: round(v, 2) if isinstance(v, float) else v for k, v in s.items()} for s in streams]
    return rep


# ------------------------------------------------------------------ a non-streaming client that reads cached tokens
async def _plain_one(session, url, model, req, rec):
    body = {"model": model, "prompt": req["prompt_ids"], "max_tokens": req["max_tokens"], "temperature": 0.0,
            "ignore_eos": True, "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0, "stream": False}
    rec.update(prompt_len=len(req["prompt_ids"]), sent=time.perf_counter(), tag=req.get("tag"))
    try:
        async with session.post(url, json=body) as resp:
            j = await resp.json()
            if resp.status != 200:
                rec["error"] = f"HTTP {resp.status}: {str(j)[:300]}"
                return
        u = j.get("usage") or {}
        rec["prompt_tokens"] = u.get("prompt_tokens")
        rec["cached"] = ((u.get("prompt_tokens_details") or {}).get("cached_tokens"))
        rec["out_tokens"] = u.get("completion_tokens")
    except Exception as e:  # noqa: BLE001
        rec["error"] = repr(e)[:300]
    rec["done"] = time.perf_counter()


async def _plain_drive(port, model, reqs, concurrency):
    import aiohttp
    url = f"http://127.0.0.1:{port}/v1/completions"
    recs = [{} for _ in reqs]
    sem = asyncio.Semaphore(concurrency)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=3600)) as s:
        async def go(i, r):
            async with sem:
                await _plain_one(s, url, model, r, recs[i])
        await asyncio.gather(*[go(i, r) for i, r in enumerate(reqs)])
    return recs


def plain(srv, reqs, concurrency=1):
    """Send reqs (each {"prompt_ids", "max_tokens", "tag"}) with at most `concurrency` in flight; one at a time by
    default, so each request sees the cache the previous ones left. Returns per-request records and the makespan."""
    S.touch_lock()
    m0 = S.metrics(srv.port)
    t0 = time.perf_counter()
    recs = asyncio.run(_plain_drive(srv.port, srv.model, reqs, concurrency))
    t1 = time.perf_counter()
    m1 = S.metrics(srv.port)
    S.touch_lock()
    for r in recs:
        if "sent" in r:
            r["sent_ms"] = round((r.pop("sent") - t0) * 1e3, 2)
            r["done_ms"] = round((r.pop("done") - t0) * 1e3, 2)
    return {"makespan_s": t1 - t0, "requests": recs, "metrics": S.metrics_diff(srv.engine, m0, m1)}


# ------------------------------------------------------------------ prompts as exact token ids
_TOK = None


def tok():
    global _TOK
    if _TOK is None:
        _TOK = S.tokenizer(M)
    return _TOK


def enc(text):
    return tok()(text, add_special_tokens=False)["input_ids"]


def chat_ids(messages, add_generation_prompt=True):
    """The Qwen2.5 chat template, built from its pieces as token ids (the same ids apply_chat_template gives, checked
    in check_template())."""
    ids = []
    for m in messages:
        ids += enc("<|im_start|>" + m["role"] + "\n") + m.get("ids", enc(m.get("content", ""))) + enc("<|im_end|>\n")
    if add_generation_prompt:
        ids += enc("<|im_start|>assistant\n")
    return ids


def check_template():
    msgs = [{"role": "system", "content": "You are a help-desk assistant."}, {"role": "user", "content": "Hello there?"}]
    want = enc(tok().apply_chat_template(msgs, add_generation_prompt=True, tokenize=False))
    return chat_ids(msgs) == want
