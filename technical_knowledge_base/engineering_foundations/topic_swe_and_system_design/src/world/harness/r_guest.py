"""Run (guest): is the model stub's shape honest? A real small model on the CPU against the stub set to its timings.

The guest: Qwen2.5-0.5B-Instruct (bf16 GGUF, ~/kb_data/inference/gguf/qwen2.5-0.5B-instruct-bf16.gguf) served by
llama.cpp's llama-server built for the inference course (~/kb_data/inference/llama.cpp/src/build/bin). CPU only:
CUDA_VISIBLE_DEVICES is empty (the build has CUDA, so no GPU may be visible to it), --device none, -ngl 0, 4 threads
pinned to cores 20 to 23, nice 15, one slot, prompt caching off. The client streams the same chat request each time
(a ~200-token prompt, 64 output tokens, temperature 0) and records the first-token time and every gap between tokens.
Then the stub runs natively (uvicorn, core 24) with TTFT_MS and TPOT_MS set to the guest's measured medians, and the
same client measures it. Per repeat: 2 warm-up requests, then 8 measured requests to each server.
Three repeats. Output: runs/guest.json."""
import json
import os
import subprocess
import time

import httpx
import numpy as np

import world as W

REPEATS = 3
BIN = os.path.expanduser("~/kb_data/inference/llama.cpp/src/build/bin")
GGUF = os.path.expanduser("~/kb_data/inference/gguf/qwen2.5-0.5B-instruct-bf16.gguf")
LLAMA, STUB = 58095, 58096
PROMPT = ("You are the assistant of a chat product. A user writes: my web service answers in 40 ms at night and in "
          "900 ms at noon, with the same code and the same database. The CPU is at 80% at noon. Explain, step by step, "
          "what is happening, which numbers I should measure first, and what I should change, in plain words. ") * 2
BODY = {"model": "guest", "messages": [{"role": "user", "content": PROMPT}], "max_tokens": 64, "temperature": 0,
        "stream": True, "cache_prompt": False, "ignore_eos": True}


def stream_once(port):
    t0 = time.perf_counter()
    stamps = []
    with httpx.Client(timeout=120) as c:
        with c.stream("POST", f"http://127.0.0.1:{port}/v1/chat/completions", json=BODY) as r:
            for line in r.iter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    d = json.loads(line[6:])
                    if d.get("choices") and d["choices"][0].get("delta", {}).get("content"):
                        stamps.append(time.perf_counter())
    gaps = np.diff(stamps) * 1000
    return {"first_ms": (stamps[0] - t0) * 1000, "tokens": len(stamps), "gaps_ms": gaps.tolist(),
            "total_ms": (stamps[-1] - t0) * 1000}


def measure(port, n=8, warm=2):
    for _ in range(warm):
        stream_once(port)
    runs = [stream_once(port) for _ in range(n)]
    gaps = np.concatenate([r["gaps_ms"] for r in runs])
    return {"first_ms": W.summarize([r["first_ms"] for r in runs]), "gap_ms": W.summarize(gaps),
            "gap_p10_ms": round(float(np.percentile(gaps, 10)), 3), "gap_cv": round(float(gaps.std() / gaps.mean()), 4),
            "total_ms": W.summarize([r["total_ms"] for r in runs]), "tokens": sorted({r["tokens"] for r in runs})}


def gpu_procs():
    out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout
    return out.strip().splitlines()


def main():
    reps = []
    env = {"guest": "Qwen2.5-0.5B-Instruct bf16 GGUF", "server": "llama.cpp llama-server", "threads": 4,
           "cores": "20-23", "gpu_layers": 0, "cuda_visible_devices": ""}
    for rep in range(REPEATS):
        W.log("repeat", rep)
        e = dict(os.environ, CUDA_VISIBLE_DEVICES="")
        llama = subprocess.Popen(["nice", "-n", "15", "taskset", "-c", "20-23", f"{BIN}/llama-server", "-m", GGUF,
                                  "--device", "none", "-ngl", "0", "-t", "4", "-c", "4096", "-np", "1", "--port", str(LLAMA),
                                  "--host", "127.0.0.1", "--no-webui", "--no-cache-prompt"],
                                 stdout=subprocess.DEVNULL, stderr=open(os.path.join(W.BIG, "llama.log"), "w"), env=e)
        try:
            W.wait_until(lambda: httpx.get(f"http://127.0.0.1:{LLAMA}/health", timeout=2).status_code == 200, 120, 0.5, "llama-server")
            mine = [p for p in gpu_procs() if str(llama.pid) in p or "llama" in p]
            guest = measure(LLAMA)
            guest["gpu_processes_named_llama"] = mine
        finally:
            llama.terminate()
            llama.wait(30)
        W.log("guest", json.dumps({k: guest[k] for k in ("first_ms", "gap_ms", "gap_cv")}))
        se = dict(os.environ, TTFT_MS=str(guest["first_ms"]["p50"]), TPOT_MS=str(guest["gap_ms"]["p50"]))
        stub = subprocess.Popen(["taskset", "-c", "24", os.path.join(os.path.dirname(os.sys.executable), "uvicorn"), "stub:app",
                                 "--app-dir", os.path.join(W.WORLD, "model_stub"), "--port", str(STUB), "--log-level", "warning"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=se)
        try:
            W.wait_until(lambda: httpx.get(f"http://127.0.0.1:{STUB}/healthz", timeout=2).status_code == 200, 30, 0.2, "stub")
            s = measure(STUB)
        finally:
            stub.terminate()
            stub.wait(30)
        W.log("stub", json.dumps({k: s[k] for k in ("first_ms", "gap_ms", "gap_cv")}))
        reps.append({"guest": guest, "stub": s, "stub_set_to": {"TTFT_MS": guest["first_ms"]["p50"], "TPOT_MS": guest["gap_ms"]["p50"]}})
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {f"{who}_{k}": pick(lambda r, who=who, k=k: r[who][k.split(':')[0]][k.split(':')[1]] if ":" in k else r[who][k])
               for who in ("guest", "stub") for k in ("first_ms:p50", "gap_ms:p50", "gap_ms:p99", "total_ms:p50", "gap_cv")}
    summary = {k.replace(":", "_"): v for k, v in summary.items()}
    W.write_run("guest", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
