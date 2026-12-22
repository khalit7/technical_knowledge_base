"""Lesson 11's runs, in Docker on the CPU (no GPU used). Every fault is injected on purpose, into containers this script
starts, and every stack is taken down when its run ends.
  python l11_runs.py slow_model storm stall health drain held fresh cures work breaker_cases breaker_again rejected   (three repeats each, a fresh stack for every variant and repeat)
Writes ../runs/l11_<name>.json. Needs the course's world (../../../src/world/README.md)."""
import asyncio
import json
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("OWNER", "swe-l11")
sys.path[:0] = [HERE, os.path.join(HERE, "../../../src/world/harness")]
import httpx  # noqa: E402
import l11_load as L  # noqa: E402
import world as W  # noqa: E402

W.STACK_FILES["l11"] = ["base.yaml", "faults.yaml", os.path.join(HERE, "l11.yaml")]
W.STACK_FILES["l11c"] = ["base.yaml", "faults.yaml", os.path.join(HERE, "l11_copies.yaml")]
RUNS = os.path.join(HERE, "../runs")
REPEATS = 3


def save(name, data, lab):
    os.makedirs(RUNS, exist_ok=True)
    env = {k: v for k, v in lab.env.items() if k != "stack_env"}      # the overlay's folder is this machine's business
    m = {k: v for k, v in W.machine().items() if k in ("cpu", "logical_cpus", "mem_mib", "docker", "python", "client_cores")}
    out = {"name": name, "date": time.strftime("%Y-%m-%d"), "app_hash": W.app_hash(), "gpu": "none used", "machine": m, "stack": env, **data}
    json.dump(out, open(os.path.join(RUNS, f"l11_{name}.json"), "w"), indent=1)
    W.log("wrote", name)


def stack(name="l11", **env):
    return W.Lab(name, env={"L11_LAB": HERE, **env}, hold_lock=False)       # the lock is held around a whole run, below


def with_lock(fn):
    """One turn with the docker lock for one run; other lessons' runs go before and after it."""
    while True:
        try:
            W.lock("acquire")
            break
        except RuntimeError:
            W.log("still waiting for the docker lock")
    try:
        fn()
    finally:
        W.lock("release")


def phases(out, kind, cuts):
    return [{"from": a, "to": b, **L.table(out, kind, a, b)} for a, b in zip(cuts, cuts[1:])]


# ---------------------------------------------------------------- 1. the model turns slow for 40 s
def slow_model():
    """One app copy at its share of lesson 6's busy hour (28 sends/s, 111 reads/s). From second 10 to 50 every new model
    call waits 20 s before its first token."""
    variants = {"nothing": ("", {}), "deadline": ("model_timeout_ms=2000", {}),
                "breaker": ("model_timeout_ms=2000&model_breaker=1", {}), "cap": ("", {"send": 200})}
    cuts, dur, res = [0, 10, 50, 80], 80, {k: [] for k in variants}
    for rep in range(REPEATS):
        for name, (sq, limits) in variants.items():
            with stack() as lab:
                httpx.post(W.APP + "/lab/limits", json=limits)
                cid, n = lab.container("app"), dur + 2
                fd = subprocess.Popen(["sg", "docker", "-c", f"docker exec {cid} sh -c 'for i in $(seq 1 {n}); do ls /proc/1/fd | wc -l; sleep 1; done'"],
                                      stdout=subprocess.PIPE, text=True)
                out, _ = asyncio.run(L.run(dur, reads=111, sends=28, sq=sq, seed=10 * rep + 1,
                                           events=[(10, L.slow_model(20000)), (50, L.slow_model(0))]))
                fds = [int(x) for x in fd.communicate(timeout=60)[0].split()]
                sends = [x for x in out if x[1] == "send"]
                first = [x[4] for x in sends if x[4] and (x[0] < 10 or x[0] >= 55)]
                res[name].append({"read": phases(out, "read", cuts), "send": phases(out, "send", cuts), "open_files": fds,
                                  "open_sends": [sum(1 for x in sends if x[0] <= s < x[0] + x[3] / 1000) for s in range(dur)],
                                  "read_s": L.per_second(out, "read", dur), "send_s": L.per_second(out, "send", dur),
                                  # a send that failed within a second was refused without a call (breaker or limit)
                                  "model_calls_fault": sum(1 for x in sends if 10 <= x[0] < 50 and (x[2] == 200 or x[3] > 1000)),
                                  "healthy_first_ms": W.summarize(first), "healthy_first": first if name == "deadline" else None})
                W.log(name, rep, [p["success"] for p in res[name][-1]["read"]], [p["success"] for p in res[name][-1]["send"]], max(fds))
    pooled = [x for r in res["deadline"] for x in r.pop("healthy_first")]
    for v in res.values():
        for r in v:
            r.pop("healthy_first", None)
    save("slow_model", {"setup": {"reads_s": 111, "sends_s": 28, "fault": "20 s before the first token, seconds 10 to 50", "duration_s": dur,
                                  "read_patience_s": 10, "send_patience_s": 60, "tokens": 256}, "first_token_healthy_ms": W.summarize(pooled), "variants": res}, lab)


# ---------------------------------------------------------------- 2. a five-second fault, and what retries make of it
def storm():
    """150 reads/s that hold a database connection for 40 ms each (db_slow_ms=40; 10 connections), a 100 ms timeout per
    attempt. From second 10 to 15 Toxiproxy delays the database's answers by 40 ms. Then the fault is gone."""
    base = "db_slow_ms=40&timeout_ms=100"
    variants = {"no_retries": ("", {}, None), "retries": ("&retries=3", {}, None), "jitter": ("&retries=3&backoff_ms=100", {}, None),
                "budget": ("&retries=3&backoff_ms=100&budget=1", {}, None), "breaker": ("&retries=3&backoff_ms=100&breaker=1", {}, None),
                "cap": ("&retries=3", {"read": 15}, None), "cap_late": ("&retries=3", {}, 30)}
    cuts, dur, res = [0, 10, 15, 25, 45], 45, {k: [] for k in variants}

    async def attempts(c, s):
        async with c.get(W.APP + "/metrics") as r:
            t = await r.text()
        return {"attempts": sum(float(x.rsplit(" ", 1)[1]) for x in t.splitlines() if x.startswith("db_queries_total"))}

    def late(c):
        return L.http(c, "POST", W.APP + "/lab/limits", {"read": 15})

    with stack() as lab:                                   # capacity: the same reads, one attempt, ever more of them
        cap = []
        for rate in (200, 220, 240, 260, 300):
            out, _ = asyncio.run(L.run(12, reads=rate, rq="db_slow_ms=40", seed=5))
            cap.append({"rate": rate, **L.table(out, "read", 4, 12)})
            time.sleep(2)
        sat = W.run_closed(40, 10, query="db_slow_ms=40")
    for rep in range(REPEATS):
        for name, (q, limits, late_at) in variants.items():
            with stack() as lab:
                httpx.post(W.APP + "/lab/limits", json=limits)
                ev = [(10, lambda c: L.tox_on(c, "pg", "slow", "latency", {"latency": 40})), (15, lambda c: L.tox_off(c, "pg", "slow"))]
                if late_at:
                    ev.append((late_at, late))
                out, sm = asyncio.run(L.run(dur, reads=150, rq=base + q, events=ev, seed=10 * rep + 1, each_second=attempts))
                a = [x.get("attempts") for x in sm]
                res[name].append({"read": phases(out, "read", cuts), "last10": L.table(out, "read", 35, 45), "read_s": L.per_second(out, "read", dur),
                                  "attempts_s": [round(y - x) if x is not None and y is not None else None for x, y in zip(a, a[1:])]})
                W.log(name, rep, [p["success"] for p in res[name][-1]["read"]], res[name][-1]["attempts_s"][16:20])
    save("storm", {"setup": {"reads_s": 150, "query": base, "pool": 10, "fault": "database answers 40 ms later, seconds 10 to 15", "duration_s": dur,
                             "cap_late_s": 30}, "capacity": cap, "closed": sat, "variants": res}, lab)


# ---------------------------------------------------------------- 3. what a first-token deadline does not cover
def stall():
    """Messages with a 2 s first-token deadline; the model sends the first token of each reply and then nothing for 60 s."""
    res = []
    for rep in range(REPEATS):
        with stack() as lab:
            httpx.post("http://127.0.0.1:58090/lab/extra", json={"gap_ms": 60000})
            out, _ = asyncio.run(L.run(0.5, sends=40, sq="model_timeout_ms=2000", seed=rep + 1, send_patience=30))
            res.append({**L.table(out, "send", 0, 1), "first_token_ms": W.summarize([x[4] for x in out if x[4]])})
            W.log("stall", rep, res[-1]["codes"], res[-1]["all_ms"], res[-1]["first_token_ms"])
    save("stall", {"setup": {"deadline_ms": 2000, "client_patience_s": 30, "fault": "60 s between tokens"}, "repeats": res}, lab)


# ---------------------------------------------------------------- round 1: the facts behind the tables
def socks(cid, seconds):
    """What the app's open files are, second by second, and how many connections wait to be taken (l11_socks.py)."""
    return subprocess.Popen(["sg", "docker", "-c", f"docker exec {cid} python /srv/v3/l11_socks.py {seconds}"], stdout=subprocess.PIPE, text=True)


def rows(p):
    return [json.loads(x) for x in p.communicate(timeout=90)[0].splitlines()]


def drain():
    """slow_model's "nothing" again, with the load going on for 130 s after the fault: when does the app come back, and
    what does a message wait for? And 40 s of its "deadline", for what the open files are."""
    res, dur = [], 180
    for rep in range(REPEATS):
        with stack() as lab:
            p = socks(lab.container("app"), dur + 2)
            out, _ = asyncio.run(L.run(dur, reads=111, sends=28, seed=10 * rep + 1, events=[(10, L.slow_model(20000)), (50, L.slow_model(0))]))
            s = rows(p)
            q = lambda kind, a, b: L.table(out, kind, a, b)
            res.append({"files": [x["files"] for x in s], "queue": [x["queue"] for x in s], "clients": [x["clients"] for x in s], "model": [x["model"] for x in s],
                        "read_s": L.per_second(out, "read", dur), "send_s": L.per_second(out, "send", dur),
                        "by_10_s": [{"from": a, "read": q("read", a, a + 10)["success"], "send": q("send", a, a + 10)["success"],
                                     "send_ms": q("send", a, a + 10)["ok_ms"].get("p50"), "send_first_ms": q("send", a, a + 10)["first_ms"].get("p50"),
                                     "codes": q("send", a, a + 10)["codes"]} for a in range(0, dur, 10)]})
            json.dump(out, open(os.path.expanduser(f"~/kb_data/swe/l11/drain_raw_{rep}.json"), "w"))
            W.log("drain", rep, [(b["from"], b["read"], b["send"], b["send_ms"]) for b in res[-1]["by_10_s"]], res[-1]["queue"][::10])
    with stack() as lab:
        p = socks(lab.container("app"), 52)
        asyncio.run(L.run(50, reads=111, sends=28, sq="model_timeout_ms=2000", seed=1, events=[(10, L.slow_model(20000)), (50, L.slow_model(0))]))
        kinds = rows(p)
        W.log(kinds[5], kinds[30])
    save("drain", {"setup": {"reads_s": 111, "sends_s": 28, "fault": "20 s before the first token, seconds 10 to 50", "duration_s": dur,
                             "read_patience_s": 10, "send_patience_s": 60}, "repeats": res, "with_2s_timeout": kinds}, lab)


def held():
    """Why does the app not come back after the fault? slow_model's "nothing" with a look inside the app (its core, its
    accept loop), as it is and with the `return` that Python 3.12's accept loop lacks (l11_app.py, watch_accept)."""
    res = {"as_is": [], "return": []}
    for rep in range(REPEATS):
        for name, mode in (("as_is", "1"), ("return", "return")):
            with stack(L11_SAMPLE=mode) as lab:
                httpx.post(W.APP + "/lab/limits", json={"send": 10 ** 9, "read": 10 ** 9})       # counts them, refuses nobody
                cid = lab.container("app")
                p = socks(cid, 112)
                out, _ = asyncio.run(L.run(110, reads=111, sends=28, seed=10 * rep + 1, events=[(10, L.slow_model(20000)), (50, L.slow_model(0))]))
                s = rows(p)
                inside = [json.loads(x) for x in W.docker(f"logs {cid}").splitlines() if x.startswith('{"open"')]
                first = next(i for i, x in enumerate(inside) if x["open"].get("send"))
                res[name].append({"rep": rep, "reads": phases(out, "read", [0, 10, 50, 80, 110]), "sends": phases(out, "send", [0, 10, 50, 80, 110]),
                                  "files": s, "inside": inside[first:first + 112]})
            W.log(name, rep, [x["codes"] for x in res[name][-1]["reads"]])
            for k in range(5, 110, 15):
                W.log("   ", k, s[k], inside[first + k])
    save("held", {"cuts": [0, 10, 50, 80, 110], "variants": res}, lab)


def _slow(lab, dur, rep, fresh=False, events=(), **k):
    return asyncio.run(L.run(dur, reads=111, sends=28, seed=10 * rep + 1, fresh=fresh,
                             events=[(10, L.slow_model(20000)), (50, L.slow_model(0)), *events], **k))[0]


def fresh():
    """held again with a new connection for every read: the file limit alone (`return`), and with this Python's loop."""
    res = {"as_is": [], "return": []}
    for rep in range(REPEATS):
        for name, mode in (("return", "return"), ("as_is", "1")):
            with stack(L11_SAMPLE=mode) as lab:
                httpx.post(W.APP + "/lab/limits", json={"send": 10 ** 9, "read": 10 ** 9})
                cid = lab.container("app")
                p = socks(cid, 112)
                out = _slow(lab, 110, rep, fresh=True)
                s = rows(p)
                inside = [json.loads(x) for x in W.docker(f"logs {cid}").splitlines() if x.startswith('{"open"')]
                first = next(i for i, x in enumerate(inside) if x["open"].get("send"))
                res[name].append({"rep": rep, "reads": phases(out, "read", [0, 10, 50, 80, 110]), "sends": phases(out, "send", [0, 10, 50, 80, 110]),
                                  "read_s": L.per_second(out, "read", 110), "files": s, "inside": inside[first:first + 112]})
            W.log("fresh", name, rep, [x["codes"] for x in res[name][-1]["reads"]], [x["codes"] for x in res[name][-1]["sends"]])
            for k in range(5, 110, 15):
                W.log("   ", k, s[k], inside[first + k])
    save("fresh", {"cuts": [0, 10, 50, 80, 110], "variants": res}, lab)


def cures():
    """With a new connection for every read: does the 2 s timeout hold? And with the shared ones: does a restart at
    second 60, ten seconds after the model is well, end the failure?"""
    res = {"timeout": [], "restart": []}
    for rep in range(REPEATS):
        with stack() as lab:
            out = _slow(lab, 80, rep, fresh=True, sq="model_timeout_ms=2000")
            res["timeout"].append({"rep": rep, "reads": phases(out, "read", [0, 10, 50, 80]), "sends": phases(out, "send", [0, 10, 50, 80])})
            W.log("timeout", rep, [x["codes"] for x in res["timeout"][-1]["reads"]])
        with stack() as lab:
            cid = lab.container("app")

            async def restart(_):
                await asyncio.to_thread(W.docker, f"restart -t 0 {cid}")
            out = _slow(lab, 110, rep, events=[(60, restart)])
            cuts = [0, 10, 50, 60, 70, 80, 110]
            res["restart"].append({"rep": rep, "cuts": cuts, "reads": phases(out, "read", cuts), "sends": phases(out, "send", cuts), "read_s": L.per_second(out, "read", 110)})
            W.log("restart", rep, [x["codes"] for x in res["restart"][-1]["reads"]], res["restart"][-1]["read_s"][58:75])
    save("cures", {"variants": res}, lab)


def work():
    """What becomes of each database attempt: got no connection in time, was cut off holding one, or finished."""
    res = []
    for name, tox, q, dur in (("section3_no_retries", (0, 15), "timeout_ms=100", 15), ("section3_retries", (0, 15), "timeout_ms=100&retries=3", 15),
                              ("section4_retries", (10, 15), "db_slow_ms=40&timeout_ms=100&retries=3", 45)):
        for rep in range(REPEATS):
            with stack() as lab:
                at = 20 if dur == 45 else 3                       # count from here on, when things have settled
                async def start(c):
                    await L.http(c, "POST", W.APP + "/lab/trace")
                fault = {"latency": 30, "jitter": 30} if dur == 15 else {"latency": 40}
                ev = [(tox[0], lambda c: L.tox_on(c, "pg", "slow", "latency", fault)), (at, start)]
                if tox[1] < dur:
                    ev.append((tox[1], lambda c: L.tox_off(c, "pg", "slow")))
                out, _ = asyncio.run(L.run(dur, reads=150, rq=q, seed=rep + 1, events=ev))
                t = httpx.get(W.APP + "/lab/trace").json()
                r = {"run": name, "rep": rep, "read": L.table(out, "read", at, dur)["success"], "attempts": t["attempts"], "finished": t["ok"], "cut_with_connection": t["cut"],
                     "no_connection": t["attempts"] - t["ok"] - t["cut"], **{k: W.summarize(t[k]) for k in ("ok_held_ms", "ok_waited_ms", "cut_held_ms", "cut_waited_ms")}}
                res.append(r)
                W.log(name, rep, r)
    save("work", {"repeats": res}, lab)


def breaker_cases():
    """The course's breaker and the corrected one: a model that refuses connections from the start, and one that is slow,
    then refuses (so that a trial ends in a refused connection), then is well."""
    async def enable(c, on):
        assert await L.http(c, "POST", f"{L.TOX}/proxies/model", {"enabled": on}) == 200
    off, on = (lambda c: enable(c, False)), (lambda c: enable(c, True))
    res = []
    for which in ("world", "fixed"):
        for rep in range(REPEATS):
            for case, dur, ev in (("refused", 20, [(0, off)]),
                                  ("slow_then_refused", 50, [(5, L.slow_model(20000)), (12, off), (20, L.slow_model(0)), (20.1, on)])):
                with stack(L11_BREAKER=which) as lab:
                    credit = lambda: int(W.docker(f"exec {lab.container('pg')} psql -U app -tAc 'select sum(balance) from credits'"))
                    c0 = credit()
                    out, _ = asyncio.run(L.run(dur, sends=28, sq="model_timeout_ms=2000&model_breaker=1", seed=rep + 1, events=ev))
                    time.sleep(1)
                    m = httpx.get(W.APP + "/metrics").text
                    calls = sum(float(x.rsplit(" ", 1)[1]) for x in m.splitlines() if x.startswith("model_calls_total") and "attempt" in x)
                    r = {"breaker": which, "case": case, "rep": rep, "all": L.table(out, "send", 0, dur), "after_20": L.table(out, "send", 20.2, dur) if dur > 20 else None,
                         "last_20": L.table(out, "send", dur - 20, dur), "credits_spent": c0 - credit(), "model_calls": calls}
                    res.append(r)
                    W.log(which, case, rep, r["all"]["codes"], r["last_20"]["codes"], "spent", r["credits_spent"], "calls", calls)
    save("breaker_cases", {"setup": {"sends_s": 28, "query": "model_timeout_ms=2000&model_breaker=1"}, "repeats": res}, lab)


def rejected():
    """The model answers 400 to every request: ten messages, one after another, each with its own idempotency key. Status,
    credits, keys left behind, and whether the breaker stays closed; then the model is well and the same keys are sent again."""
    res = []
    q = "?model_timeout_ms=2000&model_breaker=1"
    for which in ("world", "fixed"):
        with stack(L11_BREAKER=which) as lab:
            sql = lambda s: int(W.docker(f"exec {lab.container('pg')} psql -U app -tAc '{s}'"))
            credit, keys = (lambda: sql("select sum(balance) from credits")), (lambda: sql("select count(*) from idempotency_keys"))
            send = lambda i: httpx.post(f"{W.APP}/v1/conversations/{10 * i + 1}/messages{q}", headers={**W.auth(i + 1), "Idempotency-Key": f"k{i}"},
                                        json={"content": "hello there"}, timeout=30)
            c0, k0 = credit(), keys()
            httpx.post("http://127.0.0.1:58090/lab/extra", json={"status": 400})
            bad = [send(i).status_code for i in range(10)]
            r = {"breaker": which, "while_400": bad, "credits_spent": c0 - credit(), "keys_left": keys() - k0}
            httpx.post("http://127.0.0.1:58090/lab/extra", json={})
            time.sleep(2.2)                                               # longer than an open breaker would stay open
            r["same_keys_again"] = [(x.status_code, "event: done" in x.text) for x in map(send, range(10))]
            res.append(r)
            W.log("rejected", r)
    save("rejected", {"repeats": res}, lab)


def breaker_again():
    """The two breaker runs of slow_model and storm with the corrected breaker (the same seeds): do their numbers move?"""
    a, b = [], []
    for rep in range(REPEATS):
        with stack():
            out, _ = asyncio.run(L.run(80, reads=111, sends=28, sq="model_timeout_ms=2000&model_breaker=1", seed=10 * rep + 1,
                                       events=[(10, L.slow_model(20000)), (50, L.slow_model(0))]))
            s = [x for x in out if x[1] == "send"]
            a.append({"read": phases(out, "read", [0, 10, 50, 80]), "send": phases(out, "send", [0, 10, 50, 80]),
                      "model_calls_fault": sum(1 for x in s if 10 <= x[0] < 50 and (x[2] == 200 or x[3] > 1000))})
            W.log("slow_model", rep, [p["codes"] for p in a[-1]["send"]], a[-1]["model_calls_fault"])
        with stack() as lab:
            ev = [(10, lambda c: L.tox_on(c, "pg", "slow", "latency", {"latency": 40})), (15, lambda c: L.tox_off(c, "pg", "slow"))]
            out, _ = asyncio.run(L.run(45, reads=150, rq="db_slow_ms=40&timeout_ms=100&retries=3&backoff_ms=100&breaker=1", events=ev, seed=10 * rep + 1))
            b.append({"read": phases(out, "read", [0, 10, 15, 25, 45]), "read_s": L.per_second(out, "read", 45)})
            W.log("storm", rep, [p["success"] for p in b[-1]["read"]])
    save("breaker_again", {"slow_model": a, "storm": b}, lab)


# ---------------------------------------------------------------- 4. a health check that asks the database
COPIES = {"app": 58080, "app2": 58081, "app3": 58082}


def health():
    """Three copies, one database. From second 10 to 40 its answers come 1.2 s late. This script plays the balancer (round
    robin, next copy when one refuses the connection) and the orchestrator (a probe every 2 s, 1 s to answer, three
    failures in a row restart the copy)."""
    res = {}
    for name, probe in (("process", "/healthz"), ("database", "/readyz")):
        res[name] = []
        for rep in range(REPEATS):
            with stack("l11c") as lab:
                ids = {s: lab.container(s) for s in COPIES}
                r = asyncio.run(_health(probe, ids, rep))
                res[name].append(r)
                W.log(name, rep, r["restarts"], [p["success"] for p in r["read"]], [p["codes"] for p in r["send"]])
    save("health", {"setup": {"copies": 3, "reads_s": 5, "sends_s": 1, "fault": "database answers 1.2 s later, seconds 10 to 40",
                              "probe": "every 2 s, 1 s timeout, 3 failures", "duration_s": 70, "patience_s": 30}, "variants": res}, lab)


async def _health(probe, ids, rep):
    import aiohttp
    dur, out, restarts, up, tasks = 70, [], [], [], []
    names, turn = list(COPIES), [0]
    rng = random.Random(rep)
    async with W._session(60) as c, W._session(5) as ctl:
        t0 = time.perf_counter() + 0.1
        now = lambda: time.perf_counter() - t0

        async def request(kind, t):
            w = rng.randint(1, 100_000)
            h, first, st = W.auth((w - 1) // 10 + 1), None, "refused by all"
            turn[0] += 1
            for k in range(3):
                url = f"http://127.0.0.1:{COPIES[names[(turn[0] + k) % 3]]}/v1/conversations/{w}/messages"
                try:
                    async with asyncio.timeout_at(asyncio.get_running_loop().time() + 30 - (now() - t)):
                        async with (c.get(url, headers=h) if kind == "read" else c.post(url, headers=h, json={"content": "hello there"})) as r:
                            body = await r.read()
                            st = r.status if kind == "read" or r.status != 200 or b"event: done" in body else "cut"
                    break
                except TimeoutError:
                    st = "gave up"
                    break
                except aiohttp.ClientConnectorError:
                    continue
                except aiohttp.ClientError:
                    st = "cut"
                    break
            out.append((round(t, 3), kind, st, round((now() - t) * 1000, 1), first))

        async def arrivals(rate, kind, seed):
            arr, t = random.Random(seed), 0.0
            while (t := t + arr.expovariate(rate)) < dur:
                await asyncio.sleep(max(0, t - now()))
                tasks.append(asyncio.create_task(request(kind, t)))

        async def orchestrate(s):
            fails = 0
            await asyncio.sleep(max(0, -now()))
            while now() < dur:
                t = now()
                try:
                    async with asyncio.timeout(1.0), ctl.get(f"http://127.0.0.1:{COPIES[s]}{probe}") as r:
                        ok = r.status == 200
                except Exception:
                    ok = False
                fails = 0 if ok else fails + 1
                if fails >= 3:
                    start = now()
                    p = await asyncio.create_subprocess_exec("sg", "docker", "-c", f"docker restart -t 5 {ids[s]}", stdout=subprocess.DEVNULL)
                    await p.wait()
                    while now() < dur + 40:                     # wait for it to start, as a start-up probe would
                        try:
                            async with asyncio.timeout(1.0), ctl.get(f"http://127.0.0.1:{COPIES[s]}/healthz") as r:
                                if r.status == 200:
                                    break
                        except Exception:
                            pass
                        await asyncio.sleep(0.25)
                    restarts.append({"copy": s, "at": round(start, 1), "up_again": round(now(), 1)})
                    fails = 0
                await asyncio.sleep(max(0, 2 - (now() - t)))

        async def fault():
            await asyncio.sleep(max(0, 10 - now()))
            await L.tox_on(ctl, "pg", "slow", "latency", {"latency": 1200})
            await asyncio.sleep(max(0, 40 - now()))
            await L.tox_off(ctl, "pg", "slow")

        await asyncio.gather(arrivals(5, "read", rep + 1), arrivals(1, "send", rep + 2), fault(), *[orchestrate(s) for s in names])
        await asyncio.gather(*tasks)
    out.sort(key=lambda x: (x[0], x[1]))
    cuts = [0, 10, 40, 70]
    down = [sum(1 for r in restarts if r["at"] <= s < r["up_again"]) for s in range(dur)]
    return {"restarts": restarts, "copies_down_s": down, "read": phases(out, "read", cuts), "send": phases(out, "send", cuts),
            "read_s": L.per_second(out, "read", dur), "send_s": L.per_second(out, "send", dur)}


if __name__ == "__main__":
    W.pin_client()
    for n in sys.argv[1:]:
        with_lock(globals()[n])
