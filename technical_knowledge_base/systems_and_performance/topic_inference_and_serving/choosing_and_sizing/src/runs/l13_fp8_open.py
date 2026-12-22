"""l13_fp8_open.py: how many requests a second does the 7B in fp8 carry inside the promise (99 of 100 first tokens within
500 ms, 99 of 100 answers averaging 30 ms a token or less)? The page's 4 cards rest on an estimate, 12 x 1.51 = 18.1.

Lesson 5's open loop (its code and seeds: Poisson arrivals, 60 s of them, 512 random tokens in, 256 out) on lesson 8's fp8
server (its configuration "fp8": the bf16 checkpoint cast to fp8 at load, KV cache in bf16, FlashAttention 2, 0.9 of the card).
Rates 12, 14, 16, 18, 20, 22 requests a second, 3 repeats. 12 to 18 send exactly the requests of lesson 5 at its moments; 20
and 22, which lesson 5 did not run, follow the same seed rule.

  P=~/kb_data/inference/venv/bin/python
  $P l13_fp8_open.py dry            no server, no load, no lock: checks the plan, and the scoring against lesson 5's own runs
  $P l13_fp8_open.py run [rate...]  takes the bench lock as inf-l13 (gpu.sh), then measures; needs GPU 0 free

Writes l13_fp8_open_r<rate>.json (every request) after every repeat and l13_fp8_open.json (the summary) after every level.
"""
import json, os, signal, statistics, sys, urllib.error, urllib.request
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("scheduling_and_latency/src/code", "quantization_for_serving/src/code", "src/world"):
    sys.path.insert(0, os.path.join(COURSE, p))
import l5_vllm as L5, q8_runs as Q8, serve_lib as S

OWNER, RATES, REPEATS, SECONDS = "inf-l13", (12, 14, 16, 18, 20, 22), 3, 60
MODEL, ARGS, ATTENTION, _ = Q8.CONFIGS["fp8"]
TTFT, TPOT = 500.0, 30.0                       # lesson 5's promise, ms


def save(name, data):
    s = json.dumps({"name": name, "environment": S.environment()} | data, separators=(",", ":"), default=str).replace(os.path.expanduser("~"), "~")
    p = os.path.join(HERE, name + ".json")
    with open(p + ".part", "w") as f:
        f.write(s)
    os.replace(p + ".part", p)                 # a kill never leaves half a file


def score(rep):
    """What lesson 5's l5_numbers.py reports for one repeat, by its own rules."""
    q = [x for x in rep["requests"] if x[1] is not None]
    if not q:
        return {"failed": len(rep["requests"]), "ttft_p50_ms": None, "ttft_p99_ms": None, "tpot_p50_ms": None, "tpot_p99_ms": None, "share_inside": 0.0,
                "goodput_req_s": 0.0, "served_req_s": 0.0, "out_tok_s": 0.0, "running_max": None, "waiting_max": None}
    good = sum(1 for x in q if x[1] <= TTFT and x[4] is not None and x[4] <= TPOT)
    tp = [x[4] for x in q if x[4] is not None]
    return {"failed": len(rep["requests"]) - len(q), "ttft_p50_ms": S.pct([x[1] for x in q], 50), "ttft_p99_ms": S.pct([x[1] for x in q], 99),
            "tpot_p50_ms": S.pct(tp, 50), "tpot_p99_ms": S.pct(tp, 99), "share_inside": good / len(rep["requests"]),
            "goodput_req_s": good / rep["duration_s"], "served_req_s": len(q) / rep["duration_s"], "out_tok_s": rep["summary"]["out_tok_s"],
            "running_max": max((g[1] or 0 for g in rep["gauges"]), default=None), "waiting_max": max((g[2] or 0 for g in rep["gauges"]), default=None)}


def level(reps):
    per = [score(r) for r in reps]
    row = {k: S.med_spread([p[k] for p in per]) for k in per[0]}
    held = [p["failed"] == 0 and p["ttft_p99_ms"] <= TTFT and p["tpot_p99_ms"] <= TPOT for p in per]
    return row | {"repeats_that_held": sum(held), "holds": len(held) == REPEATS and all(held)}


def show(rate, row):
    m = lambda k: row[k]["median"]
    if m("ttft_p99_ms") is None:
        return print(f"{rate}/s: no request completed", flush=True)
    print(f"{rate}/s: first token p99 {m('ttft_p99_ms'):.0f} ms, time per token p99 {m('tpot_p99_ms'):.1f} ms, inside {m('share_inside'):.1%}, "
          f"goodput {m('goodput_req_s'):.2f}/s, held in {row['repeats_that_held']} repeats", flush=True)


def seed(rate, rep):
    return S.seed_for("l5_open", rate, rep)


def port_free():
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{S.PORT}/health", timeout=3)
    except urllib.error.HTTPError:
        return False                           # something answers, only not with 200
    except urllib.error.URLError as e:
        return isinstance(e.reason, ConnectionRefusedError)
    except Exception:
        return False
    return False


def measure(rates):
    owner = os.path.join(S.LOCKDIR, "bench", "owner")
    if not os.path.exists(owner) or open(owner).read().split()[0] != OWNER:
        sys.exit(f"the bench lock is not held by {OWNER}")
    if not port_free():
        sys.exit(f"port {S.PORT} already answers: another server is running, nothing started")
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(143))   # so that the `with` below still stops the server, by its pid
    signal.signal(signal.SIGHUP, lambda *a: sys.exit(129))
    out = {"setup": f"lesson 5's open loop on lesson 8's fp8 server: Poisson arrivals for {SECONDS} s, 512 random tokens in, 256 out, eos ignored, "
                    "greedy; medians of the repeats, with every value", "promise": {"ttft_p99_ms": TTFT, "tpot_p99_ms": TPOT}, "levels": {}}
    done = os.path.join(HERE, "l13_fp8_open.json")
    if os.path.exists(done):                   # a rerun of some rates keeps the other levels
        out["levels"] = json.load(open(done))["levels"]
    with S.Server("vllm", MODEL, tag="l13_fp8_open", args=ARGS, attention=ATTENTION) as srv:
        if srv.proc.poll() is not None or srv.info.get("attention_backend") != ATTENTION or "fp8" not in " ".join(srv.cmd):
            raise RuntimeError(f"not the server asked for: {srv.info}")
        print("server ready", srv.info.get("linear_backend"), srv.info.get("kv_tokens"), "tokens of cache", flush=True)
        S.warmup(srv)
        for rate in rates:
            reps = []
            for rep in range(REPEATS):
                sd = seed(rate, rep)
                r = L5.drive(srv, S.random_requests(rate * SECONDS, 512, 256, seed=sd), 10 ** 6, rate=rate, seed=sd)
                r["summary"] = L5.slim_summary(r["summary"])
                reps.append(r | {"seed": sd})
                save(f"l13_fp8_open_r{rate}", {"setup": out["setup"], "rate": rate, "fields": L5.FIELDS, "repeats": reps})
                if srv.proc.poll() is not None:
                    raise RuntimeError("the server died; the repeats so far are saved")
            out["levels"][str(rate)] = level(reps)
            out["server"] = L5.describe(srv)
            save("l13_fp8_open", out)
            show(rate, out["levels"][str(rate)])


def dry(rates):
    """Starts nothing and sends nothing."""
    srv = S.Server("vllm", MODEL, tag="l13_fp8_open", args=ARGS, attention=ATTENTION)
    ref = json.load(open(os.path.join(COURSE, "quantization_for_serving/src/runs/q8_fp8.json")))["server"]["command"]
    assert " ".join(srv.command()).replace(os.path.expanduser("~"), "~") == ref, ("command differs from lesson 8's", ref)
    print("server command is lesson 8's:", ref)
    import random
    total = 0
    for rate in rates:
        for rep in range(REPEATS):
            sd = seed(rate, rep); reqs = S.random_requests(rate * SECONDS, 512, 256, seed=sd); rng = random.Random(sd)
            last = 0.0; at = []
            for _ in reqs:
                last += rng.expovariate(rate); at.append(last)
            assert len(reqs) == rate * SECONDS and all(len(r["prompt_ids"]) == 512 and r["max_tokens"] == 256 for r in reqs)
            total += last
            f = os.path.join(COURSE, f"scheduling_and_latency/src/runs/l5_open_r{rate}.json")
            if os.path.exists(f):              # the same moments as lesson 5 sent at (its send times are some ms late, never early)
                sent = [x[0] for x in json.load(open(f))["repeats"][rep]["requests"]]
                late = [s - a for s, a in zip(sent, at) if s is not None]
                assert len(sent) == len(at) and min(late) > -0.002 and max(late) < 0.5, (rate, rep, min(late), max(late))
    print(f"{len(rates)} rates x {REPEATS}: {total / 60:.0f} minutes of arrivals; moments match lesson 5's where it ran them")
    for rate in (12, 14, 16, 18):              # the scoring, on lesson 5's recorded bf16 runs
        print("lesson 5, bf16,", end=" ")
        show(rate, level(json.load(open(os.path.join(COURSE, f"scheduling_and_latency/src/runs/l5_open_r{rate}.json")))["repeats"]))
    print("outputs would go to", os.path.relpath(HERE, COURSE), "; port", S.PORT, "; nothing started, nothing sent")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    rates = tuple(int(x) for x in sys.argv[2:]) or RATES
    if mode == "dry":
        dry(rates)
    elif mode == "run" and os.environ.get("L13_UNDER_LOCK") == "1":
        measure(rates)
    elif mode == "run":                        # take the lock through gpu.sh, which runs this file again and releases the lock at its end
        if os.environ.pop("BENCH_NO_LOCK", None):
            sys.exit("BENCH_NO_LOCK is set: refusing to measure without the lock")
        env = os.environ | {"L13_UNDER_LOCK": "1", "KB_SCRATCH": os.path.expanduser("~/kb_data/inference/scratch")}
        env.pop("KB_LOCK_DIR", None)
        os.execvpe("sh", ["sh", os.path.join(COURSE, "src/world/gpu.sh"), OWNER, sys.executable, os.path.abspath(__file__), "run", *map(str, rates)], env)
    else:
        sys.exit(__doc__)
