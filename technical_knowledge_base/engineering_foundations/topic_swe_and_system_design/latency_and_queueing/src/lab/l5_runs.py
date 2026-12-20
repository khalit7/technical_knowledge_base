"""Lesson 5's own runs on the app (the course world's harness, src/world/harness/world.py; rules in its README).

  hist     the core stack, the read path with burn_ms=4 (the knee's setup, world run (b)): capacity from a saturated
           closed loop (k6, 8 users, 15 s), then Poisson arrivals at 70% of it for 30 s after 3 s of warm-up, every
           latency kept (from the scheduled arrival): the latency distribution of section 1. Three repeats.
  streams  the core stack, messages sent with an open loop (Poisson) at 10 and 20 per second for 40 s after 6 s of
           warm-up, each reply streamed whole (256 tokens from the model stub at 35.1 ms + 9.73 ms a token): the
           messages in flight counted from the client's own timestamps and the stub's streams in flight sampled every
           0.2 s from its /metrics (gauge stub_streams_in_flight), against Little's law. Three repeats.
  pool     lesson 5's own stack (src/lab/pool.yaml): four copies of the app, each on its own pinned core, burn_ms=4.
           split:  each arrival sent to one copy chosen at random (four queues, one per copy);
           shared: arrivals wait in ONE queue in the generator and four senders, one per copy, each take the next
                   request as soon as their copy has answered (one queue for four servers).
           Each variant's capacity measured saturated (split: each copy under a closed loop of 8 users for 10 s, summed;
           shared: the four senders with a full queue for 10 s: lower, since a copy idles for the round trip between
           answering and receiving its next request); then Poisson load at 50, 70, 80, 90, 95% of the SMALLER of the
           two, the same absolute rates for both variants, 30 s a point after 3 s of warm-up. Three repeats.
           send_lag_ms is the generator's lag (scheduled to sent, or scheduled to queued in shared mode).
Output: src/runs/l5_<run>.json (small), raw samples in ~/kb_data/swe/l5/. Run one at a time under the docker lock:
  OWNER=swe-l5 python src/lab/l5_runs.py hist streams pool   (the world harness sets KB_SCRATCH and takes the docker lock)"""
import asyncio
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(PAGE_SRC, "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
os.environ.setdefault("OWNER", "swe-l5")
import world as W  # noqa: E402

OUT = os.path.join(PAGE_SRC, "runs")
BIG = os.path.expanduser("~/kb_data/swe/l5")
W.STACK_FILES["l5pool"] = [os.path.join(HERE, "pool.yaml")]
COPIES = [f"http://127.0.0.1:{p}" for p in (58181, 58182, 58183, 58184)]
Q = "burn_ms=4"
REPEATS = 3


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": W.app_hash(),
            "machine": W.machine(), **data}
    s = json.dumps(data, indent=1)
    assert len(s) < 400_000, (name, len(s))
    open(os.path.join(OUT, f"l5_{name}.json"), "w").write(s + "\n")
    W.log("wrote", name, len(s), "bytes")


# ------------------------------------------------------------------ hist
def run_hist():
    reps, raw = [], []
    with W.Lab("core") as lab:
        for rep in range(REPEATS):
            s = W.k6(lab, "read.js", {"MODE": "closed", "VUS": 8, "DURATION": "15s", "QUERY": Q}, "l5_cap")
            cap = s["metrics"]["http_reqs"]["rate"]
            p = W.run_open(round(0.7 * cap, 2), 30.0, "poisson", seed=700 + rep, query=Q, warmup=3.0, keep=True)
            samples = p.pop("samples_ms")
            raw.append(samples)
            p["capacity_rps"] = round(cap, 2)
            reps.append(p)
            W.log("hist", rep, cap, json.dumps(p["latency_ms"]))
        env = lab.env
    os.makedirs(BIG, exist_ok=True)
    json.dump(raw, open(os.path.join(BIG, "hist_samples.json"), "w"))
    # the repeat whose p99 is the median of the three is the one drawn (its samples binned at 1 ms, 0 to 80 ms)
    order = sorted(range(REPEATS), key=lambda i: reps[i]["latency_ms"]["p99"])
    mid = order[1]
    a = np.asarray(raw[mid])
    counts, edges = np.histogram(a, bins=np.arange(0, 81, 1.0))
    drawn = {"repeat": mid, "n": int(a.size), "bins_ms": [float(e) for e in edges], "counts": [int(c) for c in counts],
             "above_80ms": int((a >= 80).sum()), "summary": W.summarize(a), "min_ms": round(float(a.min()), 3),
             "share_above_mean": round(float((a > a.mean()).mean()), 4),
             "slowest_10_ms": sorted(round(float(x), 2) for x in np.sort(a)[-10:])}
    save("hist", {"setup": __doc__.split("\n  streams")[0], "env": env, "repeats": reps, "drawn": drawn,
                  "summary": {k: W.med_spread([r["latency_ms"][k] for r in reps]) for k in ("mean", "p50", "p90", "p99", "p999", "max")}})


# ------------------------------------------------------------------ streams
async def _streams(rate, duration, warmup, seed):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    rows, gauge = [], []
    async with W._session(120) as c:
        async def one(t_sched):
            conv = rng.randint(1, 100_000)
            t_send = time.perf_counter()
            try:
                async with c.post(f"{W.APP}/v1/conversations/{conv}/messages", headers=W.auth((conv - 1) // 10 + 1),
                                  json={"content": "How do I make this faster?"}) as r:
                    status = r.status
                    async for _ in r.content.iter_any():
                        pass
            except Exception as e:
                status = type(e).__name__
            rows.append((t_sched, t_send, time.perf_counter(), status))

        stop = [False]

        async def sample():
            while not stop[0]:
                t = time.perf_counter()
                try:
                    async with c.get("http://127.0.0.1:58090/metrics") as r:
                        txt = await r.text()
                    v = next(float(l.split()[-1]) for l in txt.splitlines() if l.startswith("stub_streams_in_flight"))
                    gauge.append((t, v))
                except Exception:
                    pass
                await asyncio.sleep(0.2)

        tasks = []
        t0 = time.perf_counter() + 0.05
        win = (t0 + warmup, t0 + warmup + duration)
        smp = asyncio.create_task(sample())
        t = t0
        while True:
            t += arr.expovariate(rate)
            if t > win[1]:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            tasks.append(asyncio.create_task(one(t)))
        await asyncio.gather(*tasks)
        stop[0] = True
        await smp
    ok = [r for r in rows if r[3] == 200]
    # messages in flight at the client (scheduled arrival to last byte), time-averaged over the window, exactly
    a, b = win
    inflight = sum(max(0.0, min(e, b) - max(s, a)) for s, _, e, _ in ok) / (b - a)
    arrived = [r for r in ok if a <= r[0] < b]
    dur = [(e - s) * 1000 for s, _, e, _ in arrived]
    g = [v for (t, v) in gauge if a <= t < b]
    return {"rate_set": rate, "window_s": duration, "warmup_s": warmup, "sent": len(rows), "ok": len(ok),
            "arrived_in_window": len(arrived), "rate_measured": round(len(arrived) / duration, 3),
            "duration_ms": W.summarize(dur), "client_in_flight_mean": round(inflight, 3),
            "stub_gauge_mean": round(float(np.mean(g)), 3) if g else None, "stub_gauge_samples": len(g),
            "stub_gauge_min_max": [min(g), max(g)] if g else None,
            "little_rate_x_duration": round(len(arrived) / duration * float(np.mean(dur)) / 1000, 3) if dur else None,
            "gauge_series": [[round(t - a, 2), v] for (t, v) in gauge if a <= t < b]}


def run_streams():
    reps = []
    with W.Lab("core") as lab:
        for rep in range(REPEATS):
            for rate in (10, 20):
                p = asyncio.run(_streams(rate, 40.0, 6.0, seed=900 + 10 * rep + rate))
                W.log("streams", rep, rate, json.dumps({k: p[k] for k in ("rate_measured", "client_in_flight_mean", "stub_gauge_mean", "little_rate_x_duration")}),
                      "dur p50", p["duration_ms"].get("p50"))
                reps.append({"repeat": rep, **p})
        env = lab.env
    summ = {}
    for rate in (10, 20):
        pts = [r for r in reps if r["rate_set"] == rate]
        for k in ("rate_measured", "client_in_flight_mean", "stub_gauge_mean", "little_rate_x_duration"):
            summ[f"{rate}_{k}"] = W.med_spread([p[k] for p in pts])
        summ[f"{rate}_duration_mean_ms"] = W.med_spread([p["duration_ms"]["mean"] for p in pts])
        summ[f"{rate}_duration_p50_ms"] = W.med_spread([p["duration_ms"]["p50"] for p in pts])
    save("streams", {"setup": "streams: " + __doc__.split("  streams")[1].split("\n  pool")[0], "env": env,
                     "repeats": reps, "summary": summ})


# ------------------------------------------------------------------ pool
async def _pool(mode, rate, duration, warmup, seed, saturate=False):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    res, lags = [], []
    async with W._session(60) as c:
        async def send(base, t_sched, path, h, record):
            t_send = time.perf_counter()
            if record:
                lags.append((t_send - t_sched) * 1000)
            try:
                async with c.get(base + path, headers=h) as r:
                    await r.read()
                    out = (r.status, (time.perf_counter() - t_sched) * 1000)
            except Exception as e:
                out = (type(e).__name__, (time.perf_counter() - t_sched) * 1000)
            if record:
                res.append(out)

        t0 = time.perf_counter() + 0.05
        end_warm, end = t0 + warmup, t0 + warmup + duration
        if saturate:   # shared mode, queue never empty: the four senders' throughput
            done = [0]

            async def sender(base):
                while time.perf_counter() < end:
                    path, h = W.random_read(rng, Q)
                    async with c.get(base + path, headers=h) as r:
                        await r.read()
                    if time.perf_counter() >= end_warm:
                        done[0] += 1
            await asyncio.gather(*[sender(b) for b in COPIES])
            return done[0] / duration
        q = asyncio.Queue()
        tasks, workers, enq = [], [], []
        if mode == "shared":
            async def worker(base):
                while True:
                    item = await q.get()
                    if item is None:
                        return
                    await send(base, *item)
            workers = [asyncio.create_task(worker(b)) for b in COPIES]
        t = t0
        while True:
            t += arr.expovariate(rate)
            if t > end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            path, h = W.random_read(rng, Q)
            if mode == "shared":
                if t >= end_warm:
                    enq.append((time.perf_counter() - t) * 1000)
                q.put_nowait((t, path, h, t >= end_warm))
            else:
                tasks.append(asyncio.create_task(send(rng.choice(COPIES), t, path, h, t >= end_warm)))
        if mode == "shared":
            for _ in COPIES:
                q.put_nowait(None)
            await asyncio.gather(*workers)
        await asyncio.gather(*tasks)
    ok = [r[1] for r in res if r[0] == 200]
    return {"mode": mode, "rate": rate, "duration_s": duration, "warmup_s": warmup, "sent": len(res), "ok": len(ok),
            "latency_ms": W.summarize(ok), "send_lag_ms": W.summarize(lags if mode == "split" else enq),
            "queue_wait_in_generator_ms": W.summarize(lags) if mode == "shared" else None}


UTILS = [0.5, 0.7, 0.8, 0.9, 0.95]


def run_pool():
    W.pin_client()
    reps = []
    with W.Lab("l5pool") as lab:
        for b in COPIES:   # warm every copy (connections, pool)
            W.run_sequential(50, warmup=50, query=Q, base=b)
        for rep in range(REPEATS):
            caps = [W.run_closed(8, 10.0, seed=50 + rep, query=Q, base=b)["rps"] for b in COPIES]
            cap_split = sum(caps)
            cap_shared = asyncio.run(_pool("shared", 0, 10.0, 2.0, 60 + rep, saturate=True))
            r = {"copy_caps_rps": caps, "cap_split_rps": round(cap_split, 2), "cap_shared_rps": round(cap_shared, 2),
                 "single_copy_service": W.run_sequential(300, warmup=50, query=Q, seed=70 + rep, base=COPIES[0]), "points": []}
            W.log("pool caps", caps, cap_split, cap_shared)
            cap = min(cap_split, cap_shared)   # both variants get the same absolute rates
            r["cap_used_rps"] = round(cap, 2)
            for mode in ("split", "shared"):
                for u in UTILS:
                    p = asyncio.run(_pool(mode, round(u * cap, 2), 30.0, 3.0, 1000 * rep + int(100 * u) + (0 if mode == "split" else 7)))
                    p["util_target"] = u
                    r["points"].append(p)
                    W.log(mode, u, p["rate"], json.dumps({k: p["latency_ms"].get(k) for k in ("mean", "p50", "p99")}), "lag p99", p["send_lag_ms"].get("p99"))
            reps.append(r)
        env = lab.env
    summ = {"cap_used_rps": W.med_spread([r["cap_used_rps"] for r in reps]),
            "cap_split_rps": W.med_spread([r["cap_split_rps"] for r in reps]),
            "cap_shared_rps": W.med_spread([r["cap_shared_rps"] for r in reps])}
    for mode in ("split", "shared"):
        for u in UTILS:
            pts = [next(p for p in r["points"] if p["mode"] == mode and p["util_target"] == u) for r in reps]
            for k in ("mean", "p50", "p99"):
                summ[f"{mode}_{u}_{k}_ms"] = W.med_spread([p["latency_ms"].get(k) for p in pts])
            summ[f"{mode}_{u}_send_lag_p99_ms"] = W.med_spread([p["send_lag_ms"].get("p99") for p in pts])
    save("pool", {"setup": "pool: " + __doc__.split("  pool")[1].split("\nOutput")[0], "env": env, "repeats": reps,
                  "summary": summ})


if __name__ == "__main__":
    W.pin_client()
    for name in sys.argv[1:]:
        {"hist": run_hist, "streams": run_streams, "pool": run_pool}[name]()
