"""Lesson 2's own runs on the app (the course world's harness, src/world/harness/world.py; rules in the world README).
Every run uses lesson 2's stack "l2": the world's core stack (the app v3 on core 14 with a pool of 10, Postgres 17.6 on
cores 8 and 9 with the seeded world, the model stub on core 10) plus the lab variant of the app (src/lab/lab_app.py,
the same image, core 13, a pool of 10; src/lab/l2.yaml). Load comes from the host (cores 2 and 3). Three repeats each.

  index    The read path's query (the app's RECENT: a conversation's latest 20 messages) with the index
           messages_conversation (conversation_id, id) and without it (dropped in this stack; ANALYZE after):
           EXPLAIN (ANALYZE, BUFFERS) on five conversations (1, 25,000, 50,000, 75,000, 100,000), each run 5 times
           (the median execution time kept); the app v3's reads one at a time (500 after 50 of warm-up, the world's
           run_sequential) and saturated (a closed loop of 8 users, 10 s, after 2 s of warm-up); the index's size, the
           time to build it on the 600,000 rows, and the time to insert 100,000 messages with and without it.
  tx       The lab app's spend route. Atomicity: 100 sends to a conversation that does not exist, one at a time, with
           and without a transaction: credits taken and messages stored. Concurrency: (last credits) a balance of 10,
           50 spends released at the same instant (raw HTTP/1.1, 50 connections opened first); (busy row) a balance of
           1,000, 200 spends at once. Each of the four modes (naive, forupdate, atomic, serializable): requests charged
           (200), refused (402), gave up (409), the final balance, retries, and the time from release to the last answer.
  pool     Opening a connection: 300 times, connect (asyncpg, TCP to Postgres's published port, password checked by
           SCRAM as the image's pg_hba sets it), SELECT 1, close, against SELECT 1 on one open connection; then the lab
           app's read with a pooled connection against a connection opened per request: one at a time (500) and
           saturated (closed loop, 8 users, 10 s). Running out: the lab app's read holding its connection 20 ms
           (slow_ms=20: pg_sleep inside the query), a pool of 10; capacity measured with a closed loop of 40 users;
           then open-loop Poisson load at 50, 80, 90, 95, 100 and 110% of it, 15 s a point after 3 s warm-up, without
           and with a 100 ms limit on waiting for a connection; the wait for a connection timed apart (Server-Timing
           acquire) from the query.
  hold     Messages with a whole reply from the model stub (35.1 ms + 255 x 9.73 ms, about 2.5 s), sent open-loop
           (Poisson, 6 a second, 20 s, to random seeded conversations); the lab app borrows a connection twice around
           the model call (hold=0) or holds one connection and one transaction through it (hold=1).
  plan     Which plan does the app's read get without the index? The app's driver (asyncpg) prepares every statement;
           after 5 executions Postgres may switch to a generic plan, made without the parameter values. Here: the
           B-tree's depth (pageinspect bt_metap) at 600,000 rows; then without messages_conversation, EXPLAIN on literal
           values; 30 executions of the prepared statement through asyncpg, each timed; and EXPLAIN (ANALYZE) EXECUTE of
           a server-side PREPARE after 6 executions, in the default plan_cache_mode (auto), so the plan the cache picked;
           then, forced generic (plan_cache_mode = force_generic_plan), the same statement with LIMIT 20 written in and
           with LIMIT $3, to see which of the two makes the slow plan.
  s3check  Section 3's code block, run as printed against a user whose balance is 0: does a message get stored for
           free? Then the fixed form (RETURNING balance; nothing back means 402 and no INSERT). One run: the answer is
           yes or no, not a time.
  pages    Where the with-index read's 8 pages come from: pg_statio counters (flushed with pg_stat_force_next_flush)
           around one run of the read, with its values written in, for conversations 1, 25,000 and 100,000, split by
           index and table; and the table pages (ctid) holding each conversation's messages. One run: counts, not times.
  migrate  Schema changes on the busy messages table: the app v3's read path under Poisson load at 200 reads a
           second plus a writer inserting messages straight into Postgres at 50 a second (Poisson, its own pool of 4),
           on messages enlarged first to 6,000,000 rows (the seeded 600,000 copied nine more times, then VACUUM ANALYZE:
           on 600,000 rows an index build took about 0.07 s, too short to see), 
           16 s per variant, the change started 5 s in; every request's scheduled time and latency kept.
           Variants: add_nullable (ADD COLUMN, no default), add_const (ADD COLUMN ... NOT NULL DEFAULT false),
           add_volatile (ADD COLUMN ... DEFAULT gen_random_uuid(): rewrites the table), index (CREATE INDEX),
           index_conc (CREATE INDEX CONCURRENTLY), queue (a transaction that read messages stays open 4 s; the ADD
           COLUMN (nullable) arrives 0.5 s after it began), queue_timeout (the same with SET lock_timeout = '500ms'
           and a retry every 1 s). Each change is undone before the next variant.
Output: src/runs/l2_<run>.json (small); raw samples in ~/kb_data/swe/l2/.
Run one at a time under the docker lock: OWNER=swe-l2 python src/lab/l2_runs.py index tx pool hold migrate"""
import asyncio
import json
import os
import random
import statistics
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(PAGE_SRC, "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
os.environ.setdefault("OWNER", "swe-l2")
import world as W  # noqa: E402
import asyncpg  # noqa: E402
import aiohttp  # noqa: E402

OUT = os.path.join(PAGE_SRC, "runs")
BIG = os.path.expanduser("~/kb_data/swe/l2")
W.STACK_FILES["l2"] = ["base.yaml", os.path.join(HERE, "l2.yaml")]
DSN = "postgresql://app:app@127.0.0.1:55432/app"
LAB = "http://127.0.0.1:58281"
REPEATS = 3

# Another lesson's stack may still be releasing a host port for a few seconds after it gives up the docker lock:
# retry bringing the stack up (each try first takes it down) instead of losing the run.
_enter = W.Lab.__enter__


def _enter_retry(self):
    for k in range(6):
        try:
            return _enter(self)
        except RuntimeError as e:
            if "address already in use" not in str(e) or k == 5:
                raise
            W.log("port still in use; retrying in 20 s")
            time.sleep(20)


W.Lab.__enter__ = _enter_retry
RECENT = """SELECT m.id, m.role, m.content, m.tokens, m.created_at
FROM messages m JOIN conversations c ON c.id = m.conversation_id
WHERE m.conversation_id = {cid} AND c.user_id = {uid}
ORDER BY m.id DESC LIMIT 20"""


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": W.app_hash(),
            "lab_app_sha": W.hash_tree([os.path.relpath(HERE, WORLD)])[:16], "machine": W.machine(), **data}
    s = json.dumps(data, indent=1)
    assert len(s) < 500_000, (name, len(s))
    open(os.path.join(OUT, f"l2_{name}.json"), "w").write(s + "\n")
    W.log("wrote", name, len(s), "bytes")


def med(xs):
    return W.med_spread(xs)


# ------------------------------------------------------------------ index
async def explain(c, cid, times=5):
    uid = (cid - 1) // 10 + 1
    sql = "EXPLAIN (ANALYZE, BUFFERS) " + RECENT.format(cid=cid, uid=uid)
    plans, ex = [], []
    for _ in range(times):
        rows = await c.fetch(sql)
        text = "\n".join(r[0] for r in rows)
        plans.append(text)
        ex.append(float(text.split("Execution Time: ")[1].split(" ms")[0]))
    return {"cid": cid, "exec_ms_median": round(statistics.median(ex), 3), "exec_ms": ex, "plan": plans[len(plans) // 2]}


async def index_db(phase):
    c = await asyncpg.connect(DSN)
    out = {}
    if phase == "drop":
        await c.execute("DROP INDEX messages_conversation")
        await c.execute("ANALYZE messages")
    if phase == "build":
        t = time.perf_counter()
        await c.execute("CREATE INDEX messages_conversation ON messages(conversation_id, id)")
        out["build_s"] = round(time.perf_counter() - t, 3)
        await c.execute("ANALYZE messages")
    if phase in ("with", "drop"):
        out["explain"] = [await explain(c, cid) for cid in (1, 25000, 50000, 75000, 100000)]
    if phase == "with":
        out["table_bytes"] = await c.fetchval("SELECT pg_relation_size('messages')")
        out["index_bytes"] = await c.fetchval("SELECT pg_relation_size('messages_conversation')")
        out["rows"] = await c.fetchval("SELECT count(*) FROM messages")
    await c.close()
    return out


async def insert_cost(with_index):
    c = await asyncpg.connect(DSN)
    ts = []
    for _ in range(3):
        t = time.perf_counter()
        await c.execute("INSERT INTO messages (conversation_id, role, content, tokens) "
                        "SELECT 1 + (g % 100000), 'user', 'an inserted message for the index cost run', 8 "
                        "FROM generate_series(1, 100000) g")
        ts.append(round(time.perf_counter() - t, 3))
        await c.execute("DELETE FROM messages WHERE content = 'an inserted message for the index cost run'")
        await c.execute("VACUUM messages")
    await c.close()
    return ts


def run_index():
    reps = []
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {"with": asyncio.run(index_db("with"))}
            r["with"]["seq"] = W.run_sequential(500, warmup=50, seed=21 + rep)
            r["with"]["closed8"] = W.run_closed(8, 10, seed=31 + rep)
            r["with"]["insert_100k_s"] = asyncio.run(insert_cost(True))
            r["without"] = asyncio.run(index_db("drop"))
            r["without"]["seq"] = W.run_sequential(100, warmup=10, seed=21 + rep)
            r["without"]["closed8"] = W.run_closed(8, 10, seed=31 + rep)
            r["without"]["insert_100k_s"] = asyncio.run(insert_cost(False))
            r["build"] = asyncio.run(index_db("build"))   # the index is absent here: time one clean build
            env = lab.env
        W.log("index", rep, r["with"]["explain"][0]["exec_ms_median"], r["without"]["explain"][0]["exec_ms_median"],
              r["with"]["closed8"]["rps"], r["without"]["closed8"]["rps"])
        reps.append(r)
    save("index", {"setup": __doc__.split("\n  tx ")[0], "env": env, "repeats": reps})


# ------------------------------------------------------------------ tx
async def burst_post(n, path, base=LAB):
    host, port = base.split("//")[1].split(":")
    conns = [await asyncio.open_connection(host, int(port)) for _ in range(n)]
    req = f"POST {path} HTTP/1.1\r\nHost: {host}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".encode()

    async def one(rw):
        rd, wr = rw
        t = time.perf_counter()
        wr.write(req)
        await wr.drain()
        data = await rd.read()
        ms = (time.perf_counter() - t) * 1000
        wr.close()
        head, _, body = data.partition(b"\r\n\r\n")
        status = int(head.split(b"\r\n")[0].split()[1])
        try:
            retries = json.loads(body.decode()).get("retries", 0)
        except Exception:
            retries = 0
        return status, ms, retries
    t = time.perf_counter()
    res = await asyncio.gather(*[one(rw) for rw in conns])
    return res, (time.perf_counter() - t) * 1000


async def balance(uid):
    c = await asyncpg.connect(DSN)
    b = await c.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid)
    await c.close()
    return b


async def tx_round(mode, uid, start, n):
    async with aiohttp.ClientSession() as s:
        async with s.post(f"{LAB}/lab/balance/{uid}?set={start}") as r:
            await r.read()
    res, wall = await burst_post(n, f"/lab/spend/{uid}?mode={mode}")
    end = await balance(uid)
    codes = {}
    for st, _, _ in res:
        codes[str(st)] = codes.get(str(st), 0) + 1
    ms = [m for _, m, _ in res]
    return {"mode": mode, "start": start, "sent": n, "codes": codes, "charged": codes.get("200", 0),
            "final_balance": end, "taken": start - end, "lost_updates": codes.get("200", 0) - (start - end),
            "retries": sum(r for _, _, r in res), "wall_ms": round(wall, 2), "latency_ms": W.summarize(ms)}


async def atomicity(uid):
    c = await asyncpg.connect(DSN)
    out = {}
    async with aiohttp.ClientSession() as s:
        for tx in (0, 1):
            await c.execute("UPDATE credits SET balance = 1000 WHERE user_id = $1", uid)
            m0 = await c.fetchval("SELECT count(*) FROM messages")
            codes = {}
            for _ in range(100):
                async with s.post(f"{LAB}/lab/send/999999?uid={uid}&tx={tx}") as r:
                    await r.read()
                    codes[str(r.status)] = codes.get(str(r.status), 0) + 1
            out[f"tx{tx}"] = {"codes": codes, "credits_taken": 1000 - await c.fetchval(
                "SELECT balance FROM credits WHERE user_id = $1", uid),
                "messages_stored": await c.fetchval("SELECT count(*) FROM messages") - m0}
    await c.close()
    return out


def run_tx():
    reps = []
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {"atomicity": asyncio.run(atomicity(9))}
            for mode in ("naive", "forupdate", "atomic", "serializable"):
                r[f"last_{mode}"] = asyncio.run(tx_round(mode, 7, 10, 50))
                r[f"busy_{mode}"] = asyncio.run(tx_round(mode, 8, 1000, 200))
                W.log("tx", rep, mode, r[f"last_{mode}"]["charged"], r[f"last_{mode}"]["final_balance"],
                      r[f"busy_{mode}"]["lost_updates"], r[f"busy_{mode}"]["wall_ms"], r[f"busy_{mode}"]["retries"])
            env = lab.env
        reps.append(r)
    save("tx", {"setup": __doc__.split("\n  tx ")[1].split("\n  pool ")[0], "env": env, "repeats": reps})


# ------------------------------------------------------------------ pool
async def connect_cost(n=300):
    new, reuse = [], []
    for _ in range(20):
        c = await asyncpg.connect(DSN)
        await c.fetchval("SELECT 1")
        await c.close()
    for _ in range(n):
        t = time.perf_counter()
        c = await asyncpg.connect(DSN)
        t1 = time.perf_counter()
        await c.fetchval("SELECT 1")
        t2 = time.perf_counter()
        await c.close()
        t3 = time.perf_counter()
        new.append(((t1 - t) * 1000, (t2 - t1) * 1000, (t3 - t) * 1000))
    c = await asyncpg.connect(DSN)
    for _ in range(50):
        await c.fetchval("SELECT 1")
    for _ in range(n):
        t = time.perf_counter()
        await c.fetchval("SELECT 1")
        reuse.append((time.perf_counter() - t) * 1000)
    hba = [dict(r) for r in await c.fetch("SELECT type, database, user_name, address, auth_method FROM pg_hba_file_rules")]
    await c.close()
    return {"connect_ms": W.summarize([x[0] for x in new]), "select1_on_new_ms": W.summarize([x[1] for x in new]),
            "connect_query_close_ms": W.summarize([x[2] for x in new]), "select1_reused_ms": W.summarize(reuse),
            "pg_hba": [{k: (str(v) if v is not None else None) for k, v in h.items()} for h in hba]}


def open_split(rate, dur, query, seed, warmup=3.0):
    """W.run_open against the lab app, keeping the acquire and query parts from Server-Timing."""
    r = W.run_open(rate, dur, "poisson", seed=seed, query=query, warmup=warmup, base=LAB, timeout=30.0)
    return r


async def _open_parts(rate, dur, query, seed, warmup):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    res = []
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=30)) as s:
        async def one(t_sched, path, h, rec):
            try:
                async with s.get(LAB + path, headers=h) as r:
                    await r.read()
                    st = W.parse_timing(r.headers.get("server-timing"))
                    out = (r.status, (time.perf_counter() - t_sched) * 1000, st.get("acquire", 0.0), st.get("query", 0.0))
            except Exception as e:
                out = (type(e).__name__, (time.perf_counter() - t_sched) * 1000, 0.0, 0.0)
            if rec:
                res.append(out)
        tasks, t0 = [], time.perf_counter() + 0.05
        t, end_w, end = t0, t0 + warmup, t0 + warmup + dur
        while True:
            t += arr.expovariate(rate)
            if t > end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            path, h = W.random_read(rng, query)
            tasks.append(asyncio.create_task(one(t, path, h, t >= end_w)))
        await asyncio.gather(*tasks)
    ok = [x for x in res if x[0] == 200]
    codes = {}
    for x in res:
        codes[str(x[0])] = codes.get(str(x[0]), 0) + 1
    return {"rate": rate, "duration_s": dur, "sent": len(res), "codes": codes,
            "success": round(len(ok) / max(1, len(res)), 4), "latency_ok_ms": W.summarize([x[1] for x in ok]),
            "latency_all_ms": W.summarize([x[1] for x in res]), "acquire_ok_ms": W.summarize([x[2] for x in ok]),
            "query_ok_ms": W.summarize([x[3] for x in ok]),
            "share_waited_over_1ms": round(sum(1 for x in ok if x[2] > 1.0) / max(1, len(ok)), 4)}


def run_pool():
    reps = []
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {"connect": asyncio.run(connect_cost())}
            for conn in ("pool", "new"):
                r[f"seq_{conn}"] = W.run_sequential(500, warmup=50, seed=41 + rep, query=f"conn={conn}", base=LAB)
                r[f"closed8_{conn}"] = W.run_closed(8, 10, seed=51 + rep, query=f"conn={conn}", base=LAB)
            q = "conn=pool&slow_ms=20"
            cap = W.run_closed(40, 10, seed=61 + rep, query=q, base=LAB)
            r["capacity"] = cap
            c = cap["rps"]
            r["load"] = []
            for share in (0.5, 0.8, 0.9, 0.95, 1.0, 1.1):
                for lim in (0, 100):
                    qq = q + (f"&acquire_timeout_ms={lim}" if lim else "")
                    p = asyncio.run(_open_parts(round(share * c, 1), 15.0, qq, 71 + rep, 3.0))
                    p.update({"share": share, "acquire_timeout_ms": lim})
                    r["load"].append(p)
                    W.log("pool", rep, share, lim, p["success"], p["latency_ok_ms"].get("p99"), p["acquire_ok_ms"].get("p99"))
            env = lab.env
        reps.append(r)
    save("pool", {"setup": __doc__.split("\n  pool ")[1].split("\n  hold ")[0], "env": env, "repeats": reps})


# ------------------------------------------------------------------ hold
async def _open_send(rate, dur, hold, seed):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    res = []
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=120)) as s:
        async def one(t_sched, cid):
            h = W.auth((cid - 1) // 10 + 1)
            try:
                async with s.post(f"{LAB}/v1/conversations/{cid}/messages?hold={hold}", headers=h,
                                  json={"content": "how do I make this faster?"}) as r:
                    await r.read()
                    st = W.parse_timing(r.headers.get("server-timing"))
                    out = (r.status, (time.perf_counter() - t_sched) * 1000, st.get("acquire", 0.0), t_sched)
            except Exception as e:
                out = (type(e).__name__, (time.perf_counter() - t_sched) * 1000, 0.0, t_sched)
            res.append(out)
        tasks, t0 = [], time.perf_counter() + 0.05
        t, end = t0, t0 + dur
        while True:
            t += arr.expovariate(rate)
            if t > end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            tasks.append(asyncio.create_task(one(t, rng.randint(1, 100_000))))
        await asyncio.gather(*tasks)
    ok = [x for x in res if x[0] == 200]
    ok_sorted = sorted(ok, key=lambda x: x[3])
    third = max(1, len(ok_sorted) // 3)
    return {"rate": rate, "duration_s": dur, "hold": hold, "sent": len(res), "ok": len(ok),
            "latency_ms": W.summarize([x[1] for x in ok]), "acquire_ms": W.summarize([x[2] for x in ok]),
            "first_third_p50_ms": W.summarize([x[1] for x in ok_sorted[:third]]).get("p50"),
            "last_third_p50_ms": W.summarize([x[1] for x in ok_sorted[-third:]]).get("p50"),
            "last_finished_s_after_end": round(max((x[3] + x[1] / 1000) for x in ok) - (t0 + dur), 2) if ok else None,
            "timeline": [[round(x[3] - t0, 3), round(x[1], 1)] for x in ok_sorted]}


def run_hold():
    reps = []
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {}
            for hold in (0, 1):
                r[f"hold{hold}"] = asyncio.run(_open_send(6.0, 20.0, hold, 81 + rep))
                W.log("hold", rep, hold, r[f"hold{hold}"]["latency_ms"])
            env = lab.env
        reps.append(r)
    save("hold", {"setup": __doc__.split("\n  hold ")[1].split("\n  migrate ")[0], "env": env, "repeats": reps})


def foreign_containers():
    """Every running container that is not this stack's, to prove the machine was ours during a run."""
    out = W.docker("ps --format '{{.Names}}'", check=False)
    return [n for n in out.split() if not n.startswith("swe-world-l2-")]


async def _plan():
    c = await asyncpg.connect(DSN)
    out = {}
    await c.execute("CREATE EXTENSION IF NOT EXISTS pageinspect")
    out["btree_level_600k"] = await c.fetchval("SELECT level FROM bt_metap('messages_conversation')")
    out["index_pages_600k"] = await c.fetchval("SELECT pg_relation_size('messages_conversation') / 8192")
    await c.execute("DROP INDEX messages_conversation")
    await c.execute("ANALYZE messages")
    q = RECENT.replace("{cid}", "$1").replace("{uid}", "$2").replace("LIMIT 20", "LIMIT $3")   # exactly as the app sends it
    out["explain_literal"] = "\n".join(r[0] for r in await c.fetch("EXPLAIN (ANALYZE) " + RECENT.format(cid=1, uid=1)))
    stmt = await c.prepare(q)
    ts = []
    for i in range(30):
        cid = 1 + (i * 3331) % 100000
        t = time.perf_counter()
        await stmt.fetch(cid, (cid - 1) // 10 + 1, 20)
        ts.append(round((time.perf_counter() - t) * 1000, 2))
    out["prepared_ms"] = ts
    await c.execute("PREPARE p(bigint, bigint, bigint) AS " + q)
    for i in range(6):
        await c.fetch(f"EXECUTE p({1 + i * 777}, {(i * 777) // 10 + 1}, 20)")
    out["explain_execute_auto"] = "\n".join(r[0] for r in await c.fetch("EXPLAIN (ANALYZE) EXECUTE p(1, 1, 20)"))
    out["plan_cache_mode"] = await c.fetchval("SHOW plan_cache_mode")
    # is it the parameterised LIMIT that makes the bad generic plan? the same statement with LIMIT 20 written in, forced generic
    await c.execute("SET plan_cache_mode = force_generic_plan")
    await c.execute("PREPARE p20(bigint, bigint) AS " + RECENT.replace("{cid}", "$1").replace("{uid}", "$2"))
    out["explain_forced_generic_limit20"] = "\n".join(r[0] for r in await c.fetch("EXPLAIN (ANALYZE) EXECUTE p20(1, 1)"))
    out["explain_forced_generic_limit_param"] = "\n".join(r[0] for r in await c.fetch("EXPLAIN (ANALYZE) EXECUTE p(1, 1, 20)"))
    await c.execute("RESET plan_cache_mode")
    await c.close()
    return out


def run_plan():
    reps = []
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {"foreign_before": foreign_containers()}
            r.update(asyncio.run(_plan()))
            r["foreign_after"] = foreign_containers()
            env = lab.env
        W.log("plan", rep, r["btree_level_600k"], r["prepared_ms"][:8], r["foreign_before"], r["foreign_after"])
        reps.append(r)
    save("plan", {"setup": __doc__.split("\n  plan ")[1].split("\n  migrate ")[0], "env": env, "repeats": reps})


# ------------------------------------------------------------------ s3check
async def _s3check():
    c = await asyncpg.connect(DSN)
    uid = await c.fetchval("INSERT INTO users (name) VALUES ('zero') RETURNING id")
    await c.execute("INSERT INTO credits VALUES ($1, 0)", uid)
    cid = await c.fetchval("INSERT INTO conversations (user_id, title) VALUES ($1, 't') RETURNING id", uid)
    text, out = "hello", {}
    conn = c
    async with conn.transaction():           # the block as section 3 printed it in round 2
        out["update_status"] = await conn.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1", uid)
        await conn.execute("INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', $2)", cid, text)
    out["printed_block"] = {"balance": await c.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid),
                            "messages_stored": await c.fetchval("SELECT count(*) FROM messages WHERE conversation_id = $1", cid)}
    await c.execute("DELETE FROM messages WHERE conversation_id = $1", cid)
    try:
        async with conn.transaction():       # the fixed block, as section 3 prints it now
            if await conn.fetchval("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1 RETURNING balance", uid) is None:
                raise LookupError("402 not enough credits")
            await conn.execute("INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', $2)", cid, text)
        out["fixed_answer"] = "stored"
    except LookupError as e:
        out["fixed_answer"] = str(e)
    out["fixed_block"] = {"balance": await c.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid),
                          "messages_stored": await c.fetchval("SELECT count(*) FROM messages WHERE conversation_id = $1", cid)}
    await c.close()
    return out


def run_s3check():
    with W.Lab("l2") as lab:
        r = {"foreign_before": foreign_containers()}
        r.update(asyncio.run(_s3check()))
        r["foreign_after"] = foreign_containers()
        env = lab.env
    W.log("s3check", r)
    save("s3check", {"setup": __doc__.split("\n  s3check ")[1].split("\n  migrate ")[0], "env": env, "repeats": [r]})


# ------------------------------------------------------------------ pages
async def _pages():
    c = await asyncpg.connect(DSN)
    qi = "SELECT indexrelname, idx_blks_hit FROM pg_statio_user_indexes WHERE relname IN ('messages', 'conversations')"
    qt = "SELECT relname, heap_blks_hit FROM pg_statio_user_tables WHERE relname IN ('messages', 'conversations')"

    async def snap():
        await c.execute("SELECT pg_stat_force_next_flush()")
        return ({r[0]: r[1] for r in await c.fetch(qi)}, {r[0]: r[1] for r in await c.fetch(qt)})
    out = {}
    for cid in (1, 25000, 100000):
        q = RECENT.format(cid=cid, uid=(cid - 1) // 10 + 1)
        await c.fetch(q)                         # warm caches first
        (i0, t0) = await snap()
        await c.fetch(q)
        (i1, t1) = await snap()
        d = {k: i1[k] - i0[k] for k in i1 if i1[k] - i0[k]}
        d.update({"table " + k: t1[k] - t0[k] for k in t1 if t1[k] - t0[k]})
        d["message_table_pages"] = len({str(r[0]).split(",")[0] for r in await c.fetch("SELECT ctid FROM messages WHERE conversation_id = $1", cid)})
        out[str(cid)] = d
    out["buffers_explain"] = [l.strip() for l in (r[0] for r in await c.fetch("EXPLAIN (ANALYZE, BUFFERS) " + RECENT.format(cid=1, uid=1))) if "Buffers" in l][0]
    await c.close()
    return out


def run_pages():
    with W.Lab("l2") as lab:
        r = {"foreign_before": foreign_containers()}
        r.update(asyncio.run(_pages()))
        r["foreign_after"] = foreign_containers()
        env = lab.env
    W.log("pages", r)
    save("pages", {"setup": __doc__.split("\n  pages ")[1].split("\n  migrate ")[0], "env": env, "repeats": [r]})


# ------------------------------------------------------------------ migrate
VARIANTS = {
    "add_nullable": ("ALTER TABLE messages ADD COLUMN flagged boolean", "ALTER TABLE messages DROP COLUMN flagged"),
    "add_const": ("ALTER TABLE messages ADD COLUMN flagged boolean NOT NULL DEFAULT false",
                  "ALTER TABLE messages DROP COLUMN flagged"),
    "add_volatile": ("ALTER TABLE messages ADD COLUMN ref uuid DEFAULT gen_random_uuid()",
                     "ALTER TABLE messages DROP COLUMN ref"),
    "index": ("CREATE INDEX messages_created ON messages(created_at)", "DROP INDEX messages_created"),
    "index_conc": ("CREATE INDEX CONCURRENTLY messages_created ON messages(created_at)", "DROP INDEX messages_created"),
    "queue": ("ALTER TABLE messages ADD COLUMN flagged boolean", "ALTER TABLE messages DROP COLUMN flagged"),
    "queue_timeout": ("ALTER TABLE messages ADD COLUMN flagged boolean", "ALTER TABLE messages DROP COLUMN flagged"),
}


async def _migrate(variant, seed, dur=16.0, at=5.0, read_rate=200.0, write_rate=50.0):
    ddl, undo = VARIANTS[variant]
    rng, arr, warr = random.Random(seed), random.Random(seed + 1), random.Random(seed + 2)
    reads, writes, events = [], [], []
    wpool = await asyncpg.create_pool(DSN, min_size=4, max_size=4)
    ddl_conn = await asyncpg.connect(DSN)
    long_conn = await asyncpg.connect(DSN)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=60)) as s:
        t0 = time.perf_counter() + 0.2

        async def read(t_sched, path, h):
            try:
                async with s.get(W.APP + path, headers=h) as r:
                    await r.read()
                    st = r.status
            except Exception as e:
                st = type(e).__name__
            reads.append((round(t_sched - t0, 4), round((time.perf_counter() - t_sched) * 1000, 2), st))

        async def write(t_sched, cid):
            try:
                await wpool.execute("INSERT INTO messages (conversation_id, role, content, tokens) "
                                    "VALUES ($1, 'user', 'a message written during the migration run', 8)", cid)
                st = 200
            except Exception as e:
                st = type(e).__name__
            writes.append((round(t_sched - t0, 4), round((time.perf_counter() - t_sched) * 1000, 2), st))

        async def gen(rate, rnd, make):
            tasks, t = [], t0
            while True:
                t += rnd.expovariate(rate)
                if t > t0 + dur:
                    break
                d = t - time.perf_counter()
                if d > 0:
                    await asyncio.sleep(d)
                tasks.append(asyncio.create_task(make(t)))
            await asyncio.gather(*tasks)

        async def change():
            await asyncio.sleep(max(0, t0 + at - time.perf_counter()))
            if variant.startswith("queue"):
                tl = time.perf_counter()
                await long_conn.execute("BEGIN")
                await long_conn.fetchval("SELECT count(*) FROM messages WHERE id = 1")
                events.append(("long_tx_begin", round(tl - t0, 4)))

                async def end_long():
                    await asyncio.sleep(4.0)
                    await long_conn.execute("COMMIT")
                    events.append(("long_tx_commit", round(time.perf_counter() - t0, 4)))
                el = asyncio.create_task(end_long())
                await asyncio.sleep(0.5)
                if variant == "queue_timeout":
                    await ddl_conn.execute("SET lock_timeout = '500ms'")
                attempt = 0
                while True:
                    attempt += 1
                    ts = time.perf_counter()
                    try:
                        await ddl_conn.execute(ddl)
                        events.append(("ddl_done", round(ts - t0, 4), round(time.perf_counter() - t0, 4), attempt))
                        break
                    except asyncpg.LockNotAvailableError:
                        events.append(("ddl_gave_up", round(ts - t0, 4), round(time.perf_counter() - t0, 4), attempt))
                        await asyncio.sleep(1.0)
                await el
            else:
                ts = time.perf_counter()
                await ddl_conn.execute(ddl)
                events.append(("ddl_done", round(ts - t0, 4), round(time.perf_counter() - t0, 4), 1))

        def mk_read(t):
            path, h = W.random_read(rng)
            return read(t, path, h)

        await asyncio.gather(gen(read_rate, arr, mk_read),
                             gen(write_rate, warr, lambda t: write(t, rng.randint(1, 100_000))), change())
    await ddl_conn.execute("RESET lock_timeout")
    await ddl_conn.execute(undo)
    await ddl_conn.execute("DELETE FROM messages WHERE content = 'a message written during the migration run'")
    await ddl_conn.execute("VACUUM ANALYZE messages")
    await ddl_conn.close()
    await long_conn.close()
    await wpool.close()

    def summ(xs, lo, hi):
        sel = [x[1] for x in xs if lo <= x[0] < hi and x[2] == 200]
        return W.summarize(sel)
    d = [e for e in events if e[0] == "ddl_done"][0]
    return {"variant": variant, "ddl": ddl, "events": events, "ddl_s": round(d[2] - d[1], 4),
            "reads_before": summ(reads, 1.0, at), "reads_during": summ(reads, at, d[2] + 0.5),
            "writes_before": summ(writes, 1.0, at), "writes_during": summ(writes, at, d[2] + 0.5),
            "reads_max_ms": max(x[1] for x in reads), "writes_max_ms": max(x[1] for x in writes),
            "reads_over_100ms": sum(1 for x in reads if x[1] > 100), "writes_over_100ms": sum(1 for x in writes if x[1] > 100),
            "reads_failed": sum(1 for x in reads if x[2] != 200), "n_reads": len(reads), "n_writes": len(writes),
            "reads": reads, "writes": writes}


async def _io():
    """Postgres's page counters for messages: found in its shared buffers (hit) or asked of the operating system (read)."""
    c = await asyncpg.connect(DSN)
    r = await c.fetchrow("SELECT heap_blks_read, heap_blks_hit FROM pg_statio_user_tables WHERE relname = 'messages'")
    await c.close()
    return {"heap_blks_read": r[0], "heap_blks_hit": r[1]}


async def enlarge():
    c = await asyncpg.connect(DSN)
    t = time.perf_counter()
    await c.execute("INSERT INTO messages (conversation_id, role, content, tokens, created_at) "
                    "SELECT m.conversation_id, m.role, m.content, m.tokens, m.created_at FROM messages m, generate_series(1, 9)")
    await c.execute("VACUUM ANALYZE messages")
    out = {"rows": await c.fetchval("SELECT count(*) FROM messages"), "enlarge_s": round(time.perf_counter() - t, 1),
           "table_bytes": await c.fetchval("SELECT pg_relation_size('messages')"),
           "shared_buffers": await c.fetchval("SHOW shared_buffers")}
    await c.execute("CREATE EXTENSION IF NOT EXISTS pageinspect")
    out["btree_level_6m"] = await c.fetchval("SELECT level FROM bt_metap('messages_conversation')")
    await c.close()
    return out


def run_migrate():
    reps = []
    os.makedirs(BIG, exist_ok=True)
    for rep in range(REPEATS):
        with W.Lab("l2") as lab:
            r = {"table": asyncio.run(enlarge())}
            r["table"]["foreign_before"] = foreign_containers()
            W.log("enlarged", r["table"])
            for v in VARIANTS:
                io0 = asyncio.run(_io())
                x = asyncio.run(_migrate(v, 91 + rep))
                x["io"] = {k: asyncio.run(_io())[k] - io0[k] for k in io0}
                x.pop("table", None)
                W.log("migrate", rep, v, x["ddl_s"], x["reads_max_ms"], x["writes_max_ms"], x["reads_over_100ms"],
                      x["writes_over_100ms"])
                r[v] = x
            r["table"]["foreign_after"] = foreign_containers()
            env = lab.env
        json.dump(r, open(os.path.join(BIG, f"migrate_rep{rep}.json"), "w"))
        # the run file keeps the summaries and, per 100 ms of the run, the slowest read and write that were due then
        def bins(xs):
            b = {}
            for t, ms, st in xs:
                k = int(t * 10)
                b[k] = max(b.get(k, 0.0), ms)
            return [round(b.get(k, 0.0), 1) for k in range(0, 160)]
        reps.append({v: ({**{k: x[k] for k in x if k not in ("reads", "writes")},
                          "read_max_per_100ms": bins(x["reads"]), "write_max_per_100ms": bins(x["writes"])} if v != "table" else x)
                     for v, x in r.items()})
    save("migrate", {"setup": __doc__.split("\n  migrate ")[1].split("\nOutput")[0], "env": env, "repeats": reps})


if __name__ == "__main__":
    W.pin_client()
    for name in sys.argv[1:]:
        {"index": run_index, "tx": run_tx, "pool": run_pool, "hold": run_hold, "migrate": run_migrate, "plan": run_plan, "s3check": run_s3check, "pages": run_pages}[name]()
