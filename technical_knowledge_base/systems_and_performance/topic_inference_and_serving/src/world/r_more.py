"""r_more.py: the 14B across two cards, and one smoke run of each mechanism later lessons measure for themselves.

  sh gpu.sh inf-world ~/kb_data/inference/venv/bin/python r_more.py <step> [<step> ...]
Steps:
  big14    Qwen2.5-14B-Instruct (29.54 GB of bf16 files): on one card with the default context (32,768 tokens) and
           with 4,096; then tensor parallel across both cards (--tensor-parallel-size 2): users 1, 16, 64, 256
           (512 in, 256 out, eos ignored), 3 repeats. (~10 min) -> runs/big14.json
  smoke    one run each, so lesson authors know the mechanism works on this machine (NOT canonical numbers; each
           lesson measures its own with repeats): n-gram and EAGLE-3 speculation on the chat and edit workloads at
           1 user (16 requests, up to 256 tokens, greedy, eos respected) against no speculation; fp8 weights at 1 and
           256 users; the AWQ 4-bit checkpoint at 1 user; the 7B tensor parallel at 1 user and two replicas
           (--data-parallel-size 2) at 256 users; llama.cpp's llama-bench (pp512, tg128) on the 7B GGUFs.
           (~15 min) -> runs/smoke.json
"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import serve_lib as S
import r_vllm as V


def try_server(tag, model, args, gpus="0", max_wait=180, env=None):
    """Start a server; return (server or None, what happened)."""
    srv = S.Server("vllm", model, tag=tag, args=args, gpus=gpus, max_wait=max_wait, env=env)
    try:
        srv.__enter__()
        return srv, {"started": True, "ready_s": round(srv.ready_s, 1), "from_log": srv.info}
    except RuntimeError as e:
        txt = open(srv.log, errors="replace").read()
        errs = [l.strip()[-400:] for l in txt.splitlines() if ("Error" in l or "error" in l) and "File " not in l][-6:]
        return None, {"started": False, "errors": errs, "from_log": S.parse_log("vllm", srv.log), "exception": str(e)[-600:]}


def step_big14():
    out = {"model": S.MODEL_14B, "revision": S.REVISIONS[S.MODEL_14B], "one_gpu": {}, "tp2": {}}
    for label, extra in (("default_context", []), ("context_4096", ["--max-model-len", "4096"])):
        srv, info = try_server(f"big14_1gpu_{label}", S.MODEL_14B, V.BASE + extra)
        out["one_gpu"][label] = info
        if srv:
            r = V.sweep_level(srv, 1, 0, "big14_1gpu")
            info["c1"] = V.slim(r)
            srv.__exit__()
        print(label, json.dumps(info)[:800], flush=True)
    srv, info = try_server("big14_tp2", S.MODEL_14B, V.BASE + ["--tensor-parallel-size", "2"], gpus="0,1")
    out["tp2"]["start"] = info
    if srv:
        try:
            S.warmup(srv)
            for c in (1, 16, 64, 256):
                reps = [V.slim(V.sweep_level(srv, c, rep, "big14_tp2")) for rep in range(V.REPEATS)]
                out["tp2"][str(c)] = {"repeats": reps, "combined": S.combine(reps)}
            out["tp2"]["server"] = srv.describe()
        finally:
            srv.__exit__()
    S.save("big14", out)


def step_big14_default_util():
    """The 14B on one card with vLLM's own memory setting (gpu_memory_utilization unset: 1.0 with the extensible KV cache
    in 0.35) and a 4,096-token context: does it start, how much KV cache is left, and how does it serve 1 and 64 users
    (one repeat each)? Adds one_gpu["default_util_context_4096"] to runs/big14.json. (~3 min)"""
    p = os.path.join(S.RUNS, "big14.json")
    out = json.load(open(p))
    srv, info = try_server("big14_1gpu_default_util", S.MODEL_14B, ["--max-model-len", "4096"])
    if srv:
        try:
            S.warmup(srv)
            for c in (1, 64):
                info[f"c{c}"] = V.slim(V.sweep_level(srv, c, 0, "big14_1gpu_default_util"))
        finally:
            srv.__exit__()
    print("default_util", json.dumps({k: v for k, v in info.items() if not k.startswith("c")})[:800], flush=True)
    out["one_gpu"]["default_util_context_4096"] = info
    S.save("big14", out)


def spec_runs(srv, label, out):
    for wl in ("chat", "edit"):
        reqs = S.text_requests(os.path.join(HERE, "workloads", f"{wl}.jsonl"), n=16, out_len=256)
        r = S.run_load(srv, reqs, 1, label=f"{label} {wl} c=1")
        print(label, wl, S.line(r), r["metrics"].get("spec_acceptance_rate"), r["metrics"].get("spec_tokens_per_step"), flush=True)
        out[f"{label}_{wl}_c1"] = V.slim(r)


def step_smoke():
    out = {}
    runs = [
        ("plain", S.MODEL_7B, V.BASE, "0", "spec"),
        ("ngram", S.MODEL_7B, V.BASE + ["--speculative-config", json.dumps({"method": "ngram", "num_speculative_tokens": 4,
                                                                             "prompt_lookup_max": 4, "prompt_lookup_min": 2})], "0", "spec"),
        ("eagle3", S.MODEL_7B, V.BASE + ["--speculative-config", json.dumps({"method": "eagle3", "model": S.EAGLE3,
                                                                              "num_speculative_tokens": 4})], "0", "spec"),
        ("fp8", S.MODEL_7B, V.BASE + ["--quantization", "fp8"], "0", "c1c256"),
        ("awq", S.MODEL_AWQ, V.BASE, "0", "c1"),
        ("tp2", S.MODEL_7B, V.BASE + ["--tensor-parallel-size", "2"], "0,1", "c1"),
        ("dp2", S.MODEL_7B, V.BASE + ["--data-parallel-size", "2"], "0,1", "c256"),
        # the probe served with --max-model-len 4096 and measured 9.27 ms per token, 4,564 tokens/s at 256 users;
        # the desk keeps the model's 32,768: does the context limit alone move the step?
        ("ctx4096", S.MODEL_7B, V.BASE + ["--max-model-len", "4096"], "0", "c1c256"),
        ("ctx4096_triton", S.MODEL_7B, V.BASE + ["--max-model-len", "4096", "--attention-backend", "TRITON_ATTN"], "0", "c1c256"),
    ]
    for label, model, args, gpus, kind in runs:
        srv, info = try_server(f"smoke_{label}", model, args, gpus=gpus)
        out[f"{label}_start"] = info
        if not srv:
            print(label, "FAILED", info.get("errors"), flush=True)
            continue
        try:
            S.warmup(srv)
            if kind == "spec":
                spec_runs(srv, label, out)
            for c in {"c1": (1,), "c256": (256,), "c1c256": (1, 256)}.get(kind, ()):
                out[f"{label}_c{c}"] = V.slim(V.sweep_level(srv, c, 0, f"smoke_{label}"))
            out[f"{label}_server"] = srv.describe()
        finally:
            srv.__exit__()
    # llama.cpp
    lb = os.path.join(S.LLAMA_BIN, "llama-bench")
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.join(S.VENV, "lib/python3.12/site-packages/nvidia/cu13/lib"),
               CUDA_VISIBLE_DEVICES="0")
    out["llamacpp"] = {}
    for g in ("qwen2.5-7B-instruct-bf16.gguf", "qwen2.5-7B-instruct-Q4_K_M.gguf"):
        p = subprocess.run(["nice", "-n", "15", lb, "-m", os.path.join(S.DATA, "gguf", g), "-ngl", "99", "-fa", "1",
                            "-p", "512", "-n", "128", "-r", "3", "-o", "json"], capture_output=True, text=True, env=env, timeout=600)
        try:
            out["llamacpp"][g] = [{k: x.get(k) for k in ("build_commit", "n_prompt", "n_gen", "avg_ts", "stddev_ts", "model_size",
                                                         "gpu_info", "flash_attn")} for x in json.loads(p.stdout)]
        except Exception:
            out["llamacpp"][g] = {"error": p.stderr[-800:]}
        print(g, out["llamacpp"][g], flush=True)
    S.save("smoke", out)


if __name__ == "__main__":
    S.require_lock()
    for s in sys.argv[1:]:
        t = time.time()
        print(f"=== {s} {time.strftime('%H:%M:%S')}", flush=True)
        {"big14": step_big14, "big14u": step_big14_default_util, "smoke": step_smoke}[s]()
        print(f"=== {s} done in {time.time() - t:.0f} s", flush=True)
