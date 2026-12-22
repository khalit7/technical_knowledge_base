"""fl_client.py: lesson 12's client and its traffic. One process; every token's arrival time is taken as it is read.
A request is timed from the moment it was due (open loop, lesson 5), and keeps the token ids it got (vLLM's return_token_ids),
so a conversation's next turn really resends the answer.
"""
import asyncio, json, math, random, time
import aiohttp

BASE = {"stream": True, "temperature": 0.0, "ignore_eos": True, "return_token_ids": True, "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0}
ids = lambda rng, n: [rng.randrange(1000, 100000) for _ in range(n)]


async def one(s, url, model, prompt, out, due, t0, **meta):
    r = dict(meta, due=due, sent=time.perf_counter() - t0, prompt=len(prompt), t=[], ids=[], err=None, port=None)
    try:
        async with s.post(url + "/v1/completions", json=dict(BASE, model=model, prompt=prompt, max_tokens=out)) as x:
            r["port"] = x.headers.get("X-Replica")
            if x.status != 200:
                r["err"] = f"HTTP {x.status}"; return r
            buf, end = b"", False
            async for piece in x.content.iter_any():
                now = time.perf_counter() - t0; buf += piece
                while b"\n\n" in buf:
                    ev, buf = buf.split(b"\n\n", 1)
                    d = ev[5:].strip()
                    if d == b"[DONE]":
                        end = True; continue
                    c = json.loads(d)["choices"][0]; k = c.get("token_ids") or []
                    r["t"] += [now] * len(k); r["ids"] += k
                    if c.get("finish_reason") == "abort":
                        r["err"] = "aborted"
            if not end and not r["err"]:
                r["err"] = "cut"
    except Exception as e:
        r["err"] = r["err"] or ("cut" if r["t"] else "refused: " + repr(e)[:120])
    r["end"] = time.perf_counter() - t0
    return r


def session():
    return aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0), timeout=aiohttp.ClientTimeout(total=900, sock_read=120))


def arrivals(rate_of, T, seed):
    """Poisson arrival times in [0, T) for a rate that may change with time (thinning)."""
    rng, top, t, out = random.Random(seed), max(rate_of(i * T / 1000) for i in range(1001)), 0.0, []
    while True:
        t += rng.expovariate(top)
        if t >= T:
            return out
        if rng.random() < rate_of(t) / top:
            out.append(t)


async def open_loop(url, model, times, n_in, n_out, seed, side=None):
    """Independent requests of random tokens at the given times; `side(t0)` is a coroutine run beside them."""
    rng = random.Random(seed); P = [ids(rng, n_in) for _ in times]
    async with session() as s:
        t0 = time.perf_counter()

        async def go(t, p):
            await asyncio.sleep(max(0, t0 + t - time.perf_counter()))
            return await one(s, url, model, p, n_out, t, t0)
        jobs = [go(t, p) for t, p in zip(times, P)]
        res = await asyncio.gather(*jobs, *([side(t0)] if side else []))
    return res[:len(jobs)]


async def conversations(url, model, rate, T, seed, shared=0, own=2000, user=72, turns=6, out=128, think=4.0):
    """Conversations start at random moments, `rate` a second for T seconds. Each opens with `shared` tokens common to all, then
    `own` tokens of its own; after every answer the user thinks (exponential, mean `think` s) and sends everything again plus `user` tokens."""
    rng = random.Random(seed); common = ids(random.Random(99), shared)
    starts = arrivals(lambda t: rate, T, seed)
    plan = [(ids(rng, own), [ids(rng, user) for _ in range(turns - 1)], [rng.expovariate(1 / think) for _ in range(turns - 1)]) for _ in starts]
    async with session() as s:
        t0 = time.perf_counter(); recs = []

        async def conv(i, st, p):
            hist, due = common + p[0], st
            for k in range(turns):
                await asyncio.sleep(max(0, t0 + due - time.perf_counter()))
                r = await one(s, url, model, hist, out, due, t0, conv=i, turn=k + 1); recs.append(r)
                if r["err"] or k == turns - 1:
                    return
                hist = hist + r["ids"] + p[1][k]; due = r["end"] + p[2][k]
        await asyncio.gather(*[conv(i, st, p) for i, (st, p) in enumerate(zip(starts, plan))])
    return recs


def pct(v, p):
    v = sorted(v)
    if not v:
        return None
    k = (len(v) - 1) * p / 100; f = math.floor(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def summary(recs):
    ok = [r for r in recs if not r["err"] and r["t"]]
    tt = [1e3 * (r["t"][0] - r["due"]) for r in ok]; tp = [1e3 * (r["t"][-1] - r["t"][0]) / (len(r["t"]) - 1) for r in ok if len(r["t"]) > 1]
    ports = {}
    for r in recs:
        ports[str(r["port"])] = ports.get(str(r["port"]), 0) + 1
    return {"n": len(recs), "ok": len(ok), "cut": sum(r["err"] in ("cut", "aborted") for r in recs), "failed": sum(bool(r["err"]) and r["err"] not in ("cut", "aborted") for r in recs),
            "ttft_p50": pct(tt, 50), "ttft_p90": pct(tt, 90), "ttft_p99": pct(tt, 99), "ttft_max": max(tt, default=None), "tpot_p50": pct(tp, 50), "tpot_p99": pct(tp, 99),
            "within_500ms": sum(x <= 500 for x in tt) / max(1, len(recs)), "late_ms_max": max(1e3 * (r["sent"] - r["due"]) for r in recs), "ports": ports, "span_s": max(r.get("end", 0) for r in recs)}
