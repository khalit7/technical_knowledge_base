"""l1_vllm.py: lesson 1's runs on the desk (vLLM 0.35.0, FlashAttention 2, Qwen2.5-7B-Instruct in bf16, GPU 0).

  cd src/code && KB_SCRATCH=<the bench lock folder> sh ../../../src/world/gpu.sh inf-l1 \
      ~/kb_data/inference/venv/bin/python -B l1_vllm.py          (about 6 minutes)

The desk's flags (world README, "The engines": --gpu-memory-utilization 0.9, --generation-config vllm, defaults
otherwise: prefix caching on, chunked prefill with a 2,048-token budget, CUDA graphs). Every prompt is fresh random
token ids (its own seed per length and repeat, so the prefix cache never hits; checked from /metrics), sent as ids.
1. prefill  one request at a time, max_tokens 1: the first token's time (client) and vLLM's own prefill and
            first-token histograms, for prompts of 1 to 8,192 tokens. 8 requests per length, 3 repeats.
2. context  one request at a time, 128 answer tokens: the time per output token at prompts of 128 to 32,000 tokens
            (the context the cache holds grows from there). 3 requests per length, 3 repeats.
Writes ../runs/l1_vllm.json (medians of the repeats beside each repeat's value).
"""
import json, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

S.require_lock()
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9", "--generation-config", "vllm"]
H = ["vllm:time_to_first_token_seconds", "vllm:request_queue_time_seconds", "vllm:request_prefill_time_seconds",
     "vllm:request_decode_time_seconds", "vllm:inter_token_latency_seconds", "vllm:e2e_request_latency_seconds"]
PREFILL = (1, 8, 16, 32, 64, 96, 128, 160, 192, 256, 384, 512, 768, 1024, 2048, 4096, 8192)
CONTEXT = (128, 1024, 4096, 8192, 16384, 32000)


def med(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


out = {"setup": __doc__.split("\n\n", 1)[1], "prefill": {}, "context": {}}
with S.Server("vllm", M, tag="l1_desk", args=BASE, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
    S.warmup(srv)
    for L in PREFILL:
        reps = []
        for rep in range(3):
            m0 = S.metrics(srv.port)
            r = S.run_load(srv, S.random_requests(8, L, 1, seed=S.seed_for("l1_prefill", L, rep)), 1,
                           label=f"prefill {L} rep {rep}")
            ph = S.histograms("vllm", m0, S.metrics(srv.port), H)
            s = r["summary"]
            reps.append({"ttft_ms_median": s["ttft_ms"]["median"], "phases": ph,
                         "prefix_hit_rate": r["metrics"].get("prefix_hit_rate"),
                         "sm_mhz": ((r.get("telemetry") or {}).get("0") or {}).get("sm_mhz_median")})
        out["prefill"][str(L)] = {"reps": reps,
                                  "ttft_ms": med(x["ttft_ms_median"] for x in reps),
                                  "prefill_ms": med(x["phases"].get("request_prefill_time_seconds_mean_ms") for x in reps),
                                  "server_ttft_ms": med(x["phases"].get("time_to_first_token_seconds_mean_ms") for x in reps),
                                  "queue_ms": med(x["phases"].get("request_queue_time_seconds_mean_ms") for x in reps)}
        print("prefill", L, {k: v for k, v in out["prefill"][str(L)].items() if k != "reps"},
              "hit", [x["prefix_hit_rate"] for x in reps], flush=True)
    for L in CONTEXT:
        reps = []
        for rep in range(3):
            m0 = S.metrics(srv.port)
            r = S.run_load(srv, S.random_requests(3, L, 128, seed=S.seed_for("l1_context", L, rep)), 1,
                           label=f"context {L} rep {rep}")
            ph = S.histograms("vllm", m0, S.metrics(srv.port), H)
            s = r["summary"]
            reps.append({"tpot_ms_median": s["tpot_ms"]["median"], "itl_ms_median": s["itl_ms"]["median"],
                         "itl_ms_p99": s["itl_ms"]["p99"], "ttft_ms_median": s["ttft_ms"]["median"], "phases": ph,
                         "prefix_hit_rate": r["metrics"].get("prefix_hit_rate")})
        out["context"][str(L)] = {"reps": reps, "tpot_ms": med(x["tpot_ms_median"] for x in reps),
                                  "ttft_ms": med(x["ttft_ms_median"] for x in reps),
                                  "itl_ms_p99": med(x["itl_ms_p99"] for x in reps)}
        print("context", L, {k: v for k, v in out["context"][str(L)].items() if k != "reps"}, flush=True)
    out["server"] = srv.describe()
out["environment"] = S.environment()
p = os.path.join(HERE, "..", "runs", "l1_vllm.json")
s = json.dumps(out, indent=1, default=str).replace(os.path.expanduser("~"), "~")   # no home path in the repo
assert len(s) < 900_000
open(p, "w").write(s)
print("saved", p, len(s))
