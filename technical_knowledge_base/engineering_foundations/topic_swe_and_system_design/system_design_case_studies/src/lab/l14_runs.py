"""Lesson 14's docker runs, on the CPU (no GPU used), under one docker lock:
  python l14_runs.py <big folder> links max crash limiter seats feed
links    the announcement and the ordinary busy hour, open loop, versions 1 to 3 of the shortener
max      the most redirects a second (k6, closed loop), one link against many; how busy the cores are; version 3 with a full cache
row      changes a second that one row takes, asked directly, by 1 to 10 connections
crash    the shortener killed, stopped, and stopped while a write is under way, under load: clicks answered against clicks stored
limiter  the check-then-act race on Redis, and the atomic form
seats    many people, one seat: check then insert, the same in a transaction, and a primary key; every request also sent twice
feed     one feed read by collecting or from a stored list, with 10 and 100 posts per person; how many a second; the cost of storing
Writes ../runs/l14_<name>.json. The stack comes down when it ends. Needs the course's world (../../../src/world/README.md)."""
import asyncio
import json
import multiprocessing as mp
import os
import random
import resource
import statistics
import string
import subprocess
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("OWNER", "swe-l14")
sys.path[:0] = [HERE, os.path.join(HERE, "../../../src/world/harness")]
import aiohttp  # noqa: E402
import asyncpg  # noqa: E402
import httpx  # noqa: E402
import redis as sredis  # noqa: E402
import redis.asyncio as aredis  # noqa: E402
import world as W  # noqa: E402

W.STACK_FILES["l14"] = ["base.yaml", "cache.yaml", os.path.join(HERE, "l14.yaml")]
RUNS = os.path.join(HERE, "../runs")
LINKS, DSN, RURL = "http://127.0.0.1:58081", "postgresql://app:app@127.0.0.1:55432/app", "redis://127.0.0.1:56379/0"
N_LINKS, ANNOUNCE, BUSY = 1_000_000, 1667, 232      # seeded links; clicks a second: the announcement's link, all other links
URL = "https://example.com/an/article/with/a/long/path/%d?utm_source=chat&utm_medium=message"
REPEATS, POOL = 3, 1000         # POOL: open connections to the shortener, as a load balancer in front of it would keep; others wait their turn


def save(name, data, lab):
    env = {k: v for k, v in lab.env.items() if k != "stack_env"}
    m = {k: v for k, v in W.machine().items() if k in ("cpu", "logical_cpus", "mem_mib", "docker", "python", "client_cores", "load_1min")}
    json.dump({"name": name, "date": time.strftime("%Y-%m-%d"), "gpu": "none used", "machine": m, "stack": env, **data},
              open(os.path.join(RUNS, f"l14_{name}.json"), "w"), indent=1)
    W.log("wrote", name)


async def pg(f):
    c = await asyncpg.connect(DSN)
    try:
        return await f(c)
    finally:
        await c.close()


def seed(big):
    """A million links with random codes; the first 100,000 are the ones the load uses, the very first is the announcement's."""
    rng, abc = random.Random(14), string.digits + string.ascii_letters
    codes = list(dict.fromkeys("".join(rng.choices(abc, k=7)) for _ in range(N_LINKS)))
    json.dump(codes[:100_000], open(os.path.join(big, "codes.json"), "w"))

    async def go(c):
        await c.copy_records_to_table("links", records=[(k, URL % i, 0) for i, k in enumerate(codes)], columns=["code", "url", "clicks"])
        await c.execute("VACUUM ANALYZE links")
        return await c.fetchval("SELECT pg_total_relation_size('links')") / len(codes)
    return codes, asyncio.run(pg(go))


def version(n):
    httpx.post(LINKS + "/lab", json={"version": n}).raise_for_status()


def reset_clicks():
    async def go(c):
        await c.execute("UPDATE links SET clicks = 0 WHERE clicks > 0")
        await c.execute("VACUUM links")
    asyncio.run(pg(go))


async def _load(codes, streams, duration, timeout, seed_, watch=False):
    """streams: {name: (rate, pick)}; Poisson arrivals; latency from the scheduled arrival; a user gives up after `timeout` s."""
    res, lags, tasks = {k: [] for k in streams}, [], []
    rng = random.Random(seed_)
    plan = []
    for name, (rate, pick) in streams.items():
        t = 0.0
        while True:
            t += rng.expovariate(rate)
            if t > duration:
                break
            plan.append((t, name, pick(rng)))
    plan.sort()
    row, seen = [], await asyncpg.connect(DSN) if watch else None

    async def watcher():
        while True:                                          # how far the announced link's row has got, twice a second
            row.append((time.perf_counter() - t0, await seen.fetchval("SELECT clicks FROM links WHERE code = $1", codes[0])))
            await asyncio.sleep(0.5)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=POOL), timeout=aiohttp.ClientTimeout(total=timeout)) as c:
        t0 = time.perf_counter() + 0.2

        async def one(due, name, code):
            lags.append((time.perf_counter() - due) * 1000)
            try:
                async with c.get(LINKS + "/" + code, allow_redirects=False) as r:
                    await r.read()
                    st = r.status
            except asyncio.TimeoutError:
                st = "gave up"
            except Exception as e:
                st = type(e).__name__
            res[name].append((st, (time.perf_counter() - due) * 1000, due - t0))
        w = asyncio.create_task(watcher()) if watch else None
        for t, name, code in plan:
            d = t0 + t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            tasks.append(asyncio.create_task(one(t0 + t, name, code)))
        if w:
            w.cancel()
            await asyncio.gather(w, return_exceptions=True)
            await seen.close()
        await asyncio.gather(*tasks)
    out = {"send_lag_ms": W.summarize(lags)}
    if watch:
        out["row"] = [(round(t, 2), n) for t, n in row]
    for k, xs in res.items():
        ok = [ms for st, ms, _ in xs if st == 302]
        codes_ = {}
        for st, _, _ in xs:
            codes_[str(st)] = codes_.get(str(st), 0) + 1
        out[k] = {"sent": len(xs), "ok": len(ok), "in_1s": sum(ms <= 1000 for ms in ok), "last_in_1s_at": round(max([d for st, ms, d in xs if st == 302 and ms <= 1000], default=0), 2), "codes": codes_, "ms": W.summarize(ok)}
        if watch:
            out[k]["in_1s_by_second"] = [sum(st == 302 and ms <= 1000 and int(d) == s for st, ms, d in xs) for s in range(int(duration))]
    return out


def load(codes, streams, duration, timeout=5.0, seed_=1, watch=False):
    return asyncio.run(_load(codes, streams, duration, timeout, seed_, watch))


def fill_cache(codes):
    """Version 3 starts with every link of the load already in Redis."""
    r = sredis.Redis.from_url(RURL)
    p = r.pipeline(transaction=False)
    for i, k in enumerate(codes[:100_000]):
        p.set("url:" + k, URL % i, ex=3600)
    p.execute()


def hits():
    s = sredis.Redis.from_url(RURL).info("stats")
    return s["keyspace_hits"], s["keyspace_misses"]


def cpu(cid):
    """Processor time that a container has used, in microseconds."""
    s = subprocess.run(["sg", "docker", "-c", f"docker exec {cid} cat /sys/fs/cgroup/cpu.stat"], capture_output=True, text=True, check=True).stdout
    return int(s.split("usage_usec")[1].split()[0])


def links(lab, codes, bpr, big):
    hot, many = (lambda r: codes[0]), (lambda r: codes[r.randrange(1, 100_000)])
    out = {"links": len(codes), "bytes_per_link": bpr, "timeout_s": 5, "connections": POOL, "announce_rate": ANNOUNCE, "busy_rate": BUSY, "busy_s": 20, "announce_s": 20, "runs": {}}
    for rep in range(REPEATS):
        for v in (1, 2, 3):
            version(v)
            if v == 3:
                fill_cache(codes)
            load(codes, {"others": (BUSY, many)}, 2, seed_=90 + rep)          # warm
            for name, streams, dur in (("busy", {"others": (BUSY, many)}, 20), ("announce", {"one": (ANNOUNCE, hot), "others": (BUSY, many)}, 20)):
                alone = asyncio.run(pg(one_by_one)) if v == 1 and name == "announce" else None
                r = load(codes, streams, dur, seed_=10 * rep + v, watch=v == 1 and name == "announce")
                if alone:
                    r["one_change_ms"] = alone
                out["runs"].setdefault(f"v{v}_{name}", []).append(r)
                W.log(v, name, {k: (x["sent"], x["in_1s"], x["ms"].get("p50"), x["ms"].get("p99")) for k, x in r.items() if k not in ("send_lag_ms", "row", "one_change_ms")}, r["send_lag_ms"]["p99"], r.get("row", [])[-1:], r["one"].get("in_1s_by_second") if "one" in r else "", alone and alone["p50"])
                W.wait_until(lambda: idle(), 120, 0.5, "the shortener idle again")
            reset_clicks()
    save("links", out, lab)


async def one_by_one(c):
    """One connection changes one quiet row again and again: what a single change costs with nobody in the way, just before the announcement."""
    xs = []
    for _ in range(600):
        t = time.perf_counter()
        await c.fetchval("UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url", CODES[200_000])
        xs.append((time.perf_counter() - t) * 1000)
    return W.summarize(xs[100:])


def idle():
    t = time.perf_counter()
    httpx.get(LINKS + "/" + CODES[7], timeout=2)
    return time.perf_counter() - t < 0.05


def most(lab, codes, bpr, big):
    out = {"users": 64, "seconds": 11, "runs": {}}
    for rep in range(REPEATS):
        for v in (1, 2, 3):
            version(v)
            if v == 3:
                fill_cache(codes)
            for one in (1, 0):
                name = f"l14_{v}_{one}_{rep}"
                outdir = os.path.join(os.environ["KB_SCRATCH"], "k6")
                busy, ids, h0 = {}, {n: lab.container(n) for n in ("links", "pg")}, hits()

                def watch():                                 # five seconds in the middle of the run
                    time.sleep(4)
                    a = {n: (time.perf_counter(), cpu(i)) for n, i in ids.items()}
                    time.sleep(5)
                    b = {n: (time.perf_counter(), cpu(i)) for n, i in ids.items()}
                    busy.update({n: round((b[n][1] - a[n][1]) / 1e6 / (b[n][0] - a[n][0]), 3) for n in ids})
                th = threading.Thread(target=watch)
                th.start()
                lab.compose(f"run --rm --no-deps -v {outdir}:/out k6 run -q --summary-export /out/{name}.json --summary-trend-stats 'avg,med,p(90),p(99),max' "
                            f"-e VUS=64 -e DURATION=11s -e ONE={one} /l14/l14_k6.js", timeout=300)
                s = json.load(open(os.path.join(outdir, name + ".json")))["metrics"]
                r = {"rps": round(s["http_reqs"]["rate"], 1), "p50": s["http_req_duration"]["med"], "p99": s["http_req_duration"]["p(99)"], "failed": s["http_req_failed"]}
                th.join()
                h1 = hits()
                r["cores_busy"], r["cache"] = busy, {"hits": h1[0] - h0[0], "misses": h1[1] - h0[1]}
                out["runs"].setdefault(f"v{v}_{'one' if one else 'many'}", []).append(r)
                W.log(v, "one" if one else "many", r["rps"], r["p99"], r["cores_busy"], r["cache"])
        reset_clicks()
    save("max", out, lab)


def row(lab, codes, bpr, big):
    """Version 1's statement sent straight to Postgres, all to one row: 1 to 10 connections, 5 s each; the last line without waiting for the disk."""
    SQL = "UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url"
    out = {"seconds": 5, "runs": {}}

    async def go(_, n, wait):
        cs = [await asyncpg.connect(DSN, server_settings={"synchronous_commit": "on" if wait else "off"}) for _ in range(n)]
        end, done = time.perf_counter() + 5, [0] * n

        async def one(i):
            while time.perf_counter() < end:
                await cs[i].fetchval(SQL, codes[0])
                done[i] += 1
        await asyncio.gather(*[one(i) for i in range(n)])
        for c in cs:
            await c.close()
        stored = await _.fetchval("SELECT clicks FROM links WHERE code = $1", codes[0])
        assert stored == sum(done), (stored, sum(done))
        return stored / 5
    for rep in range(REPEATS):
        for n, wait in ((1, True), (2, True), (5, True), (10, True), (10, False)):
            reset_clicks()
            out["runs"].setdefault(f"{n}{'' if wait else ', no wait for the disk'}", []).append(round(asyncio.run(pg(lambda c: go(c, n, wait))), 1))
    W.log(out["runs"])
    save("row", out, lab)


def crash(lab, codes, bpr, big):
    """Version 2 under the ordinary load plus 500 clicks a second on one link: killed, or stopped cleanly, after about 6 s."""
    out = {"rate": BUSY + 500, "runs": {"kill": [], "stop": [], "stop in a write": []}}
    many = lambda r: codes[r.randrange(1, 100_000)]
    for rep in range(REPEATS):
        for how in ("kill", "stop", "stop in a write"):
            reset_clicks()
            version(2)
            cid = lab.container("links")

            async def go():
                t = asyncio.create_task(_load(codes, {"one": (500, lambda r: codes[0]), "others": (BUSY, many)}, 8, 5, 50 + rep))
                await asyncio.sleep(6 + 0.3 * rep)
                if how == "stop in a write":                 # somebody holds the busy link's row, so the next write has to wait; the stop comes then
                    c = await asyncpg.connect(DSN)
                    tx = c.transaction()
                    await tx.start()
                    await c.execute("SELECT 1 FROM links WHERE code = $1 FOR UPDATE", codes[0])
                    await asyncio.sleep(1.3)
                    waiting = await c.fetchval("SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock' AND query LIKE 'UPDATE links%'")
                    assert waiting == 1, waiting
                p = await asyncio.create_subprocess_shell(f'sg docker -c "docker {how[:4]} {cid}"', stdout=asyncio.subprocess.DEVNULL)
                if how == "stop in a write":
                    await asyncio.sleep(1.5)
                    await tx.rollback()
                    await c.close()
                await p.wait()
                return await t
            r = asyncio.run(go())
            answered = r["one"]["ok"] + r["others"]["ok"]
            stored = asyncio.run(pg(lambda c: c.fetchval("SELECT sum(clicks) FROM links")))
            out["runs"][how].append({"answered": answered, "stored": int(stored), "lost": answered - int(stored)})
            W.log(how, out["runs"][how][-1])
            lab.compose("up -d --wait --no-deps links")
    save("crash", out, lab)


# ---- the limiter: four copies of the app are four processes, each with 50 requests at once
def copy_of_app(way, key, n, bar, q, core, spread):
    os.sched_setaffinity(0, {core})          # each copy on its own core, as copies on their own machines would be

    async def go():
        cs = [aredis.Redis.from_url(RURL) for _ in range(n)]
        await asyncio.gather(*[c.ping() for c in cs])
        bar.wait()

        async def check_then_add(c):
            if int(await c.get(key) or 0) >= 100:
                return False
            await c.incr(key)
            return True

        async def add_then_check(c):
            async with c.pipeline(transaction=True) as p:
                used, _ = await p.incr(key).expire(key, 120).execute()
            return used <= 100
        f = check_then_add if way == "check then add" else add_then_check

        async def later(c, wait):
            await asyncio.sleep(wait)
            return await f(c)
        rng = random.Random(f"{key} {core}")
        got = await asyncio.gather(*[later(c, rng.random() * spread) for c in cs])
        for c in cs:
            await c.aclose()
        q.put(sum(got))
    asyncio.run(go())


def limiter(lab, codes, bpr, big):
    r = sredis.Redis.from_url(RURL)
    out = {"limit": 100, "copies": 4, "requests": 200, "runs": {}}
    for way, spread in (("check then add", 0), ("add then check", 0), ("check then add", 0.1), ("add then check", 0.1)):
        name = way + (", spread over 100 ms" if spread else "")
        for rep in range(20):
            key = f"limit:{name}:{rep}"
            bar, q = mp.Barrier(4), mp.Queue()
            ps = [mp.Process(target=copy_of_app, args=(way, key, 50, bar, q, 2 + i, spread)) for i in range(4)]
            [p.start() for p in ps]
            got = sum(q.get(timeout=60) for _ in ps)
            [p.join() for p in ps]
            out["runs"].setdefault(name, []).append(got)
        W.log(name, out["runs"][name])
    out["ttl_after"] = r.ttl("limit:add then check:0")

    def timed(f, n=3000):
        xs = []
        for _ in range(n):
            t = time.perf_counter()
            f()
            xs.append((time.perf_counter() - t) * 1000)
        return W.summarize(xs[200:])

    def one_check():
        p = r.pipeline(transaction=True)
        p.incr("t").expire("t", 120)
        p.execute()
    out["redis_ms"] = [timed(one_check) for _ in range(REPEATS)]

    async def pgw(c):
        await c.execute("CREATE TABLE IF NOT EXISTS counts (who text PRIMARY KEY, n int NOT NULL)")
        await c.execute("INSERT INTO counts VALUES ('t', 0) ON CONFLICT DO NOTHING")
        res = []
        for _ in range(REPEATS):
            xs = []
            for _ in range(1000):
                t = time.perf_counter()
                await c.fetchval("UPDATE counts SET n = n + 1 WHERE who = 't' RETURNING n")
                xs.append((time.perf_counter() - t) * 1000)
            res.append(W.summarize(xs[100:]))
        return res
    out["postgres_ms"] = asyncio.run(pg(pgw))
    W.log("redis", [x["p50"] for x in out["redis_ms"]], "postgres", [x["p50"] for x in out["postgres_ms"]])
    save("limiter", out, lab)


# ---- booking
BOOK = "INSERT INTO bookings (seat, person) VALUES ($1, $2) ON CONFLICT (seat) DO NOTHING RETURNING person"


async def book(c, seat, person):
    if await c.fetchval(BOOK, seat, person):
        return "yours"
    holder = await c.fetchval("SELECT person FROM bookings WHERE seat = $1", seat)
    return "yours" if holder == person else "taken"


def seats(lab, codes, bpr, big):
    S, N, rng = 200, 20, random.Random(3)
    out = {"seats": S, "people": N, "runs": {}}

    async def naive(c, seat, person):
        if await c.fetchval("SELECT 1 FROM bookings_plain WHERE seat = $1", seat):
            return "taken"
        await c.execute("INSERT INTO bookings_plain (seat, person) VALUES ($1, $2)", seat, person)
        return "yours"

    async def in_tx(c, seat, person):
        async with c.transaction():
            return await naive(c, seat, person)

    async def go(_):
        cs = [await asyncpg.connect(DSN) for _ in range(2 * N)]
        await cs[0].execute("CREATE TABLE IF NOT EXISTS bookings (seat int PRIMARY KEY, person int NOT NULL); "
                            "CREATE TABLE IF NOT EXISTS bookings_plain (seat int, person int); CREATE INDEX IF NOT EXISTS b_s ON bookings_plain (seat)")
        for rep in range(REPEATS):
            for name, f in (("check then insert", naive), ("the same in a transaction", in_tx), ("primary key", book), ("check then insert, spread over 100 ms", naive), ("the same in a transaction, spread over 100 ms", in_tx), ("primary key, spread over 100 ms", book)):
                await cs[0].execute("TRUNCATE bookings, bookings_plain")
                told, twice_ok = [], 0
                for s in range(S):
                    async def later(i, who):
                        await asyncio.sleep(rng.random() * 0.1 if "spread" in name else 0)
                        return await f(cs[i], s, who)
                    if f is book:             # every person's request arrives twice, and once more afterwards
                        a = await asyncio.gather(*[later(i, i % N) for i in range(2 * N)])
                        again = await asyncio.gather(*[f(cs[i], s, i) for i in range(N)])
                        twice_ok += all(a[i] == a[i + N] == again[i] for i in range(N))
                        told.append(sum(x == "yours" for x in again))
                    else:
                        a = await asyncio.gather(*[later(i, i) for i in range(N)])
                        told.append(sum(x == "yours" for x in a))
                r = {"sold_once": sum(x == 1 for x in told), "sold_more": sum(x > 1 for x in told), "worst": max(told), "none": sum(x == 0 for x in told), "promises": sum(told)}
                if f is book:
                    r["same_answer_every_time"] = twice_ok
                    r["rows"] = await cs[0].fetchval("SELECT count(*) FROM bookings")
                out["runs"].setdefault(name, []).append(r)
                W.log(name, r)
        for c in cs:
            await c.close()
    asyncio.run(pg(go))
    save("seats", out, lab)


# ---- the feed
EVERY = "SELECT p.id FROM follows f JOIN posts p ON p.author = f.followee WHERE f.follower = $1 ORDER BY p.id DESC LIMIT 50"
COLLECT = """SELECT p.id FROM follows f CROSS JOIN LATERAL
  (SELECT id FROM posts WHERE author = f.followee ORDER BY id DESC LIMIT 50) p
WHERE f.follower = $1 ORDER BY p.id DESC LIMIT 50"""
LIST = "SELECT post_id FROM feeds WHERE reader = $1 ORDER BY post_id DESC LIMIT 50"


def readers(sql, users, core, bar, q, conns, seconds):
    """One process of the load: `conns` people who open feeds one after another."""
    os.sched_setaffinity(0, {core})

    async def go():
        cs, rng, n = [await asyncpg.connect(DSN) for _ in range(conns)], random.Random(core), [0]
        bar.wait()
        end = time.perf_counter() + seconds

        async def one(c):
            while time.perf_counter() < end:
                await c.fetch(sql, rng.randrange(users))
                n[0] += 1
        await asyncio.gather(*[one(c) for c in cs])
        for c in cs:
            await c.close()
        q.put(n[0] / seconds)
    asyncio.run(go())


def feed(lab, codes, bpr, big):
    from itertools import accumulate
    rng, U, F, CAP = random.Random(7), 10_000, 75, 800
    cw = list(accumulate(1 / (r + 1) ** 1.1 for r in range(U)))
    follows = []
    for u in range(U):
        s = set()
        while len(s) < F:
            for x in rng.choices(range(U), cum_weights=cw, k=F):
                if x != u and len(s) < F:
                    s.add(x)
        follows += [(u, v) for v in s]
    w = [0.5 + rng.random() for _ in range(U)]
    users = rng.sample(range(U), 500)
    out = {"users": U, "follows_each": F, "cap": CAP, "zipf": 1.1, "sizes": {}}

    async def timed(c, q):
        xs = []
        for u in users:
            t = time.perf_counter()
            await c.fetch(q, u)
            xs.append((time.perf_counter() - t) * 1000)
        return W.summarize(xs)

    async def grow(c, old, new):
        if not old:
            await c.execute("""CREATE TABLE follows (follower int, followee int, PRIMARY KEY (follower, followee));
                CREATE TABLE posts (id bigint PRIMARY KEY, author int NOT NULL);
                CREATE TABLE feeds (reader int, post_id bigint, PRIMARY KEY (reader, post_id));
                CREATE INDEX ON posts (author, id DESC); CREATE INDEX ON follows (followee)""")
            await c.copy_records_to_table("follows", records=follows)
        await c.copy_records_to_table("posts", records=[(old + i + 1, a) for i, a in enumerate(rng.choices(range(U), weights=w, k=new - old))])
        await c.execute("TRUNCATE feeds")
        t = time.perf_counter()
        await c.execute(f"""INSERT INTO feeds SELECT u, x.id FROM generate_series(0, {U - 1}) u CROSS JOIN LATERAL (SELECT p.id FROM follows f CROSS JOIN LATERAL
            (SELECT id FROM posts WHERE author = f.followee ORDER BY id DESC LIMIT {CAP}) p WHERE f.follower = u ORDER BY p.id DESC LIMIT {CAP}) x""", timeout=1800)
        build = time.perf_counter() - t
        for tb in ("follows", "posts", "feeds"):
            await c.execute("VACUUM ANALYZE " + tb, timeout=600)
        same = [[r[0] for r in await c.fetch(COLLECT, u)] == [r[0] for r in await c.fetch(LIST, u)] == [r[0] for r in await c.fetch(EVERY, u)] for u in range(100)]
        qs = {"collect": COLLECT, "list": LIST, "every post": EVERY}
        for q in qs.values():
            await timed(c, q)
        reads = {k: [] for k in qs}
        for _ in range(REPEATS):
            for k, q in qs.items():
                reads[k].append(await timed(c, q))
        plan = {k: [r[0] for r in await c.fetch("EXPLAIN (ANALYZE, BUFFERS) " + q.replace("$1", str(users[0])))] for k, q in qs.items()}
        return {"posts": new, "same_result_first_100": all(same), "read_ms": reads, "plans": plan, "build_s": round(build, 1),
                "feeds_rows": await c.fetchval("SELECT count(*) FROM feeds"), "feeds_bytes": await c.fetchval("SELECT pg_total_relation_size('feeds')"),
                "posts_bytes": await c.fetchval("SELECT pg_total_relation_size('posts')")}

    def most_reads(sql):
        bar, q = mp.Barrier(4), mp.Queue()
        ps = [mp.Process(target=readers, args=(sql, U, 2 + i, bar, q, 8, 6)) for i in range(4)]
        [p.start() for p in ps]
        got = sum(q.get(timeout=60) for _ in ps)
        [p.join() for p in ps]
        return round(got)
    old = 0
    for N in (100_000, 1_000_000):
        r = asyncio.run(pg(lambda c: grow(c, old, N)))
        r["per_second"] = {k: [most_reads(q) for _ in range(REPEATS)] for k, q in (("collect", COLLECT), ("list", LIST))}
        out["sizes"][str(N)], old = r, N
        W.log(N, {k: [x["p50"] for x in v] for k, v in r["read_ms"].items()}, r["per_second"], r["feeds_rows"], r["same_result_first_100"], r["build_s"])

    async def storing(c):
        fol = await c.fetch("SELECT followee, count(*) n FROM follows GROUP BY followee ORDER BY n DESC")
        med = int(statistics.median([r["n"] for r in fol] + [0] * (U - len(fol))))
        mid = min(fol, key=lambda r: abs(r["n"] - med))
        pid, posting = 10_000_000, {"top": [], "median": [], "one row": []}
        for name, a in (("top", fol[0]["followee"]), ("median", mid["followee"])):
            for _ in range(15):
                pid += 1
                t = time.perf_counter()
                await c.execute("INSERT INTO feeds SELECT follower, $1 FROM follows WHERE followee = $2", pid, a)
                posting[name].append((time.perf_counter() - t) * 1000)
        for _ in range(15):
            pid += 1
            t = time.perf_counter()
            await c.execute("INSERT INTO posts VALUES ($1, 5)", pid)
            posting["one row"].append((time.perf_counter() - t) * 1000)
        return {"top_followers": fol[0]["n"], "median_followers": mid["n"], "post_ms": {k: W.summarize(v) for k, v in posting.items()}}
    out.update(asyncio.run(pg(storing)))
    W.log({k: v["p50"] for k, v in out["post_ms"].items()})
    save("feed", out, lab)


if __name__ == "__main__":
    big, names = os.path.abspath(sys.argv[1]), sys.argv[2:]
    os.makedirs(RUNS, exist_ok=True)
    s, h = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (min(h, 65536), h))
    W.lock("acquire", wait=6 * 3600)
    W.log("have the lock")
    try:
        W.pin_client()
        with W.Lab("l14", env={"L14_LAB": HERE, "L14_BIG": big, "APP_POOL": 10}, services=["pg", "redis", "links"], hold_lock=False) as lab:
            CODES, bpr = seed(big)
            for n in names:
                try:
                    {"links": links, "max": most, "row": row, "crash": crash, "limiter": limiter, "seats": seats, "feed": feed}[n](lab, CODES, bpr, big)
                except Exception:
                    traceback.print_exc()
                    W.log("FAILED", n)
    finally:
        W.lock("release")
