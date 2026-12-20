"""check_world.py: recompute the desk's canonical numbers and fail on any mismatch (CPU only, a second; no GPU).

  ~/kb_data/inference/venv/bin/python check_world.py

Checks, in order:
  1. numbers.json and figdata.js equal what build_numbers.py makes now from runs/ (nothing stale, nothing hand-edited);
  2. a second route from the raw repeats: every combined median is the median of its repeats' summaries, and every
     repeat's output tokens per second is its output tokens over its duration; every request returned exactly the tokens
     asked for where eos was ignored;
  3. every run file: under 1 MB, the same driver everywhere, every vLLM server with an attention backend named in its
     log, and the desk's canonical servers on FlashAttention 2 (README, "Kernels");
  4. consistency: the decode floor is under every measured time per token at 1 user; time per token grows with users;
     the 256 cap holds (running requests never above 256 at 512 users) and 512 slots preempt; prefix caching hits
     on the shared prompt only when on; chunked prefill shortens the chat streams' worst gap; the desk's client agrees with
     `vllm bench serve` within 3% (throughput, median time per token); the toy matches HF generate in float32;
  5. node check_draw.mjs: world_draw.js draws every figure at 390 and 1400 px without overflowing.
"""
import glob, json, os, statistics, subprocess, sys

import build_numbers as B

HERE = B.HERE
bad, n = [], 0


def check(ok, what):
    global n
    n += 1
    if not ok:
        bad.append(what)
        print("MISMATCH", what, flush=True)


def close(a, b, rel=5e-3):
    return a is not None and b is not None and abs(a - b) <= rel * max(abs(a), abs(b))


def summaries_of(d):
    """Every (where, repeats list) in a run file whose repeats carry summaries."""
    out = []

    def walk(x, where):
        if isinstance(x, dict):
            if "repeats" in x and "combined" in x:
                out.append((where, x))
            for k, v in x.items():
                walk(v, where + "." + k)
    walk(d, "")
    return out


def main():
    N = B.compute()
    F = B.figdata(N)
    check(json.dumps(N, indent=1) == open(os.path.join(HERE, "numbers.json")).read(), "numbers.json is stale: rerun build_numbers.py")
    check("window.INFW_FIG=" + json.dumps(F, separators=(",", ":")) + ";\n" == open(os.path.join(HERE, "figdata.js")).read(),
          "figdata.js is stale: rerun build_numbers.py")

    check(B.write_readme(N, check=True), "README.md's canonical section is stale: rerun build_numbers.py")
    drivers = set()
    for p in sorted(glob.glob(os.path.join(HERE, "runs", "*.json"))):
        name = os.path.basename(p)
        check(os.path.getsize(p) < 1_000_000, f"{name} under 1 MB")
        d = json.load(open(p))
        env = d.get("environment") or {}
        if env.get("driver"):
            drivers.add(env["driver"])
        # 2. second route
        for where, blk in summaries_of(d):
            reps = [r for r in blk["repeats"] if "summary" in r]
            for key, v in blk["combined"].items():
                vals = []
                for r in reps:
                    x = r["summary"]
                    for part in key.split("."):
                        x = x.get(part) if isinstance(x, dict) else None
                    vals.append(x)
                vals = [x for x in vals if x is not None]
                if vals:
                    check(close(statistics.median(vals), v["median"], 1e-9), f"{name}{where} {key}: median of repeats")
            for i, r in enumerate(reps):
                s = r["summary"]
                check(close(s["out_tokens"] / s["duration_s"], s["out_tok_s"], 1e-6), f"{name}{where} rep {i}: tokens / duration")
                if name in ("vllm_sweep.json", "sglang_sweep.json", "vllm_cap512.json", "vllm_one.json", "vllm_backend.json", "big14.json"):
                    check(s["out_tokens"] == 256 * s["completed"], f"{name}{where} rep {i}: every request returned 256 tokens")
                check(not s["errors"] and s["completed"] == s["requests"], f"{name}{where} rep {i}: no failed requests")
        # 3. servers
        for k, srv in _servers(d):
            fl = srv.get("from_log", {})
            if srv.get("engine") == "vllm":
                check(bool(fl.get("attention_backend")), f"{name} {k}: attention backend in the log")
                if name in ("vllm_sweep.json", "vllm_one.json", "vllm_cap512.json", "vllm_prefix.json", "vllm_chunk.json"):
                    check(fl.get("attention_backend") == "FLASH_ATTN", f"{name} {k}: canonical runs on FlashAttention 2")
    check(len(drivers) <= 1, f"one driver for every run: {drivers}")

    g = lambda k: N[k]["value"] if k in N else None
    # 4. consistency
    if g("vllm.sweep.c1.tpot_ms.median"):
        check(g("model.7B.floor_ms") < g("vllm.sweep.c1.tpot_ms.median"), "7B floor under vLLM's time per token at 1 user")
        tp = [g(f"vllm.sweep.c{c}.tpot_ms.median") for c in (1, 4, 16, 64, 256)]
        check(all(a <= b * 1.02 for a, b in zip(tp, tp[1:])), f"time per token grows with users: {tp}")
        check(g("vllm.sweep.c256.out_tok_s") > 10 * g("vllm.sweep.c1.out_tok_s"), "batching multiplies throughput")
    if g("naive.7B.tpot_ms"):
        check(g("model.7B.floor_ms") < g("naive.7B.tpot_ms"), "7B floor under HF generate's time per token")
    if g("vllm.cap512.preemptions") is not None:
        check(g("vllm.cap512.preemptions") > 0, "512 slots preempt")
    sw = B.load("vllm_sweep")
    if sw:
        rm = [r["gauges"].get("running_max") for r in sw["levels"]["512"]["repeats"]]
        check(all(x is not None and x <= 256 for x in rm), f"the 256 cap holds at 512 users: {rm}")
    if g("vllm.prefix.on_c16.hit_rate") is not None:
        check(g("vllm.prefix.on_c16.hit_rate") > 0.5, "prefix caching hits on the shared prompt")
        check((g("vllm.prefix.off_c16.hit_rate") or 0) == 0, "no hits with prefix caching off")
    if g("vllm.chunk.on.chat.itl_max") and g("vllm.chunk.off.chat.itl_max"):
        check(g("vllm.chunk.on.chat.itl_max") < g("vllm.chunk.off.chat.itl_max"), "chunked prefill shortens the worst gap")
    for c in (1, 256):
        a, b = g(f"client.vllm_bench_c{c}.out_tok_s"), g(f"client.logprobs_c{c}.out_tok_s")
        if a and b:
            check(close(a, b, 0.03), f"client vs vllm bench serve at {c}: {b} vs {a} tokens/s")
            check(close(g(f"client.vllm_bench_c{c}.tpot_median"), g(f"client.logprobs_c{c}.tpot_median"), 0.03),
                  f"client vs vllm bench serve at {c}: time per token")
    if g("toy.test_pass_float32") is not None:
        check(g("toy.test_pass_float32") is True, "toy matches HF generate in float32")
    for m in ("7B", "0.5B", "14B"):
        check(N[f"model.{m}.params_check"]["value"] == N[f"model.{m}.params_check"]["expected"], f"{m} parameter count")

    # 5. drawing
    r = subprocess.run(["node", os.path.join(HERE, "check_draw.mjs")], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:])
    check(r.returncode == 0, "check_draw.mjs")

    print(("FAIL" if bad else "OK") + f": {n} checks, {len(bad)} mismatches")
    sys.exit(1 if bad else 0)


def _servers(d):
    out = []

    def walk(x, k):
        if isinstance(x, dict):
            if "from_log" in x and "engine" in x:
                out.append((k, x))
            for kk, v in x.items():
                walk(v, kk)
    walk(d, "")
    return out


if __name__ == "__main__":
    main()
