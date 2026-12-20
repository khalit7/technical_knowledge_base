"""Run (d): a Redis cache in front of the read path. Hit rate against latency, and the stampede on one hot key with
and without a defence.

On the cache stack (the core stack plus Redis 7.4.6 on core 11, no persistence, LRU; the app's pool is 20). The read
is made to cost 5 ms in the database (lab knob db_slow_ms=5, a pg_sleep inside the query) so a miss is visibly dearer
than a hit. Per repeat:
  hit_rate   for each target hit rate h: empty the cache, read a fraction h of 4,000 conversations once (filling the
             cache), then read all 4,000 once each in a shuffled order, one at a time: exactly the pre-read ones hit
  stampede   one hot conversation, its cache entry missing, 300 requests at the same instant (300 connections opened
             first, then every request written at once), the database read
             costing 100 ms; cache_mode none (every miss reads the database), lock (a Redis SET NX lock: one request
             rebuilds, the rest poll the cache every 10 ms) and singleflight (requests wait on the rebuild in flight in
             this process); database queries counted from the app's own metric db_queries_total
Three repeats. Output: runs/cache.json."""
import asyncio
import json
import random
import time

import httpx
import redis

import world as W

REPEATS = 3
RATES = [0.0, 0.5, 0.8, 0.9, 0.95, 0.99]
KEYS = 4000


def hit_rate_point(h, rep):
    rd = redis.Redis(port=56379)
    rd.flushdb()
    rng = random.Random(1000 * rep + int(h * 1000))
    convs = rng.sample(range(1, 100_001), KEYS)
    warm = set(convs[:int(round(h * KEYS))])
    q = "?cache=1&ttl=600&db_slow_ms=5"
    lat, hits = [], 0
    with httpx.Client(base_url=W.APP, timeout=30) as c:
        for cid in warm:
            c.get(f"/v1/conversations/{cid}/messages{q}", headers=W.auth((cid - 1) // 10 + 1))
        order = convs[:]
        rng.shuffle(order)
        for cid in order:
            t = time.perf_counter()
            r = c.get(f"/v1/conversations/{cid}/messages{q}", headers=W.auth((cid - 1) // 10 + 1))
            lat.append((time.perf_counter() - t) * 1000)
            hits += r.headers.get("x-cache") == "hit"
    return {"target": h, "measured_hit_rate": round(hits / KEYS, 4), "latency_ms": W.summarize(lat)}


async def stampede(mode, n=300, cid=77):
    redis.Redis(port=56379).flushdb()
    before = W.counters()
    url = f"/v1/conversations/{cid}/messages?cache=1&ttl=600&db_slow_ms=100&cache_mode={mode}"
    # all n connections opened first, then every request written at once (world.burst): a real simultaneous arrival
    res, wall = await W.burst(n, url, W.auth((cid - 1) // 10 + 1))
    after = W.counters()
    q = W.total(W.delta(before, after, "db_queries_total"), "db_queries_total")
    how = {}
    for r in res:
        how[r[2]] = how.get(r[2], 0) + 1
    return {"mode": mode, "requests": n, "ok": sum(r[0] == 200 for r in res), "db_queries": q, "wall_ms": round(wall, 1),
            "latency_ms": W.summarize([r[1] for r in res]), "x_cache": how}


def main():
    W.pin_client()
    reps = []
    with W.Lab("cache") as lab:
        for rep in range(REPEATS):
            W.log("repeat", rep)
            r = {"hit_rate": [hit_rate_point(h, rep) for h in RATES],
                 "stampede": [asyncio.run(stampede(m)) for m in ("none", "lock", "singleflight")]}
            reps.append(r)
            W.log(json.dumps([(p["target"], p["latency_ms"]["mean"], p["latency_ms"]["p99"]) for p in r["hit_rate"]]))
            W.log(json.dumps([(s["mode"], s["db_queries"], s["wall_ms"], s["latency_ms"]["p99"]) for s in r["stampede"]]))
        env = lab.env
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {}
    for i, h in enumerate(RATES):
        for k in ("mean", "p50", "p99"):
            summary[f"hit_{h}_{k}_ms"] = pick(lambda r: r["hit_rate"][i]["latency_ms"][k])
    for i, m in enumerate(("none", "lock", "singleflight")):
        summary[f"stampede_{m}_db_queries"] = pick(lambda r: r["stampede"][i]["db_queries"])
        summary[f"stampede_{m}_wall_ms"] = pick(lambda r: r["stampede"][i]["wall_ms"])
        summary[f"stampede_{m}_p99_ms"] = pick(lambda r: r["stampede"][i]["latency_ms"]["p99"])
    W.write_run("cache", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
