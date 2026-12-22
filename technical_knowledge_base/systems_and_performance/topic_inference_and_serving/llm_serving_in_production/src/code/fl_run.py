"""fl_run.py: lesson 12's runs on the desk (vLLM 0.35.0, the 7B in bf16, FlashAttention 2, --gpu-memory-utilization 0.9, one replica a card).

  export KB_SCRATCH=~/kb_data/inference/scratch
  sh ../../src/world/gpu.sh inf-l12 ~/kb_data/inference/venv_fast/bin/python -B code/fl_run.py <step> [<step> ...]
Steps (each writes runs/fl_<step>.json; raw per-request files in ~/kb_data/inference/l12/):
  route  two replicas behind code/fl_router.py: conversations (no shared start, then a shared 2,048-token system prompt) under each policy, 3 repeats; first the router's own cost (about 40 min)
  util   one replica, Poisson arrivals of 512 + 256 token requests at 10% to 115% of the ceiling, GPU utilisation from NVML, 3 repeats (about 15 min)
  hang   one replica stopped politely 10 times in each of two ways: do its streams end? (about 12 min)
  stop   two replicas with long streams; one is killed, told to stop, or drained first, 3 repeats (about 20 min)
  cold   starts of one replica, timed from its log: weights in memory, on disk, nothing cached, no CUDA graphs, and waking from sleep, 3 repeats (about 12 min)
  ramp   a climbing load with one replica; the second is started by a rule on requests running, on requests waiting, or runs from the start, 2 repeats (about 30 min)
  lora   one replica: no adapter support, then 1, 8 and 32 adapters in use, 3 repeats (about 15 min); adapters from code/fl_adapters.py
FL_STUB=1 replaces vLLM by code/fl_stub.py (CPU, a dry run, on ports of its own); FL_QUICK=1 shortens every run. A dry run is
load too: it refuses to start while anyone holds the bench lock (their timings would feel it).
"""
import asyncio, json, os, re, signal, statistics, subprocess, sys, threading, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); RUNS = os.path.join(SRC, "runs")
WORLD = os.path.normpath(os.path.join(SRC, "..", "..", "src", "world")); sys.path[:0] = [WORLD, HERE]
import serve_lib as S, fl_client as C
STUB, QUICK = os.environ.get("FL_STUB") == "1", os.environ.get("FL_QUICK") == "1"
RAW = os.path.expanduser("~/kb_data/inference/l12" + ("/stub" if STUB else "")); os.makedirs(RAW, exist_ok=True)
if STUB:
    RUNS = RAW; S.gpu_ready = lambda i: True
BASE, REP, DEV = ["--gpu-memory-utilization", "0.9"], 1 if QUICK else 3, {"VLLM_SERVER_DEV_MODE": "1"}
PY = sys.executable
RP, PA, PB = (8030, 8031, 8032) if STUB else (8000, 8011, 8012)      # router, replica on card 0, replica on card 1; the stub never uses the bench's ports
ROUTER, MODEL = f"http://127.0.0.1:{RP}", S.MODEL_7B
r1 = lambda x, d=1: None if x is None else round(x, d)


class Server(S.Server):
    def __enter__(self):
        free(self.port); return super().__enter__()

    def command(self):
        return [PY, "-B", os.path.join(HERE, "fl_stub.py"), "--port", str(self.port)] if STUB else super().command()


def free(port):
    """Refuse a port that something already answers on: it may be another job's server."""
    import socket
    with socket.socket() as k:
        if k.connect_ex(("127.0.0.1", port)) == 0:
            raise RuntimeError(f"port {port} is taken by another process: not touching it")


def server(g, tag, args=(), env=None):
    return Server("vllm", MODEL, tag=f"l12_{tag}{g}", args=BASE + list(args), gpus=str(g), port=(PA, PB)[g], env=DEV | (env or {}))


class Router:
    def __init__(self, replicas=f"{PA},{PB}", policy="rr", w=100):
        self.cmd = ["nice", "-n", "15", PY, "-B", os.path.join(HERE, "fl_router.py"), "--port", str(RP), "--replicas", replicas, "--policy", policy, "--w", str(w)]

    def __enter__(self):
        free(RP); self.p = subprocess.Popen(self.cmd, env=dict(os.environ, PYTHONHASHSEED="0")); up = 0
        for _ in range(50):
            time.sleep(.2)
            try:
                if all(r["up"] for r in admin("state")["replicas"]):
                    return self
            except OSError:
                pass
        self.p.kill(); raise RuntimeError("router not up")

    def __exit__(self, *a):
        self.p.terminate(); self.p.wait(10)


def post(url, b=None, timeout=120):
    return urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(b or {}).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=timeout).read()


def admin(what, **b):
    return json.loads(post(f"{ROUTER}/admin/{what}", b))


def warm(port, n=24):
    asyncio.run(C.open_loop(f"http://127.0.0.1:{port}", MODEL, [i * .02 for i in range(n)], 512, 64, S.seed_for("l12warm", port, time.time())))


def other_card():
    """Memory in use (GiB) and utilisation of card 1, to note whether another job ran beside a card-0 test."""
    try:
        q = subprocess.check_output(["nvidia-smi", "-i", "1", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"], text=True).split(",")
        return [round(int(q[0]) / 1024, 1), int(q[1])]
    except Exception:
        return None


def save(name, d):
    d["environment"] = S.environment() if not STUB else {}; d["date"] = time.strftime("%Y-%m-%d")
    s = json.dumps(d, indent=0).replace(os.path.expanduser("~"), "~"); open(os.path.join(RUNS, f"fl_{name}.json"), "w").write(s); print("saved", name, len(s), flush=True)


def compact(recs):
    """Per request: due (s), first token after due (ms), end (s), replica, error."""
    return [[r1(r["due"], 2), r1(1e3 * (r["t"][0] - r["due"])) if r["t"] else None, r1(r.get("end"), 2), r["port"], r["err"]] for r in sorted(recs, key=lambda r: r["due"])]


class Watch:
    """Each second (or `period`): running, waiting, cache use of each port that answers, on the client's clock."""
    def __init__(self, ports, period=1.0):
        self.ports, self.period, self.rows, self.stop, self.t0 = list(ports), period, [], threading.Event(), time.perf_counter()

    def __enter__(self):
        self.th = threading.Thread(target=self.run, daemon=True); self.th.start(); return self

    def run(self):
        while not self.stop.is_set():
            t = time.perf_counter(); row = {"t": t}
            for p in self.ports:
                try:
                    m = S.metrics(p); row[str(p)] = [m.get("vllm:num_requests_running"), m.get("vllm:num_requests_waiting"), r1(m.get("vllm:kv_cache_usage_perc"), 4)]
                except Exception:
                    pass
            self.rows.append(row); self.stop.wait(max(0, self.period - (time.perf_counter() - t)))

    def __exit__(self, *a):
        self.stop.set(); self.th.join()

    def series(self, t0):
        return [{"t": r1(r["t"] - t0, 2), **{k: v for k, v in r.items() if k != "t"}} for r in self.rows]


def overhead_in():
    """The router's own cost: the same single requests straight to a replica and through the router (taken in turn, so a drift hits all three alike)."""
    v = {"direct": [], "rr": [], "score": []}
    for i in range(5 if QUICK else 40):
        for pol in v:
            if pol != "direct":
                admin("policy", policy=pol, w=100)
            v[pol].append(C.summary(asyncio.run(C.open_loop(ROUTER if pol != "direct" else f"http://127.0.0.1:{PA}", MODEL, [0], 4000, 16, S.seed_for("l12ov", pol, i)))))
    o = {p: {"ttft_p50": statistics.median(x["ttft_p50"] for x in q), "tpot_p50": statistics.median(x["tpot_p50"] for x in q), "n": len(q), "ttft_ms": [r1(x["ttft_p50"]) for x in q]} for p, q in v.items()}
    print("overhead", o, flush=True); return o


def overhead():
    """Alone, on one replica: both the direct and the routed requests reach the same engine."""
    with server(0, "over") as a, Router(str(PA)) as _:
        warm(PA); save("overhead", {"setup": "4,000 random tokens in, 16 out, one request at a time, 40 of each, in turn", "overhead": overhead_in(), "server": a.describe()})


def route_first():
    """Repeat 0 of route's private conversations again (the first one ran beside another job's browser checks)."""
    route(loads=(("own", 0),), reps=(0,), name="route_first")


def route_third():
    """Repeat 2 of route's shared-prompt conversations again, same seeds (browser checks ran beside it, 12:19 to 12:29)."""
    route(loads=(("shared", 2048),), reps=(2,), name="route_third")


def util_low():
    """util's lowest level again (browser checks ran beside two of its three repeats, 12:30 to 12:33)."""
    util(rates=(1.4,), name="util_low")


def route(loads=(("own", 0), ("shared", 2048)), reps=None, name="route"):
    out = {"setup": "conversations start at random moments (Poisson); each opens with 2,000 random tokens of its own (after a 2,048-token system prompt common to all, in 'shared'), 6 turns, each turn resends everything plus the answer (128 tokens) and 72 new tokens, think time exponential with mean 4 s; turns due in the first 20 s are left out of the times"}
    T, rate = (12, 1.0) if QUICK else (75, 4.0)
    with server(0, "route") as a, server(1, "route") as b, Router() as _:
        warm(PA); warm(PB)
        out["overhead"] = overhead_in()
        for load, shared in loads:
            out[load] = {}
            for rep in reps or range(REP):
                for pol, w in (("rr", 0), ("busy", 0), ("cache", 0), ("score", 100)):
                    S.touch_lock(); admin("policy", policy=pol, w=w); admin("reset")
                    for p in (PA, PB):
                        post(f"http://127.0.0.1:{p}/reset_prefix_cache")
                    m0 = {p: S.metrics(p) for p in (PA, PB)}
                    with Watch((PA, PB)) as wt:
                        t0 = time.perf_counter(); recs = asyncio.run(C.conversations(ROUTER, MODEL, rate, T, S.seed_for("l12route", load, rep), shared=shared))
                    m1 = {p: S.metrics(p) for p in (PA, PB)}
                    kept = [r for r in recs if r["due"] >= (2 if QUICK else 20)]
                    x = {"all": C.summary(recs), "kept": C.summary(kept), "later_turns": C.summary([r for r in kept if r["turn"] > 1]), "replicas": {}}
                    for p in m0:
                        d = lambda k: m1[p].get(k, 0) - m0[p].get(k, 0)
                        g = [r[str(p)] for r in wt.rows if str(p) in r]
                        x["replicas"][p] = {"prompt": d("vllm:prompt_tokens_total"), "hits": d("vllm:prefix_cache_hits_total"), "queries": d("vllm:prefix_cache_queries_total"), "out": d("vllm:generation_tokens_total"), "preempt": d("vllm:num_preemptions_total"),
                                            "running_max": max(v[0] or 0 for v in g), "waiting_max": max(v[1] or 0 for v in g), "kv_max": max(v[2] or 0 for v in g)}
                    log = admin("log")["log"]; x["decide_ms_p50"] = C.pct([l["decide_ms"] for l in log if "decide_ms" in l], 50)
                    x["clock"] = time.strftime("%H:%M:%S"); x["predicted_hits"] = sum(l.get("matched", 0) for l in log)
                    if rep == 0:
                        x["requests"] = compact(recs); x["gauges"] = wt.series(t0)
                    out[load].setdefault(pol, []).append(x); k = x["kept"]
                    print(load, rep, pol, "p50", r1(k["ttft_p50"]), "p90", r1(k["ttft_p90"]), "p99", r1(k["ttft_p99"]), "tpot", r1(k["tpot_p50"]), "ports", x["all"]["ports"], {p: (v["prompt"], v["hits"], v["waiting_max"], v["kv_max"]) for p, v in x["replicas"].items()}, "err", k["cut"], k["failed"], "late", r1(k["late_ms_max"]), "decide", r1(x["decide_ms_p50"], 2), flush=True)
        out["server"] = [a.describe(), b.describe()]
    save(name, out)


def util(rates=(1.4, 4, 8, 12, 14, 16), name="util"):
    out = {"setup": "one replica on card 0, 512 random tokens in, 256 out, Poisson arrivals; the first 15 s and the time after the last arrival are left out", "levels": {}}
    T = 20 if QUICK else 60
    with server(0, "util") as a:
        warm(PA)
        for rate in rates:
            for rep in range(REP):
                S.touch_lock(); ts = C.arrivals(lambda t: rate, T, S.seed_for("l12util", rate, rep))
                with S.Telemetry([0], 0.1) as tel, Watch((PA,), 0.25) as wt:
                    print(time.strftime("%H:%M:%S"), end=" "); w0, t0 = time.time(), time.perf_counter(); recs = asyncio.run(C.open_loop(f"http://127.0.0.1:{PA}", MODEL, ts, 512, 256, S.seed_for("l12util", rate, rep, "p")))
                lo = 5 if QUICK else 15
                u = [x for x in tel.samples if w0 + lo <= x["t"] <= w0 + T]; g = [r[str(PA)] for r in wt.rows if str(PA) in r and t0 + lo <= r["t"] <= t0 + T]
                x = C.summary([r for r in recs if r["due"] >= lo]) | {"arrivals": len(ts), "util_mean": statistics.fmean(z["util"] for z in u), "power_mean": statistics.fmean(z["power_w"] for z in u), "mem_gib": u[0]["mem_used_gib"],
                      "running_mean": statistics.fmean(z[0] for z in g), "waiting_mean": statistics.fmean(z[1] for z in g), "waiting_max": max(z[1] for z in g), "kv_mean": statistics.fmean(z[2] for z in g), "idle_share": sum(z[0] == 0 for z in g) / len(g)}
                x["card1"] = other_card(); out["levels"].setdefault(str(rate), []).append(x)
                print("util", rate, rep, {k: r1(x[k], 3) for k in ("util_mean", "power_mean", "running_mean", "waiting_mean", "kv_mean", "idle_share", "ttft_p50", "ttft_p99", "tpot_p50")}, flush=True)
        out["server"] = a.describe()
    save(name, out)


EXIT_LIMIT, DRAIN_LIMIT = 30, 60       # seconds; 30 s is also Kubernetes' default patience before it kills


def wait_exit(proc, limit):
    """Wait for a server to exit; after `limit` seconds kill it, as an orchestrator would. True: the limit was reached (a result, not a failure)."""
    try:
        proc.wait(limit); return False
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL); proc.wait(20); return True


def hang():
    """How often does a polite stop leave streams hanging? One replica on card 0, 30 long streams, SIGTERM after 5 s, 10 repeats of each way:
    group (every process of the server gets the signal, as our stop() and a terminal do) and main (only the main process, as Kubernetes does)."""
    out = {"setup": "one replica on card 0, 30 requests at once (512 in, 1,024 out), SIGTERM 5 s later; the streams and the process are watched for 15 s, then the process is killed", "group": [], "main": []}
    for rep in range(10):
        for how in ("group", "main"):
            S.touch_lock(); b = server(0, "hang"); ev = {}
            with b:
                warm(PA)

                async def side(t0):
                    loop = asyncio.get_running_loop(); await asyncio.sleep(5); t = time.perf_counter()
                    os.killpg(b.proc.pid, signal.SIGTERM) if how == "group" else os.kill(b.proc.pid, signal.SIGTERM)
                    await asyncio.sleep(3)
                    ev["alive_3s"] = b.proc.poll() is None
                    try:
                        ev["health_3s"] = await loop.run_in_executor(None, lambda: urllib.request.urlopen(f"http://127.0.0.1:{PA}/health", timeout=2).status)
                    except Exception as e:
                        ev["health_3s"] = type(getattr(e, "reason", e)).__name__
                    ev["exit_limit_hit"] = await loop.run_in_executor(None, wait_exit, b.proc, 12); ev["exit_s"] = round(time.perf_counter() - t, 2)
                recs = asyncio.run(C.open_loop(f"http://127.0.0.1:{PA}", MODEL, [0.01 * i for i in range(30)], 512, 1024, S.seed_for("l12hang", rep), side))
            ends = [r["end"] - 5 for r in recs]
            x = {"card1": other_card(), "events": ev, "streams": {e: sum(str(r["err"]) == e for r in recs) for e in {str(r["err"]) for r in recs}}, "last_token_s": r1(max(r["t"][-1] for r in recs if r["t"]) - 5, 2), "stream_closed_s": [r1(min(ends), 2), r1(max(ends), 2)]}
            out[how].append(x); print("hang", rep, how, x, flush=True); time.sleep(2)
    save("hang", out)


def stop():
    out = {"setup": "two replicas behind the router (fewest in flight), Poisson arrivals at 4 a second, 512 tokens in, 1,024 out, for 50 s; at 20 s the replica on card 1 is stopped in one of three ways"}
    T, at = (14, 5) if QUICK else (50, 20)
    with server(0, "stop") as a:
        warm(PA)
        for rep in range(REP):
            for how in ("kill", "term", "drain"):
                S.touch_lock(); b = server(1, "stop"); ev = {}
                with b, Router(policy="busy") as _:
                    warm(PB)

                    async def side(t0):
                        loop = asyncio.get_running_loop(); now = lambda: round(time.perf_counter() - t0, 2)
                        await asyncio.sleep(at); ev["at"] = now(); st = await loop.run_in_executor(None, admin, "state"); ev["inflight"] = {r["port"]: r["inflight"] for r in st["replicas"]}
                        if how == "drain":
                            await loop.run_in_executor(None, lambda: admin("drain", port=PB))
                            while now() < at + DRAIN_LIMIT:
                                n = [r["inflight"] for r in (await loop.run_in_executor(None, admin, "state"))["replicas"] if r["port"] == PB][0]
                                if n == 0:
                                    break
                                await asyncio.sleep(.1)
                            ev["empty"] = now(); ev["drain_limit_hit"] = n > 0
                        os.killpg(b.proc.pid, signal.SIGKILL) if how == "kill" else os.kill(b.proc.pid, signal.SIGTERM)     # SIGTERM to the main process only, as Kubernetes does
                        ev["exit_limit_hit"] = await loop.run_in_executor(None, wait_exit, b.proc, EXIT_LIMIT); ev["gone"] = now()
                    ts = C.arrivals(lambda t: 4, T, S.seed_for("l12stop", rep))
                    recs = asyncio.run(C.open_loop(ROUTER, MODEL, ts, 512, 1024, S.seed_for("l12stop", rep, "p"), side))
                    retried = sum(l.get("tries", 1) > 1 for l in admin("log")["log"])
                x = {"events": ev, "all": C.summary(recs), "retried": retried, "after": C.summary([r for r in recs if r["due"] >= at]), "before": C.summary([r for r in recs if r["due"] < at]), "cut_tokens": [len(r["ids"]) for r in recs if r["err"]], "errors": sorted({str(r["err"]) for r in recs if r["err"]})}
                x["requests"] = compact(recs) if rep == 0 else None
                out.setdefault(how, []).append(x); print("stop", rep, how, ev, "cut", x["all"]["cut"], "failed", x["all"]["failed"], "retried", retried, x["errors"], "ttft", r1(x["after"]["ttft_p50"]), r1(x["after"]["ttft_p99"]), "tpot", r1(x["before"]["tpot_p50"]), r1(x["after"]["tpot_p50"]), flush=True)
                time.sleep(3)
        out["server"] = a.describe()
    save("stop", out)


MARKS = [("engine", r"Initializing a V1 LLM engine"), ("load0", r"Loading model from scratch"), ("load1", r"Model loading took"), ("comp0", r"Starting torch.compile"), ("comp1", r"torch.compile and initial profiling"), ("graph0", r"Capturing CUDA graphs"), ("graph1", r"Graph capturing finished"), ("init", r"init engine \("), ("http", r"Application startup complete")]


def cold_one(tag, args=(), env=None, drop=False):
    snap = subprocess.check_output(["sh", "-c", f"ls -d ~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/{S.REVISIONS[MODEL]}"], text=True).strip()
    files = [os.path.realpath(os.path.join(snap, f)) for f in os.listdir(snap) if f.endswith(".safetensors")]
    if drop:
        for f in files:                       # hand the file's pages back to the system: the next read comes from the SSD
            fd = os.open(f, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    cached = [int(x) for x in subprocess.check_output(["fincore", "-b", "-n", "-o", "RES"] + files, text=True).split()]
    free(PA); s = server(0, "cold_" + tag, args, env); s.cmd = s.command(); ev = {}
    t0 = time.perf_counter(); p = subprocess.Popen(s.cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=S.engine_env(s.venv, "0") | s.extra_env, start_new_session=True, cwd=S.LOGS)
    log = open(s.log, "wb")

    def read():
        for line in iter(lambda: p.stdout.read1(65536), b""):
            t = time.perf_counter() - t0; log.write(line); x = line.decode(errors="replace")
            for k, pat in MARKS:
                if k not in ev and re.search(pat, x):
                    ev[k] = round(t, 2)
    th = threading.Thread(target=read, daemon=True); th.start()
    try:
        while time.perf_counter() - t0 < 240:
            try:
                if urllib.request.urlopen(f"http://127.0.0.1:{PA}/health", timeout=1).status == 200:
                    break
            except Exception:
                time.sleep(.05)
            if p.poll() is not None:
                raise RuntimeError("died: " + s.tail())
        ev["healthy"] = round(time.perf_counter() - t0, 2)
        f = asyncio.run(C.open_loop(f"http://127.0.0.1:{PA}", MODEL, [0], 512, 16, S.seed_for("l12cold", tag, t0)))[0]; ev["first_token"] = round(ev["healthy"] + f["t"][0], 2); ev["first_ttft_ms"] = r1(1e3 * f["t"][0])
        f = asyncio.run(C.open_loop(f"http://127.0.0.1:{PA}", MODEL, [0], 512, 16, S.seed_for("l12cold2", tag, t0)))[0]; ev["second_ttft_ms"] = r1(1e3 * f["t"][0])
        ev["weights_cached_gb"] = round(sum(cached) / 1e9, 2)
        if tag == "sleep":
            ev["sleep"] = []
            for _ in range(3):
                t = time.perf_counter(); post(f"http://127.0.0.1:{PA}/sleep?level=1"); t1 = time.perf_counter(); time.sleep(1)
                mem = S.nvml().nvmlDeviceGetMemoryInfo(S.nvml().nvmlDeviceGetHandleByIndex(0)).used / 2**30
                t2 = time.perf_counter(); post(f"http://127.0.0.1:{PA}/wake_up"); t3 = time.perf_counter()
                f = asyncio.run(C.open_loop(f"http://127.0.0.1:{PA}", MODEL, [0], 512, 16, S.seed_for("l12wake", t)))[0]
                ev["sleep"].append({"sleep_s": round(t1 - t, 2), "asleep_gib": round(mem, 2), "wake_s": round(t3 - t2, 2), "ttft_ms": r1(1e3 * f["t"][0])})
    finally:
        os.killpg(p.pid, signal.SIGTERM)
        try:
            p.wait(40)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.wait(20)
        th.join(5); log.close()
    x = S.parse_log("vllm", s.log); t = open(s.log, errors="replace").read()
    for k, pat in (("weights_s", r"Loading weights took ([\d.]+)"), ("compile_s", r"warmup run together took ([\d.]+)")):
        m = re.search(pat, t); ev[k] = float(m.group(1)) if m else None
    ev |= {k: x.get(k) for k in ("load_s", "graph_capture_s", "init_engine_s", "weights_gib")}
    print("cold", tag, ev, flush=True); time.sleep(4); return ev


def cold():
    """Starts are CPU and disk work, so ask everyone for a quiet machine while they run."""
    q = os.path.expanduser("~/kb_data/inference/scratch/QUIET")
    if not STUB:
        open(q, "w").write("inf-l12: cold starts being timed, until about " + time.strftime("%H:%M", time.localtime(time.time() + 1200)) + "\n")
    try:
        cold_all()
    finally:
        if not STUB:
            os.remove(q)


def cold_all():
    import shutil
    out = {"setup": "one replica on card 0, started again and again; 'weights_cached_gb' is what of the 15.2 GB of files was in system memory at the start (fincore)"}
    fresh = os.path.join(RAW, "fresh_cache")
    for rep in range(REP):
        S.touch_lock(); shutil.rmtree(fresh, ignore_errors=True)
        for tag, kw in (("memory", {}), ("disk", {"drop": True}), ("first", {"drop": True, "env": {"VLLM_CACHE_ROOT": fresh}}), ("nograph", {"args": ["--compilation-config", '{"cudagraph_mode": "NONE"}']}), ("sleep", {"args": ["--enable-sleep-mode"]})):
            out.setdefault(tag, []).append(cold_one(tag, **kw))
    shutil.rmtree(fresh, ignore_errors=True)
    save("cold", out)


def ramp():
    """Rate: 6 a second for 30 s, climbing evenly to 20 over 120 s, then 20 for 60 s. One replica's ceiling is about 14 (lesson 5)."""
    lo, hi, h, cl, end = (6, 20, 30, 120, 60) if not QUICK else (4, 8, 5, 10, 5)
    rate = lambda t: lo if t < h else hi if t > h + cl else lo + (hi - lo) * (t - h) / cl
    T = h + cl + end; RULE = {"running": lambda g: g[0] >= 64, "waiting": lambda g: g[1] >= 5}
    out = {"setup": f"512 tokens in, 256 out, Poisson arrivals: {lo} a second for {h} s, climbing evenly to {hi} over {cl} s, then {hi} for {end} s; router: fewest in flight; the rule is read once a second", "rate": [lo, hi, h, cl, end], "rules": {"running": 64, "waiting": 5}}
    for rep in range(1 if QUICK else 2):
        for rule in ("running", "waiting", "always"):
            with server(0, "ramp") as a, Router(str(PA), policy="busy") as _:
                S.touch_lock(); warm(PA); b = server(1, "ramp"); ev = {}
                try:
                    if rule == "always":
                        b.__enter__(); warm(PB); admin("add", port=PB)
                    wt = Watch((PA, PB))

                    async def side(t0):
                        if rule == "always":
                            return
                        loop = asyncio.get_running_loop(); now = lambda: round(time.perf_counter() - t0, 2)
                        while now() < T:
                            await asyncio.sleep(1)
                            g = [r[str(PA)] for r in wt.rows[-2:] if str(PA) in r]
                            if g and RULE[rule](g[-1]):
                                break
                        else:
                            return
                        ev["asked"] = now(); await loop.run_in_executor(None, b.__enter__); ev["healthy"] = now()
                        await loop.run_in_executor(None, lambda: admin("add", port=PB)); ev["added"] = now()
                    ts = C.arrivals(rate, T, S.seed_for("l12ramp", rep))
                    with wt:
                        t0 = time.perf_counter(); recs = asyncio.run(C.open_loop(ROUTER, MODEL, ts, 512, 256, S.seed_for("l12ramp", rep, "p"), side))
                finally:
                    b.stop()
                x = {"events": ev, "all": C.summary(recs), "requests": compact(recs), "gauges": wt.series(t0)}
                out.setdefault(rule, []).append(x); print("ramp", rep, rule, ev, {k: r1(v, 3) for k, v in x["all"].items() if not isinstance(v, dict)}, x["all"]["ports"], flush=True)
            time.sleep(3)
    save("ramp", out)


def lora():
    ad = os.path.join(RAW if not STUB else os.path.dirname(RAW), "adapters"); N = 32; out = {"setup": "one replica on card 0, 512 random tokens in, 128 out, closed loop; adapters: rank 16 on the attention projections, random numbers (cost only); each request names one adapter, dealt out in turn"}
    mods = ["--lora-modules"] + [f"a{i}={ad}/a{i}" for i in range(N)]
    for tag, args, sets in (("off", [], (0,)), ("on8", ["--enable-lora", "--max-loras", "8", "--max-lora-rank", "16", "--max-cpu-loras", "32"] + mods, (0, 1, 8, 32))):
        with server(0, "lora_" + tag, args) as a:
            warm(PA); out[tag] = {"kv_tokens": a.info.get("kv_tokens"), "ready_s": round(a.ready_s, 1), "weights_gib": a.info.get("weights_gib")}
            for users in (1, 64):
                for k in sets:
                    v = []
                    for rep in range(REP):
                        S.touch_lock(); n = 12 if users == 1 else (64 if QUICK else 384); rng = __import__("random").Random(S.seed_for("l12lora", tag, users, k, rep)); P = [C.ids(rng, 512) for _ in range(n)]

                        async def go():
                            sem = asyncio.Semaphore(users)
                            async with C.session() as s:
                                t0 = time.perf_counter()

                                async def g(i):
                                    async with sem:
                                        return await C.one(s, f"http://127.0.0.1:{PA}", MODEL if k == 0 else f"a{i % k}", P[i], 128, time.perf_counter() - t0, t0)
                                return await asyncio.gather(*[g(i) for i in range(n)])
                        r = asyncio.run(go()); x = C.summary(r); x["out_tok_s"] = sum(len(q["t"]) for q in r) / x["span_s"]; v.append(x)
                    out[tag][f"u{users}_k{k}"] = v; print("lora", tag, users, k, [r1(x["out_tok_s"]) for x in v], [r1(x["tpot_p50"], 2) for x in v], [r1(x["ttft_p50"]) for x in v], [x["failed"] for x in v], flush=True)
            if tag == "on8":                  # each adapter really changes the answer
                p = C.ids(__import__("random").Random(5), 64)

                async def few():
                    async with C.session() as s:
                        return [(await C.one(s, f"http://127.0.0.1:{PA}", m, p, 16, 0, time.perf_counter()))["ids"] for m in (MODEL, "a0", "a1", MODEL)]
                z = asyncio.run(few()); out["differ"] = {"base_repeat_equal": z[0] == z[3], "a0_vs_base": z[0] != z[1], "a1_vs_a0": z[1] != z[2]}; print(out["differ"])
            out[tag]["server"] = a.describe()
    save("lora", out)


def lora_check():
    """Are the adapters really different, and is each request served by the one it names? 6 prompts under the base and 8 adapters, alone, then all 54 at once in one mixed batch."""
    import random
    ad = os.path.join(RAW, "adapters"); names = [MODEL] + [f"a{i}" for i in range(8)]; P = [C.ids(random.Random(500 + i), 64) for i in range(6)]
    with server(0, "lora_check", ["--enable-lora", "--max-loras", "8", "--max-lora-rank", "16", "--lora-modules"] + [f"a{i}={ad}/a{i}" for i in range(8)]) as a:
        async def ask(together):
            async with C.session() as s:
                t0 = time.perf_counter(); q = [(m, i) for m in names for i in range(6)]; f = lambda m, i: C.one(s, f"http://127.0.0.1:{PA}", m, P[i], 32, 0, t0)
                r = await asyncio.gather(*[f(m, i) for m, i in q]) if together else [await f(m, i) for m, i in q]
                return {k: x["ids"] for k, x in zip(q, r)}
        one, again, mix = asyncio.run(ask(False)), asyncio.run(ask(False)), asyncio.run(ask(True))
        ps = [(m, n) for j, m in enumerate(names) for n in names[j + 1:]]
        out = {"setup": "32 greedy tokens for each of 6 random prompts under the base and 8 adapters", "pairs_that_differ_on_some_prompt": sum(any(one[m, i] != one[n, i] for i in range(6)) for m, n in ps), "pairs": len(ps),
               "answers_differing": sum(one[m, i] != one[n, i] for m, n in ps for i in range(6)), "answers_compared": 6 * len(ps),
               "repeat_equal": sum(one[k] == again[k] for k in one), "mixed_equals_alone": sum(one[k] == mix[k] for k in one), "answers": len(one), "server": a.describe()}
    print({k: v for k, v in out.items() if k != "server"}, flush=True); save("lora_check", out)


STEPS = {"lora_check": lora_check, "route": route, "route_first": route_first, "route_third": route_third, "util_low": util_low, "overhead": overhead, "util": util, "stop": stop, "hang": hang, "cold": cold, "ramp": ramp, "lora": lora}
if __name__ == "__main__":
    if STUB:
        import glob
        held = [open(f).read().strip() for f in glob.glob(os.path.expanduser("~/kb_data/inference/scratch/locks/bench*/*"))]
        if any(not h.startswith("inf-l12") for h in held):
            sys.exit(f"bench lock held ({held[0]}): no dry run beside someone else's timings")
    S.require_lock(); bad = []
    for s in sys.argv[1:]:
        t = time.time(); print(f"=== {s} {time.strftime('%H:%M:%S')}", flush=True)
        try:
            STEPS[s]()
        except Exception as e:
            import traceback; traceback.print_exc(); bad.append(s); print("FAILED", s, repr(e)[-1500:], flush=True)
        print(f"=== {s} done in {time.time() - t:.0f} s", flush=True); time.sleep(3)
    print("ALL DONE; failed:", bad, flush=True)
