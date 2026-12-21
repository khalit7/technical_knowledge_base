"""l5_vllm.py: lesson 5's own runs on the desk (vLLM 0.35.0, Qwen2.5-7B-Instruct in bf16, GPU 0, FlashAttention 2, vLLM's
default backend here, --gpu-memory-utilization 0.9; the world's harness serve_lib.py, unchanged). Rough timings.

  cd src/code; KB_SCRATCH=~/kb_data/inference/scratch sh ../../../src/world/gpu.sh inf-l5 <venv>/bin/python l5_vllm.py <step>...

Steps (each writes ../runs/l5_<step>.json):
  budget  The token budget as a knob. The world's chunk run (16 users streaming 1,024-token chat answers, chat workload,
          end-of-sequence ignored, 32 requests; 4 long documents of 12,000 tokens plus the request sent one after another
          from 5 s in, 8 tokens out each) at budgets (max_num_batched_tokens) of 512, 1,024, 4,096 and 8,192 with chunked
          prefill on. The world has 2,048 (the default) and off. The prefix cache is emptied before each repeat. 3 repeats.
  open    Latency against offered load: Poisson arrivals (an open loop: each request is sent at its moment whatever the
          server is doing) at 2 to 18 requests/s, 60 s of arrivals each, 512 random tokens in, 256 out (end-of-sequence
          ignored), a fresh seed per rate and repeat; vLLM's running and waiting gauges polled every 0.25 s (Little's law).
          3 repeats. Then the closed loop at 256 users (1,024 requests), each request's send time and first token kept, to
          see the first wave.
  co      Coordinated omission. Short requests (256 random tokens in, 16 out). A closed loop of 4 users, then an open loop
          at the closed loop's own measured rate; in both, the server's processes are paused (SIGSTOP, then SIGCONT) for
          3.0 s half-way through: a stand-in for any stall. 3 repeats.
  bench   `vllm bench serve` (vLLM 0.35.0, the same server): its default (request rate inf: every request sent at time 0),
          --max-concurrency 64 (a closed loop) and --request-rate 12 (Poisson), 512 random tokens in, 256 out, 512 prompts;
          then the same 128 prompts twice with the default --seed 0 (the second run finds them in the prefix cache), then
          again after /reset_prefix_cache. Before any warm-up: the first 5 requests after start, one at a time.
"""
import asyncio, json, os, signal, statistics, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

OUT = os.path.join(HERE, "..", "runs")
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]           # the desk's one deliberate setting (world README, "The engines")
REPEATS = 3


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data
    s = json.dumps(data, separators=(",", ":"), default=str).replace(os.path.expanduser("~"), "~")   # no home path in a committed file
    p = os.path.join(OUT, name + ".json")
    if len(s) > 900_000:
        raise ValueError(f"{name}: {len(s)} bytes")
    open(p, "w").write(s)
    print("saved", p, len(s) // 1024, "KiB", flush=True)


def describe(srv):
    return json.loads(json.dumps(srv.describe(), default=str).replace(os.path.expanduser("~"), "~"))


FIELDS = ["sent_s", "ttft_ms", "e2e_ms", "out", "tpot_ms", "max_gap_ms"]


def compact(recs, t0):
    """Per request, a list FIELDS: send time (s from start), first token and end (ms after send), output tokens, TPOT and
    the longest gap in its stream (ms)."""
    rows = []
    for r in recs:
        if r.get("error") or not r.get("chunks"):
            rows.append([None, None, None, 0, None, None, r.get("error")])
            continue
        c = r["chunks"]
        n = r["out_len"]
        tp = (c[-1][0] - c[0][0]) / (n - c[0][1]) * 1e3 if n - c[0][1] > 0 else None
        gaps = [(b[0] - a[0]) * 1e3 for a, b in zip(c, c[1:])]
        rows.append([round(r["sent"] - t0, 4), round((c[0][0] - r["sent"]) * 1e3, 2), round((r["done"] - r["sent"]) * 1e3, 2),
                     n, round(tp, 3) if tp else None, round(max(gaps), 2) if gaps else None])
    return rows


def drive(srv, reqs, concurrency, rate=None, seed=0, during=None):
    """serve_lib's client (_drive), with every request kept compactly and vLLM's gauges kept as a time series.
    during: optional function(t0) started in a thread when the load starts (the stall in step co)."""
    S.touch_lock()
    base = f"http://127.0.0.1:{srv.port}"
    m0 = S.metrics(srv.port)
    with S.GaugeWatch(srv.engine, srv.port) as gw:
        t0w, t0 = time.time(), time.perf_counter()
        th = None
        if during:
            th = threading.Thread(target=during, args=(t0,), daemon=True)
            th.start()
        recs = asyncio.run(S._drive(base, srv.model, reqs, concurrency, rate, "logprobs", 0.0, seed))
        t1 = time.perf_counter()
        if th:
            th.join()
    m1 = S.metrics(srv.port)
    S.touch_lock()
    gauges = [[round(g["t"] - t0w, 3), g.get("running"), g.get("waiting"),
               round(g["kv_usage"], 4) if g.get("kv_usage") is not None else None] for g in gw.rows]   # t, running, waiting, kv
    return {"summary": S.summarize(recs, t0, t1), "metrics": S.metrics_diff("vllm", m0, m1), "requests": compact(recs, t0),
            "gauges": gauges, "duration_s": t1 - t0}


def slim_summary(s):
    return {k: s[k] for k in ("requests", "completed", "errors", "duration_s", "in_tokens", "out_tokens", "out_tok_s", "req_s",
                              "ttft_ms", "tpot_ms", "itl_ms", "e2e_ms")}


# ------------------------------------------------------------------ budget
def step_budget():
    chats = S.text_requests(os.path.join(WORLD, "workloads", "chat.jsonl"), out_len=1024, ignore_eos=True)
    docs = S.text_requests(os.path.join(WORLD, "workloads", "long_document.jsonl"), out_len=8, ignore_eos=True)
    out = {"setup": "as the world's chunk step: 16 users streaming chat answers (chat workload, 1,024 tokens each, eos ignored, "
                    "32 requests) while 4 long documents (12,000-token document + request, 8 tokens out) are sent one after "
                    "another from 5 s in; chunked prefill on, budget max_num_batched_tokens as named", "runs": {}}
    for budget in (512, 1024, 4096, 8192):
        with S.Server("vllm", M, tag=f"l5_budget_{budget}",
                      args=BASE + ["--max-model-len", "16384", "--max-num-batched-tokens", str(budget)],
                      env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
            S.warmup(srv)
            reps = []
            for rep in range(REPEATS):
                S.reset_prefix_cache(srv)
                k = (rep * 32) % (len(chats) - 32)
                r = S.run_mixed(srv, [{"name": "chat", "reqs": chats[k:k + 32], "concurrency": 16},
                                      {"name": "docs", "reqs": docs[rep % 2 * 4: rep % 2 * 4 + 4], "concurrency": 1,
                                       "delay_s": 5}], keep_tokens=(rep == 0))
                c, d = r["loads"]["chat"]["summary"], r["loads"]["docs"]["summary"]
                print(budget, "chat itl med/p99/max", round(c["itl_ms"]["median"], 1), round(c["itl_ms"]["p99"], 1),
                      round(c["itl_ms"]["max"], 1), "| doc ttft med", round(d["ttft_ms"]["median"], 1),
                      "| chat tok/s", round(c["out_tok_s"]), flush=True)
                rr = {"chat": slim_summary(c), "docs": slim_summary(d), "metrics": r["metrics"], "gauges": r["gauges"]}
                if rep == 0:
                    rr["chat_streams"] = r["loads"]["chat"]["requests"][:6]
                    rr["doc_requests"] = r["loads"]["docs"]["requests"]
                reps.append(rr)
            out["runs"][str(budget)] = {"repeats": reps, "server": describe(srv)}
    save("l5_budget", out)


# ------------------------------------------------------------------ open
RATES = (2, 4, 8, 12, 14, 15, 16, 18)


def step_open():
    out = {"fields": FIELDS, "setup": "Poisson arrivals at the named rate for 60 s (rate x 60 requests), 512 random tokens in, 256 out, eos "
                    "ignored, greedy; gauges every 0.25 s", "rates": {}}
    with S.Server("vllm", M, tag="l5_open", args=BASE) as srv:
        S.warmup(srv)
        for rate in RATES:
            reps = []
            for rep in range(REPEATS):
                n = rate * 60
                seed = S.seed_for("l5_open", rate, rep)
                reqs = S.random_requests(n, 512, 256, seed=seed)
                r = drive(srv, reqs, 10 ** 6, rate=rate, seed=seed)
                s = r["summary"]
                print(f"rate {rate} rep {rep}: done {s['completed']} out tok/s {s['out_tok_s']:.0f} ttft med {s['ttft_ms']['median']:.0f}"
                      f" p99 {s['ttft_ms']['p99']:.0f} tpot med {s['tpot_ms']['median']:.1f} p99 {s['tpot_ms']['p99']:.1f}"
                      f" run max {max((g[1] or 0) for g in r['gauges'])} wait max {max((g[2] or 0) for g in r['gauges'])}",
                      flush=True)
                r["summary"] = slim_summary(s)
                reps.append(r)
            save(f"l5_open_r{rate}", {"setup": out["setup"], "rate": rate, "fields": FIELDS, "repeats": reps})
        # the closed loop at 256 users: the first wave
        reqs = S.random_requests(1024, 512, 256, seed=S.seed_for("l5_wave", 256))
        r = drive(srv, reqs, 256)
        r["summary"] = slim_summary(r["summary"])
        save("l5_open_closed256", {"setup": "closed loop, 256 users, 1,024 requests, 512 random in, 256 out", "fields": FIELDS, "run": r})
        out["closed256_summary"] = r["summary"]
        print("closed 256:", r["summary"]["ttft_ms"], flush=True)
        out["server"] = describe(srv)
    save("l5_open", out)


def step_even():
    """How much of the knee is chance bunching? The open sweep's workload (512 random tokens in, 256 out) with evenly
    spaced arrivals at 12, 14 and 15 a second, rate x 60 requests, 3 repeats. serve_lib draws each gap with
    Random.expovariate(rate); here that call is replaced, in this process only, by the mean gap 1/rate."""
    import random as _r
    out = {"fields": FIELDS, "setup": "evenly spaced arrivals (gap 1/rate) at the named rate, rate x 60 requests, 512 random "
                                      "tokens in, 256 out, eos ignored, greedy; gauges every 0.25 s", "rates": {}}
    orig = _r.Random.expovariate
    _r.Random.expovariate = lambda self, lambd: 1.0 / lambd
    try:
        with S.Server("vllm", M, tag="l5_even", args=BASE) as srv:
            S.warmup(srv)
            for rate in (12, 14, 15):
                reps = []
                for rep in range(3):
                    seed = S.seed_for("l5_even", rate, rep)
                    r = drive(srv, S.random_requests(rate * 60, 512, 256, seed=seed), 10 ** 6, rate=rate, seed=seed)
                    s_ = r["summary"]
                    print(f"even rate {rate} rep {rep}: tpot med {s_['tpot_ms']['median']:.1f} p99 {s_['tpot_ms']['p99']:.1f} "
                          f"ttft med {s_['ttft_ms']['median']:.0f} p99 {s_['ttft_ms']['p99']:.0f} run max "
                          f"{max((g[1] or 0) for g in r['gauges'])} wait max {max((g[2] or 0) for g in r['gauges'])} "
                          f"dur {r['duration_s']:.1f}", flush=True)
                    r["summary"] = slim_summary(s_)
                    reps.append(r)
                out["rates"][str(rate)] = reps
            out["server"] = describe(srv)
    finally:
        _r.Random.expovariate = orig
    save("l5_even", out)


def _steps_from_chunks(recs, t0, lo, hi, gap_ms=5.0):
    """Rebuild the engine's steps from the client's token arrivals: every running request gets its token at the end of
    each step, so the arrivals come in clusters, one per step; a gap of more than gap_ms between two arrivals starts the next
    cluster. A cluster that holds some request's first token ended a step that carried a prompt piece (a 512-token prompt
    fits whole beside 256 decodes in the 2,048-token budget). Returns per step in [lo, hi) s: [start s, arrivals, firsts]."""
    ev = []
    for r in recs:
        c = r.get("chunks") or []
        for i, (t, n) in enumerate(c):
            ev.append((t - t0, i == 0))
    ev.sort()
    cl, cur = [], None
    for t, first in ev:
        if cur is None or (t - cur[1]) * 1e3 > gap_ms:
            cur = [t, t, 0, 0]
            cl.append(cur)
        cur[1] = t
        cur[2] += 1
        cur[3] += int(first)
    rows = [[round(c[0], 4), c[2], c[3], round((c[1] - c[0]) * 1e3, 2)] for c in cl if lo <= c[0] < hi]
    return rows


def step_steps():
    """Is a step that carries a prompt piece slower? The 512-in, 256-out workload at the cap in three patterns on one
    server start: a closed loop of 256 users (1,024 requests), Poisson arrivals at 18 a second and evenly spaced arrivals at
    15 a second (rate x 60 requests); steps rebuilt from the client's token arrivals in a window with the batch full."""
    import random as _r
    out = {"setup": "steps rebuilt from token arrival clusters (gap > 5 ms starts a step); per step [start s, token "
                    "arrivals, first tokens, cluster spread ms]; window with the batch full", "runs": {}}
    orig = _r.Random.expovariate
    with S.Server("vllm", M, tag="l5_steps", args=BASE) as srv:
        S.warmup(srv)
        for name, n, conc, rate, even, win in (("closed256", 1024, 256, None, False, (10, 40)),
                                               ("poisson18", 18 * 60, 10 ** 6, 18, False, (25, 55)),
                                               ("even15", 15 * 60, 10 ** 6, 15, True, (25, 55))):
            seed = S.seed_for("l5_steps", name, 0)
            reqs = S.random_requests(n, 512, 256, seed=seed)
            base = f"http://127.0.0.1:{srv.port}"
            if even:
                _r.Random.expovariate = lambda self, lambd: 1.0 / lambd
            try:
                S.touch_lock()
                with S.GaugeWatch(srv.engine, srv.port) as gw:
                    t0w, t0 = time.time(), time.perf_counter()
                    recs = asyncio.run(S._drive(base, srv.model, reqs, conc, rate, "logprobs", 0.0, seed))
                    t1 = time.perf_counter()
            finally:
                _r.Random.expovariate = orig
            S.touch_lock()
            rows = _steps_from_chunks(recs, t0, *win)
            gauges = [[round(g["t"] - t0w, 3), g.get("running"), g.get("waiting"),
                       round(g["kv_usage"], 4) if g.get("kv_usage") is not None else None] for g in gw.rows]
            ends = [r["done"] - t0 for r in recs if not r.get("error")]
            done_win = sum(1 for e in ends if win[0] <= e < win[1]) / (win[1] - win[0])
            dt = [(b[0] - a[0]) * 1e3 for a, b in zip(rows, rows[1:])]
            wp = [d for a, d in zip(rows, dt) if a[2] > 0]
            np_ = [d for a, d in zip(rows, dt) if a[2] == 0]
            print(f"{name}: steps {len(rows)}, with prompt {len(wp)} ({len(wp) / max(1, len(dt)):.0%}), step mean {statistics.fmean(dt):.1f} "
                  f"with {statistics.fmean(wp) if wp else 0:.1f} without {statistics.fmean(np_) if np_ else 0:.1f} ms, arrivals/step "
                  f"{statistics.median([r[1] for r in rows])}, completions/s in window {done_win:.2f}", flush=True)
            out["runs"][name] = {"window_s": win, "steps": rows, "gauges": gauges, "completions_per_s_window": done_win,
                                 "summary": slim_summary(S.summarize(recs, t0, t1))}
        out["server"] = describe(srv)
    save("l5_steps", out)


def step_short():
    """Does the arriving prompts' prefill explain the rising time per token? The open sweep's arrivals at 12 and 16 a
    second again, with 16-token prompts instead of 512 (same 256-token answers), 2 repeats each."""
    out = {"fields": FIELDS, "setup": "Poisson arrivals at the named rate, rate x 60 requests, 16 random tokens in, 256 out, "
                                      "eos ignored, greedy; gauges every 0.25 s", "rates": {}}
    with S.Server("vllm", M, tag="l5_short", args=BASE) as srv:
        S.warmup(srv)
        for rate in (12, 16):
            reps = []
            for rep in range(2):
                seed = S.seed_for("l5_short", rate, rep)
                r = drive(srv, S.random_requests(rate * 60, 16, 256, seed=seed), 10 ** 6, rate=rate, seed=seed)
                s = r["summary"]
                print(f"short rate {rate} rep {rep}: done {s['completed']} tpot med {s['tpot_ms']['median']:.1f} "
                      f"p99 {s['tpot_ms']['p99']:.1f} ttft p99 {s['ttft_ms']['p99']:.0f} wait max "
                      f"{max((g[2] or 0) for g in r['gauges'])} dur {r['duration_s']:.1f}", flush=True)
                r["summary"] = slim_summary(s)
                reps.append(r)
            out["rates"][str(rate)] = reps
        out["server"] = describe(srv)
    save("l5_short", out)


# ------------------------------------------------------------------ co
STALL_AT, STALL_S = 45.0, 3.0


def step_co():
    out = {"fields": FIELDS, "setup": f"256 random tokens in, 16 out, eos ignored; closed loop of 4 users (1,800 requests), then an open loop "
                    f"(Poisson) at the closed loop's measured rate for the same number of requests; the server's process "
                    f"group stopped (SIGSTOP) {STALL_S} s at {STALL_AT} s, then continued (SIGCONT)", "repeats": []}
    with S.Server("vllm", M, tag="l5_co", args=BASE) as srv:
        S.warmup(srv)
        pg = srv.proc.pid

        def stall(t0):
            while time.perf_counter() - t0 < STALL_AT:
                time.sleep(0.01)
            a = time.perf_counter() - t0
            os.killpg(pg, signal.SIGSTOP)
            time.sleep(STALL_S)
            os.killpg(pg, signal.SIGCONT)
            stall.window = (a, time.perf_counter() - t0)

        for rep in range(REPEATS):
            res = {}
            reqs = S.random_requests(1800, 256, 16, seed=S.seed_for("l5_co_closed", rep))
            r = drive(srv, reqs, 4, during=stall)
            r["stall_s"] = stall.window
            rate = r["summary"]["completed"] / r["duration_s"]
            res["closed"] = r
            seed = S.seed_for("l5_co_open", rep)
            reqs = S.random_requests(1800, 256, 16, seed=seed)
            r = drive(srv, reqs, 10 ** 6, rate=rate, seed=seed, during=stall)
            r["stall_s"] = stall.window
            r["rate"] = rate
            res["open"] = r
            for k in ("closed", "open"):
                s = res[k]["summary"]
                slow = sum(1 for q in res[k]["requests"] if (q[2] or 0) > 1000)
                print(f"rep {rep} {k}: n {s['completed']} rate {s['req_s']:.1f} e2e med {s['e2e_ms']['median']:.0f} "
                      f"p99 {s['e2e_ms']['p99']:.0f} max {s['e2e_ms']['max']:.0f} slow>1s {slow}", flush=True)
                res[k]["summary"] = slim_summary(s)
                res[k]["gauges"] = []
            out["repeats"].append(res)
        out["server"] = describe(srv)
    save("l5_co", out)


# ------------------------------------------------------------------ bench
def bench(srv, name, extra, n, seed):
    res = os.path.join(S.LOGS, f"l5_bench_{name}.json")
    cmd = [os.path.join(srv.venv, "bin", "python"), "-m", "vllm.entrypoints.cli.main", "bench", "serve", "--backend", "vllm",
           "--model", M, "--port", str(srv.port), "--dataset-name", "random", "--random-input-len", "512",
           "--random-output-len", "256", "--ignore-eos", "--num-prompts", str(n), "--seed", str(seed),
           "--percentile-metrics", "ttft,tpot,itl,e2el", "--metric-percentiles", "50,90,99",
           "--save-result", "--result-dir", S.LOGS, "--result-filename", os.path.basename(res)] + extra
    m0 = S.metrics(srv.port)
    t = time.time()
    p = subprocess.run(["nice", "-n", "15"] + cmd, env=S.engine_env(srv.venv, "0"), capture_output=True, text=True, timeout=1200)
    S.touch_lock()
    if p.returncode:
        print(p.stdout[-2000:], p.stderr[-2000:])
        raise RuntimeError("bench failed")
    m1 = S.metrics(srv.port)
    d = json.load(open(res))
    keep = {k: v for k, v in d.items() if not isinstance(v, list)}
    keep["command"] = " ".join(cmd[1:]).replace(os.path.expanduser("~"), "~")
    keep["metrics"] = S.metrics_diff("vllm", m0, m1)
    keep["wall_s"] = time.time() - t
    print(name, {k: keep.get(k) for k in ("completed", "duration", "request_throughput", "output_throughput", "median_ttft_ms",
                                         "p99_ttft_ms", "median_tpot_ms", "p99_tpot_ms")}, keep["metrics"].get("prefix_hit_rate"),
          flush=True)
    return keep


def first_requests(srv, label):
    """5 requests one at a time (512 in, 64 out), each first token and TPOT."""
    reqs = S.random_requests(5, 512, 64, seed=S.seed_for("l5_first", label))
    r = drive(srv, reqs, 1)
    return [{"ttft_ms": q[1], "tpot_ms": q[4]} for q in r["requests"]]


def step_bench():
    out = {"setup": "vllm bench serve 0.35.0 against the desk; random dataset, 512 in, 256 out, ignore-eos", "runs": {}}
    with S.Server("vllm", M, tag="l5_bench", args=BASE, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
        out["cold_first5"] = first_requests(srv, "cold")          # no warm-up at all
        print("cold", out["cold_first5"], flush=True)
        out["warm_next5"] = first_requests(srv, "warm")
        print("warm", out["warm_next5"], flush=True)
        out["runs"]["default_inf"] = bench(srv, "default_inf", [], 512, 101)
        out["runs"]["closed64"] = bench(srv, "closed64", ["--max-concurrency", "64"], 512, 102)
        out["runs"]["poisson12"] = bench(srv, "poisson12", ["--request-rate", "12"], 512, 103)
        S.reset_prefix_cache(srv)
        out["runs"]["seed0_first"] = bench(srv, "seed0_first", ["--max-concurrency", "16"], 128, 0)
        out["runs"]["seed0_again"] = bench(srv, "seed0_again", ["--max-concurrency", "16"], 128, 0)
        S.reset_prefix_cache(srv)
        out["runs"]["seed0_after_reset"] = bench(srv, "seed0_after_reset", ["--max-concurrency", "16"], 128, 0)
        out["server"] = describe(srv)
    save("l5_bench", out)


# ------------------------------------------------------------------ cold
HIST = ["vllm:time_to_first_token_seconds", "vllm:request_queue_time_seconds", "vllm:request_prefill_time_seconds",
        "vllm:request_decode_time_seconds"]


def one_timed(srv):
    """One request (512 random in, 64 out) with vLLM's own phase histograms read before and after it."""
    a = S.metrics(srv.port)
    q = drive(srv, S.random_requests(1, 512, 64, seed=S.seed_for("l5_cold", srv.tag, time.time())), 1)["requests"][0]
    b = S.metrics(srv.port)
    return {"client_ttft_ms": q[1], "client_tpot_ms": q[4], "max_gap_ms": q[5]} | S.histograms("vllm", a, b, HIST)


def step_cold():
    """Is the first request after a server start slower, and is it the server or the client? Three server starts. In each:
    the client process is warmed first (aiohttp session, a /v1/models call), then 5 requests one at a time, each with
    vLLM's own TTFT, queue, prefill and decode histograms; then a fresh client process sends 2 more."""
    import urllib.request
    out = {"setup": "3 server starts; per start: client warmed on /v1/models, then 5 single requests (512 random in, 64 out) "
                    "with vLLM's phase histograms per request; then 2 requests from a fresh Python process", "starts": []}
    for k in range(3):
        with S.Server("vllm", M, tag=f"l5_cold{k}", args=BASE) as srv:
            async def models():
                import aiohttp
                async with aiohttp.ClientSession() as s:
                    async with s.get(f"http://127.0.0.1:{srv.port}/v1/models") as r:
                        await r.read()
            asyncio.run(models())
            first = [one_timed(srv) for _ in range(5)]
            code = ("import sys,json;sys.path.insert(0,%r);sys.path.insert(0,%r);import l5_vllm as L,serve_lib as S;"
                    "srv=type('X',(),{'port':%d,'model':S.MODEL_7B,'engine':'vllm','tag':'fresh'})();"
                    "print(json.dumps([L.one_timed(srv) for _ in range(2)]))") % (WORLD, HERE, srv.port)
            p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300,
                               env=os.environ | {"BENCH_NO_LOCK": os.environ.get("BENCH_NO_LOCK", "")})
            fresh = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else {"error": p.stderr[-500:]}
            print("start", k, [round(x["client_ttft_ms"], 1) for x in first], "fresh", fresh if isinstance(fresh, dict) else
                  [round(x["client_ttft_ms"], 1) for x in fresh], flush=True)
            out["starts"].append({"ready_s": srv.ready_s, "first5": first, "fresh_process2": fresh})
    save("l5_cold", out)


def step_wave():
    """The closed loop at 64 users with every request kept (send time, first token): do the users stay in lockstep?
    512 requests, 512 random tokens in, 256 out; and the same 512 requests' sizes as Poisson arrivals at the closed loop's
    measured rate. One run each."""
    out = {"fields": FIELDS, "setup": "closed loop 64 users, 512 requests, 512 random in, 256 out; then Poisson at the "
                                      "closed loop's measured rate, 512 requests"}
    with S.Server("vllm", M, tag="l5_wave", args=BASE) as srv:
        S.warmup(srv)
        r = drive(srv, S.random_requests(512, 512, 256, seed=S.seed_for("l5_wave64")), 64)
        r["summary"] = slim_summary(r["summary"])
        out["closed64"] = r
        rate = r["summary"]["completed"] / r["duration_s"]
        seed = S.seed_for("l5_wave64_open")
        r = drive(srv, S.random_requests(512, 512, 256, seed=seed), 10 ** 6, rate=rate, seed=seed)
        r["summary"] = slim_summary(r["summary"])
        r["rate"] = rate
        out["open_same_rate"] = r
        for k in ("closed64", "open_same_rate"):
            print(k, out[k]["summary"]["req_s"], out[k]["summary"]["ttft_ms"], flush=True)
        out["server"] = describe(srv)
    save("l5_wave", out)


if __name__ == "__main__":
    steps = {"steps": step_steps, "even": step_even, "short": step_short, "wave": step_wave, "budget": step_budget, "open": step_open, "co": step_co, "bench": step_bench, "cold": step_cold}
    for s in sys.argv[1:]:
        steps[s]()
