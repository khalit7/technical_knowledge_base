"""Lesson 6's own runs on the app (the course world's harness, src/world/harness/world.py; rules in the world README).

  prof   the core stack plus src/lab6/prof.yaml (py-spy 0.4.1 mounted into the app container, CAP_SYS_PTRACE).
         (1) the app's default read path saturated by a closed loop of 8 users (the generator, cores 2 and 3) for
         20 s; py-spy samples the app process 200 times a second for 12 s (--nonblocking: the app is not paused to
         read its stack) and writes the collapsed stacks; throughput measured in the same run with and without
         py-spy attached. (2) the same with every read waiting 20 ms in the database (db_slow_ms=20), 100 reads a
         second open loop: once on-CPU only, once with --idle (idle threads included). Three repeats of (1).
  co     the core stack, every read given 4 ms of busy Python (burn_ms=4: lesson 5's knee setup, capacity about
         228 reads a second), 100 reads a second for 60 s after 3 s of warm-up. Four times in each window (at 7.5,
         22.5, 37.5 and 52.5 s) one extra read with burn_ms=1500 holds the app's only event loop for 1.5 s: a stall,
         as a blocking call or a garbage-collection pause would make. Four ways of sending the same 100 reads a second:
           closed  the generator as 10 users, each due to send every 0.1 s (staggered); a user sends when its read is
                   due or, if its last answer came back late, at once; latency timed from the SEND (what the tool
                   reports) and from the moment the read was DUE (the corrected reading)
           open    the world's generator (Poisson arrivals at 100 a second, latency from the scheduled arrival)
           k6vus   k6 1.3.0, constant-vus: 10 paced users (src/lab6/k6/paced.js), latency from the send
           k6rate  k6 1.3.0, constant-arrival-rate 100 a second (src/lab6/k6/open.js), latency from the send
         Three repeats. The stall reads are sent by a separate client and left out of every statistic.
  step   the core stack, burn_ms=4: capacity from a saturated closed loop (k6, 8 users, 15 s), then a k6 step test:
         constant-arrival-rate at 30, 50, 70, 80, 90, 95, 100 and 110% of it, 30 s a step; k6's own p50 and p99 per
         step (from the send), its achieved rate, its dropped iterations and the largest number of users it needed.
         Three repeats.
  lb     src/lab6/lb.yaml: four copies of the app, the generator choosing a copy for every read (a client-side
         balancer, counting its own reads in flight per copy). Four policies: random, round robin, two choices
         (two copies at random, the one with fewer in flight; ties at random) and least outstanding (the copy with
         the fewest in flight; ties at random). Three kinds of work, each with the same arrival times and the same
         work per read for every policy (one seed per repeat):
           same    every read burn_ms=4, Poisson at 90% of the four copies' measured capacity
           mixed   90% of reads burn_ms=2, 10% burn_ms=22 (mean 4 ms, coefficient of variation 1.5), at 90%
           slow    every read burn_ms=4, except that copy 1 is three times slower (burn_ms=12 on that copy), at 70% of
                   the four normal copies' capacity
         30 s a point after 3 s of warm-up; latency from the scheduled arrival; send lag recorded; every 20 ms, the reads
         in flight at each copy (the first 10 s kept for the first repeat, for the figure). Three repeats.
Output: src/runs/l6_<run>.json (small), raw samples and profiles in ~/kb_data/swe/l6/. One run at a time under the
docker lock (owner swe-l6):  KB_SCRATCH=~/kb_data/swe/scratch python src/lab6/l6_runs.py prof co step lb"""
import asyncio
import csv
import collections, json
import os
import random
import subprocess
import sys
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(PAGE_SRC, "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
os.environ.setdefault("OWNER", "swe-l6")
os.environ.setdefault("KB_SCRATCH", os.path.expanduser("~/kb_data/swe/scratch"))
import world as W  # noqa: E402

OUT = os.path.join(PAGE_SRC, "runs")
BIG = os.path.expanduser("~/kb_data/swe/l6")
PYSPY = os.path.join(BIG, "tools", "pyspy-venv", "bin", "py-spy")
W.STACK_FILES["l6prof"] = ["base.yaml", os.path.join(HERE, "prof.yaml")]
W.STACK_FILES["l6lb"] = [os.path.join(HERE, "lb.yaml")]
COPIES = [f"http://127.0.0.1:{p}" for p in (58181, 58182, 58183, 58184)]
REPEATS = 3


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": W.app_hash(),
            "machine": W.machine(), **data}
    s = json.dumps(data, indent=1).replace(os.path.expanduser("~"), "~")   # no home path in committed files
    assert len(s) < 500_000, (name, len(s))
    open(os.path.join(OUT, f"l6_{name}.json"), "w").write(s + "\n")
    W.log("wrote", name, len(s), "bytes")


def k6run(lab, script, env, tag, csv_out=False):
    """k6 1.3.0 on the stack's network (the stack's k6 service: cores 4 and 5), with this lesson's scripts mounted.
    Returns (summary dict, csv path or None)."""
    out_host = os.path.join(os.environ["KB_SCRATCH"], "k6")
    os.makedirs(out_host, exist_ok=True)
    os.chmod(out_host, 0o777)
    envs = " ".join(f"-e {k}={v}" for k, v in env.items())
    extra = f"--out csv=/out/{tag}.csv" if csv_out else ""
    lab.compose(f"run --rm -e K6_CSV_TIME_FORMAT=unix_milli -v {os.path.join(HERE, 'k6')}:/l6:ro -v {out_host}:/out k6 run -q "
                f"--summary-export /out/{tag}.json --summary-trend-stats 'avg,med,p(90),p(99),max' {extra} {envs} /l6/{script}",
                timeout=900)
    summ = json.load(open(os.path.join(out_host, tag + ".json")))
    return summ, (os.path.join(out_host, tag + ".csv") if csv_out else None)


def k6_samples(path):
    """(unix seconds, ms) of every http_req_duration in a k6 CSV."""
    out = []
    with open(path) as f:
        for row in csv.DictReader(f):
            if row["metric_name"] == "http_req_duration":
                out.append((int(row["timestamp"]) / 1000.0, float(row["metric_value"])))
    return out


# ------------------------------------------------------------------ prof
def pyspy(lab, args, seconds, name):
    c = lab.container("app")
    W.docker(f"exec {c} py-spy record --pid 1 --nonblocking --format raw -r 200 -d {seconds} -o /prof/{name}.txt {args}",
             timeout=seconds + 120)
    return os.path.join(BIG, "prof", name + ".txt")


def collapse_summary(path, top=40):
    """Read py-spy's collapsed stacks ("frame;frame;frame count"): total samples, and the self and total share of the
    widest frames by function name."""
    total, self_c, incl = 0, {}, {}
    stacks = []
    for line in open(path):
        line = line.rstrip("\n")
        if not line:
            continue
        st, _, n = line.rpartition(" ")
        n = int(n)
        frames = st.split(";")
        total += n
        stacks.append((frames, n))
        leaf = frames[-1]
        self_c[leaf] = self_c.get(leaf, 0) + n
        for f in set(frames):
            incl[f] = incl.get(f, 0) + n
    s = sorted(self_c.items(), key=lambda kv: -kv[1])[:top]
    i = sorted(incl.items(), key=lambda kv: -kv[1])[:top]
    return {"samples": total, "self_top": [[k, v] for k, v in s], "total_top": [[k, v] for k, v in i]}, stacks


def run_prof():
    prof_dir = os.path.join(BIG, "prof")
    os.makedirs(prof_dir, exist_ok=True)
    os.chmod(prof_dir, 0o777)
    reps = []
    with W.Lab("l6prof", env={"PYSPY_BIN": PYSPY, "PROF_OUT": prof_dir}) as lab:
        W.run_sequential(200, warmup=200)
        for rep in range(REPEATS):
            base = W.run_closed(8, 12.0, seed=10 + rep)
            res = {}

            def load():
                res["r"] = W.run_closed(8, 20.0, seed=20 + rep, warmup=2.0)
            th = threading.Thread(target=load)
            th.start()
            time.sleep(4.0)   # inside the closed run's recorded window
            path = pyspy(lab, "", 12, f"read_r{rep}")
            th.join()
            summ, _ = collapse_summary(path)
            reps.append({"repeat": rep, "rps_without_pyspy": base["rps"], "rps_with_pyspy_run": res["r"]["rps"],
                         "latency_without_ms": base["latency_ms"], "profile": summ})
            W.log("prof", rep, base["rps"], res["r"]["rps"], summ["samples"])
        # db waits: on-CPU profile against one that includes idle threads
        waits = {}
        for mode, args in (("cpu", ""), ("idle", "--idle")):
            res = {}

            def load2():
                res["r"] = W.run_open(100, 16.0, "poisson", seed=31, query="db_slow_ms=20", warmup=2.0)
            th = threading.Thread(target=load2)
            th.start()
            time.sleep(4.0)
            path = pyspy(lab, args, 10, f"dbwait_{mode}")
            th.join()
            summ, _ = collapse_summary(path)
            waits[mode] = {"profile": summ, "load": {k: res["r"][k] for k in ("rate", "ok", "latency_ms", "db_ms", "send_lag_ms")}}
            W.log("prof dbwait", mode, summ["samples"], res["r"]["latency_ms"].get("p50"))
        env = lab.env
    save("prof", {"setup": __doc__.split("\n  co ")[0], "env": env, "repeats": reps, "dbwait": waits,
                  "summary": {"rps_without_pyspy": W.med_spread([r["rps_without_pyspy"] for r in reps]),
                              "rps_with_pyspy_run": W.med_spread([r["rps_with_pyspy_run"] for r in reps])}})


ORIG_RETURN = '    return {"conversation_id": cid, "messages": rows}\n'
NEW_RETURN = ('    # lesson 6 variant: encode once with json.dumps (the rows are already plain str and int values)\n'
              '    return Response(json.dumps({"conversation_id": cid, "messages": rows}), media_type="application/json",\n'
              '                    headers=dict(response.headers))\n')


def make_variant():
    src = open(os.path.join(WORLD, "app", "v3", "chatapp", "main.py")).read()
    assert src.count(ORIG_RETURN) == 1, "the read handler's return line changed in the world's main.py"
    path = os.path.join(BIG, "variant", "main.py")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(src.replace(ORIG_RETURN, NEW_RETURN))
    return path


def run_fix():
    """The profile-guided fix: saturated throughput (closed loop, 8 users, 12 s) of the app as it is and of the
    variant (variant.yaml), alternating stacks, three repeats; the variant profiled once per repeat."""
    prof_dir = os.path.join(BIG, "prof")
    os.makedirs(prof_dir, exist_ok=True)
    os.chmod(prof_dir, 0o777)
    vmain = make_variant()
    W.STACK_FILES["l6var"] = ["base.yaml", os.path.join(HERE, "prof.yaml"), os.path.join(HERE, "variant.yaml")]
    reps = []
    envs = {}
    for rep in range(REPEATS):
        r = {"repeat": rep}
        for name, stack in (("as_is", "l6prof"), ("variant", "l6var")):
            with W.Lab(stack, env={"PYSPY_BIN": PYSPY, "PROF_OUT": prof_dir, "VARIANT_MAIN": vmain}) as lab:
                seq = W.run_sequential(500, warmup=300)
                body_ok = True
                if name == "variant":
                    import httpx
                    rr = httpx.get(W.APP + "/v1/conversations/1/messages", headers=W.auth(1))
                    body_ok = rr.status_code == 200 and len(rr.json()["messages"]) == 6 and "server-timing" in rr.headers
                cl = W.run_closed(8, 12.0, seed=40 + rep)
                r[name] = {"rps": cl["rps"], "closed_latency_ms": cl["latency_ms"], "sequential": seq, "response_ok": body_ok}
                if name == "variant":
                    res = {}
                    th = threading.Thread(target=lambda: res.setdefault("r", W.run_closed(8, 20.0, seed=60 + rep)))
                    th.start()
                    time.sleep(4.0)
                    summ, _ = collapse_summary(pyspy(lab, "", 12, f"variant_r{rep}"))
                    th.join()
                    r[name]["profile"] = summ
                envs[name] = lab.env
            W.log("fix", rep, name, r[name]["rps"], r[name]["sequential"]["total"]["p50"], "ok", body_ok)
        reps.append(r)
    save("fix", {"setup": run_fix.__doc__, "patch": {"from": ORIG_RETURN, "to": NEW_RETURN}, "env": envs, "repeats": reps,
                 "summary": {k: W.med_spread([r[k]["rps"] for r in reps]) for k in ("as_is", "variant")} |
                            {k + "_p50_ms": W.med_spread([r[k]["sequential"]["total"]["p50"] for r in reps]) for k in ("as_is", "variant")}})


# ------------------------------------------------------------------ cpu
def cpu_usec(lab):
    out = W.docker(f"exec {lab.container('app')} cat /sys/fs/cgroup/cpu.stat")
    return int(next(l.split()[1] for l in out.splitlines() if l.startswith("usage_usec")))


async def _messages(rate, duration, seed):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    done = []
    async with W._session(120) as c:
        async def one():
            conv = rng.randint(1, 100_000)
            try:
                async with c.post(f"{W.APP}/v1/conversations/{conv}/messages", headers=W.auth((conv - 1) // 10 + 1),
                                  json={"content": "How do I make this faster?"}) as r:
                    async for _ in r.content.iter_any():
                        pass
                    done.append(r.status)
            except Exception as e:
                done.append(type(e).__name__)
        tasks, t = [], time.perf_counter()
        end = t + duration
        while True:
            t += arr.expovariate(rate)
            if t > end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            tasks.append(asyncio.create_task(one()))
        await asyncio.gather(*tasks)
    return done


def run_cpu():
    """The app's own CPU per request, from its container's cgroup counter (cpu.stat usage_usec) on the core stack:
    idle for 10 s (the baseline), then 1,000 default reads a second for 20 s (open loop, Poisson), then 20 messages a
    second for 40 s (open loop, Poisson; each reply streamed whole: 256 tokens from the model stub at 35.1 ms + 9.73 ms
    a token), each window's CPU minus the idle baseline, divided by the requests answered. Three repeats."""
    reps = []
    with W.Lab("core") as lab:
        W.run_sequential(300, warmup=300)
        for rep in range(REPEATS):
            r = {"repeat": rep}
            a = cpu_usec(lab); time.sleep(10.0); b = cpu_usec(lab)
            idle = (b - a) / 10.0
            a = cpu_usec(lab); t = time.perf_counter()
            p = W.run_open(1000, 20.0, "poisson", seed=300 + rep, warmup=0.0)
            el = time.perf_counter() - t; b = cpu_usec(lab)
            r["reads"] = {"ok": p["ok"], "elapsed_s": round(el, 2), "cpu_ms": round((b - a) / 1000, 1),
                          "core_ms_per_read": round(((b - a) - idle * el) / 1000 / max(1, p["ok"]), 4), "latency_ms": p["latency_ms"]}
            a = cpu_usec(lab); t = time.perf_counter()
            st = asyncio.run(_messages(20, 40.0, seed=400 + rep))
            el = time.perf_counter() - t; b = cpu_usec(lab)
            ok = sum(1 for s in st if s == 200)
            r["messages"] = {"ok": ok, "sent": len(st), "elapsed_s": round(el, 2), "cpu_ms": round((b - a) / 1000, 1),
                             "core_ms_per_message": round(((b - a) - idle * el) / 1000 / max(1, ok), 3)}
            r["idle_core_ms_per_s"] = round(idle / 1000, 3)
            W.log("cpu", rep, json.dumps(r["reads"]["core_ms_per_read"]), r["messages"]["core_ms_per_message"], "idle", r["idle_core_ms_per_s"])
            reps.append(r)
        env = lab.env
    save("cpu", {"setup": run_cpu.__doc__, "env": env, "repeats": reps,
                 "summary": {"core_ms_per_read": W.med_spread([r["reads"]["core_ms_per_read"] for r in reps]),
                             "core_ms_per_message": W.med_spread([r["messages"]["core_ms_per_message"] for r in reps]),
                             "idle_core_ms_per_s": W.med_spread([r["idle_core_ms_per_s"] for r in reps])}})


# ------------------------------------------------------------------ co
RATE, USERS, DUR, WARM = 100.0, 10, 60.0, 3.0
STALLS = [7.5, 22.5, 37.5, 52.5]
STALL_MS = 1500
QCO = "burn_ms=4"


async def _stall_injector(t_start, c):
    """At each stall time after t_start (perf_counter seconds), one read that holds the event loop for STALL_MS."""
    rng = random.Random(5)
    done = []
    for s in STALLS:
        d = t_start + s - time.perf_counter()
        if d > 0:
            await asyncio.sleep(d)
        path, h = W.random_read(rng, f"burn_ms={STALL_MS}")
        t = time.perf_counter()
        async with c.get(W.APP + path, headers=h) as r:
            await r.read()
        done.append([round(t - t_start, 3), round((time.perf_counter() - t) * 1000, 1), time.time() - (time.perf_counter() - t)])
    return done


async def _co_closed(seed):
    rng = random.Random(seed)
    rows = []
    async with W._session(60) as c, W._session(60) as cs:
        t0 = time.perf_counter() + 0.1
        t_rec, t_end = t0 + WARM, t0 + WARM + DUR
        inj = asyncio.create_task(_stall_injector(t_rec, cs))

        async def user(u):
            gap = USERS / RATE
            due = t0 + u * (1 / RATE)
            while due < t_end:
                d = due - time.perf_counter()
                if d > 0:
                    await asyncio.sleep(d)
                path, h = W.random_read(rng, QCO)
                ts = time.perf_counter()
                async with c.get(W.APP + path, headers=h) as r:
                    await r.read()
                    st = r.status
                te = time.perf_counter()
                if due >= t_rec and st == 200:
                    rows.append((due - t_rec, (te - ts) * 1000, (te - due) * 1000, ts - t_rec))
                due += gap
        await asyncio.gather(*[user(u) for u in range(USERS)])
        stalls = await inj
    return rows, stalls


async def _co_open(seed):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    rows, lags = [], []
    async with W._session(60) as c, W._session(60) as cs:
        t0 = time.perf_counter() + 0.1
        t_rec, t_end = t0 + WARM, t0 + WARM + DUR
        inj = asyncio.create_task(_stall_injector(t_rec, cs))

        async def one(t_sched, path, h):
            ts = time.perf_counter()
            async with c.get(W.APP + path, headers=h) as r:
                await r.read()
                st = r.status
            te = time.perf_counter()
            if t_sched >= t_rec and st == 200:
                rows.append((t_sched - t_rec, (te - ts) * 1000, (te - t_sched) * 1000, ts - t_rec))
                lags.append((ts - t_sched) * 1000)
        tasks, t = [], t0
        while True:
            t += arr.expovariate(RATE)
            if t > t_end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            path, h = W.random_read(rng, QCO)
            tasks.append(asyncio.create_task(one(t, path, h)))
        await asyncio.gather(*tasks)
        stalls = await inj
    return rows, stalls, lags


def _k6_with_stalls(lab, script, env, tag):
    """Run k6 while the stall injector runs in a thread; stall times are aligned to k6's own first sample."""
    box = {}

    async def inj():
        async with W._session(60) as cs:
            box["t_perf"] = time.perf_counter() + 2.0 + WARM   # k6's container start is about 1 to 2 s
            box["t_unix"] = time.time() + 2.0 + WARM
            box["stalls"] = await _stall_injector(box["t_perf"], cs)
    th = threading.Thread(target=lambda: asyncio.run(inj()))
    th.start()
    summ, path = k6run(lab, script, env, tag, csv_out=True)
    th.join()
    samples = k6_samples(path)
    return summ, samples, box


def _stats(xs):
    return W.summarize(xs)


def run_co():
    reps = []
    big = os.path.join(BIG, "co")
    os.makedirs(big, exist_ok=True)
    with W.Lab("core") as lab:
        W.run_sequential(200, warmup=200, query=QCO)
        for rep in range(REPEATS):
            r = {"repeat": rep}
            rows, stalls = asyncio.run(_co_closed(100 + rep))
            r["closed"] = {"n": len(rows), "rate_achieved": round(len(rows) / DUR, 2),
                           "from_send_ms": _stats([x[1] for x in rows]), "from_due_ms": _stats([x[2] for x in rows]),
                           "stalls": stalls, "in_stall_sent": sum(1 for x in rows if any(s <= x[3] < s + STALL_MS / 1000 for s in STALLS))}
            json.dump(rows, open(os.path.join(big, f"closed_r{rep}.json"), "w"))
            W.log("co closed", rep, json.dumps({k: r["closed"][k] for k in ("n", "rate_achieved")}),
                  r["closed"]["from_send_ms"]["p99"], r["closed"]["from_due_ms"]["p99"])
            rows, stalls, lags = asyncio.run(_co_open(200 + rep))
            r["open"] = {"n": len(rows), "rate_achieved": round(len(rows) / DUR, 2),
                         "from_send_ms": _stats([x[1] for x in rows]), "from_due_ms": _stats([x[2] for x in rows]),
                         "send_lag_ms": _stats(lags), "stalls": stalls}
            json.dump(rows, open(os.path.join(big, f"open_r{rep}.json"), "w"))
            W.log("co open", rep, r["open"]["n"], r["open"]["from_send_ms"]["p99"], r["open"]["from_due_ms"]["p99"], "lag p99", r["open"]["send_lag_ms"]["p99"])
            for kind, script, env in (("k6vus", "paced.js", {"VUS": USERS, "RATE": int(RATE), "DURATION": f"{int(DUR + WARM)}s", "QUERY": QCO}),
                                      ("k6rate", "open.js", {"MODE": "open", "RATE": int(RATE), "DURATION": f"{int(DUR + WARM)}s", "QUERY": QCO})):
                summ, samples, box = _k6_with_stalls(lab, script, env, f"l6co_{kind}_r{rep}")
                t_first = min(t for t, _ in samples)
                rec = [(t - box["t_unix"], ms) for t, ms in samples if t >= box["t_unix"] - 0.0]
                m = summ["metrics"]
                r[kind] = {"n_all": len(samples), "n": len(rec), "k6_first_sample_vs_window_s": round(box["t_unix"] - t_first, 2),
                           "k6_reported_ms": {k: m["http_req_duration"].get(k) for k in ("avg", "med", "p(90)", "p(99)", "max")},
                           "window_ms": _stats([ms for _, ms in rec]), "rate_achieved": round(m["http_reqs"]["rate"], 2),
                           "dropped_iterations": m.get("dropped_iterations", {}).get("count", 0),
                           "vus_max": m.get("vus_max", {}).get("value"), "stalls": box["stalls"]}
                json.dump(rec, open(os.path.join(big, f"{kind}_r{rep}.json"), "w"))
                W.log("co", kind, rep, r[kind]["k6_reported_ms"], r[kind]["window_ms"].get("p99"), "dropped", r[kind]["dropped_iterations"])
            reps.append(r)
        env = lab.env
    summ = {}
    for kind in ("closed", "open"):
        for basis in ("from_send_ms", "from_due_ms"):
            for k in ("p50", "p90", "p99", "max", "mean"):
                summ[f"{kind}_{basis}_{k}"] = W.med_spread([r[kind][basis][k] for r in reps])
        summ[f"{kind}_rate"] = W.med_spread([r[kind]["rate_achieved"] for r in reps])
    for kind in ("k6vus", "k6rate"):
        for k in ("med", "p(90)", "p(99)", "max", "avg"):
            summ[f"{kind}_reported_{k}"] = W.med_spread([r[kind]["k6_reported_ms"][k] for r in reps])
        summ[f"{kind}_rate"] = W.med_spread([r[kind]["rate_achieved"] for r in reps])
        summ[f"{kind}_dropped"] = W.med_spread([r[kind]["dropped_iterations"] for r in reps])
    summ["closed_in_stall_sent"] = W.med_spread([r["closed"]["in_stall_sent"] for r in reps])
    save("co", {"setup": "co: " + __doc__.split("\n  co ")[1].split("\n  step")[0], "env": env, "repeats": reps, "summary": summ})


# ------------------------------------------------------------------ step
STEPS = [0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0, 1.1]


def run_step():
    reps = []
    with W.Lab("core") as lab:
        W.run_sequential(200, warmup=200, query="burn_ms=4")
        for rep in range(REPEATS):
            cap_s, _ = k6run(lab, "open.js", {"MODE": "closed", "VUS": 8, "DURATION": "15s", "QUERY": "burn_ms=4"}, f"l6cap_r{rep}")
            cap = cap_s["metrics"]["http_reqs"]["rate"]
            pts = []
            for u in STEPS:
                rate = int(round(u * cap))
                s, _ = k6run(lab, "open.js", {"MODE": "open", "RATE": rate, "DURATION": "30s", "QUERY": "burn_ms=4"}, f"l6step_{u}_r{rep}")
                m = s["metrics"]
                p = {"share": u, "rate_offered": rate, "rate_achieved": round(m["http_reqs"]["rate"], 2),
                     "ms": {k: m["http_req_duration"].get(k) for k in ("avg", "med", "p(90)", "p(99)", "max")},
                     "dropped_iterations": m.get("dropped_iterations", {}).get("count", 0),
                     "vus_max": m.get("vus_max", {}).get("value"), "vus_peak": m.get("vus", {}).get("max"),
                     "iterations": m.get("iterations", {}).get("count")}
                pts.append(p)
                W.log("step", rep, u, rate, p["rate_achieved"], p["ms"]["med"], p["ms"]["p(99)"], "dropped", p["dropped_iterations"], "vus", p["vus_peak"])
            reps.append({"repeat": rep, "capacity_rps": round(cap, 2), "points": pts})
        env = lab.env
    summ = {"capacity_rps": W.med_spread([r["capacity_rps"] for r in reps])}
    for u in STEPS:
        ps = [next(p for p in r["points"] if p["share"] == u) for r in reps]
        summ[f"{u}_rate_offered"] = W.med_spread([p["rate_offered"] for p in ps])
        summ[f"{u}_rate_achieved"] = W.med_spread([p["rate_achieved"] for p in ps])
        for k in ("med", "p(99)", "avg", "max"):
            summ[f"{u}_{k}"] = W.med_spread([p["ms"][k] for p in ps])
        summ[f"{u}_dropped"] = W.med_spread([p["dropped_iterations"] for p in ps])
        summ[f"{u}_vus_peak"] = W.med_spread([p["vus_peak"] for p in ps])
    save("step", {"setup": "step: " + __doc__.split("\n  step ")[1].split("\n  lb ")[0], "env": env, "repeats": reps, "summary": summ})


# ------------------------------------------------------------------ lb
POLICIES = ["random", "round_robin", "two_choices", "least_outstanding"]
KINDS = {"same": 0.9, "mixed": 0.9, "slow": 0.7}


def work_for(kind, rng):
    if kind == "mixed":
        return 22.0 if rng.random() < 0.1 else 2.0
    return 4.0


async def _lb(policy, kind, rate, duration, warmup, seed):
    arr, wrk, pick, keys = random.Random(seed), random.Random(seed + 1), random.Random(seed + 2), random.Random(seed + 3)
    inflight = [0, 0, 0, 0]
    res, lags, sent_to = [], [], [0, 0, 0, 0]
    rr = [0]

    def choose():
        if policy == "random":
            return pick.randrange(4)
        if policy == "round_robin":
            rr[0] = (rr[0] + 1) % 4
            return rr[0]
        if policy == "two_choices":
            a, b = pick.sample(range(4), 2)
            if inflight[a] == inflight[b]:
                return a if pick.random() < 0.5 else b
            return a if inflight[a] < inflight[b] else b
        m = min(inflight)
        return pick.choice([i for i in range(4) if inflight[i] == m])

    async with W._session(120) as c:
        async def one(t_sched, i, path, h, record):
            ts = time.perf_counter()
            try:
                async with c.get(COPIES[i] + path, headers=h) as r:
                    await r.read()
                    st = r.status
            except Exception as e:
                st = type(e).__name__
            inflight[i] -= 1
            done.append((i, st, time.perf_counter() - end_warm, record))
            if record:
                res.append((st, (time.perf_counter() - t_sched) * 1000, i))
                lags.append((ts - t_sched) * 1000)

        tasks = []
        t0 = time.perf_counter() + 0.05
        end_warm, end = t0 + warmup, t0 + warmup + duration
        snaps, done = [], []

        async def sampler():   # every 20 ms of the recorded window: reads in flight at each copy (sent, not answered)
            while time.perf_counter() < end_warm:
                await asyncio.sleep(0.005)
            k = 0
            while True:
                tk = end_warm + 0.02 * k
                if tk > end:
                    return
                d = tk - time.perf_counter()
                if d > 0:
                    await asyncio.sleep(d)
                snaps.append(list(inflight))
                k += 1
        smp = asyncio.create_task(sampler())
        t = t0
        while True:
            t += arr.expovariate(rate)
            if t > end:
                break
            w = work_for(kind, wrk)
            cid = keys.randint(1, 100_000)
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            i = choose()
            if kind == "slow" and i == 0:
                w = 12.0
            inflight[i] += 1
            rec = t >= end_warm
            if rec:
                sent_to[i] += 1
            path = f"/v1/conversations/{cid}/messages?burn_ms={w:g}"
            tasks.append(asyncio.create_task(one(t, i, path, W.auth((cid - 1) // 10 + 1), rec)))
        await asyncio.gather(*tasks)
        await smp
    ok = [r[1] for r in res if r[0] == 200]
    n = max(1, sum(sent_to))
    idle_beside_queue = sum(1 for x in snaps if min(x) == 0 and max(x) >= 2) / max(1, len(snaps))
    return {"policy": policy, "kind": kind, "rate": rate, "duration_s": duration, "sent": len(res), "ok": len(ok),
            "latency_ms": W.summarize(ok), "send_lag_ms": W.summarize(lags), "share_per_copy": [round(x / n, 4) for x in sent_to],
            "p99_per_copy_ms": [W.summarize([r[1] for r in res if r[2] == i and r[0] == 200]).get("p99") for i in range(4)],
            "snapshots": len(snaps), "idle_beside_queue": round(idle_beside_queue, 4),
            "max_in_flight_one_copy": max((max(x) for x in snaps), default=None),
            "snaps_first_10s": snaps[:500:2],
            "status_per_copy": [dict(collections.Counter(str(d[1]) for d in done if d[0] == i and d[3])) for i in range(4)],
            "answered_per_10s_copy1": [sum(1 for d in done if d[0] == 0 and d[1] == 200 and 10 * k <= d[2] + 3 < 10 * (k + 1))
                                       for k in range(16)]}   # every answer from copy 1, warm-up included; windows from the first send


def run_lb():
    reps = []
    with W.Lab("l6lb") as lab:
        for b in COPIES:
            W.run_sequential(50, warmup=50, query="burn_ms=4", base=b)
        for rep in range(REPEATS):
            caps = [W.run_closed(8, 10.0, seed=50 + rep, query="burn_ms=4", base=b)["rps"] for b in COPIES]
            cap = sum(caps)
            r = {"repeat": rep, "copy_caps_rps": caps, "cap_rps": round(cap, 2), "points": []}
            W.log("lb caps", caps, cap)
            for kind, u in KINDS.items():
                for pol in POLICIES:
                    p = asyncio.run(_lb(pol, kind, round(u * cap, 2), 30.0, 3.0, seed=7000 + 100 * rep + list(KINDS).index(kind)))
                    p["share_target"] = u
                    r["points"].append(p)
                    W.log("lb", rep, kind, pol, p["rate"], json.dumps({k: p["latency_ms"].get(k) for k in ("p50", "p99", "max")}),
                          "lag p99", p["send_lag_ms"].get("p99"), "shares", p["share_per_copy"])
            if rep:   # the per-20-ms snapshots are kept for the first repeat only (the figure); the rest are summarised
                for p in r["points"]:
                    p.pop("snaps_first_10s", None)
            reps.append(r)
        env = lab.env
    summ = {"cap_rps": W.med_spread([r["cap_rps"] for r in reps])}
    for kind in KINDS:
        for pol in POLICIES:
            ps = [next(p for p in r["points"] if p["kind"] == kind and p["policy"] == pol) for r in reps]
            for k in ("mean", "p50", "p99", "max"):
                summ[f"{kind}_{pol}_{k}_ms"] = W.med_spread([p["latency_ms"].get(k) for p in ps])
            summ[f"{kind}_{pol}_lag_p99_ms"] = W.med_spread([p["send_lag_ms"].get("p99") for p in ps])
            summ[f"{kind}_{pol}_share_copy1"] = W.med_spread([p["share_per_copy"][0] for p in ps])
            summ[f"{kind}_{pol}_idle_beside_queue"] = W.med_spread([p["idle_beside_queue"] for p in ps])
            summ[f"{kind}_{pol}_max_in_flight"] = W.med_spread([p["max_in_flight_one_copy"] for p in ps])
            summ[f"{kind}_rate"] = W.med_spread([p["rate"] for p in ps])
    save("lb", {"setup": "lb: " + __doc__.split("\n  lb ")[1].split("\nOutput")[0], "env": env, "repeats": reps, "summary": summ})


def run_lbslow():
    """The slow-copy workload again, three repeats, each policy on a fresh stack (no leftover work from the policy before), recording
    each reply's status, how many reads copy 1 answered in each 10 s from the first send, and copy 1's core time over the run."""
    old = os.path.join(OUT, "l6_lbslow.json")   # resumable: points already saved are kept (a stack can fail to start)
    pts = json.load(open(old))["points"] if os.path.exists(old) else []
    env = None
    for rep, pol in [(r, p_) for r in range(REPEATS) for p_ in POLICIES]:
        if any(p["repeat"] == rep and p["policy"] == pol for p in pts):
            continue
        time.sleep(5)   # let the previous stack's ports go
        with W.Lab("l6lb") as lab:
            for b in COPIES:
                W.run_sequential(50, warmup=50, query="burn_ms=4", base=b)
            caps = [W.run_closed(8, 10.0, seed=50, query="burn_ms=4", base=b)["rps"] for b in COPIES]
            c1 = lab.container("app1")
            use = lambda: int(next(l.split()[1] for l in W.docker(f"exec {c1} cat /sys/fs/cgroup/cpu.stat").splitlines() if l.startswith("usage_usec")))
            u0, t0 = use(), time.perf_counter()
            p = asyncio.run(_lb(pol, "slow", round(KINDS["slow"] * sum(caps), 2), 30.0, 3.0, seed=7002 + 100 * rep))
            p["repeat"] = rep
            u1, t1 = use(), time.perf_counter()
            p.pop("snaps_first_10s", None)
            p["caps"] = caps
            p["copy1_busy_share"] = round((u1 - u0) / 1e6 / (t1 - t0), 4)
            p["run_wall_s"] = round(t1 - t0, 1)
            pts.append(p)
            W.log("lbslow", rep, pol, p["rate"], p["latency_ms"].get("p99"), p["status_per_copy"][0], p["answered_per_10s_copy1"],
                  "copy1 busy", p["copy1_busy_share"], "wall", p["run_wall_s"])
            env = lab.env
            save("lbslow", {"setup": run_lbslow.__doc__, "env": env, "points": pts})


if __name__ == "__main__":
    W.pin_client()
    for name in sys.argv[1:]:
        {"prof": run_prof, "fix": run_fix, "cpu": run_cpu, "co": run_co, "step": run_step, "lb": run_lb, "lbslow": run_lbslow}[name]()
