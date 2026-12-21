"""l4_vllm.py: lesson 4's own runs on the desk (vLLM 0.35.0, Qwen2.5-7B-Instruct, bf16, GPU 0; the world's harness
serve_lib.py, unchanged; FlashAttention 2, vLLM's default backend here, unless a step says otherwise). Rough timings.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l4 <venv>/bin/python l4_vllm.py fit chat evict fp8

Steps (each writes ../runs/l4_<step>.json):
  fit    How many requests fit in the cache. --max-num-seqs 512 (so the cap of 256 does not bind). One wave of N requests
         sent at once (N users, one request each), each a 64-token random prompt and exactly 704 output tokens
         (end-of-sequence ignored, greedy): 768 tokens per request, so every request reaches its full length within a
         few steps of the others. N = 256, 296, 304, 307, 308, 312, 320, 384. Preemptions from /metrics, running and
         KV use from the gauges, per-request longest gap. 3 repeats, a fresh seed each. (~9 min)
  chat   The chat workload's real lengths. 256 chat prompts (chat template), greedy, max_tokens 4096 (the client's
         limit), stopping at end-of-sequence, 64 users. One run (the lengths are the data; greedy answers repeat).
         Per-request prompt and answer tokens, the KV use gauge. (~2 min)
  evict  Prefix-cache eviction, and a CPU tier behind it. VLLM_SERVER_DEV_MODE=1. Each repeat: empty the prefix cache;
         shared-prompt question A (cold), question B (its 2,048-token system prompt now cached); a filler wave of 256
         random requests (960 prompt + 64 output tokens, 256 users) that allocates more blocks than the cache holds;
         question C. Default server, then the same with --kv-offloading-size 8 (vLLM's native CPU offloading, 8 GiB).
         First-token times and prefix hits per question. 3 repeats. (~6 min)
  fp8    The cache in fp8 (--kv-cache-dtype fp8, --max-num-seqs 512, attention backend as vLLM chooses): the KV tokens
         from the log; one request at a time (20 requests, 512 in, 256 out); the fit wave at 384; the world's cap-512
         closed loop (512 users, 512 in, 256 out, 1,024 requests). 3 repeats. (~8 min)
"""
import json, os, random, statistics, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

OUT = os.path.join(HERE, "..", "runs")
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]           # the desk's one deliberate setting (world README, "The engines")
REPEATS = 3
FIT_LEVELS = (256, 296, 304, 307, 308, 312, 320, 384)


def keep(r, per_request=False):
    s = r["summary"]
    out = {"label": r["label"], "concurrency": r["concurrency"],
           "summary": {k: s[k] for k in ("requests", "completed", "errors", "duration_s", "in_tokens", "out_tokens",
                                         "out_tok_s", "req_s", "ttft_ms", "tpot_ms", "itl_ms", "e2e_ms")},
           "metrics": r["metrics"], "gauges": r["gauges"],
           "telemetry": {k: v for k, v in (r.get("telemetry") or {}).items() if not isinstance(v, list)}}
    if per_request and r.get("requests"):
        rows = []
        for q in r["requests"]:
            c = q["chunks_ms"]
            gaps = [b[0] - a[0] for a, b in zip(c, c[1:])]
            rows.append({"prompt_len": q["prompt_len"], "out_len": q["out_len"],
                         "ttft_ms": round(c[0][0] - q["sent_ms"], 2) if c else None,
                         "max_gap_ms": round(max(gaps), 2) if gaps else None,
                         "gaps_over_1s": sum(1 for g in gaps if g > 1000),
                         "e2e_ms": round(c[-1][0] - q["sent_ms"], 2) if c else None})
        out["per_request"] = rows
    return out


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data

    def columns(x):                                   # per_request lists become columns (ms rounded): committed files stay small
        if isinstance(x, dict):
            pr = x.get("per_request")
            if isinstance(pr, list) and pr:
                x["per_request"] = {k: [None if q.get(k) is None else round(q[k]) for q in pr] for k in pr[0]}
            for v in x.values():
                columns(v)
        elif isinstance(x, list):
            for v in x:
                columns(v)
    if name.startswith("l4_fit"):
        columns(data)
    s = json.dumps(data, indent=1, default=str)
    s = s.replace(os.path.expanduser("~"), "~")      # no home path in a committed file
    p = os.path.join(OUT, name + ".json")
    open(p, "w").write(s)
    print("saved", p, len(s) // 1024, "KiB", flush=True)


def describe(srv):
    d = srv.describe()
    return json.loads(json.dumps(d, default=str).replace(os.path.expanduser("~"), "~"))


def fit_wave(srv, n, rep, tag):
    reqs = S.random_requests(n, 64, 704, seed=S.seed_for(tag, n, rep))
    r = S.run_load(srv, reqs, n, label=f"{tag} N={n} rep {rep}", keep_tokens=True)
    print(S.line(r), "| preempt", r["metrics"].get("preemptions"), "| run max", r["gauges"].get("running_max"),
          "| kv max", r["gauges"].get("kv_usage_max"), flush=True)
    return keep(r, per_request=True)


def step_fit(levels=FIT_LEVELS):
    out = {"setup": "--max-num-seqs 512; one wave of N requests sent at once, 64 random prompt tokens and exactly 704 "
                    "output tokens each (768 in all; eos ignored, greedy); 3 repeats, own seed each", "levels": {}}
    with S.Server("vllm", M, tag="l4_fit", args=BASE + ["--max-num-seqs", "512"]) as srv:
        S.warmup(srv)
        for n in levels:
            out["levels"][str(n)] = {"repeats": [fit_wave(srv, n, rep, "l4fit") for rep in range(REPEATS)]}
        out["server"] = describe(srv)
    save("l4_fit", out)


def step_chat():
    reqs = S.text_requests(os.path.join(WORLD, "workloads", "chat.jsonl"), out_len=4096)
    out = {"setup": "chat workload, 256 prompts through the chat template, greedy, max_tokens 4096, stop at end-of-sequence, "
                    "64 users, one run"}
    with S.Server("vllm", M, tag="l4_chat", args=BASE) as srv:
        S.warmup(srv)
        r = S.run_load(srv, reqs, 64, label="chat c=64", keep_tokens=True)
        print(S.line(r), "| kv max", r["gauges"].get("kv_usage_max"), flush=True)
        out["run"] = keep(r, per_request=True)
        out["server"] = describe(srv)
    save("l4_chat", out)


def raw_metrics(port):
    m = S.metrics(port)
    return {k: v for k, v in m.items() if any(s in k for s in ("prefix", "offload", "kv_", "connector", "transfer"))}


def one(srv, req, label):
    m0 = raw_metrics(srv.port)
    r = S.run_load(srv, [req], 1, label=label)
    m1 = raw_metrics(srv.port)
    d = {k: m1.get(k, 0) - m0.get(k, 0) for k in set(m0) | set(m1) if m1.get(k, 0) != m0.get(k, 0)}
    return {"label": label, "ttft_ms": r["summary"]["ttft_ms"]["median"], "prompt_tokens": len(req["prompt_ids"]),
            "metrics": r["metrics"], "raw_metric_changes": d}


def step_evict():
    sp = json.load(open(os.path.join(WORLD, "workloads", "shared_prompt.json")))
    tok = S.tokenizer(M)

    def q(i):
        text = tok.apply_chat_template([{"role": "system", "content": sp["system"]},
                                        {"role": "user", "content": sp["questions"][i]["prompt"]}],
                                       add_generation_prompt=True, tokenize=False)
        return {"prompt_ids": tok(text, add_special_tokens=False)["input_ids"], "max_tokens": 32, "ignore_eos": True}
    out = {"setup": "each repeat: prefix cache emptied; question A (cold), question B (shared system prompt cached), a "
                    "filler wave of 256 random requests (960 prompt + 64 output tokens, 256 users, more blocks than the "
                    "cache holds), question C. Questions are shared-prompt workload questions, 32 tokens out.", "modes": {}}
    for mode, extra in (("gpu_only", []), ("cpu_tier", ["--kv-offloading-size", "8"])):
        try:
            with S.Server("vllm", M, tag=f"l4_evict_{mode}", args=BASE + extra, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
                S.warmup(srv)
                reps = []
                for rep in range(REPEATS):
                    S.reset_prefix_cache(srv)
                    base = 10 + 7 * rep
                    a = one(srv, q(base), f"{mode} A rep {rep}")
                    b = one(srv, q(base + 1), f"{mode} B rep {rep}")
                    m0 = raw_metrics(srv.port)
                    fill = S.run_load(srv, S.random_requests(256, 960, 64, seed=S.seed_for("l4fill", mode, rep)), 256,
                                      label=f"{mode} filler rep {rep}")
                    c = one(srv, q(base + 2), f"{mode} C rep {rep}")
                    rec = {"A": a, "B": b, "C": c, "filler": keep(fill)}
                    print(mode, rep, "A", round(a["ttft_ms"], 1), "B", round(b["ttft_ms"], 1), "C", round(c["ttft_ms"], 1),
                          "| C hits", c["metrics"].get("prefix_cache_hits"), c["raw_metric_changes"], flush=True)
                    reps.append(rec)
                out["modes"][mode] = {"repeats": reps, "server": describe(srv)}
        except RuntimeError as e:
            out["modes"][mode] = {"error": str(e).replace(os.path.expanduser("~"), "~")[-3000:]}
            print(mode, "FAILED", str(e)[-800:], flush=True)
    save("l4_evict", out)


def step_fp8():
    out = {"setup": "--kv-cache-dtype fp8 --max-num-seqs 512, attention backend vLLM's choice; one at a time (20 "
                    "requests, 512 in, 256 out); the fit wave at N=384; the closed loop at 512 users (512 in, 256 out, "
                    "1,024 requests). 3 repeats each.", "runs": {}}
    try:
        with S.Server("vllm", M, tag="l4_fp8", args=BASE + ["--max-num-seqs", "512", "--kv-cache-dtype", "fp8"],
                      attention="auto") as srv:
            S.warmup(srv)
            reps = []
            for rep in range(REPEATS):
                r = S.run_load(srv, S.random_requests(20, 512, 256, seed=S.seed_for("l4fp8one", rep)), 1,
                               label=f"fp8 one rep {rep}")
                print(S.line(r), flush=True)
                reps.append(keep(r))
            out["runs"]["one"] = {"repeats": reps, "combined": S.combine(reps)}
            out["runs"]["fit384"] = {"repeats": [fit_wave(srv, 384, rep, "l4fp8fit") for rep in range(REPEATS)]}
            reps = []
            for rep in range(REPEATS):
                reqs = S.random_requests(1024, 512, 256, seed=S.seed_for("l4fp8c512", rep))
                r = S.run_load(srv, reqs, 512, label=f"fp8 c=512 rep {rep}")
                print(S.line(r), "| preempt", r["metrics"].get("preemptions"), "| run max", r["gauges"].get("running_max"),
                      flush=True)
                reps.append(keep(r))
            out["runs"]["c512"] = {"repeats": reps, "combined": S.combine(reps)}
            out["server"] = describe(srv)
    except RuntimeError as e:
        out["error"] = str(e).replace(os.path.expanduser("~"), "~")[-3000:]
        print("fp8 FAILED", str(e)[-800:], flush=True)
    save("l4_fp8", out)


def step_fit2():
    """The edge, closer: the same waves at N = 280, 288, 290, 291, 292, 293, and one wave at 320 whose token arrival
    times are kept for 6 streams that were preempted and 6 that were not (the figure of section 4)."""
    out = {"setup": "as fit; N = 280, 288, 290, 291, 292, 293 (3 repeats); one more wave at N = 320 with the arrival "
                    "times of 12 streams kept", "levels": {}}
    with S.Server("vllm", M, tag="l4_fit2", args=BASE + ["--max-num-seqs", "512"]) as srv:
        S.warmup(srv)
        for n in (280, 288, 290, 291, 292, 293):
            out["levels"][str(n)] = {"repeats": [fit_wave(srv, n, rep, "l4fit2") for rep in range(REPEATS)]}
        reqs = S.random_requests(320, 64, 704, seed=S.seed_for("l4gaps", 320))
        r = S.run_load(srv, reqs, 320, label="gaps N=320", keep_tokens=True)
        k = keep(r, per_request=True)
        rows = r["requests"]
        stalled = [i for i, q in enumerate(k["per_request"]) if q["max_gap_ms"] and q["max_gap_ms"] > 1000]
        calm = [i for i, q in enumerate(k["per_request"]) if q["max_gap_ms"] and q["max_gap_ms"] < 500]
        pick = stalled[:6] + calm[:6]
        k["streams"] = [{"index": i, "preempted": i in stalled, "sent_ms": rows[i]["sent_ms"],
                         "t_ms": [round(t, 1) for t, _ in rows[i]["chunks_ms"]]} for i in pick]
        out["gaps320"] = k
        print(S.line(r), "| preempt", r["metrics"].get("preemptions"), "| stalled", len(stalled), flush=True)
        out["server"] = describe(srv)
    save("l4_fit2", out)


def step_evict2():
    """When is the cached system prompt evicted? The same A, B, filler, C sequence with fillers of 128 to 256 requests
    of 1,024 tokens (16 blocks each). Read from the code: evicted once the filler has taken more blocks than the free
    blocks queued ahead of the prompt's (about 3,661 of 3,695, so about 229 requests)."""
    sp = json.load(open(os.path.join(WORLD, "workloads", "shared_prompt.json")))
    tok = S.tokenizer(M)

    def q(i):
        text = tok.apply_chat_template([{"role": "system", "content": sp["system"]},
                                        {"role": "user", "content": sp["questions"][i]["prompt"]}],
                                       add_generation_prompt=True, tokenize=False)
        return {"prompt_ids": tok(text, add_special_tokens=False)["input_ids"], "max_tokens": 32, "ignore_eos": True}
    out = {"setup": "gpu only; per filler size and repeat: prefix cache emptied; A (cold), B (cached prompt), a filler "
                    "of N random requests (960 prompt + 64 output tokens, 256 users), C. N = 128, 224, 228, 232, 240, 256; "
                    "2 repeats", "levels": {}}
    with S.Server("vllm", M, tag="l4_evict2", args=BASE, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
        S.warmup(srv)
        for n in (128, 224, 228, 232, 240, 256):
            reps = []
            for rep in range(2):
                S.reset_prefix_cache(srv)
                base = 40 + 7 * rep
                a = one(srv, q(base), f"A n={n}")
                b = one(srv, q(base + 1), f"B n={n}")
                fill = S.run_load(srv, S.random_requests(n, 960, 64, seed=S.seed_for("l4fill2", n, rep)), 256,
                                  label=f"filler n={n}")
                c = one(srv, q(base + 2), f"C n={n}")
                reps.append({"A": a, "B": b, "C": c, "filler_kv_max": fill["gauges"].get("kv_usage_max"),
                             "filler_preemptions": fill["metrics"].get("preemptions")})
                print("evict2 n", n, "A", round(a["ttft_ms"], 1), "B", round(b["ttft_ms"], 1), "C", round(c["ttft_ms"], 1),
                      "C hits", c["metrics"].get("prefix_cache_hits"), "kv max", fill["gauges"].get("kv_usage_max"), flush=True)
            out["levels"][str(n)] = reps
        out["server"] = describe(srv)
    save("l4_evict2", out)


if __name__ == "__main__":
    steps = {"evict2": step_evict2, "fit": step_fit, "chat": step_chat, "evict": step_evict, "fp8": step_fp8, "fit2": step_fit2}
    for name in sys.argv[1:]:
        t = time.time()
        steps[name]()
        print(f"step {name} done in {time.time() - t:.0f} s", flush=True)
