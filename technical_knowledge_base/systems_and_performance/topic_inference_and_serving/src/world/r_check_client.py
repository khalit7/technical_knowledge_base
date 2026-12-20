"""r_check_client.py: does the desk's client (serve_lib.run_load) move the numbers? Against `vllm bench serve`.

  sh gpu.sh inf-world ~/kb_data/inference/venv/bin/python r_check_client.py        (~6 minutes)
One vLLM server (the desk's settings). At 1 user (16 requests) and 256 users (1,024 requests), 512 random tokens in and 256
out, eos ignored: (a) serve_lib counting tokens with logprobs (the default), (b) serve_lib counting with vLLM's usage
stream (no logprobs), (c) vllm bench serve (its own random prompts). Writes runs/client_check.json.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import serve_lib as S
import r_vllm as V

S.require_lock()
out = {"runs": {}}
with S.Server("vllm", S.MODEL_7B, tag="client_check", args=V.BASE) as srv:
    S.warmup(srv)
    for c in (1, 256):
        n = 16 if c == 1 else 1024
        for mode in ("logprobs", "usage"):
            r = S.run_load(srv, S.random_requests(n, 512, 256, seed=S.seed_for("cc", c, mode)), c, count_mode=mode)
            print(mode, S.line(r), flush=True)
            out["runs"][f"{mode}_c{c}"] = V.slim(r)
        res = os.path.join(S.LOGS, f"cc_bench_c{c}.json")
        cmd = [os.path.join(srv.venv, "bin", "python"), "-m", "vllm.entrypoints.cli.main", "bench", "serve", "--backend", "vllm",
               "--model", S.MODEL_7B, "--port", str(srv.port), "--dataset-name", "random", "--random-input-len", "512",
               "--random-output-len", "256", "--ignore-eos", "--max-concurrency", str(c), "--num-prompts", str(n),
               "--seed", str(S.seed_for("cc", c, "bench") % 100000), "--percentile-metrics", "ttft,tpot,itl,e2el",
               "--save-result", "--result-dir", S.LOGS, "--result-filename", os.path.basename(res)]
        subprocess.run(["nice", "-n", "15"] + cmd, env=S.engine_env(srv.venv, "0"), capture_output=True, check=True, timeout=900)
        d = json.load(open(res))
        out["runs"][f"vllm_bench_c{c}"] = {k: d.get(k) for k in ("completed", "output_throughput", "request_throughput", "median_ttft_ms",
                                                                  "p99_ttft_ms", "median_tpot_ms", "p99_tpot_ms", "median_itl_ms",
                                                                  "p99_itl_ms", "total_output_tokens")}
        print("bench", out["runs"][f"vllm_bench_c{c}"], flush=True)
    out["server"] = srv.describe()
S.save("client_check", out)
