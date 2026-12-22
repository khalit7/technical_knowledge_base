"""Lesson 7's runs: a job queue in the app's Postgres, worked by separate worker processes that call the app.

Run with the course world's venv (world README, "The harness"), from this folder:
  P=~/kb_data/swe/venv/bin/python; OWNER=swe-l7 KB_SCRATCH=~/kb_data/swe/scratch $P l7_runs.py <run> [<run> ...]
Runs (each starts the world's core stack under the docker lock, repeats 3 times, stops the stack with down -v):
  inline    one long reply (4,096 tokens) asked for inside a request, the app stopped 5 s in (a deploy); plus the
            time to enqueue a job instead (one INSERT, 1,000 times)
  claim     FOR UPDATE against SKIP LOCKED: 200 jobs, 1, 2, 4 and 8 workers, the row lock held for the whole job
            ("held") or only for the claim ("lease")
  crash     at-most-once, at-least-once and at-least-once with an idempotency key: 1,000 jobs, 4 workers, each attempt
            killed (SIGKILL, by the worker itself) with probability 5% at the point between the two steps
  lease     a lease shorter than the longest jobs, without and with a heartbeat: 300 jobs of 1 to 100 tokens, no crash
  retry     a 10 s model outage under 200 queued jobs (+5 poison jobs): retry at once, backoff, backoff with jitter
  backlog   Poisson arrivals into the queue: a burst above capacity, a slow model, a bounded queue; depth and the age
            of the oldest job sampled every 0.5 s
  appcrash  the app killed between its two transactions, then the same Idempotency-Key retried (review round 1)
  onetx     the recommended worker: calls the model itself, then ack (attempt-checked), credit and reply in one
            transaction; crashes, jobs that kill their worker every time, stalls past the lease (review round 2)
Each run writes ../runs/l7_<run>.json (small); the setup is recorded in it. Workers are processes started here and
killed only by themselves (the crash injection) or by this script at the end of a repeat.
"""
import asyncio
import json
import os
import random
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
os.environ.setdefault("OWNER", "swe-l7")
import world as W  # noqa: E402

import aiohttp  # noqa: E402
import asyncpg  # noqa: E402
import numpy as np  # noqa: E402

DSN = "postgresql://app:app@127.0.0.1:55432/app"
APP = "http://127.0.0.1:58080"
STUB = "http://127.0.0.1:58090"
OUT = os.path.normpath(os.path.join(HERE, "../runs"))
WORKER_CORES = {4, 5, 6, 7}
REPEATS = 3

SCHEMA = """
DROP TABLE IF EXISTS jobs;
CREATE TABLE jobs (
  id               bigserial PRIMARY KEY,
  conversation_id  bigint NOT NULL,
  user_id          bigint NOT NULL,
  max_tokens       integer NOT NULL,
  state            text NOT NULL DEFAULT 'queued' CHECK (state IN ('queued', 'running', 'done', 'dead')),
  attempts         integer NOT NULL DEFAULT 0,   -- tries against the limit (a requeue sets 0)
  claim_no         integer NOT NULL DEFAULT 0,   -- only grows, +1 per claim: proves who holds the job (round 3)
  run_after        timestamptz NOT NULL DEFAULT now(),
  lease_until      timestamptz,
  created_at       timestamptz NOT NULL DEFAULT now(),
  done_at          timestamptz,
  last_error       text
);
CREATE INDEX jobs_queued ON jobs (id) WHERE state IN ('queued', 'running');
"""

# The claim statements the page prints (lesson section 2): the lease form and the held form.
CLAIM_LEASE = """
UPDATE jobs SET claim_no = claim_no + 1,
       state = CASE WHEN attempts >= $2 THEN 'dead' ELSE 'running' END,
       attempts = CASE WHEN attempts >= $2 THEN attempts ELSE attempts + 1 END,
       last_error = CASE WHEN attempts >= $2 THEN 'claimed ' || attempts || ' times, never finished' ELSE last_error END,
       lease_until = now() + make_interval(secs => $1)
WHERE id = (
  SELECT id FROM jobs
  WHERE (state = 'queued' AND run_after <= now())
     OR (state = 'running' AND lease_until < now())
  ORDER BY id LIMIT 1
  FOR UPDATE {skip})
RETURNING id, conversation_id, user_id, max_tokens, attempts, claim_no, state"""
# claim_no and the last_error of the CASE were added in review round 3 (2026-12-22); only the onetx and reuse runs
# have them. The CASE (review round 2, 2026-12-21): a job whose lease ran out max_attempts times (its worker died every time) is
# sent to 'dead' instead of being claimed again. The runs before it (inline .. appcrash) used the claim without the
# CASE; none of their jobs reached it (no failure in claim, at most a few crashes per job in crash and lease, and
# on_failure dead-letters at 8 in retry), so their results stand.
CLAIM_HELD = """
SELECT id, conversation_id, user_id, max_tokens, attempts FROM jobs
WHERE state = 'queued' ORDER BY id LIMIT 1
FOR UPDATE {skip}"""
CLAIM_AMO = """
UPDATE jobs SET state = 'done', attempts = attempts + 1, done_at = now()
WHERE id = (
  SELECT id FROM jobs WHERE state = 'queued' ORDER BY id LIMIT 1
  FOR UPDATE SKIP LOCKED)
RETURNING id, conversation_id, user_id, max_tokens, attempts"""
ACK = "UPDATE jobs SET state = 'done', done_at = now(), lease_until = NULL WHERE id = $1"
# The owner check on every write a worker makes (review round 3): this worker's claim is still the latest one.
OWN = "id = $1 AND claim_no = $2 AND state = 'running'"
ACK_CHECKED = "UPDATE jobs SET state = 'done', done_at = now(), lease_until = NULL WHERE " + OWN + " RETURNING 1"
# The two earlier forms, kept for run reuse: round 2's run (attempt number and state) and the form section 2 printed
# in round 2 (attempt number only). attempts can go down (a requeue), so an old number can match again.
ACK_ATTEMPT_STATE = ("UPDATE jobs SET state = 'done', done_at = now(), lease_until = NULL "
                     "WHERE id = $1 AND attempts = $2 AND state = 'running' RETURNING 1")
ACK_ATTEMPT = "UPDATE jobs SET state = 'done', done_at = now(), lease_until = NULL WHERE id = $1 AND attempts = $2 RETURNING 1"
ACKS = {"claim": (ACK_CHECKED, "claim_no"), "attempt_state": (ACK_ATTEMPT_STATE, "attempts"),
        "attempt": (ACK_ATTEMPT, "attempts")}


async def call_model(sess, job):
    """The recommended worker's work: call the model itself (the stub), not the app."""
    async with sess.post(f"{STUB}/v1/chat/completions",
                         json={"model": "stub-qwen2.5-7b", "messages": [{"role": "user", "content": f"job {job['id']}"}],
                               "max_tokens": job["max_tokens"], "stream": False}) as r:
        body = await r.json()
        return r.status, body["choices"][0]["message"]["content"] if r.status == 200 else ""


async def worker_one_tx(cfg, conn, sess, note, rng):
    """Section 4's job-row repair: claim (lease, with the attempt limit), call the model, then ONE transaction that acks
    (only if this worker's claim is still the latest: AND attempts = $2), spends the credit and stores the reply."""
    lease, maxa = float(cfg.get("lease_s", 3)), cfg.get("max_attempts", 8)
    kill = set(cfg.get("kill_ids", []))
    if cfg.get("check", True):
        ack, field = ACKS[cfg.get("ack", "claim")]
    else:
        ack, field = ACK + " RETURNING 1", None

    def crash(where, p):
        if p and rng.random() < p:
            note(ev="crash", where=where)
            os.kill(os.getpid(), signal.SIGKILL)
    job = await conn.fetchrow(CLAIM_LEASE.format(skip="SKIP LOCKED"), lease, maxa)
    if job is None:
        return None
    if job["state"] == "dead":
        note(ev="dead_at_claim", id=job["id"], attempt=job["attempts"])
        return job
    note(ev="claim", id=job["id"], attempt=job["attempts"])
    if job["id"] in kill:
        crash("killer_job", 1.0)                  # a job that kills its worker every time (say, out of memory)
    st, text = await call_model(sess, job)
    if st != 200:
        await on_failure(conn, {**cfg, "owner_check": True}, rng, job, st)
        note(ev="fail", id=job["id"], status=st)
        return job
    crash("before_tx", cfg.get("crash_p", 0))
    if cfg.get("pause_p") and rng.random() < cfg["pause_p"]:
        note(ev="pause", id=job["id"])
        await asyncio.sleep(cfg["pause_s"])       # a stall past the lease: another worker claims the job meanwhile
    tr = conn.transaction()
    await tr.start()
    ok = await conn.fetchval(ack, job["id"]) if field is None else await conn.fetchval(ack, job["id"], job[field])
    if ok is None:
        await tr.rollback()
        note(ev="stale", id=job["id"], attempt=job["attempts"])
        return job
    await conn.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = $1", job["user_id"])
    await conn.execute("INSERT INTO messages (conversation_id, role, content, tokens) VALUES ($1, 'assistant', $2, $3)",
                       job["conversation_id"], text, job["max_tokens"])
    crash("in_tx", cfg.get("crash_p", 0))         # killed with the transaction open: Postgres rolls all three back
    await tr.commit()
    note(ev="done", id=job["id"], attempt=job["attempts"])
    return job


# ------------------------------------------------------------------ the worker (a separate process)
async def call_app(sess, job, key):
    """The job's work: ask the app for a whole reply (the app spends a credit, calls the model, stores the reply)."""
    h = dict(W.auth(job["user_id"]))
    if key:
        h["Idempotency-Key"] = f"job-{job['id']}"
    t = time.perf_counter()
    async with sess.post(f"{APP}/v1/conversations/{job['conversation_id']}/messages", headers=h,
                         json={"content": f"job {job['id']}", "max_tokens": job["max_tokens"], "stream": False}) as r:
        await r.read()
        return r.status, r.headers.get("Idempotent-Replayed") == "true", time.perf_counter() - t


async def worker(cfg):
    os.sched_setaffinity(0, WORKER_CORES)
    rng = random.Random(cfg["seed"])
    conn = await asyncpg.connect(DSN)
    sess = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120))
    mode, skip = cfg["mode"], "SKIP LOCKED" if cfg.get("skip", True) else ""
    log = open(cfg["log"], "a")
    lease = float(cfg.get("lease_s", 30))

    def note(**kw):
        log.write(json.dumps({"t": time.time(), "pid": os.getpid(), **kw}) + "\n")
        log.flush()

    def maybe_crash(where):
        if cfg.get("crash_p", 0) and rng.random() < cfg["crash_p"]:
            note(ev="crash", where=where)
            os.kill(os.getpid(), signal.SIGKILL)

    idle_since = None
    while True:
        t0 = time.perf_counter()
        if mode == "one_tx":
            job = await worker_one_tx(cfg, conn, sess, note, rng)
        elif mode == "held":
            tr = conn.transaction()
            await tr.start()
            job = await conn.fetchrow(CLAIM_HELD.format(skip=skip))
            if job is None:
                await tr.rollback()
            else:
                note(ev="claim", id=job["id"], wait=time.perf_counter() - t0)
                st, rep, dt = await call_app(sess, job, cfg.get("key"))
                await conn.execute(ACK, job["id"])
                await tr.commit()
                note(ev="done", id=job["id"], status=st, replay=rep, work=dt)
        elif mode == "amo":
            job = await conn.fetchrow(CLAIM_AMO)
            if job is not None:
                note(ev="claim", id=job["id"], wait=time.perf_counter() - t0)
                maybe_crash("after_ack")          # the job is already marked done: a crash here loses it
                st, rep, dt = await call_app(sess, job, cfg.get("key"))
                note(ev="done", id=job["id"], status=st, replay=rep, work=dt)
        else:  # lease
            job = await conn.fetchrow(CLAIM_LEASE.format(skip=skip), lease, cfg.get("max_attempts", 8))
            if job is not None and job["state"] == "dead":
                note(ev="dead_at_claim", id=job["id"])
            elif job is not None:
                note(ev="claim", id=job["id"], attempt=job["attempts"], wait=time.perf_counter() - t0)
                hb = None
                if cfg.get("heartbeat_s"):
                    async def beat(jid=job["id"], cno=job["claim_no"]):
                        c2 = await asyncpg.connect(DSN)
                        # the lease run (round 1) beat on id and state; with owner_check the beat matches the claim too
                        cond = ("WHERE id = $1 AND claim_no = $3 AND state = 'running'" if cfg.get("owner_check")
                                else "WHERE id = $1 AND state = 'running' AND $3::int IS NOT NULL")
                        try:
                            while True:
                                await asyncio.sleep(cfg["heartbeat_s"])
                                await c2.execute("UPDATE jobs SET lease_until = now() + make_interval(secs => $2) "
                                                 + cond, jid, lease, cno)
                        finally:
                            await c2.close()
                    hb = asyncio.create_task(beat())
                try:
                    st, rep, dt = await call_app(sess, job, cfg.get("key"))
                except Exception as e:
                    st, rep, dt = 599, False, 0.0
                    note(ev="error", id=job["id"], err=type(e).__name__)
                if hb:
                    hb.cancel()
                if st == 200:
                    maybe_crash("before_ack")     # the work is done, the ack is not: a crash here repeats the work
                    await conn.execute(ACK, job["id"])
                    note(ev="done", id=job["id"], status=st, replay=rep, work=dt, attempt=job["attempts"])
                else:
                    await on_failure(conn, cfg, rng, job, st)
                    note(ev="fail", id=job["id"], status=st, attempt=job["attempts"], work=dt)
        if job is None:
            if cfg.get("exit_when_empty"):
                left = await conn.fetchval("SELECT count(*) FROM jobs WHERE state IN ('queued', 'running')")
                if left == 0:
                    idle_since = idle_since or time.time()
                    if time.time() - idle_since > 1.0:
                        break
                else:
                    idle_since = None
            await asyncio.sleep(cfg.get("poll_s", 0.02))
    await sess.close()
    await conn.close()


async def on_failure(conn, cfg, rng, job, status):
    """A failed attempt: a 4xx is permanent (dead at once) except 409 (still in progress) and 429 (too many requests),
    which mean "not yet"; a 5xx or a timeout is retried after the policy's delay, at most max_attempts.
    (Until review round 1, 2026-12-21, 409 and 429 were dead at once too; no run ever received either.)"""
    pol = cfg.get("retry", "now")
    a = job["attempts"]
    # Review round 3 (2026-12-22): with cfg owner_check every write matches the worker's claim (OWN), so a worker
    # that lost its lease cannot requeue or kill a job another worker now holds. Runs before onetx/reuse matched the id.
    if cfg.get("owner_check"):
        own, args = OWN, (job["id"], job["claim_no"])
    else:
        own, args = "id = $1", (job["id"],)
    n = len(args)
    # A 409 ("still in progress") is retried like a 429 and counts as an attempt (review round 4, 2026-12-22: the
    # round-2/3 rule that gave the attempt back until a deadline was removed; no run received a 409 from a worker,
    # and the one-transaction worker of section 4 never meets one).
    if (400 <= status < 500 and status not in (409, 429)) or a >= cfg.get("max_attempts", 8):
        await conn.execute(f"UPDATE jobs SET state = 'dead', last_error = ${n + 1}, lease_until = NULL WHERE {own}",
                           *args, str(status))
        return
    base, cap = cfg.get("base_s", 0.5), cfg.get("cap_s", 10.0)
    if pol == "now":
        delay = 0.0
    elif pol == "backoff":
        delay = min(cap, base * 2 ** (a - 1))
    elif pol == "equal":  # half the backoff, plus a random half: never below half
        b = min(cap, base * 2 ** (a - 1))
        delay = b / 2 + rng.uniform(0, b / 2)
    else:  # full jitter (AWS Architecture Blog, "Exponential Backoff And Jitter", 2015)
        delay = rng.uniform(0, min(cap, base * 2 ** (a - 1)))
    await conn.execute(f"UPDATE jobs SET state = 'queued', lease_until = NULL, last_error = ${n + 1}, "
                       f"run_after = now() + make_interval(secs => ${n + 2}) WHERE {own}", *args, str(status), delay)


# ------------------------------------------------------------------ the controller
def start_worker(cfg, i, gen=0):
    c = dict(cfg, seed=cfg.get("seed0", 1) * 1000 + i * 37 + gen * 7919)
    return subprocess.Popen([sys.executable, __file__, "worker", json.dumps(c)])


def run_workers(cfg, n, timeout_s=900, restart=True):
    """Start n worker processes; restart any that dies (a crash) until the queue is empty; return (seconds, crashes)."""
    procs = {i: start_worker(cfg, i) for i in range(n)}
    gens = {i: 0 for i in range(n)}
    crashes, t0 = 0, time.perf_counter()
    while procs:
        time.sleep(0.05)
        for i, p in list(procs.items()):
            rc = p.poll()
            if rc is None:
                continue
            if rc == -signal.SIGKILL and restart:
                crashes += 1
                gens[i] += 1
                procs[i] = start_worker(cfg, i, gens[i])
            else:
                del procs[i]
        if time.perf_counter() - t0 > timeout_s:
            for p in procs.values():
                p.kill()
            raise TimeoutError("workers did not finish")
    return time.perf_counter() - t0, crashes


async def reset(n_jobs, first_user, max_tokens, poison=0, seed=1):
    """Empty the queue and enqueue n_jobs, job i for user first_user + i (its first conversation), so each job has its own
    user and conversation and its effects can be counted by the user's credits and the conversation's replies."""
    conn = await asyncpg.connect(DSN)
    await conn.execute(SCHEMA)
    rng = random.Random(seed)
    rows = []
    for i in range(n_jobs):
        uid = first_user + i
        cid = (uid - 1) * 10 + 1          # the seeded world: conversation c belongs to user (c - 1) // 10 + 1
        mt = max_tokens if isinstance(max_tokens, int) else rng.randint(*max_tokens)
        rows.append((cid, uid, mt))
    for i in range(poison):               # a job for a conversation that is not its user's: the app answers 404 every time
        uid = first_user + n_jobs + i
        rows.append(((uid - 1) * 10 + 11, uid, 8))
    await conn.executemany("INSERT INTO jobs (conversation_id, user_id, max_tokens) VALUES ($1, $2, $3)", rows)
    BASE.clear()
    BASE.update(dict(await conn.fetch("SELECT user_id, balance FROM credits WHERE user_id = ANY($1::bigint[])",
                                      [r[1] for r in rows])))
    await conn.close()
    return rows


BASE = {}   # each job's user's balance when its jobs were enqueued


async def effects(rows, t_start):
    """Per job: credits its user spent and replies stored in its conversation since the start."""
    conn = await asyncpg.connect(DSN)
    uids = [r[1] for r in rows]
    bal = dict(await conn.fetch("SELECT user_id, balance FROM credits WHERE user_id = ANY($1::bigint[])", uids))
    rep = dict(await conn.fetch("SELECT conversation_id, count(*) FROM messages WHERE role = 'assistant' "
                                "AND created_at >= to_timestamp($2) AND conversation_id = ANY($1::bigint[]) "
                                "GROUP BY conversation_id", [r[0] for r in rows], t_start))
    states = dict(await conn.fetch("SELECT state, count(*) FROM jobs GROUP BY state"))
    await conn.close()
    spent = [BASE.get(r[1], 1000) - bal[r[1]] for r in rows]
    replies = [rep.get(r[0], 0) for r in rows]
    return spent, replies, states


def read_log(path):
    out = []
    if os.path.exists(path):
        for line in open(path):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def logpath(name):
    d = os.path.join(os.environ.get("KB_SCRATCH", os.path.expanduser("~/kb_data/swe/scratch")), "l7")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".jsonl")
    if os.path.exists(p):
        os.remove(p)
    return p


def stub_mode(**kw):
    import urllib.request
    req = urllib.request.Request(STUB + "/admin/mode", data=json.dumps(kw).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=5).read())


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": W.app_hash(),
            "machine": W.machine(), **data}
    s = json.dumps(data, indent=1)
    assert len(s) < 400_000, f"{name} too big"
    open(os.path.join(OUT, f"l7_{name}.json"), "w").write(s + "\n")
    W.log("wrote", name, len(s), "bytes")


# ------------------------------------------------------------------ runs
def run_inline(lab):
    """One 4,096-token reply inside a request; the app container stopped 5 s in. Then the enqueue time."""
    import threading
    import urllib.request
    asyncio.run(reset(0, 1, 8))
    reps = []
    for r in range(REPEATS):
        uid, cid = 9001 + r, (9001 + r - 1) * 10 + 1
        out = {}

        def send():
            t = time.perf_counter()
            req = urllib.request.Request(f"{APP}/v1/conversations/{cid}/messages", method="POST",
                                         data=json.dumps({"content": "write the long report", "max_tokens": 4096,
                                                          "stream": False}).encode(),
                                         headers={**W.auth(uid), "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    out["status"] = resp.status
            except Exception as e:
                out["error"] = type(e).__name__ + ": " + str(e)[:120]
            out["seconds"] = round(time.perf_counter() - t, 2)

        th = threading.Thread(target=send)
        t0 = time.time()
        th.start()
        time.sleep(5.0)
        app = lab.container("app")
        ts = time.perf_counter()
        W.docker(f"stop -t 60 {app}")     # SIGTERM; uvicorn drains requests in flight for up to 30 s, then exits
        stop_s = time.perf_counter() - ts
        th.join(130)
        W.docker(f"start {app}")
        W.wait_until(lambda: urllib.request.urlopen(APP + "/readyz", timeout=2).status == 200, 60, 0.2, "app ready")
        BASE.clear()
        spent, replies, _ = asyncio.run(effects([(cid, uid, 0)], t0))
        reps.append({"client": out, "stop_command_s": round(stop_s, 2), "credits_spent": spent[0],
                     "replies_stored": replies[0]})
        W.log("inline", reps[-1])

    async def enqueue_times():
        conn = await asyncpg.connect(DSN)
        await conn.execute(SCHEMA)
        ts = []
        for i in range(1100):
            t = time.perf_counter()
            await conn.fetchval("INSERT INTO jobs (conversation_id, user_id, max_tokens) VALUES ($1, $2, 4096) "
                                "RETURNING id", 1, 1)
            ts.append((time.perf_counter() - t) * 1000)
        await conn.close()
        return W.summarize(ts[100:])
    enq = [asyncio.run(enqueue_times()) for _ in range(REPEATS)]
    return {"long_reply": reps, "enqueue_ms": enq,
            "enqueue_p50_ms": W.med_spread([e["p50"] for e in enq]),
            "enqueue_p99_ms": W.med_spread([e["p99"] for e in enq]),
            "setup": "one message with max_tokens 4096 and stream=false (the stub: 35.1 ms + 4,095 x 9.73 ms = 39.9 s); "
                     "5 s after it was sent, docker stop -t 60 on the app container (SIGTERM; uvicorn's "
                     "--timeout-graceful-shutdown 30). Enqueue: 1,100 single-row INSERTs from one asyncpg connection on "
                     "the host, the first 100 dropped, synchronous_commit on (the default)."}


def run_claim(lab):
    res = []
    for mode in ("held", "lease"):
        for skip in (False, True):
            for n in (1, 2, 4, 8):
                for r in range(REPEATS):
                    first = 1 + 200 * len(res)
                    rows = asyncio.run(reset(200, first, 8))
                    lp = logpath(f"claim_{mode}_{skip}_{n}_{r}")
                    t_s = time.time()
                    secs, _ = run_workers({"mode": mode, "skip": skip, "exit_when_empty": True, "log": lp,
                                           "lease_s": 30, "seed0": r + 1}, n)
                    spent, replies, states = asyncio.run(effects(rows, t_s))
                    ev = read_log(lp)
                    work = [e["work"] for e in ev if e.get("ev") == "done"]
                    waits = [e["wait"] * 1000 for e in ev if e.get("ev") == "claim"]
                    t_first = min(e["t"] - e["wait"] for e in ev if e.get("ev") == "claim")
                    t_last = max(e["t"] for e in ev if e.get("ev") == "done")
                    res.append({"mode": mode, "skip_locked": skip, "workers": n, "repeat": r,
                                "seconds_with_start_and_exit": round(secs, 3), "seconds": round(t_last - t_first, 3),
                                "jobs_per_s": round(200 / (t_last - t_first), 2),
                                "work_s": W.summarize(work), "claim_wait_ms": W.summarize(waits),
                                "spent_total": sum(spent), "replies_total": sum(replies), "states": states})
                    W.log("claim", mode, skip, n, r, res[-1]["jobs_per_s"], "jobs/s", "wait p50",
                          res[-1]["claim_wait_ms"].get("p50"))
    summ = {}
    for mode in ("held", "lease"):
        for skip in (False, True):
            for n in (1, 2, 4, 8):
                xs = [x["jobs_per_s"] for x in res if x["mode"] == mode and x["skip_locked"] == skip and x["workers"] == n]
                summ[f"{mode}.{'skip' if skip else 'wait'}.{n}"] = W.med_spread(xs)
    return {"runs": res, "jobs_per_s": summ,
            "setup": "200 jobs, each a whole reply of 8 tokens from the app (POST message, stream=false; the stub: "
                     "35.1 ms + 7 x 9.73 ms = 103 ms, plus the app's two transactions); 1, 2, 4 or 8 worker processes on "
                     "host cores 4 to 7, one asyncpg connection each; 'held': the claimed row stays locked in an open "
                     "transaction until the job is done; 'lease': a short claim transaction marks the row running with a "
                     "lease. Throughput = 200 / (time from the first claim to the last job done, from the workers' logs)."}


def run_crash(lab):
    res = []
    variants = [("at_most_once", {"mode": "amo"}), ("at_least_once", {"mode": "lease", "key": False}),
                ("with_key", {"mode": "lease", "key": True})]
    k = 0
    for name, v in variants:
        for r in range(REPEATS):
            first = 1 + 1000 * k
            k += 1
            rows = asyncio.run(reset(1000, first, 8))
            lp = logpath(f"crash_{name}_{r}")
            t_s = time.time()
            secs, crashes = run_workers({**v, "exit_when_empty": True, "log": lp, "lease_s": 3, "crash_p": 0.05,
                                         "seed0": 11 + r}, 4)
            spent, replies, states = asyncio.run(effects(rows, t_s))
            ev = read_log(lp)
            res.append({"variant": name, "repeat": r, "seconds": round(secs, 2), "crashes": crashes,
                        "lost": sum(1 for s in spent if s == 0), "duplicated_jobs": sum(1 for s in spent if s > 1),
                        "extra_charges": sum(max(0, s - 1) for s in spent), "credits_spent": sum(spent),
                        "replies_stored": sum(replies), "extra_replies": sum(max(0, x - 1) for x in replies),
                        "replayed": sum(1 for e in ev if e.get("ev") == "done" and e.get("replay")),
                        "states": states})
            W.log("crash", res[-1])
    summ = {}
    for name, _ in variants:
        for f in ("lost", "extra_charges", "credits_spent", "replies_stored", "crashes", "replayed", "seconds"):
            summ[f"{name}.{f}"] = W.med_spread([x[f] for x in res if x["variant"] == name])
    return {"runs": res, "summary": summ,
            "setup": "1,000 jobs, each for its own user and conversation, each a whole reply of 8 tokens from the app; 4 "
                     "worker processes; on every attempt the worker kills itself (SIGKILL) with probability 0.05 at the "
                     "point between its two steps: after the ack and before the work (at most once), after the work "
                     "and before the ack (at least once, with and without an Idempotency-Key); a dead worker is "
                     "replaced at once; lease 3 s. Effects counted in Postgres: credits spent by each job's user, "
                     "replies stored in its conversation."}


def run_lease(lab):
    res = []
    k = 0
    for name, hb in (("no_heartbeat", None), ("heartbeat", 0.15)):
        for r in range(REPEATS):
            first = 1 + 300 * k
            k += 1
            rows = asyncio.run(reset(300, first, (1, 100), seed=r + 1))
            lp = logpath(f"lease_{name}_{r}")
            t_s = time.time()
            secs, _ = run_workers({"mode": "lease", "exit_when_empty": True, "log": lp, "lease_s": 0.5,
                                   "heartbeat_s": hb, "seed0": 21 + r}, 4)
            spent, replies, states = asyncio.run(effects(rows, t_s))
            ev = read_log(lp)
            work = [e["work"] for e in ev if e.get("ev") == "done"]
            long_jobs = sum(1 for row in rows if 0.0351 + (row[2] - 1) * 0.00973 > 0.5)
            res.append({"variant": name, "repeat": r, "seconds": round(secs, 2), "jobs_longer_than_lease": long_jobs,
                        "duplicated_jobs": sum(1 for s in spent if s > 1),
                        "extra_charges": sum(max(0, s - 1) for s in spent), "lost": sum(1 for s in spent if s == 0),
                        "work_s": W.summarize(work), "states": states})
            W.log("lease", res[-1])
    summ = {}
    for name in ("no_heartbeat", "heartbeat"):
        for f in ("duplicated_jobs", "extra_charges", "jobs_longer_than_lease", "lost"):
            summ[f"{name}.{f}"] = W.med_spread([x[f] for x in res if x["variant"] == name])
    return {"runs": res, "summary": summ,
            "setup": "300 jobs of 1 to 100 tokens (uniform, seeded: 35 ms to 1.0 s of model time), 4 workers, lease "
                     "0.5 s, no crash, no Idempotency-Key; with a heartbeat the worker extends the lease by 0.5 s every "
                     "0.15 s while the job runs."}


def run_retry(lab):
    res = []
    k = 0
    # L7_POL=a,b reruns only those policies and keeps the others from the last saved file (review round 1 added "equal")
    only = [x for x in os.environ.get("L7_POL", "").split(",") if x]
    if only:
        old = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "l7_retry.json")))
        res = [x for x in old["runs"] if x["policy"] not in only]
        k = 3 * len({x["policy"] for x in res})
    for pol in ("now", "backoff", "jitter", "equal"):
        if only and pol not in only:
            continue
        for r in range(REPEATS):
            first = 1 + 210 * k
            k += 1
            rows = asyncio.run(reset(200, first, 8, poison=5))
            lp = logpath(f"retry_{pol}_{r}")
            stub_mode(mode="fail", fail_rate=1.0)
            t_s = time.time()
            cfg = {"mode": "lease", "exit_when_empty": True, "log": lp, "lease_s": 30, "retry": pol,
                   "max_attempts": 8, "base_s": 0.5, "cap_s": 10.0, "seed0": 31 + r, "key": True}
            procs = {i: start_worker(cfg, i) for i in range(4)}
            time.sleep(10.0)
            stub_mode(mode="normal")
            t_heal = time.time()
            for p in procs.values():
                p.wait(timeout=300)
            secs = time.time() - t_s
            spent, replies, states = asyncio.run(effects(rows, t_s))
            ev = read_log(lp)
            att = [e for e in ev if e.get("ev") in ("done", "fail")]
            during = sum(1 for e in att if e["t"] < t_heal)
            per = np.histogram([e["t"] - t_s for e in att], bins=np.arange(0, max(40, secs) + 0.5, 0.5))[0].tolist()
            res.append({"policy": pol, "repeat": r, "seconds": round(secs, 2), "attempts": len(att),
                        "attempts_during_outage": during, "dead": states.get("dead", 0), "done": states.get("done", 0),
                        "dead_poison": sum(1 for e in ev if e.get("ev") == "fail" and e.get("status") == 404),
                        "last_done_after_heal_s": round(max([e["t"] for e in ev if e.get("ev") == "done"] or [t_heal]) - t_heal, 2),
                        "attempts_per_half_s": per, "credits_spent": sum(spent)})
            W.log("retry", {k2: v for k2, v in res[-1].items() if k2 != "attempts_per_half_s"})
    summ = {}
    for pol in sorted({x["policy"] for x in res}):
        for f in ("attempts", "attempts_during_outage", "dead", "done", "last_done_after_heal_s", "credits_spent"):
            summ[f"{pol}.{f}"] = W.med_spread([x[f] for x in res if x["policy"] == pol])
    return {"runs": res, "summary": summ,
            "setup": "200 jobs (8 tokens each) plus 5 poison jobs (a conversation that is not the job's user's: the app "
                     "answers 404), 4 workers; the model stub fails every request (mode fail; the app answers 503 and "
                     "refunds) for the first 10 s, then recovers. A 4xx is dead at once; a 5xx is retried, at most 8 "
                     "attempts: 'now' at once, 'backoff' after min(10 s, 0.5 s x 2^(attempt-1)), 'jitter' after a "
                     "uniform random time between 0 and that (full jitter), 'equal' after half of that plus a uniform random half (added 2026-12-21). Every request carries the job's "
                     "Idempotency-Key."}


async def enqueuer(plan, bound, stop_at, seed, log):
    """Poisson arrivals at the planned rates: plan = [(t_from, rate), ...]; a bounded queue refuses above bound."""
    rng = random.Random(seed)
    conn = await asyncpg.connect(DSN)
    t0 = time.perf_counter()
    t, sent, refused = 0.0, 0, 0
    while True:
        rate = [r for (a, r) in plan if a <= t][-1]
        t += rng.expovariate(rate)
        if t >= stop_at:
            break
        d = t0 + t - time.perf_counter()
        if d > 0:
            await asyncio.sleep(d)
        if bound:
            depth = await conn.fetchval("SELECT count(*) FROM jobs WHERE state = 'queued'")
            if depth >= bound:
                refused += 1
                log.append((round(t, 3), "refused"))
                continue
        uid = rng.randint(1, 10_000)
        await conn.execute("INSERT INTO jobs (conversation_id, user_id, max_tokens) VALUES ($1, $2, 8)",
                           (uid - 1) * 10 + 1, uid)
        sent += 1
    await conn.close()
    return sent, refused


async def monitor(stop_at, every, samples):
    conn = await asyncpg.connect(DSN)
    t0 = time.perf_counter()
    k = 0
    while True:
        due = t0 + k * every
        d = due - time.perf_counter()
        if d > 0:
            await asyncio.sleep(d)
        if k * every > stop_at:
            break
        row = await conn.fetchrow(
            "SELECT count(*) FILTER (WHERE state = 'queued') AS depth, "
            "count(*) FILTER (WHERE state = 'running') AS running, "
            "count(*) FILTER (WHERE state = 'done') AS done, "
            "coalesce(extract(epoch FROM now() - min(created_at) FILTER (WHERE state = 'queued')), 0) AS oldest "
            "FROM jobs")
        samples.append([round(k * every, 2), row["depth"], row["running"], row["done"], round(float(row["oldest"]), 2)])
        k += 1
    await conn.close()


def run_backlog(lab):
    scen = {
        "burst": {"plan": [(0, 25), (30, 50), (60, 25)], "bound": None, "slow": None},
        "slow_model": {"plan": [(0, 25)], "bound": None, "slow": (30, 50)},
        "bounded": {"plan": [(0, 25), (30, 50), (60, 25)], "bound": 150, "slow": None},
    }
    dur = 120
    res = []
    # L7_SCEN=a,b reruns only those scenarios and keeps the others from the last saved file
    only = [x for x in os.environ.get("L7_SCEN", "").split(",") if x]
    if only:
        old = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "l7_backlog.json")))
        res = [x for x in old["runs"] if x["scenario"] not in only]
    for name, sc in scen.items():
        if only and name not in only:
            continue
        for r in range(REPEATS):
            asyncio.run(reset(0, 1, 8))
            lp = logpath(f"backlog_{name}_{r}")
            # no Idempotency-Key here: each repeat's enqueuer draws the same users in every scenario, so the key
            # job-<id> would replay the earlier scenario's answer instead of doing the work (the first run of
            # 2026-12-21 did that for slow_model and bounded, which were rerun without a key)
            cfg = {"mode": "lease", "exit_when_empty": False, "log": lp, "lease_s": 60, "seed0": 41 + r, "key": False,
                   "poll_s": 0.02}
            procs = [start_worker(cfg, i) for i in range(4)]
            samples, refl = [], []

            async def main():
                tasks = [asyncio.create_task(enqueuer(sc["plan"], sc["bound"], dur, r + 1, refl)),
                         asyncio.create_task(monitor(dur + 10, 0.5, samples))]
                if sc["slow"]:
                    a, b = sc["slow"]
                    await asyncio.sleep(a)
                    stub_mode(mode="slow", slow_factor=10.0)
                    await asyncio.sleep(b - a)
                    stub_mode(mode="normal")
                return await asyncio.gather(*tasks)
            (sent, refused), _ = asyncio.run(main())
            for p in procs:
                p.send_signal(signal.SIGTERM)
            for p in procs:
                try:
                    p.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    p.kill()
            ev = read_log(lp)
            dn = [e for e in ev if e.get("ev") == "done"]
            res.append({"scenario": name, "repeat": r, "sent": sent, "refused": refused, "samples": samples,
                        "done": len(dn), "refused_times": [x[0] for x in refl][:2000]})
            W.log("backlog", name, r, "sent", sent, "refused", refused, "max depth", max(s[1] for s in samples),
                  "max age", max(s[4] for s in samples))
    return {"runs": res, "duration_s": dur,
            "setup": "Jobs (8 tokens each, about 0.11 s) enqueued at random (Poisson) times; 4 workers; the queue "
                     "sampled every 0.5 s (queued, running, done, and the age of the oldest queued job). burst: 25 "
                     "jobs/s, then 50/s from 30 to 60 s, then 25/s; slow_model: 25/s throughout, the model stub 10 "
                     "times slower from 30 to 50 s; bounded: as burst, but the producer refuses a job while 150 are "
                     "queued. Arrivals stop at 120 s; sampling at 130 s."}


def run_appcrash(lab):
    """The app killed between its two transactions (key and credit in, response not yet saved), then the job retried
    with the same Idempotency-Key: what does the repeat get, and what did the user pay? (review round 1, 2026-12-21)"""
    import threading
    import urllib.request
    import urllib.error
    asyncio.run(reset(0, 1, 8))
    reps = []

    def post(uid, cid, key, max_tokens, timeout=60):
        req = urllib.request.Request(f"{APP}/v1/conversations/{cid}/messages", method="POST",
                                     data=json.dumps({"content": "job", "max_tokens": max_tokens,
                                                      "stream": False}).encode(),
                                     headers={**W.auth(uid), "Content-Type": "application/json", "Idempotency-Key": key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return {"status": resp.status, "replayed": resp.headers.get("Idempotent-Replayed")}
        except urllib.error.HTTPError as e:
            return {"status": e.code, "body": e.read().decode()[:120]}
        except Exception as e:
            return {"error": type(e).__name__}

    for r in range(REPEATS):
        uid = 9101 + r
        cid = (uid - 1) * 10 + 1
        key = f"job-appcrash-{r}"
        first = {}
        t0 = time.time()
        th = threading.Thread(target=lambda: first.update(post(uid, cid, key, 512)))
        th.start()
        time.sleep(1.5)                      # 512 tokens take about 5 s: the first transaction is done, the reply is not
        app = lab.container("app")
        W.docker(f"kill {app}")             # SIGKILL: no drain, no refund, no cleanup
        th.join(30)
        W.docker(f"start {app}")
        W.wait_until(lambda: urllib.request.urlopen(APP + "/readyz", timeout=2).status == 200, 60, 0.2, "app ready")
        retry1 = post(uid, cid, key, 512)
        time.sleep(10)
        retry2 = post(uid, cid, key, 512)

        async def key_row():
            conn = await asyncpg.connect(DSN)
            row = await conn.fetchrow("SELECT response IS NULL AS no_response FROM idempotency_keys "
                                      "WHERE user_id = $1 AND key = $2", uid, key)
            await conn.close()
            return None if row is None else row["no_response"]
        BASE.clear()
        spent, replies, _ = asyncio.run(effects([(cid, uid, 0)], t0))
        reps.append({"first": first, "retry_after_restart": retry1, "retry_10s_later": retry2,
                     "key_row_without_response": asyncio.run(key_row()), "credits_spent": spent[0],
                     "replies_stored": replies[0]})
        W.log("appcrash", reps[-1])
    return {"runs": reps,
            "setup": "a message of 512 tokens (about 5 s) with an Idempotency-Key; 1.5 s in, docker kill on the app "
                     "container (SIGKILL); the app restarted; the same request retried at once and again 10 s later. "
                     "Effects read from Postgres."}


def run_onetx(lab):
    """Section 4's job-row repair, run (review round 2, 2026-12-21): the worker calls the model itself and writes the
    ack, the credit and the reply in one transaction that matches the attempt. Three variants:
      crash      1,000 jobs, 4 workers, lease 3 s; each attempt killed with probability 5% after the model call and
                 before the transaction, and 5% inside it before COMMIT; plus 2 jobs that kill their worker every time
      pause      300 jobs, lease 0.5 s, no crash; 10% of attempts stall 1.0 s after the model call (past the lease)
      pause_nochk  the same, with the ack matching only the id (no attempt check)"""
    res = []
    variants = [("crash", {"crash_p": 0.05, "lease_s": 3}, 1000, 2),
                ("pause", {"pause_p": 0.1, "pause_s": 1.0, "lease_s": 0.5}, 300, 0),
                ("pause_nochk", {"pause_p": 0.1, "pause_s": 1.0, "lease_s": 0.5, "check": False}, 300, 0)]
    k = 0
    for name, v, n, killers in variants:
        for r in range(REPEATS):
            first = 1 + 1000 * k
            k += 1
            rows = asyncio.run(reset(n + killers, first, 8))
            lp = logpath(f"onetx_{name}_{r}")
            t_s = time.time()
            cfg = {"mode": "one_tx", "exit_when_empty": True, "log": lp, "max_attempts": 8, "seed0": 41 + r,
                   "kill_ids": list(range(n + 1, n + killers + 1)), **v}
            secs, crashes = run_workers(cfg, 4)
            spent, replies, states = asyncio.run(effects(rows[:n], t_s))
            ev = read_log(lp)

            async def killer_rows():
                conn = await asyncpg.connect(DSN)
                x = [dict(x) for x in await conn.fetch("SELECT id, state, attempts FROM jobs WHERE id > $1 ORDER BY id", n)]
                await conn.close()
                return x
            res.append({"variant": name, "repeat": r, "seconds": round(secs, 2), "crashes": crashes,
                        "crash_where": {w: sum(1 for e in ev if e.get("ev") == "crash" and e.get("where") == w)
                                        for w in ("before_tx", "in_tx", "killer_job")},
                        "pauses": sum(1 for e in ev if e.get("ev") == "pause"),
                        "stale_rejected": sum(1 for e in ev if e.get("ev") == "stale"),
                        "lost": sum(1 for s in spent if s == 0), "extra_charges": sum(max(0, s - 1) for s in spent),
                        "credits_spent": sum(spent), "replies_stored": sum(replies),
                        "extra_replies": sum(max(0, x - 1) for x in replies),
                        "killer_jobs": asyncio.run(killer_rows()), "states": states})
            W.log("onetx", res[-1])
    summ = {}
    for name, *_ in variants:
        for f in ("crashes", "pauses", "stale_rejected", "lost", "extra_charges", "credits_spent", "replies_stored"):
            summ[f"{name}.{f}"] = W.med_spread([x[f] for x in res if x["variant"] == name])
    return {"runs": res, "summary": summ, "ack_sql": ACK_CHECKED,
            "setup": "the worker calls the model stub itself (8 tokens, about 103 ms), then in ONE transaction: the ack "
                     "matching the claimed attempt (rolled back if no row matches), the credit spent, the reply stored. "
                     "crash: 1,000 jobs, 4 workers, lease 3 s, SIGKILL with p 0.05 before the transaction and p 0.05 "
                     "inside it before COMMIT, plus 2 jobs whose worker kills itself on every claim (attempt limit 8, "
                     "checked at the claim); pause: 300 jobs, lease 0.5 s, 10% of attempts stall 1.0 s before the "
                     "transaction; pause_nochk: the same with an ack on the id only."}


def run_reuse(lab):
    """Review round 3 (2026-12-22): can a worker that lost its lease still charge, once the attempt number has gone
    back down? Scripted, one job at a time: worker A claims (lease 0.3 s) and calls the model, then stalls; B claims
    the job after the lease ran out and gets a 503, its 2nd attempt of 2 (max_attempts 2 here), so the job goes dead;
    an operator requeues it (attempts back to 0); C claims it (attempt 1 again) and runs it. A's stalled final
    transaction lands either after C committed ("after") or while C waits on the model ("during"). Three acks:
    attempt (section 2's printed form in round 2), attempt_state (round 2's run), claim (claim_no, round 3)."""
    res = []
    k = 0
    for ack_name in ("attempt", "attempt_state", "claim"):
        for order in ("after", "during"):
            for r in range(REPEATS):
                k += 1
                first = 1 + 20 * k
                charges, commits = [], []
                for j in range(5):
                    rows = asyncio.run(reset(1, first + j, 8))

                    async def trial():
                        conn = await asyncpg.connect(DSN)
                        sess = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))
                        cfg = {"ack": ack_name, "max_attempts": 2}
                        who = []

                        async def final_tx(job, text, name):
                            ack, field = ACKS[ack_name]
                            c = await asyncpg.connect(DSN)
                            try:
                                async with c.transaction():
                                    ok = await c.fetchval(ack, job["id"], job[field])
                                    if ok is None:
                                        raise LookupError
                                    await c.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = $1",
                                                    job["user_id"])
                                    await c.execute("INSERT INTO messages (conversation_id, role, content, tokens) "
                                                    "VALUES ($1, 'assistant', $2, $3)", job["conversation_id"], text,
                                                    job["max_tokens"])
                                who.append(name)
                            except LookupError:
                                pass
                            finally:
                                await c.close()
                        claim = CLAIM_LEASE.format(skip="SKIP LOCKED")
                        a = await conn.fetchrow(claim, 0.3, 2)                   # A: attempt 1, claim 1
                        _, ta = await call_model(sess, a)
                        await asyncio.sleep(0.4)                                 # A stalls; its lease runs out
                        b = await conn.fetchrow(claim, 0.3, 2)                   # B: attempt 2, claim 2
                        await on_failure(conn, {**cfg, "owner_check": True}, random.Random(1), b, 503)  # 2 of 2: dead
                        await conn.execute("UPDATE jobs SET state = 'queued', attempts = 0, run_after = now() "
                                           "WHERE id = $1 AND state = 'dead'", b["id"])  # an operator requeues it
                        c = await conn.fetchrow(claim, 30, 2)                    # C: attempt 1 again, claim 3
                        if order == "during":
                            mc = asyncio.create_task(call_model(sess, c))
                            await asyncio.sleep(0.02)
                            await final_tx(a, ta, "A")                           # A lands while C waits on the model
                            _, tc = await mc
                            await final_tx(c, tc, "C")
                        else:
                            _, tc = await call_model(sess, c)
                            await final_tx(c, tc, "C")
                            await final_tx(a, ta, "A")                           # A lands after C committed
                        await sess.close()
                        await conn.close()
                        return who, (a["attempts"], a["claim_no"], c["attempts"], c["claim_no"])
                    t_s = time.time() - 1
                    who, nums = asyncio.run(trial())
                    spent, replies, states = asyncio.run(effects(rows, t_s))
                    charges.append(spent[0])
                    commits.append("+".join(who) or "none")
                res.append({"ack": ack_name, "order": order, "repeat": r, "charges_per_job": charges,
                            "committed": commits, "numbers_A_C": list(nums)})
                W.log("reuse", res[-1])
    summ = {f"{a}.{o}": {"jobs": sum(len(x["charges_per_job"]) for x in res if x["ack"] == a and x["order"] == o),
                         "charged_twice": sum(1 for x in res if x["ack"] == a and x["order"] == o
                                              for c in x["charges_per_job"] if c > 1),
                         "committed_by_stale_A": sum(1 for x in res if x["ack"] == a and x["order"] == o
                                                     for c in x["committed"] if "A" in c)}
            for a in ("attempt", "attempt_state", "claim") for o in ("after", "during")}
    return {"runs": res, "summary": summ, "acks": {k: v[0] for k, v in ACKS.items()},
            "setup": run_reuse.__doc__.strip()}


RUNS = {"reuse": run_reuse, "onetx": run_onetx, "appcrash": run_appcrash, "inline": run_inline, "claim": run_claim, "crash": run_crash, "lease": run_lease, "retry": run_retry,
        "backlog": run_backlog}

if __name__ == "__main__":
    if sys.argv[1] == "worker":
        cfg = json.loads(sys.argv[2])
        signal.signal(signal.SIGTERM, lambda *a: os._exit(0))
        asyncio.run(worker(cfg))
        sys.exit(0)
    os.sched_setaffinity(0, W.CLIENT_CORES)
    names = sys.argv[1:] or list(RUNS)
    with W.Lab("core") as lab:
        for n in names:
            W.log("run", n)
            data = RUNS[n](lab)
            data["containers"] = lab.env.get("containers")
            data["claim_sql"] = {"lease": CLAIM_LEASE.strip(), "held": CLAIM_HELD.strip(), "at_most_once": CLAIM_AMO.strip()}
            save(n, data)
