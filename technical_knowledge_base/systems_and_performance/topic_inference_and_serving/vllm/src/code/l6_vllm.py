"""l6_vllm.py: lesson 6's own runs on the desk (vLLM 0.35.0 with the rebuilt kernels, Qwen2.5-7B-Instruct in bf16,
GPU 0; the world's harness serve_lib.py, unchanged; FlashAttention 2, vLLM's default backend here). Rough timings.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l6 <venv>/bin/python l6_vllm.py procs engine

Steps (each writes ../runs/l6_<step>.json):
  procs   The process split. Start the desk's server (one GPU), list every process under the server's pid (name, threads,
          memory) and the processes holding GPU memory; then the same with --tensor-parallel-size 2 on both GPUs.
          Right after the one-GPU server is healthy, probe the first replies (the 85 ms lesson 5 saw on the first reply
          after a start): six single requests in a row, varying the endpoint and whether logprobs are asked for, each
          with vLLM's own time-to-first-token histogram beside the client's. (~3 min)
  engine  One server per configuration, every one with --enable-logging-iteration-details (vLLM logs each engine step:
          prompt requests and tokens, decode requests and tokens, the GPU time of the step from CUDA events, KV use):
            default     the desk (CUDA graphs FULL_AND_PIECEWISE, async scheduling on)
            noasync     --no-async-scheduling
            eager       --enforce-eager (no CUDA graphs, no torch.compile)
            piecewise   -cc cudagraph_mode=PIECEWISE (no full graphs for decode steps)
            wide        -cc max_prefill_cudagraph_capture_tokens=2048 (piecewise graphs for mixed steps up to the budget)
          Per configuration: the first-reply probe (as procs, order alternating), then 1 user (8 requests per repeat),
          64 users (256 requests), 256 users (512 requests), all closed loops, and Poisson arrivals at 18 a second
          (540 requests, open loop); 512 random tokens in, 256 out, end-of-sequence ignored, greedy; 3 repeats, a fresh
          seed each; the step log of every run kept as counts per step type. (~35 min)
"""
import json, os, re, statistics, subprocess, sys, time, asyncio
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

OUT = os.path.join(HERE, "..", "runs")
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]           # the desk's one deliberate setting (world README, "The engines")
REPEATS = 3
CONFIGS = {
    "default": [],
    "noasync": ["--no-async-scheduling"],
    "eager": ["--enforce-eager"],
    "piecewise": ["-cc", json.dumps({"cudagraph_mode": "PIECEWISE"})],
    "wide": ["-cc", json.dumps({"max_prefill_cudagraph_capture_tokens": 2048})],
    "triton": ["--attention-backend", "TRITON_ATTN"],    # run alone after the others (engine:triton): is the mixed step's cost the attention kernel?
}
LOADS = [("c1", 1, None, 8), ("c64", 64, None, 256), ("c256", 256, None, 512), ("p18", 1024, 18.0, 540)]
ITER = re.compile(r"Iteration\((\d+)\): (\d+) context requests, (\d+) context tokens, (\d+) generation requests, "
                  r"(\d+) generation tokens(?:, iteration elapsed time: ([\d.]+) ms)?( \(dummy\))?, \S* ?KV cache usage: ([\d.]+)%")


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data
    s = json.dumps(data, indent=1, default=str)
    s = s.replace(os.path.expanduser("~"), "~")      # no home path in a committed file
    if len(s) > 900_000:
        raise ValueError(f"{name}: {len(s)} bytes")
    p = os.path.join(OUT, name + ".json")
    open(p, "w").write(s)
    print("saved", p, len(s) // 1024, "KiB", flush=True)


def keep(r):
    s = r["summary"]
    return {"label": r["label"], "concurrency": r["concurrency"], "rate": r.get("rate_req_s"),
            "summary": {k: s[k] for k in ("requests", "completed", "errors", "duration_s", "in_tokens", "out_tokens",
                                         "out_tok_s", "req_s", "ttft_ms", "tpot_ms", "itl_ms", "e2e_ms")},
            "metrics": r["metrics"], "gauges": r["gauges"],
            "telemetry": {k: v for k, v in (r.get("telemetry") or {}).items() if not isinstance(v, list)}}


def log_offset(srv):
    try:
        return os.path.getsize(srv.log)
    except OSError:
        return 0


def steps_between(srv, a, b):
    """Parse vLLM's iteration lines written to the server log between byte offsets a and b. Each step:
    [prompt requests, prompt tokens, decode requests, decode tokens, gpu ms or None, kv %]."""
    with open(srv.log, "rb") as f:
        f.seek(a)
        t = f.read(b - a).decode(errors="replace")
    rows = []
    for m in ITER.finditer(t):
        if m.group(7):
            continue                                    # dummy iterations
        rows.append([int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)),
                     float(m.group(6)) if m.group(6) else None, float(m.group(8))])
    return rows


def step_stats(rows):
    """Steps grouped by kind: decode only, and with a prompt piece (by prompt tokens in the step)."""
    def summ(v):
        v = [x for x in v if x is not None]
        return {"n": len(v), "median": statistics.median(v), "mean": statistics.fmean(v)} if v else {"n": 0}
    dec = [r[4] for r in rows if r[0] == 0 and r[2] > 0]
    out = {"steps": len(rows), "timed": sum(1 for r in rows if r[4] is not None),
           "decode_only": summ(dec), "with_prompt": summ([r[4] for r in rows if r[0] > 0]),
           "share_with_prompt": (sum(1 for r in rows if r[0] > 0) / len(rows)) if rows else None,
           "gpu_ms_total": sum(r[4] for r in rows if r[4] is not None)}
    # decode-only steps by batch (requests), in bands
    bands = {}
    for r in rows:
        if r[0] == 0 and r[2] > 0 and r[4] is not None:
            b = r[2]
            key = "1" if b == 1 else ("2-16" if b <= 16 else ("17-64" if b <= 64 else ("65-192" if b <= 192 else "193-256")))
            bands.setdefault(key, []).append(r[4])
    out["decode_by_batch"] = {k: summ(v) for k, v in bands.items()}
    # steps with a prompt piece, by total tokens in the step
    tb = {}
    for r in rows:
        if r[0] > 0 and r[4] is not None:
            n = r[1] + r[3]
            key = "<=512" if n <= 512 else ("513-1024" if n <= 1024 else ("1025-1536" if n <= 1536 else "1537-2048"))
            tb.setdefault(key, []).append(r[4])
    out["prompt_by_tokens"] = {k: summ(v) for k, v in tb.items()}
    # at the cap: steps with 250 or more decodes, by number of prompts (pieces) in the step
    cap = {}
    for r in rows:
        if r[2] + r[0] >= 250 and r[4] is not None:
            cap.setdefault(str(min(r[0], 3)), []).append(r[4])
    out["at_cap_by_prompts"] = {k: summ(v) for k, v in sorted(cap.items())}
    return out


# ------------------------------------------------------------------ first replies after a start
def one(srv, kind, seed):
    """One request alone; kind: ids (token ids, /v1/completions, no logprobs), ids_lp (with logprobs), chat (text through
    /v1/chat/completions, no logprobs). Returns client TTFT and vLLM's own TTFT histogram for it."""
    if kind == "chat":
        req = {"messages": [{"role": "user", "content": f"Name a colour. ({seed})"}], "max_tokens": 16, "ignore_eos": True}
        mode = "usage"
    else:
        req = S.random_requests(1, 512, 16, seed=seed)[0]
        mode = "usage" if kind == "ids" else "logprobs"
    m0 = S.metrics(srv.port)
    t0 = time.perf_counter()
    recs = asyncio.run(S._drive(f"http://127.0.0.1:{srv.port}", srv.model, [req], 1, None, mode, 0.0, 0))
    t1 = time.perf_counter()
    m1 = S.metrics(srv.port)
    r = recs[0]
    h = S.histograms("vllm", m0, m1, ["vllm:time_to_first_token_seconds", "vllm:request_queue_time_seconds",
                                      "vllm:request_prefill_time_seconds"])
    return {"kind": kind, "client_ttft_ms": round((r["chunks"][0][0] - r["sent"]) * 1e3, 2) if r.get("chunks") else None,
            "client_total_ms": round((t1 - t0) * 1e3, 1), "error": r.get("error")} | {k: round(v, 3) for k, v in h.items()}


def first_replies(srv, order, tag):
    out = []
    for i, kind in enumerate(order):
        out.append(one(srv, kind, S.seed_for("l6_first", tag, i, time.time())))
        print("  first", out[-1], flush=True)
    return out


ORDER_A = ["ids", "ids", "ids_lp", "ids_lp", "chat", "chat"]
ORDER_B = ["ids_lp", "ids_lp", "ids", "ids", "chat", "chat"]


# ------------------------------------------------------------------ procs
def tree(pid):
    import psutil
    p = psutil.Process(pid)
    rows = []
    for q in [p] + p.children(recursive=True):
        try:
            cmd = " ".join(q.cmdline())[:120].replace(os.path.expanduser("~"), "~")
            rows.append({"pid": q.pid, "ppid": q.ppid(), "name": q.name(), "cmd": cmd, "threads": q.num_threads(),
                         "rss_mib": round(q.memory_info().rss / 2**20)})
        except psutil.Error:
            pass
    return rows


def gpu_procs():
    t = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,gpu_bus_id,used_memory", "--format=csv,noheader"],
                       capture_output=True, text=True).stdout
    return [l.strip() for l in t.splitlines() if l.strip()]


def step_procs():
    out = {}
    with S.Server("vllm", M, tag="l6_procs1", args=BASE + ["--enable-logging-iteration-details"]) as srv:
        out["first_replies"] = first_replies(srv, ORDER_A, "procs1")
        time.sleep(2)
        out["one_gpu"] = {"tree": tree(srv.proc.pid), "gpu": gpu_procs(), "server": srv.describe()}
        print(json.dumps(out["one_gpu"]["tree"], indent=0)[:3000], flush=True)
    time.sleep(5)
    with S.Server("vllm", M, tag="l6_procs2", gpus="0,1", args=BASE + ["--tensor-parallel-size", "2"], max_wait=300) as srv:
        time.sleep(2)
        out["two_gpu_tp2"] = {"tree": tree(srv.proc.pid), "gpu": gpu_procs(), "server": srv.describe()}
        print(json.dumps(out["two_gpu_tp2"]["tree"], indent=0)[:3000], flush=True)
    save("l6_procs", out)


# ------------------------------------------------------------------ engine configurations
def step_engine(only=None):
    out = {"setup": "per configuration one server, --enable-logging-iteration-details; first-reply probe; then 1, 64, "
                    "256 users closed loop and Poisson 18/s open loop, 512 random in, 256 out, ignore_eos, greedy; "
                    f"{REPEATS} repeats each", "configs": {}}
    names = only or list(CONFIGS)
    for ci, name in enumerate(names):
        args = BASE + ["--enable-logging-iteration-details"] + CONFIGS[name]
        cfg = {"args": CONFIGS[name], "loads": {}}
        try:
            with S.Server("vllm", M, tag=f"l6_{name}", args=args, max_wait=300) as srv:
                cfg["first_replies"] = first_replies(srv, ORDER_A if ci % 2 == 0 else ORDER_B, name)
                S.warmup(srv)
                for lname, users, rate, n in LOADS:
                    reps = []
                    for rep in range(REPEATS):
                        reqs = S.random_requests(n, 512, 256, seed=S.seed_for("l6", name, lname, rep))
                        a = log_offset(srv)
                        r = S.run_load(srv, reqs, users, rate=rate, label=f"{name}_{lname}_r{rep}", seed=rep)
                        time.sleep(1.5)                       # let the last iteration lines reach the log
                        rows = steps_between(srv, a, log_offset(srv))
                        k = keep(r)
                        k["steps"] = step_stats(rows)
                        if rep == 0 and lname in ("c256", "p18"):
                            k["step_rows"] = rows[:1500]
                        reps.append(k)
                        print(name, lname, rep, S.line(r), "| steps", k["steps"]["steps"],
                              "dec", k["steps"]["decode_only"].get("median"), "pr", k["steps"]["with_prompt"].get("median"),
                              flush=True)
                    cfg["loads"][lname] = {"repeats": reps, "combined": S.combine(reps)}
                cfg["server"] = srv.describe()
        except Exception as e:                            # a configuration that does not start is a result too
            cfg["error"] = str(e)[:3000]
            print(name, "FAILED", str(e)[:500], flush=True)
        out["configs"][name] = cfg
        save("l6_engine" + ("" if not only else "_" + "_".join(only)), out)
        time.sleep(5)


if __name__ == "__main__":
    S.require_lock()
    steps = sys.argv[1:] or ["procs", "engine"]
    for st in steps:
        if st == "procs":
            step_procs()
        elif st == "engine":
            step_engine()
        elif st.startswith("engine:"):
            step_engine(st.split(":", 1)[1].split(","))
        else:
            raise SystemExit("unknown step " + st)
