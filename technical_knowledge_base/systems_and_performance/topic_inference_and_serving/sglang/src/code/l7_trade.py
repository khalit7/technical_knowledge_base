"""l7_trade.py: the first-token and stutter trade between the two engines, measured with every token's arrival time.

  KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l7 ~/kb_data/inference/venv/bin/python code/l7_trade.py [servers...]

Servers (one start each, GPU 0, the 7B in bf16):
  vllm_fa2     vLLM 0.35.0, FlashAttention 2 (the desk's default), --gpu-memory-utilization 0.9
  vllm_fi      vLLM 0.35.0, FlashInfer attention (the backend SGLang uses), the same memory setting
  sgl          SGLang 1.0.1, its defaults (FlashInfer, prefill batches kept apart from decode batches, chunks of 4,096)
  sgl_mix      SGLang 1.0.1 with --enable-mixed-chunk (prefill chunks mixed into decode batches, as vLLM does)
  sgl_mix2048  the same with --chunked-prefill-size 2048 (vLLM's token budget on this card)
Loads (512 random prompt tokens, 256 answer tokens, end of answer ignored, greedy; the same seeds on every server):
  c64      closed loop, 64 users, 256 requests, 3 repeats
  poisson  open loop, Poisson arrivals at 8 requests a second, 240 requests (about 30 s), 3 repeats
  c256     closed loop, 256 users, 1,024 requests, 1 repeat (SGLang's KV pool holds fewer requests: see the README)
Tokens are counted from each engine's streamed usage counts (count_mode "usage"), not from log-probabilities: SGLang
1.0.1 never mixes a prompt into a decode batch for a request that asks for log-probabilities (scheduler.py L5774 to L5778),
so the mixed-chunk servers would not mix. Every request's token arrival times are kept while the run lasts and reduced to per-stream numbers (l7_lib.gap_report);
12 streams of each first repeat are kept whole for the figure. Writes runs/l7_trade_<server>.json.
About 5 minutes per server.
"""
import sys, time
import l7_lib as L

S = L.S
BASE = ["--gpu-memory-utilization", "0.9"]
SERVERS = {
    "vllm_fa2": dict(engine="vllm", args=BASE, attention="FLASH_ATTN"),
    "vllm_fi": dict(engine="vllm", args=BASE, attention="FLASHINFER"),
    "sgl": dict(engine="sglang", args=[], attention="flashinfer"),
    "sgl_mix": dict(engine="sglang", args=["--enable-mixed-chunk"], attention="flashinfer"),
    "sgl_mix2048": dict(engine="sglang", args=["--enable-mixed-chunk", "--chunked-prefill-size", "2048"],
                        attention="flashinfer"),
}
LOADS = [("c64", 64, None, 256, 3), ("poisson", 1024, 8.0, 240, 3), ("c256", 256, None, 1024, 1)]
KEEP_STREAMS = 12


def slim(r):
    return {k: v for k, v in r.items() if k != "server"}


def one_server(name):
    cfg = SERVERS[name]
    out = {"server_name": name, "setup": __doc__.split("Loads")[1][:600], "loads": {}}
    with S.Server(cfg["engine"], L.M, tag=f"l7_{name}", args=cfg["args"], attention=cfg["attention"]) as srv:
        S.warmup(srv)
        for load, users, rate, n, reps in LOADS:
            res = []
            for rep in range(reps):
                reqs = S.random_requests(n, 512, 256, seed=S.seed_for("l7trade", load, rep))
                r = S.run_load(srv, reqs, users, rate=rate, keep_tokens=True, count_mode="usage", seed=S.seed_for("l7arr", load, rep),
                               label=f"{name} {load} rep {rep}")
                keep = None
                if rep == 0:
                    keep = [{"sent_ms": q["sent_ms"], "chunks_ms": [c[0] for c in q["chunks_ms"]]}
                            for q in r["requests"][:KEEP_STREAMS]]
                rep_ = L.gap_report(r)
                if keep:
                    r["kept_streams"] = keep
                r.pop("streams", None) if rep else None
                print(S.line(r), "| run max", r["gauges"].get("running_max"), "| gaps", {k: round(v, 3) if isinstance(v, float) else v for k, v in rep_.items()}, flush=True)
                res.append(slim(r))
            comb = S.combine(res)
            for k in ("share_streams_gap_over_100", "share_streams_gap_over_200", "gaps_over_100_per_stream",
                      "longest_gap_ms", "longest_gap_after_token2_ms", "median_stream_longest_gap_ms", "ttft_ms_median"):
                comb["gap." + k] = S.med_spread([x["gap_report"].get(k) for x in res])
            comb["running_max"] = S.med_spread([x["gauges"].get("running_max") for x in res])
            out["loads"][load] = {"repeats": res, "combined": comb}
        out["server"] = srv.describe()
    L.save(f"l7_trade_{name}", out)


if __name__ == "__main__":
    S.require_lock()
    names = sys.argv[1:] or list(SERVERS)
    for nm in names:
        t = time.time()
        print(f"=== {nm} {time.strftime('%H:%M:%S')}", flush=True)
        one_server(nm)
        print(f"=== {nm} done in {time.time() - t:.0f} s", flush=True)
