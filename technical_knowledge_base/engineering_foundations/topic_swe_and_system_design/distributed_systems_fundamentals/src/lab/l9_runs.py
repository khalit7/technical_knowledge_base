"""Lesson 9's runs: the app's Postgres 17.6 with one or two streaming replicas, on the course world's replica stack
(primary "pg" on cores 8 and 9, "pg-replica" on core 12, "pg-replica2" on core 13; this process on cores 2 and 3).

  P=~/kb_data/swe/venv/bin/python; OWNER=swe-l9 KB_SCRATCH=~/kb_data/swe/scratch $P -B l9_runs.py <run> [<run> ...]
Runs (written to ../runs/l9_<run>.json; each stack starts under the docker lock and always stops with down -v):
  pause     set a user's balance on the primary, wait 0 to 50 ms, read it on the replica: how many reads are stale;
            500 per pause and repeat, with the primary idle and with lesson 6's busy hour (222 sends a second)
  stall     a long report on the replica reads the table messages; a migration on the primary (ALTER TABLE messages ADD
            COLUMN) then has to wait on the replica; every 100 ms a new balance is written on the primary and read on the
            replica: how old is what the replica shows
  policy    1,000 spends, each followed after 0 to 20 ms by a read of the balance, by three rules (always the copy, always
            the primary, the copy only if it has replayed the user's position: l9_code.py), on a healthy replica and
            during the stall
  failover  four writers commit without pause; after 3 s the primary is killed (SIGKILL) and the replica promoted: how many
            acknowledged writes are missing, with asynchronous and with synchronous replication; five repeats each
  split     the replica is cut off the network but the primary lives; the replica is promoted; a user with 10 credits sends
            20 messages through each of the two
  block     synchronous replication: a commit while the only replica is stopped, watched for 60 s; then two replicas with
            "any 1 of 2": commit times with both, and with one stopped
  newold    synchronous replication with remote_apply: a reader sees a new value on the replica, then at once reads the
            primary: how often does the primary still give the old one
Three repeats unless stated. Counts are exact for each repeat; timings rough (a shared desktop)."""
import asyncio
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
sys.path.insert(0, HERE)
os.environ.setdefault("OWNER", "swe-l9")
import asyncpg  # noqa: E402
import world as W  # noqa: E402
import l9_code as C  # noqa: E402

W.STACK_FILES["replica2"] = ["base.yaml", "replica.yaml", os.path.join(HERE, "replica2.yaml")]
OUT = os.path.normpath(os.path.join(HERE, "../runs"))
PRI = "postgresql://app:app@127.0.0.1:55432/app"
REP = "postgresql://app:app@127.0.0.1:55433/app"
REPEATS = int(os.environ.get("REPEATS", 3))
now = time.perf_counter


def lab(two=False):
    s = ["pg", "pg-replica"] + (["pg-replica2"] if two else [])
    return W.Lab("replica2" if two else "replica", services=s)


def save(name, env, runs, **extra):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"l9_{name}.json"), "w") as f:
        json.dump({"run": name, "date": time.strftime("%Y-%m-%d"), "setup": __doc__, "env": env, **extra, "runs": runs}, f, indent=1)
    W.log("wrote", name)


async def until(conn, q, *a, timeout=30.0):
    t = now()
    while now() - t < timeout:
        if await conn.fetchval(q, *a):
            return (now() - t) * 1000
        await asyncio.sleep(0.0005)
    raise TimeoutError(q)


async def spin(ms):
    t = now() + ms / 1000
    while now() < t:
        await asyncio.sleep(0)


SEND = ("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1",
        "INSERT INTO messages (conversation_id, role, content) VALUES ($1, 'user', 'a message of ordinary length, sent at the busy hour')")


async def load(rate, stop):
    """Open-loop sends (the app's send transaction) with random gaps, on a pool of 8 connections."""
    pool = await asyncpg.create_pool(PRI, min_size=8, max_size=8)
    rng, tasks, n = random.Random(7), set(), 0

    async def one():
        u = rng.randrange(100, 10000)
        async with pool.acquire() as c, c.transaction():
            await c.execute(SEND[0], u)
            await c.execute(SEND[1], (u - 1) * 10 + 1)
    t = now()
    while not stop.is_set():
        t += rng.expovariate(rate)
        d = t - now()
        if d > 0:
            await asyncio.sleep(d)
        k = asyncio.create_task(one())
        tasks.add(k)
        k.add_done_callback(tasks.discard)
        n += 1
    if tasks:
        await asyncio.wait(tasks)
    await pool.close()
    return n


# ------------------------------------------------------------------ pause
PAUSES = [0, 1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50]


async def pause_once(rate, n=500):
    p, r = await asyncpg.connect(PRI), await asyncpg.connect(REP)
    stop = asyncio.Event()
    bg = asyncio.create_task(load(rate, stop)) if rate else None
    await asyncio.sleep(1)
    todo = [x for x in PAUSES for _ in range(n)]
    random.Random(1).shuffle(todo)
    stale = {x: 0 for x in PAUSES}
    for k, x in enumerate(todo):
        await p.execute("UPDATE credits SET balance = $1 WHERE user_id = 7", 1000 + k)
        if x:
            await spin(x)
        if await r.fetchval("SELECT balance FROM credits WHERE user_id = 7") != 1000 + k:
            stale[x] += 1
    stop.set()
    sent = await bg if bg else 0
    await p.close(), await r.close()
    return {"sends_a_second": rate, "reads_per_pause": n, "stale": stale, "background_sends": sent}


def pause():
    env, runs = None, []
    with lab() as L:
        env = L.env
        for rep in range(REPEATS):
            for rate in (0, 222):
                r = asyncio.run(pause_once(rate))
                W.log(rep, rate, r["stale"])
                runs.append({"repeat": rep, **r})
    save("pause", env, runs)


# ------------------------------------------------------------------ stall
REPORT = "SELECT sum(length(m.content) % g) FROM messages m, generate_series(1, 100000) g"


async def report(t0):
    r = await asyncpg.connect(REP)
    t = now()
    try:
        await r.fetchval(REPORT)
        err = None
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    await r.close()
    return {"started_s": round(t - t0, 2), "ended_s": round(now() - t0, 2), "error": err}


async def stall_once(col, seconds=60):
    p, m, r = await asyncpg.connect(PRI), await asyncpg.connect(PRI), await asyncpg.connect(REP)
    t0, wrote, series, mig = now(), [], [], {}
    rep = None
    for k in range(seconds * 10):
        d = t0 + k / 10 - now()
        if d > 0:
            await asyncio.sleep(d)
        if k == 80:
            rep = asyncio.create_task(report(t0))
        if k == 100:
            t = now()
            await m.execute(f"ALTER TABLE messages ADD COLUMN {col} text")
            mig = {"started_s": round(t - t0, 2), "took_ms": round((now() - t) * 1000, 1)}
        await p.execute("UPDATE credits SET balance = $1 WHERE user_id = 7", k)
        wrote.append(now() - t0)
        await asyncio.sleep(0.05)
        seen = await r.fetchval("SELECT balance FROM credits WHERE user_id = 7")
        t = now() - t0
        # how long ago the first write that the replica does not show yet was made (0 if it shows the newest)
        series.append([round(t, 2), round(t - wrote[seen + 1], 2) if 0 <= seen < k else 0.0])
    rr = await rep
    await p.close(), await m.close(), await r.close()
    return {"series_s_behind_s": series, "report": rr, "migration": mig, "worst_s": max(x[1] for x in series)}


def stall():
    env, runs = None, []
    for rep in range(REPEATS):
        with lab() as L:
            env = env or L.env
            r = asyncio.run(stall_once(f"note{rep}"))
            W.log(rep, r["worst_s"], r["report"], r["migration"])
            runs.append({"repeat": rep, **r})
    save("stall", env, runs, report_sql=REPORT)


# ------------------------------------------------------------------ policy
async def policy_once(stalled, n=1000):
    p, r, m = await asyncpg.connect(PRI), await asyncpg.connect(REP), await asyncpg.connect(PRI)
    await p.execute("UPDATE credits SET balance = 1000000 WHERE user_id = 7")
    rep, rng, out = None, random.Random(3), {}
    await asyncio.sleep(0.5)
    if stalled:
        rep = asyncio.create_task(report(now()))
        await asyncio.sleep(1)
        await m.execute("ALTER TABLE messages ADD COLUMN note text")

    class Count:                      # counts which database answered the balance read
        def __init__(self, conn):
            self.conn, self.n = conn, 0

        async def fetchval(self, q, *a):
            self.n += "SELECT balance" in q
            return await self.conn.fetchval(q, *a)
    t0 = now()
    for rule in ("copy", "primary", "check"):
        cp, cr, stale, waits = Count(p), Count(r), 0, []
        for k in range(n if not stalled else n // 4):
            row, pos = await C.spend(p, 7)
            await spin(rng.uniform(0, 20))
            t = now()
            if rule == "copy":
                got = await C.read_balance(cp, cr, 7, None)
            elif rule == "primary":
                got = await C.read_balance(cp, cp, 7, None)
            else:
                got = await C.read_balance(cp, cr, 7, pos)
            waits.append((now() - t) * 1000)
            stale += got != row["balance"]
        out[rule] = {"reads": len(waits), "stale": stale, "answered_by_copy": cr.n, "answered_by_primary": cp.n, "read_ms": W.summarize(waits)}
    out["took_s"] = round(now() - t0, 1)
    if rep:
        out["report"] = await rep
    await p.close(), await r.close(), await m.close()
    return {"stalled": stalled, **out}


def policy():
    env, runs = None, []
    for rep in range(REPEATS):
        with lab() as L:
            env = env or L.env
            for st in (False, True):
                r = asyncio.run(policy_once(st))
                W.log(rep, st, {k: (v["stale"], v["answered_by_copy"]) for k, v in r.items() if isinstance(v, dict) and "stale" in v}, r["took_s"])
                runs.append({"repeat": rep, **r})
    save("policy", env, runs)


# ------------------------------------------------------------------ failover
async def set_sync(names, commit="on", want=1):
    p = await asyncpg.connect(PRI)
    await p.execute(f"ALTER SYSTEM SET synchronous_standby_names = '{names}'")
    await p.execute(f"ALTER SYSTEM SET synchronous_commit = '{commit}'")
    await p.execute("SELECT pg_reload_conf()")
    if names:
        await until(p, "SELECT count(*) >= $1 FROM pg_stat_replication WHERE sync_state IN ('sync', 'quorum')", want)
    await p.close()


async def failover_once(L, sync):
    p = await asyncpg.connect(PRI)
    await p.execute("CREATE TABLE sent (id bigint PRIMARY KEY)")
    await p.close()
    if sync:
        await set_sync("replica1")
    acked, tried, ids = [], [], iter(range(10 ** 9))

    async def writer():
        c = await asyncpg.connect(PRI)
        try:
            while True:
                k = next(ids)
                tried.append(k)
                await c.execute("INSERT INTO sent VALUES ($1)", k)
                acked.append(k)
        except Exception:
            return
    ws = [asyncio.create_task(writer()) for _ in range(4)]
    await asyncio.sleep(3)
    cid = L.container("pg") if False else CID["pg"]
    await asyncio.to_thread(W.docker, f"kill {cid}")
    await asyncio.wait(ws, timeout=20)
    r = await asyncpg.connect(REP)
    t = now()
    await r.fetchval("SELECT pg_promote(wait => true)")
    prom = now() - t
    have = {x["id"] for x in await r.fetch("SELECT id FROM sent")}
    await r.close()
    return {"sync": sync, "acknowledged": len(acked), "acknowledged_missing": len(set(acked) - have),
            "in_flight": len(set(tried) - set(acked)), "in_flight_present": len((set(tried) - set(acked)) & have),
            "promote_s": round(prom, 3)}


CID = {}


def failover():
    env, runs = None, []
    for rep in range(5):
        for sync in (False, True):
            with lab() as L:
                env = env or L.env
                CID["pg"] = L.container("pg")
                r = asyncio.run(failover_once(L, sync))
                W.log(rep, r)
                runs.append({"repeat": rep, **r})
    save("failover", env, runs)


# ------------------------------------------------------------------ split
async def split_once(L):
    net = "swe-world-replica_default"
    rep = L.container("pg-replica")
    p = await asyncpg.connect(PRI)
    await p.execute("UPDATE credits SET balance = 10 WHERE user_id = 7")
    lsn = await p.fetchval("SELECT pg_current_wal_lsn()::text")
    r = await asyncpg.connect(REP)
    await until(r, "SELECT pg_last_wal_replay_lsn() >= $1::text::pg_lsn", lsn)
    await r.close()
    W.docker(f"network disconnect {net} {rep}")
    await p.execute("UPDATE users SET name = 'renamed' WHERE id = 7")
    # the cut-off copy still answers, with the old name (asked from inside its container)
    old = W.docker(f"exec {rep} psql -U app -d app -Atc \"SELECT name = 'renamed' FROM users WHERE id = 7\"").strip()
    W.docker(f"exec {rep} psql -U app -d app -Atc \"SELECT pg_promote(true)\"")
    W.docker(f"network connect {net} {rep}")
    await asyncio.sleep(1)
    r = await asyncpg.connect(REP)
    res = {"cut_off_copy_shows_new_name": old == "t", "old_primary_in_recovery": await p.fetchval("SELECT pg_is_in_recovery()"),
           "new_primary_in_recovery": await r.fetchval("SELECT pg_is_in_recovery()")}
    for name, c in (("old", p), ("new", r)):
        ok = 0
        for _ in range(20):
            async with c.transaction():
                if await c.fetchval(SEND[0] + " RETURNING 1", 7):
                    await c.execute(SEND[1], 61)
                    ok += 1
        res[name] = {"accepted": ok, "balance_after": await c.fetchval("SELECT balance FROM credits WHERE user_id = 7"),
                     "messages": await c.fetchval("SELECT count(*) FROM messages WHERE conversation_id = 61 AND content LIKE '%busy hour'")}
    await p.close(), await r.close()
    return res


def split():
    env, runs = None, []
    for rep in range(REPEATS):
        with lab() as L:
            env = env or L.env
            r = asyncio.run(split_once(L))
            W.log(rep, r)
            runs.append({"repeat": rep, **r})
    save("split", env, runs)


# ------------------------------------------------------------------ block
async def commits(n=500):
    p, x = await asyncpg.connect(PRI), []
    for _ in range(n):
        t = now()
        await p.execute(SEND[1], 3)
        x.append((now() - t) * 1000)
    await p.close()
    return W.summarize(x)


async def block_once(L):
    out = {}
    out["async_ms"] = await commits()
    await set_sync("replica1")
    out["one_sync_ms"] = await commits()
    W.docker(f"stop -t 5 {L.container('pg-replica')}")
    p, q = await asyncpg.connect(PRI), await asyncpg.connect(PRI)
    t = now()
    task = asyncio.create_task(p.fetchval("UPDATE credits SET balance = 5 WHERE user_id = 7 RETURNING balance"))
    done, _ = await asyncio.wait({task}, timeout=60)
    out["blocked"] = {"watched_s": 60, "still_waiting": not done,
                      "others_see_old_balance": await q.fetchval("SELECT balance FROM credits WHERE user_id = 7") != 5}
    # an operator turns synchronous replication off: the waiting commit is released
    t = now()
    await q.execute("ALTER SYSTEM SET synchronous_standby_names = ''")
    await q.execute("SELECT pg_reload_conf()")
    await asyncio.wait_for(task, 30)
    out["blocked"]["released_after_ms"] = round((now() - t) * 1000, 1)
    W.docker(f"start {L.container('pg-replica') or RID['r1']}")
    await until(q, "SELECT count(*) = 2 FROM pg_stat_replication WHERE state = 'streaming'", timeout=60)
    await set_sync("ANY 1 (replica1, replica2)", want=2)
    out["any1_both_ms"] = await commits()
    W.docker(f"stop -t 5 {RID['r1']}")
    out["any1_one_stopped_ms"] = await commits()
    await p.close(), await q.close()
    return out


RID = {}


def block():
    env, runs = None, []
    for rep in range(REPEATS):
        with lab(two=True) as L:
            env = env or L.env
            RID["r1"] = L.container("pg-replica")
            r = asyncio.run(block_once(L))
            W.log(rep, {k: v.get("p50", v) for k, v in r.items()})
            runs.append({"repeat": rep, **r})
    save("block", env, runs)


# ------------------------------------------------------------------ newold
async def newold_once(n=1000):
    await set_sync("replica1", "remote_apply")
    w, p, r = await asyncpg.connect(PRI), await asyncpg.connect(PRI), await asyncpg.connect(REP)
    old, lost = 0, 0
    for k in range(n):
        v = 1000 + k
        task = asyncio.create_task(w.execute("UPDATE credits SET balance = $1 WHERE user_id = 7", v))
        while await r.fetchval("SELECT balance FROM credits WHERE user_id = 7") != v:
            pass
        old += await p.fetchval("SELECT balance FROM credits WHERE user_id = 7") != v
        await task
        # after the commit has returned, the replica must show it
        lost += await r.fetchval("SELECT balance FROM credits WHERE user_id = 7") != v
    await w.close(), await p.close(), await r.close()
    return {"writes": n, "new_on_replica_then_old_on_primary": old, "stale_after_commit_returned": lost}


def newold():
    env, runs = None, []
    with lab() as L:
        env = L.env
        for rep in range(REPEATS):
            r = asyncio.run(newold_once())
            W.log(rep, r)
            runs.append({"repeat": rep, **r})
    save("newold", env, runs)


if __name__ == "__main__":
    W.pin_client()
    for name in sys.argv[1:]:
        W.log("run", name)
        {"pause": pause, "stall": stall, "policy": policy, "failover": failover, "split": split, "block": block, "newold": newold}[name]()
