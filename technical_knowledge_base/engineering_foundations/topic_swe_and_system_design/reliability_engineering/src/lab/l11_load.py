"""The load of lesson 11's runs: an open-loop generator (Poisson arrivals, seeded; time counted from each request's
scheduled arrival) that mixes sends and reads, fires events (a fault on, a fault off) at set seconds, and records every
request as (second it was due, kind, status, ms to the answer, ms to the first token). Used by l11_runs.py."""
import asyncio
import json
import random
import time

import aiohttp
import world as W

TOX = "http://127.0.0.1:58474"


async def http(c, method, url, body=None):
    async with c.request(method, url, json=body) as r:
        await r.read()
        return r.status


async def tox_on(c, proxy, name, typ, attrs, stream="downstream"):
    s = await http(c, "POST", f"{TOX}/proxies/{proxy}/toxics", {"name": name, "type": typ, "stream": stream, "attributes": attrs})
    assert s == 200, s


async def tox_off(c, proxy, name):
    await http(c, "DELETE", f"{TOX}/proxies/{proxy}/toxics/{name}")


async def one_read(c, sched, t0, rng, query, patience, out):
    path, h = W.random_read(rng, query)
    try:
        async with asyncio.timeout_at(asyncio.get_running_loop().time() + patience - (time.perf_counter() - sched)):
            async with c.get(W.APP + path, headers=h) as r:
                await r.read()
                st = r.status
    except TimeoutError:
        st = "gave up"
    except Exception as e:
        st = type(e).__name__
    out.append((round(sched - t0, 3), "read", st, round((time.perf_counter() - sched) * 1000, 2), None))


async def one_send(c, sched, t0, rng, query, patience, out, max_tokens):
    cid = rng.randint(1, 100_000)
    h = W.auth((cid - 1) // 10 + 1)
    first, done, st = None, False, None
    body = {"content": "hello there"}
    if max_tokens:
        body["max_tokens"] = max_tokens
    try:
        async with asyncio.timeout_at(asyncio.get_running_loop().time() + patience - (time.perf_counter() - sched)):
            async with c.post(f"{W.APP}/v1/conversations/{cid}/messages" + (f"?{query}" if query else ""), headers=h, json=body) as r:
                st = r.status
                async for line in r.content:
                    if first is None and line.startswith(b"data"):
                        first = round((time.perf_counter() - sched) * 1000, 2)
                    if line.startswith(b"event: done"):
                        done = True
                if st == 200 and not done:
                    st = "cut"
    except TimeoutError:
        st = "gave up"
    except Exception as e:
        st = type(e).__name__
    out.append((round(sched - t0, 3), "send", st, round((time.perf_counter() - sched) * 1000, 2), first))


async def run(duration, reads=0.0, sends=0.0, rq="", sq="", events=(), seed=1, read_patience=10.0, send_patience=60.0,
              max_tokens=None, each_second=None, fresh=False):
    """events: [(second, async fn(client))]. each_second: async fn(client, second) -> dict, sampled once a second.
    fresh: every read opens a connection of its own; otherwise all requests share the connections already open, as browsers do."""
    rng, out, samples, tasks = random.Random(seed), [], [], []
    async with W._session(120) as c, W._session(5) as ctl, aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0, force_close=True)) as own:
        t0 = time.perf_counter() + 0.1

        async def arrivals(rate, make, sd):
            arr, t = random.Random(sd), t0
            while rate:
                t += arr.expovariate(rate)
                if t > t0 + duration:
                    return
                d = t - time.perf_counter()
                if d > 0:
                    await asyncio.sleep(d)
                tasks.append(asyncio.create_task(make(t)))

        async def at(s, fn):
            await asyncio.sleep(max(0, t0 + s - time.perf_counter()))
            await fn(ctl)

        async def sampler():
            for s in range(int(duration) + 1):
                await asyncio.sleep(max(0, t0 + s - time.perf_counter()))
                try:
                    samples.append({"s": s, **(await each_second(ctl, s))})
                except Exception as e:
                    samples.append({"s": s, "error": type(e).__name__})

        jobs = [arrivals(reads, lambda t: one_read(own if fresh else c, t, t0, rng, rq, read_patience, out), seed + 1),
                arrivals(sends, lambda t: one_send(c, t, t0, rng, sq, send_patience, out, max_tokens), seed + 2)]
        jobs += [at(s, fn) for s, fn in events]
        if each_second:
            jobs.append(sampler())
        await asyncio.gather(*jobs)
        await asyncio.gather(*tasks)
    out.sort(key=lambda x: (x[0], x[1]))
    return out, samples


def table(out, kind, lo, hi):
    """Counts and times of one kind's requests due in [lo, hi)."""
    r = [x for x in out if x[1] == kind and lo <= x[0] < hi]
    codes = {}
    for x in r:
        codes[str(x[2])] = codes.get(str(x[2]), 0) + 1
    ok = [x for x in r if x[2] == 200]
    return {"n": len(r), "ok": len(ok), "success": round(len(ok) / len(r), 4) if r else None, "codes": codes,
            "ok_ms": W.summarize([x[3] for x in ok]), "all_ms": W.summarize([x[3] for x in r]),
            "failed_ms": W.summarize([x[3] for x in r if x[2] != 200]),
            "first_ms": W.summarize([x[4] for x in ok if x[4]])}


def per_second(out, kind, n, col=None):
    """[[answered well, failed], ...] per second a request was due."""
    a = [[0, 0] for _ in range(n)]
    for x in out:
        if x[1] == kind and x[0] < n:
            a[int(x[0])][0 if x[2] == 200 else 1] += 1
    return a


def slow_model(ms):
    async def fn(c):
        s = await http(c, "POST", "http://127.0.0.1:58090/lab/extra", {"extra_ms": ms})
        assert s == 200, s
    return fn
