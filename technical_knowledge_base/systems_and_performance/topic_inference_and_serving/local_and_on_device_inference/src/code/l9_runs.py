"""l9_runs.py: lesson 9's runs on the desk: one person's model on one machine, on the CPU, the GPU, and both.

  cd src; KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l9 ~/kb_data/inference/venv/bin/python code/l9_runs.py [steps]

Steps (default: all, in this order; each writes runs/l9_<step>.json):
  membw    the CPU's own memory read speed: code/l9_membw.c (a read-only pass over 4 GiB), 1, 2, 4 and 8 threads, 5 passes.
  cpu      llama-bench on the CPU only (no GPU visible): bf16, Q8_0 and Q4_K_M, 512-token prompt (pp512) and 128 answer
           tokens (tg128), 8 threads, 3 repetitions; then Q4_K_M's answer speed at 1, 2, 4 and 8 threads (tg64, 3 reps).
  gpu      llama-bench with every layer on GPU 0: the three files, pp512 and tg128, 5 repetitions, flash attention on.
  offload  llama-bench, Q4_K_M, GPU 0 visible, -ngl 0, 4, 8, ..., 28 and 99 (all 28 layers plus the output layer):
           pp512 and tg128, 3 repetitions, 8 threads; and -ngl 0 with op offload off (-nopo 1), so the prompt stays on the CPU.
  server   llama-server with Q4_K_M, its defaults except port, threads and (for the CPU run) no GPU: the start-up log's memory
           lines, then 5 chat requests (the chat workload's first prompts, 128 answer tokens, greedy, end of answer ignored)
           streamed and timed; once with every layer on GPU 0, once on the CPU only.
  ollama   Ollama (the installed /usr/local/bin/ollama, run as our own server on port 11481 with a model store in
           ~/kb_data/inference/l9/), the same Q4_K_M file imported with a one-line Modelfile; its defaults read from its
           start-up log and /api/ps; 3 timed generations; one 12,000-token document sent with the default context and
           again with num_ctx 16384, to see how much of the prompt the model is given.
Every server is started by pid in its own session and stopped by its process group. GPU 0 only. Timings rough: one machine,
one day. Big files stay in ~/kb_data/inference/ (GGUFs: the world's, made from the 7B's safetensors at a09a3545).
"""
import http.client, json, os, re, signal, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

S.RUNS = os.path.join(SRC, "runs")
BIG = os.path.join(S.DATA, "l9")
G = os.path.join(S.DATA, "gguf")
FILES = {"bf16": "qwen2.5-7B-instruct-bf16.gguf", "Q8_0": "qwen2.5-7B-instruct-Q8_0.gguf", "Q4_K_M": "qwen2.5-7B-instruct-Q4_K_M.gguf"}
CU = os.path.join(S.VENV, "lib/python3.12/site-packages/nvidia/cu13/lib")
BASE_ENV = dict(os.environ, LD_LIBRARY_PATH=CU, CUDA_DEVICE_ORDER="PCI_BUS_ID", OMP_NUM_THREADS="8")
GPU_ENV = dict(BASE_ENV, CUDA_VISIBLE_DEVICES="0")
CPU_ENV = dict(BASE_ENV, CUDA_VISIBLE_DEVICES="")
BENCH = os.path.join(S.LLAMA_BIN, "llama-bench")
OLLAMA = "/usr/local/bin/ollama"
HOME = os.path.expanduser("~")


def scrub(s):
    return s.replace(HOME, "~")


def run(cmd, env, timeout=3600):
    S.touch_lock()
    t0 = time.time()
    p = subprocess.run(["nice", "-n", "15"] + cmd, capture_output=True, text=True, env=env, timeout=timeout)
    S.touch_lock()
    return p, time.time() - t0


def bench(files, env, extra, label):
    out = {}
    for k in files:
        cmd = [BENCH, "-m", os.path.join(G, FILES[k]), "-o", "json"] + extra
        p, dt = run(cmd, env)
        try:
            rows = json.loads(p.stdout)
            out[k] = [{f: x.get(f) for f in ("build_commit", "n_prompt", "n_gen", "n_threads", "n_gpu_layers", "no_op_offload",
                                             "avg_ts", "stddev_ts", "samples_ts", "model_size", "model_n_params", "model_type",
                                             "backends", "gpu_info", "cpu_info", "flash_attn")} for x in rows]
        except Exception:
            out[k] = {"error": scrub(p.stderr[-2000:])}
        out[k + "_cmd"] = scrub(" ".join(cmd))
        out[k + "_wall_s"] = round(dt, 1)
        print(label, k, json.dumps(out[k])[:400], flush=True)
    return out


def step_membw():
    exe = os.path.join(BIG, "membw")
    subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", os.path.join(HERE, "l9_membw.c"), "-o", exe], check=True)
    rows = []
    for th in (1, 2, 4, 8):
        p, _ = run([exe, str(th), "5"], BASE_ENV)
        rows.append(json.loads(p.stdout))
        print("membw", rows[-1], flush=True)
    cpu = subprocess.run(["lscpu"], capture_output=True, text=True).stdout
    model = re.search(r"Model name:\s*(.*)", cpu).group(1).strip()
    S.save("l9_membw", {"doc": __doc__, "cpu": model, "compile": "gcc -O3 -march=native -fopenmp l9_membw.c", "rows": rows})


def step_cpu():
    out = {"doc": __doc__}
    out["files"] = bench(FILES, CPU_ENV, ["-p", "512", "-n", "128", "-r", "3", "-t", "8"], "cpu")
    out["threads"] = bench(["Q4_K_M"], CPU_ENV, ["-p", "0", "-n", "64", "-r", "3", "-t", "1,2,4,8"], "cpu-threads")
    S.save("l9_cpu", out)


def step_gpu():
    out = {"doc": __doc__}
    out["files"] = bench(FILES, GPU_ENV, ["-p", "512", "-n", "128", "-r", "5", "-t", "8", "-ngl", "99", "-fa", "1"], "gpu")
    S.save("l9_gpu", out)


def step_offload():
    out = {"doc": __doc__}
    out["sweep"] = bench(["Q4_K_M"], GPU_ENV, ["-p", "512", "-n", "128", "-r", "3", "-t", "8", "-fa", "1",
                                               "-ngl", "0,4,8,12,16,20,24,28,99"], "offload")
    out["nopo"] = bench(["Q4_K_M"], GPU_ENV, ["-p", "512", "-n", "128", "-r", "3", "-t", "8", "-fa", "1", "-ngl", "0", "-nopo", "1"],
                        "offload-nopo")
    # GPU memory used by the process at each layer count: one short llama-bench per count while nvidia-smi samples
    mem = {}
    for ngl in (0, 8, 16, 24, 28, 99):
        cmd = ["nice", "-n", "15", BENCH, "-m", os.path.join(G, FILES["Q4_K_M"]), "-p", "0", "-n", "256", "-r", "1", "-t", "8",
               "-fa", "1", "-ngl", str(ngl), "--no-warmup"]
        pr = subprocess.Popen(cmd, env=GPU_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        peak = 0
        while pr.poll() is None:
            q = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                               capture_output=True, text=True).stdout.strip()
            try:
                peak = max(peak, int(q))
            except ValueError:
                pass
            time.sleep(0.2)
        mem[str(ngl)] = peak
        print("offload mem", ngl, peak, flush=True)
    out["gpu_mem_peak_mib"] = mem
    out["gpu_mem_idle_mib"] = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                                                 capture_output=True, text=True).stdout.strip())
    S.touch_lock()
    S.save("l9_offload", out)


# ------------------------------------------------------------------ a tiny streaming client (OpenAI chat API)
def stream_chat(port, prompt, max_tokens, model="desk"):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
                       "temperature": 0, "stream": True, "ignore_eos": True, "stream_options": {"include_usage": True}})
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=600)
    t0 = time.perf_counter()
    c.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
    r = c.getresponse()
    stamps, timings, usage, buf = [], None, None, b""
    while True:
        line = r.readline()
        if not line:
            break
        line = line.strip()
        if not line.startswith(b"data:"):
            continue
        d = line[5:].strip()
        if d == b"[DONE]":
            break
        j = json.loads(d)
        if j.get("timings"):
            timings = j["timings"]
        if j.get("usage"):
            usage = j["usage"]
        for ch in j.get("choices", []):
            if (ch.get("delta") or {}).get("content"):
                stamps.append(time.perf_counter() - t0)
    c.close()
    gaps = [b - a for a, b in zip(stamps, stamps[1:])]
    return {"ttft_ms": round(stamps[0] * 1e3, 2) if stamps else None, "chunks": len(stamps),
            "e2e_ms": round(stamps[-1] * 1e3, 2) if stamps else None,
            "gap_median_ms": round(statistics.median(gaps) * 1e3, 3) if gaps else None,
            "gap_max_ms": round(max(gaps) * 1e3, 2) if gaps else None,
            "tpot_ms": round((stamps[-1] - stamps[0]) / (len(stamps) - 1) * 1e3, 3) if len(stamps) > 1 else None,
            "timings": timings, "usage": usage}


def wait_health(port, path="/health", limit=300):
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
            c.request("GET", path)
            r = c.getresponse()
            r.read()
            if r.status == 200:
                return time.time() - t0
        except Exception:
            pass
        time.sleep(1)
        S.touch_lock()
    return None


def stop(pr):
    try:
        os.killpg(pr.pid, signal.SIGTERM)
        pr.wait(20)
    except Exception:
        try:
            os.killpg(pr.pid, signal.SIGKILL)
        except Exception:
            pass


def prompts(n):
    rows = [json.loads(l) for l in open(os.path.join(WORLD, "workloads", "chat.jsonl"))]
    return [r["prompt"] for r in rows[:n]]


KEEP = re.compile(r"(n_ctx|n_slots|n_parallel|kv_unified|model buffer size|KV buffer size|compute buffer size|llama_kv_cache|"
                  r"offloaded|n_ctx_seq|fit|CUDA0|CPU_Mapped|total|system_info|build|slot|context|flash_attn|n_seq_max|"
                  r"cache_reuse|swa|n_batch|n_ubatch|threads)", re.I)


def step_server():
    out = {"doc": __doc__}
    for where, env, extra in (("gpu", GPU_ENV, ["-ngl", "99"]), ("cpu", CPU_ENV, [])):
        log = os.path.join(BIG, f"server_{where}.log")
        cmd = ["nice", "-n", "15", os.path.join(S.LLAMA_BIN, "llama-server"), "-m", os.path.join(G, FILES["Q4_K_M"]),
               "--port", "8091", "-t", "8"] + extra
        with open(log, "w") as lf:
            pr = subprocess.Popen(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            ready = wait_health(8091)
            d = {"cmd": scrub(" ".join(cmd)), "ready_s": round(ready, 1) if ready else None, "requests": []}
            if ready:
                stream_chat(8091, "Say hello.", 16)                       # warm-up
                for p in prompts(6)[1:6]:                                 # five different prompts: no prompt cache help
                    d["requests"].append(stream_chat(8091, p, 128))
                    print("server", where, d["requests"][-1]["ttft_ms"], d["requests"][-1]["tpot_ms"], flush=True)
            for k in ("ttft_ms", "tpot_ms", "gap_median_ms"):
                v = [r[k] for r in d["requests"] if r.get(k) is not None]
                d[k + "_median"] = statistics.median(v) if v else None
        finally:
            stop(pr)
        d["log"] = [scrub(l.rstrip()) for l in open(log, errors="ignore") if KEEP.search(l)][:220]
        out[where] = d
        time.sleep(3)
    S.save("l9_server", out)


def api(port, method, path, body=None, timeout=900):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    c.request(method, path, json.dumps(body) if body is not None else None, {"Content-Type": "application/json"})
    r = c.getresponse()
    s = r.read().decode()
    c.close()
    try:
        return json.loads(s)
    except Exception:
        return {"status": r.status, "text": s[:2000]}


def step_ollama():
    out = {"doc": __doc__}
    port = 11481
    store = os.path.join(BIG, "ollama_models")
    os.makedirs(store, exist_ok=True)
    env = dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_MODELS=store, CUDA_VISIBLE_DEVICES="0",
               CUDA_DEVICE_ORDER="PCI_BUS_ID")
    for k in [k for k in env if k.startswith("OLLAMA_") and k not in ("OLLAMA_HOST", "OLLAMA_MODELS")]:
        env.pop(k)
    log = os.path.join(BIG, "ollama_serve.log")
    ver = subprocess.run([OLLAMA, "--version"], capture_output=True, text=True, env=env)
    with open(log, "w") as lf:
        pr = subprocess.Popen(["nice", "-n", "15", OLLAMA, "serve"], env=env, stdout=lf, stderr=subprocess.STDOUT,
                              start_new_session=True)
    try:
        out["ready_s"] = wait_health(port, "/api/version")
        out["version"] = api(port, "GET", "/api/version")
        out["client_version_text"] = (ver.stdout + ver.stderr).strip()
        mf = os.path.join(BIG, "Modelfile")
        open(mf, "w").write(f"FROM {os.path.join(G, FILES['Q4_K_M'])}\n")
        t0 = time.time()
        c = subprocess.run(["nice", "-n", "15", OLLAMA, "create", "desk-q4km", "-f", mf], capture_output=True, text=True, env=env,
                           timeout=1800)
        out["create"] = {"rc": c.returncode, "s": round(time.time() - t0, 1), "tail": scrub((c.stdout + c.stderr)[-600:])}
        S.touch_lock()
        show = api(port, "POST", "/api/show", {"model": "desk-q4km"})
        out["show"] = {k: show.get(k) for k in ("template", "parameters", "details", "capabilities")}
        out["show"]["model_info_ctx"] = {k: v for k, v in (show.get("model_info") or {}).items() if "context" in k}
        gens = []
        for i, p in enumerate(prompts(4)[1:4]):
            r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": [{"role": "user", "content": p}], "stream": False,
                                                "options": {"temperature": 0, "num_predict": 128}})
            gens.append({k: r.get(k) for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count", "eval_duration",
                                               "load_duration", "total_duration", "done_reason")})
            if i == 0:
                out["ps_after_first"] = api(port, "GET", "/api/ps")
            print("ollama gen", gens[-1], flush=True)
            S.touch_lock()
        out["gens"] = gens
        doc = json.loads(open(os.path.join(WORLD, "workloads", "long_document.jsonl")).readline())["prompt"]
        lc = {}
        for label, opts in (("default", {"temperature": 0, "num_predict": 32}),
                            ("num_ctx_16384", {"temperature": 0, "num_predict": 32, "num_ctx": 16384})):
            r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": [{"role": "user", "content": doc}],
                                                "stream": False, "options": opts})
            lc[label] = {k: r.get(k) for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count", "done_reason")}
            lc[label]["answer_start"] = ((r.get("message") or {}).get("content") or "")[:300]
            lc[label]["ps"] = api(port, "GET", "/api/ps")
            print("ollama long", label, lc[label]["prompt_eval_count"], flush=True)
            S.touch_lock()
        out["long_document"] = lc
    finally:
        stop(pr)
    out["log"] = [scrub(l.rstrip()) for l in open(log, errors="ignore")
                  if re.search(r"server config|OLLAMA_|num_ctx|n_ctx|context|offload|layers|KV|kv|truncat|parallel|memory|"
                               r"inference compute|starting|runner|model weights|graph", l, re.I)][:200]
    S.save("l9_ollama", out)


def step_extra():
    """Second pass, after reading the first: (1) llama-server on GPU 0 at log verbosity 4, for its memory lines, /props
    and nvidia-smi's memory in use; (2) Ollama with its Vulkan backend off (OLLAMA_VULKAN=0), so it sees GPU 0 only
    through CUDA: its VRAM-based default context, 3 timed generations, and the 12,000-token document sent with
    num_ctx 4096 (the default Ollama documents for machines under 24 GiB of VRAM) to see what the model is given."""
    out = {"doc": step_extra.__doc__}
    log = os.path.join(BIG, "server_gpu_v4.log")
    cmd = ["nice", "-n", "15", os.path.join(S.LLAMA_BIN, "llama-server"), "-m", os.path.join(G, FILES["Q4_K_M"]),
           "--port", "8091", "-t", "8", "-ngl", "99", "-lv", "4"]
    with open(log, "w") as lf:
        pr = subprocess.Popen(cmd, env=GPU_ENV, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        ready = wait_health(8091)
        d = {"cmd": scrub(" ".join(cmd)), "ready_s": ready}
        time.sleep(1)
        d["nvidia_smi_used_mib"] = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits",
                                                       "-i", "0"], capture_output=True, text=True).stdout.strip())
        pp = api(8091, "GET", "/props")
        d["props"] = {k: pp.get(k) for k in ("total_slots", "model_path", "build_info")}
        d["props"]["n_ctx"] = (pp.get("default_generation_settings") or {}).get("n_ctx")
        d["props"]["params"] = {k: v for k, v in ((pp.get("default_generation_settings") or {}).get("params") or {}).items()
                                if k in ("temperature", "top_k", "top_p", "min_p", "repeat_penalty", "n_predict")}
        if isinstance(d["props"].get("model_path"), str):
            d["props"]["model_path"] = scrub(d["props"]["model_path"])
    finally:
        stop(pr)
    d["log"] = [scrub(l.rstrip()) for l in open(log, errors="ignore")
                if re.search(r"buffer size|memory breakdown|\| +- |n_ctx|n_seq_max|kv_unified|offload|flash_attn|fit|type +[a-z0-9_]+: +\d+ tensors|file type|file size|repack|mmap", l, re.I)][:120]
    out["server"] = d
    time.sleep(3)
    port = 11482
    store = os.path.join(BIG, "ollama_models")
    env = dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_MODELS=store, CUDA_VISIBLE_DEVICES="0",
               CUDA_DEVICE_ORDER="PCI_BUS_ID", OLLAMA_VULKAN="0")
    for k in [k for k in env if k.startswith("OLLAMA_") and k not in ("OLLAMA_HOST", "OLLAMA_MODELS", "OLLAMA_VULKAN")]:
        env.pop(k)
    olog = os.path.join(BIG, "ollama_serve_cuda.log")
    with open(olog, "w") as lf:
        pr = subprocess.Popen(["nice", "-n", "15", OLLAMA, "serve"], env=env, stdout=lf, stderr=subprocess.STDOUT,
                              start_new_session=True)
    o = {}
    try:
        o["ready_s"] = wait_health(port, "/api/version")
        gens = []
        for i, p in enumerate(prompts(4)[1:4]):
            r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": [{"role": "user", "content": p}], "stream": False,
                                                "options": {"temperature": 0, "num_predict": 128}})
            gens.append({k: r.get(k) for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count", "eval_duration",
                                               "load_duration", "done_reason")})
            if i == 0:
                o["ps_after_first"] = api(port, "GET", "/api/ps")
            S.touch_lock()
        o["gens"] = gens
        doc = json.loads(open(os.path.join(WORLD, "workloads", "long_document.jsonl")).readline())["prompt"]
        r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": [{"role": "user", "content": doc}], "stream": False,
                                            "options": {"temperature": 0, "num_predict": 64, "num_ctx": 4096}})
        o["long_4096"] = {k: r.get(k) for k in ("prompt_eval_count", "eval_count", "done_reason")}
        o["long_4096"]["answer_start"] = ((r.get("message") or {}).get("content") or "")[:400]
        o["long_4096"]["ps"] = api(port, "GET", "/api/ps")
        S.touch_lock()
    finally:
        stop(pr)
    o["log"] = [scrub(l.rstrip()) for l in open(olog, errors="ignore")
                if re.search(r"server config|vram-based|inference compute|selecting|truncat|n_ctx +=|buffer size|memory breakdown|\| +- |"
                             r"offloaded|starting llama-server|context size", l, re.I)][:150]
    out["ollama_cuda"] = o
    S.save("l9_extra", out)


def step_small():
    """Review round 2: the home user's other choice, a smaller file wholly on the card against the split 4-bit file.
    Q3_K_M made from the world's bf16 GGUF with llama-quantize (no importance matrix, as the Q4_K_M file), kept in
    ~/kb_data/inference/l9/; llama-bench with every layer on GPU 0 (pp512, tg128, 5 reps, as step gpu); its peak GPU
    memory (nvidia-smi, as step offload); bytes a step reads (every tensor but the input table, from its tensor table);
    llama-perplexity against lesson 8's bf16 logits on lesson 8's text, its settings (ctx 1024, 24 chunks)."""
    out = {"doc": step_small.__doc__}
    q3 = os.path.join(BIG, "qwen2.5-7B-instruct-Q3_K_M.gguf")
    if not os.path.exists(q3):
        p, dt = run([os.path.join(S.LLAMA_BIN, "llama-quantize"), os.path.join(G, FILES["bf16"]), q3, "Q3_K_M", "8"], CPU_ENV)
        out["quantize_rc"], out["quantize_s"] = p.returncode, round(dt, 1)
        open(os.path.join(BIG, "quant_Q3_K_M.log"), "w").write(p.stdout + p.stderr)
    out["file_bytes"] = os.path.getsize(q3)
    sys.path.insert(0, os.path.join(S.DATA, "llama.cpp", "src", "gguf-py"))
    from gguf import GGUFReader
    r = GGUFReader(q3)
    types = {}
    for t in r.tensors:
        types.setdefault(t.tensor_type.name, [0, 0])
        types[t.tensor_type.name][0] += 1
        types[t.tensor_type.name][1] += int(t.n_bytes)
    out["types"] = types
    out["bytes_read_per_step"] = sum(int(t.n_bytes) for t in r.tensors if t.name != "token_embd.weight")
    del r
    FILES["Q3_K_M"] = q3                      # os.path.join(G, absolute) keeps the absolute path
    out["bench"] = bench(["Q3_K_M"], GPU_ENV, ["-p", "512", "-n", "128", "-r", "5", "-fa", "1", "-ngl", "99"], "small")
    cmd = ["nice", "-n", "15", BENCH, "-m", q3, "-p", "0", "-n", "256", "-r", "1", "-fa", "1", "-ngl", "99", "--no-warmup"]
    pr = subprocess.Popen(cmd, env=GPU_ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    peak = 0
    while pr.poll() is None:
        q = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                           capture_output=True, text=True).stdout.strip()
        try:
            peak = max(peak, int(q))
        except ValueError:
            pass
        time.sleep(0.2)
    out["gpu_mem_peak_mib"] = peak
    S.touch_lock()
    L8 = os.path.join(S.DATA, "l8")
    pp = os.path.join(S.LLAMA_BIN, "llama-perplexity")
    p, dt = run([pp, "-m", q3, "--kl-divergence-base", os.path.join(L8, "bf16_logits.kld"), "--kl-divergence",
                 "-f", os.path.join(L8, "ppl_text.txt"), "-c", "1024", "--chunks", "24", "-ngl", "99", "-fa", "on", "-t", "8"], GPU_ENV)
    log = p.stdout + p.stderr
    d = {"rc": p.returncode}
    for key, pat in (("mean_ppl_q", r"Mean PPL\(Q\)\s*:\s*([\d.]+)"), ("mean_ppl_base", r"Mean PPL\(base\)\s*:\s*([\d.]+)"),
                     ("mean_kld", r"Mean\s+KLD:\s*([\d.]+)"), ("same_top_p", r"Same top p:\s*([\d.]+)"),
                     ("mean_ln_ratio", r"Mean\s+ln\(PPL\(Q\)/PPL\(base\)\)\s*:\s*([-\d.]+)")):
        mm = re.search(pat, log)
        if mm:
            d[key] = float(mm.group(1))
    out["ppl"] = d
    print("small ppl", d, flush=True)
    S.save("l9_small", out)


def step_trunc():
    """Review round 1: what Ollama does with a conversation longer than its context, against one message that is too long.
    Our own server (port 11483, own model store, Vulkan off, GPU 0), num_ctx 4096: (a) a chat of 12 turns of about 600
    tokens each, the question in the last turn about the first turn's text; (b) one message of about 7,000 tokens.
    Records prompt_eval_count (tokens the model was given) and the reply or the error. The machine's own Ollama service
    is not used."""
    out = {"doc": step_trunc.__doc__}
    port = 11483
    env = dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_MODELS=os.path.join(BIG, "ollama_models"),
               CUDA_VISIBLE_DEVICES="0", CUDA_DEVICE_ORDER="PCI_BUS_ID", OLLAMA_VULKAN="0")
    for k in [k for k in env if k.startswith("OLLAMA_") and k not in ("OLLAMA_HOST", "OLLAMA_MODELS", "OLLAMA_VULKAN")]:
        env.pop(k)
    olog = os.path.join(BIG, "ollama_serve_trunc.log")
    with open(olog, "w") as lf:
        pr = subprocess.Popen(["nice", "-n", "15", OLLAMA, "serve"], env=env, stdout=lf, stderr=subprocess.STDOUT,
                              start_new_session=True)
    try:
        out["ready_s"] = wait_health(port, "/api/version")
        doc = json.loads(open(os.path.join(WORLD, "workloads", "long_document.jsonl")).readline())["prompt"]
        words = doc.split()
        chunk = [" ".join(words[i * 420:(i + 1) * 420]) for i in range(12)]
        msgs = [{"role": "user", "content": "Remember this. The secret word is PELICAN. " + chunk[0]},
                {"role": "assistant", "content": "Noted."}]
        for c in chunk[1:]:
            msgs += [{"role": "user", "content": "More text: " + c}, {"role": "assistant", "content": "Noted."}]
        msgs.append({"role": "user", "content": "What is the secret word I told you in my first message? One word."})
        r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": msgs, "stream": False,
                                            "options": {"temperature": 0, "num_predict": 16, "num_ctx": 4096}})
        out["long_chat"] = {"messages": len(msgs), "words": sum(len(m["content"].split()) for m in msgs),
                            "prompt_eval_count": r.get("prompt_eval_count"), "done_reason": r.get("done_reason"),
                            "answer": ((r.get("message") or {}).get("content") or "")[:200], "error": r.get("error")}
        S.touch_lock()
        one = " ".join(words[:5000])
        r = api(port, "POST", "/api/chat", {"model": "desk-q4km", "messages": [{"role": "user", "content": one}], "stream": False,
                                            "options": {"temperature": 0, "num_predict": 16, "num_ctx": 4096}})
        out["one_message"] = {"words": len(one.split()), "prompt_eval_count": r.get("prompt_eval_count"),
                              "answer": ((r.get("message") or {}).get("content") or "")[:200], "error": r.get("error")}
        out["show_parameters"] = api(port, "POST", "/api/show", {"model": "desk-q4km"}).get("parameters")
    finally:
        stop(pr)
    out["log"] = [scrub(l.rstrip()) for l in open(olog, errors="ignore")
                  if re.search(r"truncat|exceeds|n_ctx +=|context|vram-based", l, re.I)][:60]
    S.save("l9_trunc", out)


STEPS = {"small": step_small, "trunc": step_trunc, "extra": step_extra, "membw": step_membw, "cpu": step_cpu, "gpu": step_gpu, "offload": step_offload, "server": step_server,
         "ollama": step_ollama}

if __name__ == "__main__":
    os.makedirs(BIG, exist_ok=True)
    for s in (sys.argv[1:] or [k for k in STEPS if k not in ("extra", "trunc", "small")]):
        print("== step", s, time.strftime("%H:%M:%S"), flush=True)
        STEPS[s]()
