"""Lesson 12's runs, in Docker on the CPU (no GPU used). The fault is injected on purpose, into containers this script starts, and
every stack is taken down when its run ends.
  python l12_runs.py incident cost restart series page      (three repeats each, page once; a fresh stack for every variant and repeat)
Writes ../runs/l12_<name>.json; the raw logs go to ~/kb_data/swe/l12/. Needs the course's world (../../../src/world/README.md)."""
import asyncio
import json
import os
import random
import re
import sys
import threading
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("OWNER", "swe-l12")
sys.path[:0] = [os.path.join(HERE, "../../../src/world/harness")]
import httpx  # noqa: E402
import world as W  # noqa: E402

W.STACK_FILES["l12"] = ["base.yaml", "observe.yaml", os.path.join(HERE, "l12.yaml")]
RUNS, BIG = os.path.join(HERE, "../runs"), os.path.expanduser("~/kb_data/swe/l12")
PROM, JAEGER, REPEATS = "http://127.0.0.1:59090", "http://127.0.0.1:56686", 3
ACTIVE = 1000                    # the users who write during a run (the top-up job renews the same 1,000)
ROUTE = 'answer_start_seconds_bucket{route="send"}'


LIMIT = 2.0      # cores used by other programs, on average, above which a run is repeated (the machine has 16)


class Foreign(threading.Thread):
    """CPU used by programs that do not belong to this run (not this process, not a container), in cores, every 5 s. A run disturbed
    by other work on the machine is thrown away and repeated; the choice looks at this number only, never at the run's results."""
    def __init__(self):
        super().__init__(daemon=True)
        self.cores, self.done = [], threading.Event()

    @staticmethod
    def ticks():
        out = {}
        for p in filter(str.isdigit, os.listdir("/proc")):
            try:
                if int(p) == os.getpid() or "docker" in open(f"/proc/{p}/cgroup").read():
                    continue
                f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()
                out[p] = int(f[11]) + int(f[12])
            except OSError:
                pass
        return out

    def run(self):
        a, t = self.ticks(), time.time()
        while not self.done.wait(5):
            b, u = self.ticks(), time.time()
            self.cores.append(round(sum(v - a.get(p, v) for p, v in b.items()) / os.sysconf("SC_CLK_TCK") / (u - t), 2))
            a, t = b, u

    def stop(self):
        self.done.set()
        return {"mean": round(float(W.np.mean(self.cores)), 2), "max": max(self.cores), "limit_mean": LIMIT}


HELD = os.environ.get("L12_HELD") == "1"      # the shell that started this script holds the docker lock for the whole run


def stack(**env):
    return W.Lab("l12", env={"L12_LAB": HERE, "APP_OTEL_ENDPOINT": "", **env}, hold_lock=not HELD)


def save(name, data, lab=None):
    env = {k: v for k, v in lab.env.items() if k != "stack_env"} if lab else None
    m = {k: v for k, v in W.machine().items() if k in ("cpu", "logical_cpus", "mem_mib", "docker", "python", "client_cores")}
    out = {"name": name, "date": time.strftime("%Y-%m-%d"), "app_hash": W.app_hash(), "gpu": "none used", "machine": m, "stack": env, **data}
    json.dump(out, open(os.path.join(RUNS, f"l12_{name}.json"), "w"), indent=1)
    W.log("wrote", name)


# ------------------------------------------------------------------ load: open loop, Poisson arrivals, timed from the scheduled arrival
async def one(c, kind, sched, t0, rng, out, tokens):
    u = rng.randint(1, ACTIVE)
    cid = (u - 1) * 10 + rng.randint(1, 10)
    url, first, st, rid = f"{W.APP}/v1/conversations/{cid}/messages", None, None, None
    call = c.post(url, headers=W.auth(u), json={"content": "hello there", "max_tokens": tokens}) if kind == "send" else c.get(url, headers=W.auth(u))
    try:
        async with call as r:
            st, rid = r.status, r.headers.get("x-request-id")
            async for line in r.content:
                if first is None and (kind == "read" or line.startswith(b"data")):
                    first = (time.perf_counter() - sched) * 1000
    except Exception as e:
        st = type(e).__name__
    out.append({"s": round(sched - t0, 3), "kind": kind, "status": st, "first_ms": first and round(first, 2),
                "ms": round((time.perf_counter() - sched) * 1000, 2), "user": u, "rid": rid})


async def load(duration, sends, reads, seed, tokens=256, events=()):
    out, tasks = [], []
    async with W._session(120) as c:
        t0, wall0 = time.perf_counter() + 0.2, time.time() + 0.2

        async def arrivals(kind, rate, sd):
            arr, rng, t = random.Random(sd), random.Random(sd + 100), t0
            while rate:
                t += arr.expovariate(rate)
                if t > t0 + duration:
                    return
                await asyncio.sleep(max(0, t - time.perf_counter()))
                tasks.append(asyncio.create_task(one(c, kind, t, t0, rng, out, tokens)))

        async def at(s, fn):
            await asyncio.sleep(max(0, t0 + s - time.perf_counter()))
            await asyncio.to_thread(fn)
        await asyncio.gather(arrivals("send", sends, seed + 1), arrivals("read", reads, seed + 2), *[at(s, f) for s, f in events])
        await asyncio.gather(*tasks)
    return sorted(out, key=lambda x: x["s"]), wall0


# ------------------------------------------------------------------ reading what the stack recorded
def prom(q, at):
    r = httpx.get(PROM + "/api/v1/query", params={"query": q, "time": at}, timeout=10).json()["data"]["result"]
    return [(x["metric"], float(x["value"][1])) for x in r]


def prom_range(q, a, b, step=5):
    r = httpx.get(PROM + "/api/v1/query_range", params={"query": q, "start": a, "end": b, "step": step}, timeout=20).json()["data"]["result"]
    return [[round(float(t) - a), None if v in ("NaN", "+Inf") else float(v)] for t, v in r[0]["values"]] if r else []


def trace(tid):
    t = httpx.get(f"{JAEGER}/api/traces/{tid}", timeout=20).json()["data"][0]
    t0 = min(s["startTime"] for s in t["spans"])
    out = []
    for s in sorted(t["spans"], key=lambda s: s["startTime"]):
        tags = {x["key"]: x["value"] for x in s["tags"]}
        ref = next((r["spanID"] for r in s["references"] if r["refType"] == "CHILD_OF"), None)
        out.append({"id": s["spanID"], "parent": ref, "service": t["processes"][s["processID"]]["serviceName"], "name": s["operationName"],
                    "kind": tags.get("span.kind"), "start_us": s["startTime"] - t0, "us": s["duration"],
                    "sql": " ".join(str(tags.get("db.statement") or "").split())[:150] or None,
                    "events": [{"us": e["timestamp"] - t0, "name": next((f["value"] for f in e["fields"] if f["key"] == "event"), "")} for e in s["logs"]]})
    return {"trace_id": tid, "start_wall": t0 / 1e6, "spans": out}


def logs(lab, service):
    cid = lab.compose(f"ps -a -q {service}").split()[0]
    return W.sh("sg docker -c " + W.shlex.quote(f"docker logs {cid} 2>&1"))


def json_lines(text):
    out = []
    for x in text.splitlines():
        if x.startswith("{"):
            out.append(json.loads(x))
    return out


wall = lambda s: datetime.fromisoformat(s).timestamp()


def quiet():
    """Wait until other programs have used less than LIMIT cores for a minute (called before the lock is taken)."""
    f = Foreign()
    f.start()
    while len(f.cores) < 12 or max(f.cores[-12:]) > LIMIT:
        f.done.wait(5)
    f.stop()


def incident():
    """One copy at its share of lesson 6's busy hour (28 messages and 111 chat histories a second, 256 tokens a reply), by 1,000 active
    users. Seconds 0 to 60: normal. 60 to 180: the top-up job runs, one transaction per batch. 180 to 270: the repaired job runs.
    One repeat per call, kept in BIG if the machine was quiet; the third one kept writes the result."""
    cuts, res, tries = {"normal": (0, 60), "broken": (60, 180), "fixed": (190, 270)}, [], []
    kept, log = lambda k: f"{BIG}/rep_{k}.json", f"{BIG}/tries.json"
    rep = next(k for k in range(REPEATS) if not os.path.exists(kept(k)))
    if os.path.exists(log):
        tries = json.load(open(log))
    if True:
        with stack() as lab:
            names, other = {}, Foreign()
            other.start()

            def start(fixed):
                names[fixed] = W.sh("sg docker -c " + W.shlex.quote(
                    f"L12_LAB={HERE} FIXED={fixed} docker {W.compose_cmd('l12')} run -d --name swe-l12-topup-{fixed} topup")).strip().splitlines()[-1]

            def swap():
                W.docker("stop -t 0 swe-l12-topup-0")
                start(1)
            try:
                out, w0 = asyncio.run(load(270, 28, 111, 10 * rep + 1, events=[(60, lambda: start(0)), (180, swap)]))
                time.sleep(7)
                jobs = {k: json_lines(W.docker(f"logs swe-l12-topup-{k}")) for k in names}
            finally:
                for k in list(names):
                    W.docker(f"rm -f swe-l12-topup-{k}", check=False)
            tries.append(other.stop())
            W.log("other work on the machine, cores:", tries[-1])
            json.dump(tries, open(log, "w"))
            if tries[-1]["mean"] > LIMIT:
                return
            text, pg = logs(lab, "app"), logs(lab, "pg")
            lines = [x for x in json_lines(text) if x.get("service") == "app"]
            for x in lines:
                x["s"] = wall(x["time"]) - w0
            r = {"other_cores": tries[-1], "phases": {}, "prom": {}, "sends_per_user": None}
            for p, (a, b) in cuts.items():
                q = {}
                for kind in ("send", "read"):
                    cl = [x for x in out if x["kind"] == kind and a <= x["s"] < b]
                    ok = [x["first_ms"] for x in cl if x["status"] == 200]
                    lg = [x["answer_start_ms"] for x in lines if x["route"] == kind and a <= x["s"] < b]
                    q[kind] = {"n": len(cl), "ok": len(ok), "client_first_ms": W.summarize(ok), "server_ms": W.summarize(lg),
                               "over_1s": sum(v > 1000 for v in ok), "over_100ms": sum(v > 100 for v in ok),
                               "over_2s": sum(v > 2000 for v in ok) + len(cl) - len(ok)}
                r["phases"][p] = q
            pq = lambda f, w: f'histogram_quantile({f}, sum by (le) (rate({ROUTE}[{w}])))'
            r["prom"]["p50"], r["prom"]["p99"] = prom_range(pq(.5, "30s"), w0, w0 + 270), prom_range(pq(.99, "30s"), w0, w0 + 270)
            r["prom"]["mean"] = prom_range('sum(rate(answer_start_seconds_sum{route="send"}[30s])) / sum(rate(answer_start_seconds_count{route="send"}[30s]))', w0, w0 + 270)
            r["prom"]["rate"] = prom_range('sum(rate(requests_total{route="send"}[30s]))', w0, w0 + 270)
            r["prom"]["bad"] = prom_range('1 - sum(rate(answer_start_seconds_bucket{route="send",status="200",le="2.0"}[30s])) / sum(rate(answer_start_seconds_count{route="send"}[30s]))', w0, w0 + 270)
            # the histogram's estimate beside the exact percentile of the same requests (the log has every one): the last 100 s of the fault
            at = w0 + 178
            b0 = {m["le"]: v for m, v in prom(f"sum by (le) ({ROUTE})", at - 100)}
            b1 = {m["le"]: v for m, v in prom(f"sum by (le) ({ROUTE})", at)}
            win = [x["answer_start_ms"] for x in lines if x["route"] == "send" and 78 <= x["s"] < 178]
            r["estimate"] = {"window_s": 100, "buckets": sorted(((float(k), b1[k] - b0.get(k, 0)) for k in b1)),
                             "prom_ms": {q: prom(pq(q, "100s"), at)[0][1] * 1000 for q in (.5, .95, .99)},
                             "exact_ms": {q: float(W.np.percentile(win, 100 * q)) for q in (.5, .95, .99)}, "n": len(win),
                             "samples_ms": sorted(round(v) for v in win if v > 100)}
            # traces: a normal message (the middle one of the first phase) and the slow one nearest the fault's p99
            send = lambda a, b: sorted((x for x in lines if x["route"] == "send" and a <= x["s"] < b), key=lambda x: x["answer_start_ms"])
            ok, bad = send(10, 58), send(80, 170)
            # (a message can also be slow because it waited for a free connection: the page follows one that waited for its row)
            held = lambda v: max(s["us"] for s in trace(v["trace_id"])["spans"] if "UPDATE credits" in (s["sql"] or "")) > .9e3 * v["answer_start_ms"]
            pick = {"normal": ok[len(ok) // 2], "slow": next(v for v in reversed(bad[:int(len(bad) * .99) + 1]) if held(v))}
            r["traces"] = {k: {"log": v, **trace(v["trace_id"])} for k, v in pick.items()}
            # section 7's other way to a slow trace: ask Jaeger for the long ones (a whole reply is about 2.6 s, so above 4 s)
            got = httpx.get(f"{JAEGER}/api/traces", params={"service": "app", "minDuration": "4s", "limit": 1500, "start": int((w0 - 5) * 1e6), "end": int((w0 + 280) * 1e6)}, timeout=60).json()["data"]
            slow_ids = {x["trace_id"] for x in send(0, 270) if x["answer_start_ms"] > 2000}
            r["jaeger_over_4s"] = {"traces": len(got), "of_messages_over_2s": len({t["traceID"] for t in got} & slow_ids), "messages_over_2s": len(slow_ids)}
            r["reset_ms"] = W.summarize([s["us"] / 1000 for v in ok[::30] for s in trace(v["trace_id"])["spans"] if "advisory_unlock" in (s["sql"] or "")])
            model = [x for x in json_lines(logs(lab, "stub")) if x.get("trace_id") == pick["slow"]["trace_id"]]
            t = wall(pick["slow"]["time"])
            pl = pg.splitlines()
            r["model_line"], r["access"] = model, [x for x in text.splitlines() if x.startswith("INFO:") and "/messages" in x][3000:3012]
            r["pg_waiting"] = sum("still waiting for" in x for x in pl)
            hits = [i for i, x in enumerate(pl) if "still waiting for" in x]
            near = [i for i in hits if abs(calendar(pl[i]) - t) < 8]
            r["pg_near"] = [pl[i:i + 5] for i in near][:12]
            holder = {m for i in near for m in re.findall(r"holding the lock: (\d+)", " ".join(pl[i:i + 3]))}
            r["pg_holder"] = [x for x in pl if any(f"[{h}]" in x for h in holder) and "connection" in x]
            r["jobs"] = jobs
            r["job_batches"] = {k: W.summarize([x["seconds"] for x in v]) for k, v in jobs.items()}
            r["log_bytes_per_line"] = W.summarize([len(x) for x in text.splitlines() if x.startswith("{")])
            r["metrics_series"] = len(W.counters())
            r["prom_series"] = prom('count({job="app"})', at)[0][1]
            json.dump(r, open(kept(rep), "w"))
            open(f"{BIG}/app_{rep}.log", "w").write(text)
            open(f"{BIG}/pg_{rep}.log", "w").write(pg)
            open(f"{BIG}/stub_{rep}.log", "w").write(logs(lab, "stub"))
            json.dump({"wall0": w0, "requests": out}, open(f"{BIG}/client_{rep}.json", "w"))
            W.log(rep, {p: (v["send"]["client_first_ms"]["p50"], v["send"]["client_first_ms"]["p99"], v["send"]["over_2s"], v["send"]["n"]) for p, v in r["phases"].items()}, r["estimate"]["prom_ms"], r["estimate"]["exact_ms"])
    if rep < REPEATS - 1:
        return
    res = [json.load(open(kept(k))) for k in range(REPEATS)]
    save("incident", {"tries_other_cores": tries, "setup": {"sends_s": 28, "reads_s": 111, "tokens": 256, "active_users": ACTIVE, "phases_s": cuts, "scrape_s": 5,
                                "job": "batches of 100 users, a 60 ms wait per user inside the transaction"}, "repeats": res}, lab)


def calendar(line):
    import calendar as C
    return C.timegm(time.strptime(line[:19], "%Y-%m-%d %H:%M:%S")) + float("0." + line[20:23])


def cost():
    """What watching costs one request: 4,000 chat histories, one after another, timed by the client; a fresh stack for each variant."""
    variants = {"off": dict(L12_WATCH=0, L12_TRACES="off"), "watch": dict(L12_WATCH=1, L12_TRACES="off"),
                "traces": dict(L12_WATCH=1), "traces_10": dict(L12_WATCH=1, L12_SHARE="0.1"),
                "traces_switch": dict(L12_WATCH=1, L12_SWITCH_MS="0.2")}
    res = {k: [] for k in variants}
    for rep in range(REPEATS):
        for name, env in variants.items():
            with stack(**env) as lab:
                rng, rows = random.Random(31 + rep), []
                with httpx.Client(base_url=W.APP, timeout=30) as c:
                    for k in range(4300):
                        path, h = W.random_read(rng)
                        w, t = time.time(), time.perf_counter()
                        c.get(path, headers=h)
                        rows.append((w, (time.perf_counter() - t) * 1000))
                    rows = rows[300:]
                    ex = c.get("/lab/exports").json()["exports"]
                cpu = W.docker(f"exec {lab.container('app')} cat /sys/fs/cgroup/cpu.stat").split()
                slow = [(w, ms) for w, ms in rows if ms > 2]
                hit = lambda w, ms: any(a < w + ms / 1000 and b > w for a, b, _ in ex)
                res[name].append({"ms": W.summarize([ms for _, ms in rows]), "over_2ms": len(slow), "over_2ms_during_export": sum(hit(*x) for x in slow),
                                  "during_export": sum(hit(*x) for x in rows), "exports": len(ex), "spans": sum(e[2] for e in ex),
                                  "export_ms": W.summarize([(b - a) * 1000 for a, b, _ in ex]), "cpu_usec": int(cpu[1])})
                W.log(name, rep, res[name][-1]["ms"], len(slow), res[name][-1]["over_2ms_during_export"], len(ex))
    save("cost", {"setup": {"reads": 4000, "warmup": 300, "one_at_a_time": True}, "variants": res}, lab)


def restart():
    """A counter across a restart: 50 chat histories a second for 150 s, the app restarted at second 70."""
    res = []
    for rep in range(REPEATS):
        with stack() as lab:
            cid = lab.container("app")
            out, w0 = asyncio.run(load(150, 0, 50, 10 * rep + 5, events=[(70, lambda: W.docker(f"restart {cid}"))]))
            time.sleep(3)
            raw = prom_range('sum(requests_total{route="read"})', w0, w0 + 150)
            res.append({"raw": raw, "rate": prom_range('sum(rate(requests_total{route="read"}[30s]))', w0, w0 + 150),
                        "up": prom_range('up{job="app"}', w0, w0 + 150), "failed": sum(x["status"] != 200 for x in out), "n": len(out)})
            W.log(rep, res[-1]["failed"], raw[::3])
    save("restart", {"setup": {"reads_s": 50, "restart_at_s": 70, "scrape_s": 5}, "repeats": res}, lab)


def page():
    """The text of /metrics as Prometheus gets it: taken at second 60 of the normal load."""
    got, other = [], Foreign()
    with stack() as lab:
        other.start()
        asyncio.run(load(62, 28, 111, 1, events=[(60, lambda: got.append(httpx.get(W.APP + "/metrics", timeout=10).text))]))
    other = other.stop()
    if other["mean"] > LIMIT:
        sys.exit(f"disturbed, not saved: {other}")
    keep = [x for x in got[0].splitlines() if x.startswith(("requests_total", "requests_waiting", "answer_start_seconds_bucket{", "answer_start_seconds_count", "answer_start_seconds_sum", "answer_start_seconds_created", "requests_created"))]
    save("page", {"other_cores": other, "setup": {"sends_s": 28, "reads_s": 111, "at_s": 60}, "lines": keep, "bytes": len(got[0])}, lab)


def series():
    """What a label with many values costs: the lesson's histogram in one process, with a user label of more and more values."""
    from prometheus_client import CollectorRegistry, Histogram, generate_latest
    HELD or W.lock("acquire")
    other = Foreign()
    other.start()
    try:
        res = []
        for users in (1, 100, 1000, 10_000, 100_000):
            reps = []
            for _ in range(REPEATS):
                reg = CollectorRegistry()
                h = Histogram("answer_start_seconds", "x", ["route", "status", "user"], registry=reg, buckets=[.005, .01, .025, .05, .1, .25, .5, 1, 2, 5, 10])
                for u in range(users):
                    h.labels("send", 200, u).observe(.04)
                t = time.perf_counter()
                text = generate_latest(reg)
                reps.append(round((time.perf_counter() - t) * 1000, 2))
            n = sum(1 for x in text.splitlines() if not x.startswith(b"#"))   # with _created, which the client library adds
            res.append({"users": users, "series": n, "bytes": len(text), "page_ms": reps})
            W.log(res[-1])
    finally:
        HELD or W.lock("release")
    other = other.stop()
    if other["mean"] > LIMIT:
        sys.exit(f"disturbed, not saved: {other}")
    save("series", {"other_cores": other, "setup": "one route, one status, prometheus_client in one Python process", "rows": res})


if __name__ == "__main__":
    W.pin_client()
    for n in sys.argv[1:] or ["incident", "incident", "incident", "cost", "restart", "series"]:
        globals()[n]()
