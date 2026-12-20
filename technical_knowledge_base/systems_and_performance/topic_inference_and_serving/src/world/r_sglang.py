"""r_sglang.py: SGLang 1.0.1 on the desk, the same sweep and the same client as vLLM (Qwen2.5-7B-Instruct, bf16, GPU 0).

  sh gpu.sh inf-world ~/kb_data/inference/venv/bin/python r_sglang.py sweep [stream]
  sweep   users 1, 4, 16, 64, 256, 512; 512 random tokens in, 256 out, end-of-sequence ignored; the same seeds as
          r_vllm.py's sweep (so both engines get the same prompts); 3 repeats. SGLang's defaults (its own attention
          backend, memory fraction, chunked prefill 4,096, no cap on running requests) except --enable-metrics.
  stream  the stream question (the probe's open question 4): at 64 and 256 users, every token's arrival time in both
          engines, one repeat each with the token times kept for 8 streams: how many tokens each streamed chunk
          carries, and the gaps between chunks against the gaps per token.
Writes runs/sglang_sweep.json, runs/stream_check.json.
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import serve_lib as S
import r_vllm as V

M = S.MODEL_7B


def step_sweep():
    out = {"setup": "random token prompts, 512 in, 256 out, eos ignored; n = 4 x users (16 to 1024); the same seeds as vllm_sweep",
           "levels": {}}
    with S.Server("sglang", M, tag="sglang_sweep") as srv:
        S.warmup(srv)
        names = sorted(k for k in S.metrics(srv.port) if k.startswith("sglang:"))
        need = [v[1] for v in list(S.COUNTERS.values()) + list(S.GAUGES.values()) if v[1]]
        missing = [n for n in need if n not in names]
        out["metric_names"], out["metric_names_missing"] = names, missing
        print("SGLang metrics missing:", missing, flush=True)
        for c in V.LEVELS:
            reps = [V.slim(V.sweep_level(srv, c, rep, "sweep")) for rep in range(V.REPEATS)]
            out["levels"][str(c)] = {"repeats": reps, "combined": S.combine(reps)}
        out["server"] = srv.describe()
    S.save("sglang_sweep", out)


def step_stream():
    out = {"setup": "512 in, 256 out, eos ignored; 64 users (256 requests) and 256 users (1,024 requests); the token times "
                    "of 8 streams kept", "runs": {}}
    for eng, args in (("vllm", V.BASE), ("sglang", [])):
        with S.Server(eng, M, tag=f"{eng}_stream", args=args) as srv:
            S.warmup(srv)
            for c in (64, 256):
                r = V.sweep_level(srv, c, 0, "stream", keep=True)
                r["requests"] = r["requests"][:8]
                out["runs"][f"{eng}_c{c}"] = V.slim(r)
            out["runs"][f"server_{eng}"] = srv.describe()
    S.save("stream_check", out)


if __name__ == "__main__":
    S.require_lock()
    for s in sys.argv[1:]:
        t = time.time()
        print(f"=== {s} {time.strftime('%H:%M:%S')}", flush=True)
        {"sweep": step_sweep, "stream": step_stream}[s]()
        print(f"=== {s} done in {time.time() - t:.0f} s", flush=True)
