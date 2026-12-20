"""Run (c): a Postgres primary and its streaming replica. Replica lag, stale reads after writes, a read-your-writes fix,
the cost and the block of synchronous replication, and the writes an asynchronous failover loses.

On the replica stack (Postgres 17.6 primary "pg" on cores 8 and 9; replica "pg-replica" on core 12, built by
pg_basebackup and following the primary's WAL; the app is up but not used: the harness talks to both databases with
asyncpg from the host, on the app's own tables). Per repeat (a fresh stack each time, since the failover kills the primary):
  lag          1,000 times: insert a message on the primary, then poll the replica until the row is there
  burst        insert 300,000 messages in one statement; the replica's replay lag right after, and the time to catch up
  stale        1,000 times: set a user's credits on the primary, read them on the replica at once (stale = old value)
  ryw          the same 1,000 with read-your-writes: after the write take the primary's WAL position (LSN), wait until the
               replica has replayed it, then read (wait time and stale count)
  commit       500 one-row commits per synchronous_commit setting, first with asynchronous replication (off, local, on),
               then with the replica made synchronous (off, local, remote_write, on, remote_apply)
  sync_block   synchronous replication with the replica paused (docker pause): one commit, with statement_timeout 3 s,
               watched for 10 s; then the replica is unpaused and the time from the unpause command to the commit's return is measured
               (an upper bound: it includes the docker command itself, also recorded)
  failover     asynchronous again: 200 messages replicated, the replica cut off the network (docker network disconnect),
               500 more messages committed and acknowledged on the primary, the primary killed, the replica reconnected
               and promoted (pg_promote); count how many of the 500 acknowledged writes the new primary has
Three repeats. Output: runs/replica.json."""
import asyncio
import json
import time

import asyncpg

import world as W

REPEATS = 3
PRIMARY = "postgresql://app:app@127.0.0.1:55432/app"
REPLICA = "postgresql://app:app@127.0.0.1:55433/app"


async def poll(conn, q, *args, timeout=10.0):
    t = time.perf_counter()
    while time.perf_counter() - t < timeout:
        if await conn.fetchval(q, *args):
            return (time.perf_counter() - t) * 1000
    raise TimeoutError(q)


async def lag_and_reads(n=1000):
    p, r = await asyncpg.connect(PRIMARY), await asyncpg.connect(REPLICA)
    lag = []
    for k in range(n):
        t = time.perf_counter()
        mid = await p.fetchval("INSERT INTO messages (conversation_id, role, content) VALUES (1, 'user', $1) RETURNING id", f"lag {k}")
        await poll(r, "SELECT true FROM messages WHERE id = $1", mid)
        lag.append((time.perf_counter() - t) * 1000)
    # the insert's own round trip, to subtract: the same insert with nothing to wait for
    ins = []
    for k in range(200):
        t = time.perf_counter()
        await p.fetchval("INSERT INTO messages (conversation_id, role, content) VALUES (1, 'user', 'x') RETURNING id")
        ins.append((time.perf_counter() - t) * 1000)
    stale = 0
    for k in range(n):
        await p.execute("UPDATE credits SET balance = $1 WHERE user_id = 1", 1000 + k)
        if await r.fetchval("SELECT balance FROM credits WHERE user_id = 1") != 1000 + k:
            stale += 1
    ryw_stale, ryw_wait = 0, []
    for k in range(n):
        await p.execute("UPDATE credits SET balance = $1 WHERE user_id = 1", 5000 + k)
        lsn = await p.fetchval("SELECT pg_current_wal_lsn()::text")
        ryw_wait.append(await poll(r, "SELECT pg_last_wal_replay_lsn() >= $1::text::pg_lsn", lsn))
        if await r.fetchval("SELECT balance FROM credits WHERE user_id = 1") != 5000 + k:
            ryw_stale += 1
    # a burst: 300,000 rows in one statement
    t = time.perf_counter()
    await p.execute("INSERT INTO messages (conversation_id, role, content) SELECT 2, 'user', 'burst ' || g FROM generate_series(1, 300000) g")
    burst_s = time.perf_counter() - t
    rep = await p.fetchrow("SELECT replay_lag, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS bytes_behind FROM pg_stat_replication")
    lsn = await p.fetchval("SELECT pg_current_wal_lsn()::text")
    catch = await poll(r, "SELECT pg_last_wal_replay_lsn() >= $1::text::pg_lsn", lsn, timeout=60)
    await p.close(), await r.close()
    return {"lag_ms": W.summarize(lag), "insert_alone_ms": W.summarize(ins), "stale_reads": stale, "reads": n,
            "ryw_stale_reads": ryw_stale, "ryw_wait_ms": W.summarize(ryw_wait),
            "burst": {"rows": 300000, "insert_s": round(burst_s, 3),
                      "replay_lag_ms_after": rep["replay_lag"].total_seconds() * 1000 if rep["replay_lag"] else None,
                      "bytes_behind_after": int(rep["bytes_behind"]) if rep["bytes_behind"] is not None else None,
                      "catch_up_ms": round(catch, 2)}}


async def commits(modes, n=500):
    p = await asyncpg.connect(PRIMARY)
    out = {}
    for m in modes:
        await p.execute(f"SET synchronous_commit = {m}")
        lat = []
        for k in range(n):
            t = time.perf_counter()
            await p.execute("INSERT INTO messages (conversation_id, role, content) VALUES (3, 'user', 'commit')")
            lat.append((time.perf_counter() - t) * 1000)
        out[m] = W.summarize(lat)
    await p.close()
    return out


async def make_sync(on):
    p = await asyncpg.connect(PRIMARY)
    await p.execute("ALTER SYSTEM SET synchronous_standby_names = " + ("'replica1'" if on else "''"))
    await p.execute("SELECT pg_reload_conf()")
    want = "sync" if on else "async"
    await poll(p, "SELECT sync_state = $1 FROM pg_stat_replication", want, timeout=10)
    await p.close()


async def sync_block(lab):
    rep = lab.container("pg-replica")
    p = await asyncpg.connect(PRIMARY)
    await p.execute("SET statement_timeout = 3000")
    W.docker(f"pause {rep}")
    try:
        t = time.perf_counter()
        task = asyncio.create_task(p.execute("INSERT INTO messages (conversation_id, role, content) VALUES (4, 'user', 'blocked')"))
        done, _ = await asyncio.wait({task}, timeout=10.0)
        blocked_at_10s = not done
    finally:
        t_un = time.perf_counter()   # timed from before the unpause command: the commit can return while it runs
        W.docker(f"unpause {rep}")
    unpause_cmd_ms = round((time.perf_counter() - t_un) * 1000, 1)
    err = None
    try:
        await asyncio.wait_for(task, 30)
    except Exception as e:
        err = type(e).__name__ + ": " + str(e)[:200]
    res = {"watched_s": 10.0, "blocked_after_10s": blocked_at_10s, "statement_timeout_ms": 3000,
           "returned_after_unpause_ms": round((time.perf_counter() - t_un) * 1000, 1), "unpause_command_ms": unpause_cmd_ms,
           "total_s": round(time.perf_counter() - t, 2), "error": err}
    await p.close()
    return res


async def failover(lab):
    net = "swe-world-replica_default"
    rep, prim = lab.container("pg-replica"), lab.container("pg")
    p = await asyncpg.connect(PRIMARY)
    await p.execute("DELETE FROM messages WHERE conversation_id = 5")
    for k in range(200):
        await p.execute("INSERT INTO messages (conversation_id, role, content) VALUES (5, 'user', $1)", f"before {k}")
    lsn = await p.fetchval("SELECT pg_current_wal_lsn()::text")
    r = await asyncpg.connect(REPLICA)
    await poll(r, "SELECT pg_last_wal_replay_lsn() >= $1::text::pg_lsn", lsn)
    await r.close()
    W.docker(f"network disconnect {net} {rep}")
    acked = 0
    for k in range(500):
        await p.execute("INSERT INTO messages (conversation_id, role, content) VALUES (5, 'user', $1)", f"after {k}")
        acked += 1
    on_primary = await p.fetchval("SELECT count(*) FROM messages WHERE conversation_id = 5")
    await p.close()
    W.docker(f"kill {prim}")
    W.docker(f"network connect {net} {rep}")
    r = await asyncpg.connect(REPLICA)
    t = time.perf_counter()
    await r.execute("SELECT pg_promote(wait => true)")
    promote_s = time.perf_counter() - t
    have = await r.fetchval("SELECT count(*) FROM messages WHERE conversation_id = 5")
    after = await r.fetchval("SELECT count(*) FROM messages WHERE conversation_id = 5 AND content LIKE 'after %'")
    await r.execute("INSERT INTO messages (conversation_id, role, content) VALUES (5, 'user', 'on the new primary')")
    await r.close()
    return {"replicated_before_cut": 200, "acknowledged_after_cut": acked, "rows_on_old_primary": on_primary,
            "rows_on_new_primary": have, "acknowledged_writes_lost": acked - after, "promote_s": round(promote_s, 3),
            "new_primary_accepts_writes": True}


def main():
    W.pin_client()
    reps = []
    env = None
    for rep in range(REPEATS):
        W.log("repeat", rep)
        with W.Lab("replica") as lab:
            env = env or lab.env
            r = asyncio.run(lag_and_reads())
            r["commit_async"] = asyncio.run(commits(["off", "local", "on"]))
            asyncio.run(make_sync(True))
            r["commit_sync"] = asyncio.run(commits(["off", "local", "remote_write", "on", "remote_apply"]))
            r["sync_block"] = asyncio.run(sync_block(lab))
            asyncio.run(make_sync(False))
            r["failover"] = asyncio.run(failover(lab))
            reps.append(r)
            W.log(json.dumps({"lag_p50": r["lag_ms"]["p50"], "stale": r["stale_reads"], "ryw_stale": r["ryw_stale_reads"],
                              "lost": r["failover"]["acknowledged_writes_lost"], "block": r["sync_block"]}))
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {"lag_p50_ms": pick(lambda r: r["lag_ms"]["p50"]), "lag_p99_ms": pick(lambda r: r["lag_ms"]["p99"]),
               "lag_max_ms": pick(lambda r: r["lag_ms"]["max"]), "insert_alone_p50_ms": pick(lambda r: r["insert_alone_ms"]["p50"]),
               "stale_reads": pick(lambda r: r["stale_reads"]), "ryw_stale_reads": pick(lambda r: r["ryw_stale_reads"]),
               "ryw_wait_p50_ms": pick(lambda r: r["ryw_wait_ms"]["p50"]),
               "burst_replay_lag_ms": pick(lambda r: r["burst"]["replay_lag_ms_after"]),
               "burst_catch_up_ms": pick(lambda r: r["burst"]["catch_up_ms"]),
               "failover_lost": pick(lambda r: r["failover"]["acknowledged_writes_lost"]),
               "failover_promote_s": pick(lambda r: r["failover"]["promote_s"]),
               "sync_blocked_after_10s": [r["sync_block"]["blocked_after_10s"] for r in reps],
               "sync_returned_after_unpause_ms": pick(lambda r: r["sync_block"]["returned_after_unpause_ms"])}
    for kind in ("commit_async", "commit_sync"):
        for m in reps[0][kind]:
            summary[f"{kind}_{m}_p50_ms"] = pick(lambda r: r[kind][m]["p50"])
            summary[f"{kind}_{m}_p99_ms"] = pick(lambda r: r[kind][m]["p99"])
    W.write_run("replica", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
