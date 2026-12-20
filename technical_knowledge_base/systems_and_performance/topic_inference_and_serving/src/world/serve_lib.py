"""serve_lib.py: the inference course's serving harness (README.md, "The measurement protocol").

Every lesson script that measures the desk imports it (run it with the vLLM venv's Python, ~/kb_data/inference/venv):

    import serve_lib as S
    with S.Server("vllm", S.MODEL_7B, tag="l3_sweep", args=["--max-model-len", "4096"]) as srv:   # bounded /health poll
        reqs = S.random_requests(n=64, prompt_len=512, out_len=256, seed=S.seed_for("l3", 16))
        r = S.run_load(srv, reqs, concurrency=16)          # streams every request, timestamps every token
    S.save("l3_sweep_c16", r)                              # runs/l3_sweep_c16.json with the environment recorded

What `run_load` returns: one dict with the summary (out tokens/s, requests/s, first-token time, time per output token and
inter-token gaps as median, p90, p99 and max), the /metrics difference before and after (prefix-cache hits, preemptions,
spec-decode counters, peak running and waiting), the GPU telemetry over the run window (median SM clock, power, max
temperature) and, if asked, every request's token arrival times.

Rules kept here so every script follows them:
  * GPU work only under the bench lock (gpu.sh takes it); `require_lock()` refuses otherwise (BENCH_NO_LOCK=1: dry run);
  * a server is started by pid in its own process group, polled on /health for at most 180 s while it starts, and
    killed by its pid (group) when the `with` block ends, even on an error;
  * every random-token run takes its own seed (`seed_for`), so prompts never repeat across runs and the prefix cache
    cannot flatter first-token time (the probe's trap);
  * client and server at nice 15, CPU threads capped at 8 (resource-safety.md).
"""
import asyncio, datetime, json, math, os, random, re, signal, statistics, subprocess, sys, threading, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
DATA = os.path.expanduser("~/kb_data/inference")
LOGS = os.path.join(DATA, "world", "logs")
LOCKDIR = os.environ.get("KB_LOCK_DIR") or (os.path.join(os.environ["KB_SCRATCH"], "locks") if os.environ.get("KB_SCRATCH")
                                             else os.path.join(os.environ.get("TMPDIR", "/tmp"), "kb_locks"))
PORT = int(os.environ.get("DESK_PORT", "8011"))
THREADS = 8

# ------------------------------------------------------------------ the desk's models (README.md, "The models")
MODEL_7B = "Qwen/Qwen2.5-7B-Instruct"
MODEL_05B = "Qwen/Qwen2.5-0.5B-Instruct"
MODEL_14B = "Qwen/Qwen2.5-14B-Instruct"
MODEL_AWQ = "Qwen/Qwen2.5-7B-Instruct-AWQ"
EAGLE3 = "thoughtworks/Qwen2.5-7B-Instruct-Eagle3"
REVISIONS = {MODEL_7B: "a09a35458c702b33eeacc393d103063234e8bc28", MODEL_05B: "7ae557604adf67be50417f59c2c2f167def9a775",
             MODEL_14B: "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8", MODEL_AWQ: "b25037543e9394b818fdfca67ab2a00ecc7dd641",
             EAGLE3: "ff17dda64a036cf5bd7bc56c0ab728325f1c0d0b"}

# ------------------------------------------------------------------ the engines (README.md, "The engines")
VENV = os.path.join(DATA, "venv")                 # vLLM 0.35.0 (wheel from PyPI)
VENV_FAST = os.path.join(DATA, "venv_fast")       # vLLM 0.35.0 with its CUDA kernels rebuilt for sm_120 (README, "Kernels")
VENV_SGL = os.path.join(DATA, "venv_sglang")      # SGLang 1.0.1
LLAMA_BIN = os.path.join(DATA, "llama.cpp", "src", "build", "bin")


def _cuda_home(venv):
    """A CUDA_HOME for JIT builds (FlashInfer) made of the venv's pip CUDA 13 toolkit, with lib64 and unversioned library
    names added. Without lib64 the JIT link step `-L$CUDA_HOME/lib64 -lcudart` silently found the SYSTEM libcudart
    (CUDA 11.5) and every FlashInfer kernel failed with "invalid resource handle": two CUDA runtimes in one process
    (README.md, "Kernels"). The venv itself is not touched; the folder lives in ~/kb_data/inference/cuda_home/."""
    src = os.path.join(venv, "lib", "python3.12", "site-packages", "nvidia", "cu13")
    home = os.path.join(DATA, "cuda_home", os.path.basename(venv.rstrip("/")))
    if not os.path.exists(os.path.join(home, "lib64", "libcudart.so")):
        os.makedirs(os.path.join(home, "lib"), exist_ok=True)
        for d in ("bin", "include", "nvvm"):
            if os.path.exists(os.path.join(src, d)) and not os.path.lexists(os.path.join(home, d)):
                os.symlink(os.path.join(src, d), os.path.join(home, d))
        for f in os.listdir(os.path.join(src, "lib")):
            dst = os.path.join(home, "lib", f)
            if not os.path.lexists(dst):
                os.symlink(os.path.join(src, "lib", f), dst)
            if ".so." in f:
                short = os.path.join(home, "lib", f.split(".so.")[0] + ".so")
                if not os.path.lexists(short):
                    os.symlink(os.path.join(src, "lib", f), short)
        if not os.path.lexists(os.path.join(home, "lib64")):
            os.symlink("lib", os.path.join(home, "lib64"))
    return home


def vllm_venv():
    """The vLLM venv the desk uses: DESK_VLLM_VENV if set, else venv_fast when it exists, else the PyPI venv."""
    v = os.environ.get("DESK_VLLM_VENV")
    if v:
        return os.path.expanduser(v)
    return VENV_FAST if os.path.exists(os.path.join(VENV_FAST, ".desk_ok")) else VENV


def engine_env(venv, gpus):
    env = dict(os.environ)
    env.update(CUDA_DEVICE_ORDER="PCI_BUS_ID", CUDA_VISIBLE_DEVICES=str(gpus), OMP_NUM_THREADS=str(THREADS),
               MKL_NUM_THREADS=str(THREADS), CUDA_HOME=_cuda_home(venv), MAX_JOBS="8",
               FLASHINFER_WORKSPACE_BASE=os.path.join(DATA, "flashinfer_ws", os.path.basename(venv.rstrip("/"))),
               PATH=os.path.join(venv, "bin") + ":" + env.get("PATH", ""))
    env.pop("PYTHONPATH", None)
    env["HF_HUB_OFFLINE"] = "1"                        # every model is in ~/.cache/huggingface already
    return env


# The attention backend every canonical run names explicitly (README.md, "Kernels"): set after the kernel work of
# 2026-12-20 (FlashAttention 2 rebuilt for sm_120 in venv_fast; FlashInfer working once its JIT links the right runtime).
ATTENTION = {"vllm": os.environ.get("DESK_VLLM_ATTENTION", "FLASH_ATTN"),
             "sglang": os.environ.get("DESK_SGLANG_ATTENTION", "flashinfer")}


def require_lock():
    if os.environ.get("BENCH_NO_LOCK") == "1":
        return
    if not os.path.exists(os.path.join(LOCKDIR, "bench", "owner")):
        sys.exit("bench lock not held: run through sh gpu.sh <owner> <command> (or BENCH_NO_LOCK=1 for a dry run)")


def touch_lock():
    p = os.path.join(LOCKDIR, "bench", "owner")
    if os.path.exists(p):
        os.utime(p, None)


# ------------------------------------------------------------------ NVML telemetry (as the hardware world's bench.py)
_nv = None


def nvml():
    global _nv
    if _nv is None:
        import pynvml as N
        N.nvmlInit()
        _nv = N
    return _nv


def gpu_ready(idx):
    """True if no process uses GPU idx (other people's work comes first)."""
    N = nvml()
    h = N.nvmlDeviceGetHandleByIndex(idx)
    return len(N.nvmlDeviceGetComputeRunningProcesses(h)) == 0 and N.nvmlDeviceGetMemoryInfo(h).used < 1.5 * 2**30


class Telemetry:
    """Samples SM clock, memory clock, power reading, temperature and memory used of the given GPUs every `period` s."""

    def __init__(self, gpus=(0,), period=0.1):
        self.gpus, self.period, self.samples, self._stop = list(gpus), period, [], threading.Event()

    def __enter__(self):
        N = nvml()
        self._h = [N.nvmlDeviceGetHandleByIndex(i) for i in self.gpus]
        self._th = threading.Thread(target=self._run, daemon=True)
        self._th.start()
        return self

    def _run(self):
        N = nvml()
        while not self._stop.is_set():
            t = time.time()
            for i, h in zip(self.gpus, self._h):
                self.samples.append({"t": t, "gpu": i, "sm_mhz": N.nvmlDeviceGetClockInfo(h, N.NVML_CLOCK_SM),
                                     "power_w": N.nvmlDeviceGetPowerUsage(h) / 1000,
                                     "temp_c": N.nvmlDeviceGetTemperature(h, 0),
                                     "util": N.nvmlDeviceGetUtilizationRates(h).gpu,
                                     "mem_used_gib": N.nvmlDeviceGetMemoryInfo(h).used / 2**30})
            self._stop.wait(self.period)

    def __exit__(self, *a):
        self._stop.set()
        self._th.join()

    def window(self, t0, t1):
        out = {}
        for i in self.gpus:
            s = [x for x in self.samples if x["gpu"] == i and t0 <= x["t"] <= t1]
            if not s:
                continue
            out[str(i)] = {"samples": len(s), "sm_mhz_median": statistics.median(x["sm_mhz"] for x in s),
                           "power_w_median": round(statistics.median(x["power_w"] for x in s), 1),
                           "power_w_max": round(max(x["power_w"] for x in s), 1),
                           "temp_c_max": max(x["temp_c"] for x in s),
                           "util_median": statistics.median(x["util"] for x in s),
                           "mem_used_gib_max": round(max(x["mem_used_gib"] for x in s), 2)}
        return out


# ------------------------------------------------------------------ servers
class Server:
    """Start an engine's OpenAI-compatible server in its own process group; poll /health for at most `max_wait` s;
    stop it by its pid on exit. engine: 'vllm' or 'sglang'. `args` are the engine's own flags (the port is added)."""

    def __init__(self, engine, model, tag, args=(), gpus="0", port=PORT, max_wait=180, venv=None, attention=None,
                 env=None):
        self.engine, self.model, self.tag, self.args, self.gpus, self.port = engine, model, tag, list(args), str(gpus), port
        self.max_wait = max_wait
        self.venv = venv or (vllm_venv() if engine == "vllm" else VENV_SGL)
        self.attention = attention
        self.extra_env = dict(env or {})
        os.makedirs(LOGS, exist_ok=True)
        self.log = os.path.join(LOGS, f"srv_{tag}.log")
        self.proc = None

    def command(self):
        py = os.path.join(self.venv, "bin", "python")
        rev = REVISIONS.get(self.model)
        if self.engine == "vllm":
            cmd = [py, "-m", "vllm.entrypoints.cli.main", "serve", self.model, "--port", str(self.port)]
            if rev:                                    # the pinned snapshot, offline: never a silent download
                cmd += ["--revision", rev, "--tokenizer-revision", rev]
            att = self.attention or ATTENTION["vllm"]
            if att != "auto" and "--attention-backend" not in self.args:
                cmd += ["--attention-backend", att]
            if "--generation-config" not in self.args:
                # vLLM's own sampling defaults, not the model's generation_config.json (which would add repetition
                # penalty 1.05, temperature 0.7, top-k 20, top-p 0.8 to every request that does not set them)
                cmd += ["--generation-config", "vllm"]
        elif self.engine == "sglang":
            cmd = [py, "-m", "sglang.launch_server", "--model-path", self.model, "--port", str(self.port), "--enable-metrics"]
            if rev:
                cmd += ["--revision", rev]
            att = self.attention or ATTENTION["sglang"]
            if att != "auto" and "--attention-backend" not in self.args:
                cmd += ["--attention-backend", att]
        else:
            raise ValueError(self.engine)
        return ["nice", "-n", "15"] + cmd + self.args

    def __enter__(self):
        require_lock()
        for g in self.gpus.split(","):
            if not gpu_ready(int(g)):
                raise RuntimeError(f"GPU {g} is busy (another process): not starting")
        self.cmd = self.command()
        self.t_start = time.time()
        with open(self.log, "w") as f:
            f.write("# " + " ".join(self.cmd) + "\n")
            f.flush()
            self.proc = subprocess.Popen(self.cmd, stdout=f, stderr=subprocess.STDOUT, env=engine_env(self.venv, self.gpus) | self.extra_env,
                                         start_new_session=True, cwd=LOGS)
        with open(os.path.join(LOGS, f"srv_{self.tag}.pid"), "w") as f:
            f.write(str(self.proc.pid))
        deadline = self.t_start + self.max_wait
        while time.time() < deadline:     # bounded poll, only while the server starts
            if self.proc.poll() is not None:
                self.stop()
                raise RuntimeError(f"server exited during start (rc {self.proc.returncode}); log tail:\n" + self.tail())
            try:
                if urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=2).status == 200:
                    self.ready_s = time.time() - self.t_start
                    self.info = parse_log(self.engine, self.log)
                    return self
            except Exception:
                pass
            time.sleep(1)
        self.stop()
        raise RuntimeError(f"server not healthy in {self.max_wait} s; log tail:\n" + self.tail())

    def tail(self, n=25):
        try:
            return "".join(open(self.log, errors="replace").readlines()[-n:])
        except OSError:
            return ""

    def stop(self):
        if self.proc is None or self.proc.poll() is not None:
            return
        try:
            os.killpg(self.proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        try:
            self.proc.wait(timeout=40)
        except subprocess.TimeoutExpired:
            os.killpg(self.proc.pid, signal.SIGKILL)
            self.proc.wait(timeout=20)

    def __exit__(self, *a):
        self.info = parse_log(self.engine, self.log) | getattr(self, "info", {})
        self.stop()

    def describe(self):
        return {"engine": self.engine, "engine_version": engine_version(self.engine, self.venv), "venv": self.venv,
                "extra_env": self.extra_env,
                "model": self.model, "revision": REVISIONS.get(self.model), "gpus": self.gpus, "command": " ".join(self.cmd),
                "ready_s": round(getattr(self, "ready_s", float("nan")), 1), "log": self.log,
                "from_log": getattr(self, "info", {})}


def parse_log(engine, path):
    """The numbers a server prints at start: KV cache tokens, weights memory, graph capture, attention backend."""
    try:
        t = open(path, errors="replace").read()
    except OSError:
        return {}
    d = {}
    if engine == "vllm":
        m = re.findall(r"GPU KV cache size: ([\d,]+) tokens", t)
        if m:
            d["kv_tokens"] = sum(int(x.replace(",", "")) for x in m) if "data_parallel" in t else int(m[-1].replace(",", ""))
            d["kv_tokens_per_engine"] = [int(x.replace(",", "")) for x in m]
        m = re.search(r"Model loading took ([\d.]+) GiB memory and ([\d.]+) seconds", t)
        if m:
            d["weights_gib"], d["load_s"] = float(m.group(1)), float(m.group(2))
        m = re.search(r"Available KV cache memory: ([\d.]+) GiB", t)
        if m:
            d["kv_memory_gib_available"] = float(m.group(1))
        m = re.search(r"Extended KV cache to (\d+) blocks \(([\d.]+) GiB\)", t)
        if m:
            d["kv_blocks"], d["kv_gib"] = int(m.group(1)), float(m.group(2))
        m = re.search(r"Graph capturing finished in ([\d.]+) secs, took ([\d.]+) GiB", t)
        if m:
            d["graph_capture_s"], d["graph_gib"] = float(m.group(1)), float(m.group(2))
        m = re.search(r"init engine \(profile, create kv cache, warmup model\) took ([\d.]+) s", t)
        if m:
            d["init_engine_s"] = float(m.group(1))
        b = re.search(r"\]\s+attention \|\s+\d+ \| (\S+)", t)          # the "Backends selected" table
        if b:
            d["attention_backend"] = b.group(1)
        b = re.search(r"\]\s+linear\s+\|\s+\d+ \| ([^|]+?)\s+\|", t)
        if b:
            d["linear_backend"] = b.group(1)
        k = re.findall(r"Using (\w+(?:LinearKernel|Kernel))", t)
        if k:
            d["linear_kernels"] = sorted(set(k))
        m = re.search(r"non-default args: (\{.*\})", t)
        if m:
            d["non_default_args"] = m.group(1)[:2000]
        d["preemption_warnings"] = len(re.findall(r"preempted", t, re.I))
    else:
        m = re.search(r"max_total_num_tokens=(\d+), chunked_prefill_size=(-?\d+), max_prefill_tokens=(\d+), "
                      r"max_running_requests=(\d+)", t)
        if m:
            d.update(kv_tokens=int(m.group(1)), chunked_prefill_size=int(m.group(2)), max_prefill_tokens=int(m.group(3)),
                     max_running_requests=int(m.group(4)))
        m = re.search(r"KV Cache is allocated\. dtype: ([\w.]+), #tokens: (\d+), K size: ([\d.]+) GB, V size: ([\d.]+) GB", t)
        if m:
            d["kv_dtype"], d["kv_gb"] = m.group(1), float(m.group(3)) + float(m.group(4))
        m = re.search(r"'attention_backend': '(\w+)'", t)
        if m:
            d["attention_backend"] = m.group(1)
        m = re.search(r"'mem_fraction_static': ([\d.]+)", t)
        if m:
            d["mem_fraction_static"] = float(m.group(1))
    return d


_versions = {}


def engine_version(engine, venv):
    k = (engine, venv)
    if k not in _versions:
        mod = "vllm" if engine == "vllm" else "sglang"
        try:
            _versions[k] = subprocess.run([os.path.join(venv, "bin", "python"), "-c",
                                           f"import importlib.metadata as m; print(m.version('{mod}'))"],
                                          capture_output=True, text=True, timeout=60).stdout.strip()
        except Exception as e:
            _versions[k] = f"unknown ({e})"
    return _versions[k]


# ------------------------------------------------------------------ /metrics
def metrics(port=PORT):
    """Every sample on the engine's Prometheus /metrics as {name{labels}: value} (counters, gauges, histogram sums)."""
    t = urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics", timeout=10).read().decode()
    out, agg = {}, {}
    for line in t.splitlines():
        if not line or line[0] == "#":
            continue
        m = re.match(r"([a-zA-Z_:][\w:]*)(\{[^}]*\})? ([0-9.eE+-]+|NaN|\+Inf|-Inf)$", line)
        if not m:
            continue
        name, labels = m.group(1), m.group(2) or ""
        labels = re.sub(r'(model_name|engine_type|engine|tp_rank|pp_rank|dp_rank|moe_ep_rank)="[^"]*",?', "", labels).replace(",}", "}")
        if labels == "{}":
            labels = ""
        if "_bucket" in name:
            continue
        try:
            x = float(m.group(3))
        except ValueError:
            continue
        out[name + labels] = out.get(name + labels, 0.0) + x
        if labels:                                   # also the sum over labels (SGLang splits counters by is_streaming, pid)
            agg[name] = agg.get(name, 0.0) + x
    for k, x in agg.items():
        out.setdefault(k, x)
    return out


COUNTERS = {  # short name: (vLLM metric, SGLang metric)
    "prefix_cache_queries": ("vllm:prefix_cache_queries_total", None),
    "prefix_cache_hits": ("vllm:prefix_cache_hits_total", None),
    "preemptions": ("vllm:num_preemptions_total", None),   # SGLang 1.0.1 has only a gauge (num_retracted_reqs)
    "prompt_tokens": ("vllm:prompt_tokens_total", "sglang:prompt_tokens_total"),
    "generation_tokens": ("vllm:generation_tokens_total", "sglang:generation_tokens_total"),
    "cached_tokens": (None, None),                            # SGLang 1.0.1: cache_hit_rate gauge only
    "spec_drafts": ("vllm:spec_decode_num_drafts_total", None),
    "spec_draft_tokens": ("vllm:spec_decode_num_draft_tokens_total", None),
    "spec_accepted_tokens": ("vllm:spec_decode_num_accepted_tokens_total", None),
}
GAUGES = {"running": ("vllm:num_requests_running", "sglang:num_running_reqs"),
          "waiting": ("vllm:num_requests_waiting", "sglang:num_queue_reqs"),
          "kv_usage": ("vllm:kv_cache_usage_perc", "sglang:token_usage")}


def metrics_diff(engine, a, b):
    j = 0 if engine == "vllm" else 1
    d = {}
    for k, names in COUNTERS.items():
        n = names[j]
        if n and (n in b or n in a):
            d[k] = b.get(n, 0) - a.get(n, 0)
    if d.get("prefix_cache_queries"):
        d["prefix_hit_rate"] = d["prefix_cache_hits"] / d["prefix_cache_queries"]
    if d.get("spec_draft_tokens"):
        d["spec_acceptance_rate"] = d["spec_accepted_tokens"] / d["spec_draft_tokens"]
        d["spec_tokens_per_step"] = 1 + d["spec_accepted_tokens"] / d["spec_drafts"]
    return d


class GaugeWatch:
    """Polls running, waiting and KV usage every `period` s during a run (peaks and medians)."""

    def __init__(self, engine, port=PORT, period=0.25):
        self.j, self.port, self.period, self.rows, self._stop = (0 if engine == "vllm" else 1), port, period, [], threading.Event()

    def __enter__(self):
        self._th = threading.Thread(target=self._run, daemon=True)
        self._th.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            try:
                m = metrics(self.port)
                self.rows.append({"t": time.time()} | {k: m.get(v[self.j]) for k, v in GAUGES.items() if v[self.j]})
            except Exception:
                pass
            self._stop.wait(self.period)

    def __exit__(self, *a):
        self._stop.set()
        self._th.join()

    def summary(self):
        out = {}
        for k in GAUGES:
            v = [r[k] for r in self.rows if r.get(k) is not None]
            if v:
                out[k + "_max"], out[k + "_median"] = max(v), statistics.median(v)
        out["polls"] = len(self.rows)
        return out


# ------------------------------------------------------------------ requests
def seed_for(*parts):
    """A seed of its own for every run: hash of the run's name parts (never reuse one across concurrency levels)."""
    import hashlib
    return int(hashlib.sha256("/".join(map(str, parts)).encode()).hexdigest()[:8], 16)


_tok = {}


def tokenizer(model=MODEL_7B):
    if model not in _tok:
        from transformers import AutoTokenizer
        _tok[model] = AutoTokenizer.from_pretrained(model, revision=REVISIONS.get(model))
    return _tok[model]


def random_requests(n, prompt_len, out_len, seed, model=MODEL_7B, prefix_len=0, prefix_seed=None):
    """n requests whose prompts are random token ids (ids 1,000 to 100,000 of the shared Qwen2.5 vocabulary: ordinary
    word pieces, no special tokens), exactly prompt_len tokens each (plus a shared prefix of prefix_len tokens drawn with
    prefix_seed), each asking for exactly out_len tokens (end-of-sequence ignored). Sent as token ids, so lengths are exact."""
    rng = random.Random(seed)
    prefix = []
    if prefix_len:
        pr = random.Random(prefix_seed if prefix_seed is not None else seed + 1)
        prefix = [pr.randrange(1000, 100000) for _ in range(prefix_len)]
    return [{"prompt_ids": prefix + [rng.randrange(1000, 100000) for _ in range(prompt_len)], "max_tokens": out_len,
             "ignore_eos": True} for _ in range(n)]


def text_requests(path, n=None, out_len=256, model=MODEL_7B, chat=True, ignore_eos=False, system=None):
    """Requests from a workload file (workloads/*.jsonl, one {"prompt": ...} per line). chat=True applies the model's chat
    template (with `system` as the system message if given) and sends token ids; generation stops at end-of-sequence
    unless ignore_eos."""
    rows = [json.loads(l) for l in open(path)]
    if n:
        rows = rows[:n]
    tok = tokenizer(model)
    out = []
    for r in rows:
        if chat:
            msgs = ([{"role": "system", "content": r.get("system", system)}] if r.get("system", system) else []) + \
                   [{"role": "user", "content": r["prompt"]}]
            ids = tok(tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False),
                      add_special_tokens=False)["input_ids"]
        else:
            ids = tok(r["prompt"])["input_ids"]
        out.append({"prompt_ids": list(ids), "max_tokens": r.get("max_tokens", out_len), "ignore_eos": ignore_eos,
                    "id": r.get("id")})
    return out


# ------------------------------------------------------------------ the client
async def _one(session, url, model, req, rec, count_mode, temperature):
    chat = "messages" in req           # text through /v1/chat/completions: the server applies the template and tokenizes
    body = {"model": model, "max_tokens": req["max_tokens"], "stream": True, "temperature": temperature,
            "ignore_eos": bool(req.get("ignore_eos")),
            # every sampling knob explicit, so neither engine fills it from the model's generation_config.json
            "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0}
    if chat:
        url = url.replace("/v1/completions", "/v1/chat/completions")
        body["messages"] = req["messages"]
    else:
        body["prompt"] = req["prompt_ids"]
    if count_mode == "usage":
        body["stream_options"] = {"include_usage": True, "continuous_usage_stats": True}
    elif chat:
        body["logprobs"] = True
    else:
        body["logprobs"] = 0 if count_mode == "logprobs0" else 1
    rec.update(prompt_len=len(req.get("prompt_ids", [])), sent=time.perf_counter(), chunks=[], text_len=0, error=None)
    done = 0
    try:
        async with session.post(url, json=body) as resp:
            if resp.status != 200:
                rec["error"] = f"HTTP {resp.status}: {(await resp.text())[:300]}"
                return
            buf = b""
            async for piece in resp.content.iter_any():
                now = time.perf_counter()
                buf += piece
                while b"\n\n" in buf:
                    ev, buf = buf.split(b"\n\n", 1)
                    for line in ev.split(b"\n"):
                        if not line.startswith(b"data:"):
                            continue
                        data = line[5:].strip()
                        if data == b"[DONE]":
                            continue
                        j = json.loads(data)
                        ch = (j.get("choices") or [{}])
                        ch = ch[0] if ch else {}
                        lp = ch.get("logprobs") or {}
                        if count_mode == "usage" and j.get("usage"):
                            n_now = j["usage"].get("completion_tokens", done)
                            rec["prompt_len"] = j["usage"].get("prompt_tokens", rec["prompt_len"])
                        elif lp.get("tokens") is not None:                  # completions: one entry per token
                            n_now = done + len(lp["tokens"])
                        elif lp.get("content") is not None:                 # chat completions: one entry per token
                            n_now = done + len(lp["content"])
                        else:
                            n_now = done + (1 if (ch.get("text") or (ch.get("delta") or {}).get("content")) else 0)
                        if n_now > done:
                            rec["chunks"].append((now, n_now - done))
                            done = n_now
                        rec["text_len"] += len(ch.get("text") or (ch.get("delta") or {}).get("content") or "")
    except Exception as e:  # noqa: BLE001 (any client error is recorded with the request)
        rec["error"] = repr(e)[:300]
    rec["done"] = time.perf_counter()
    rec["out_len"] = done


async def _drive(base, model, reqs, concurrency, rate, count_mode, temperature, seed):
    import aiohttp
    url = base + "/v1/completions"
    recs = [{} for _ in reqs]
    sem = asyncio.Semaphore(concurrency)
    conn = aiohttp.TCPConnector(limit=0)
    timeout = aiohttp.ClientTimeout(total=3600, sock_read=600)
    rng = random.Random(seed)
    async with aiohttp.ClientSession(connector=conn, timeout=timeout) as s:
        async def go(i, r, delay):
            if delay:
                await asyncio.sleep(delay)
            async with sem:
                await _one(s, url, model, r, recs[i], count_mode, temperature)
        t, tasks = 0.0, []
        for i, r in enumerate(reqs):
            if rate:   # open loop: Poisson arrivals at `rate` requests per second (still capped by `concurrency`)
                t += rng.expovariate(rate)
            tasks.append(asyncio.create_task(go(i, r, t if rate else 0)))
        await asyncio.gather(*tasks)
    return recs


def pct(v, p):
    """Percentile with linear interpolation (numpy's default), p in 0..100."""
    if not v:
        return None
    v = sorted(v)
    k = (len(v) - 1) * p / 100
    f = math.floor(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def stats(v, scale=1e3):
    if not v:
        return None
    return {"median": pct(v, 50) * scale, "p90": pct(v, 90) * scale, "p99": pct(v, 99) * scale, "max": max(v) * scale,
            "mean": statistics.fmean(v) * scale, "n": len(v)}


def summarize(recs, t0, t1):
    ok = [r for r in recs if not r.get("error") and r.get("chunks")]
    dur = t1 - t0
    ttft = [r["chunks"][0][0] - r["sent"] for r in ok]
    tpot = [(r["chunks"][-1][0] - r["chunks"][0][0]) / (r["out_len"] - r["chunks"][0][1]) for r in ok
            if r["out_len"] - r["chunks"][0][1] > 0]
    e2e = [r["done"] - r["sent"] for r in ok]
    # itl: the gaps between successive arrivals of one stream, one per streamed chunk after the first: exactly what
    # `vllm bench serve` reports as ITL (benchmarks/lib/endpoint_request_func.py appends one gap per chunk).
    # token_gap: the same time spread per token (a chunk carrying k tokens after a gap g counts as k gaps of g / k), so an
    # engine that sends several tokens per chunk is not credited with fewer, longer gaps. Equal when every chunk is 1 token.
    gaps, tok_gaps, per_chunk = [], [], []
    for r in ok:
        c = r["chunks"]
        per_chunk += [k for _, k in c[1:]]
        for (ta, _), (tb, k) in zip(c, c[1:]):
            gaps.append(tb - ta)
            tok_gaps += [(tb - ta) / k] * k
    out_tokens = sum(r["out_len"] for r in ok)
    in_tokens = sum(r["prompt_len"] for r in ok)
    return {"requests": len(recs), "completed": len(ok), "errors": [r["error"] for r in recs if r.get("error")][:5],
            "duration_s": dur, "in_tokens": in_tokens, "out_tokens": out_tokens,
            "out_tok_s": out_tokens / dur, "total_tok_s": (in_tokens + out_tokens) / dur, "req_s": len(ok) / dur,
            "ttft_ms": stats(ttft), "tpot_ms": stats(tpot), "e2e_ms": stats(e2e),
            "itl_ms": stats(gaps), "token_gap_ms": stats(tok_gaps),
            "tokens_per_chunk": {"mean": statistics.fmean(per_chunk) if per_chunk else None,
                                 "max": max(per_chunk) if per_chunk else None,
                                 "share_single": (sum(1 for k in per_chunk if k == 1) / len(per_chunk)) if per_chunk else None}}


def run_load(srv, reqs, concurrency, rate=None, count_mode="logprobs", temperature=0.0, keep_tokens=False, seed=0,
             label=None):
    """Send `reqs` to the running server with at most `concurrency` in flight (closed loop), or as Poisson arrivals at
    `rate` requests per second (open loop). Every request streams; the arrival time of every chunk and how many tokens it
    carried are recorded (count_mode 'logprobs': each chunk's logprobs list has one entry per token, exact in both engines;
    'usage': vLLM's continuous usage counts). Returns summary, /metrics difference, gauges, GPU telemetry, environment."""
    touch_lock()
    gpus = [int(g) for g in srv.gpus.split(",")]
    base = f"http://127.0.0.1:{srv.port}"
    m0 = metrics(srv.port)
    with Telemetry(gpus) as tel, GaugeWatch(srv.engine, srv.port) as gw:
        t0w, t0 = time.time(), time.perf_counter()
        recs = asyncio.run(_drive(base, srv.model, reqs, concurrency, rate, count_mode, temperature, seed))
        t1, t1w = time.perf_counter(), time.time()
    m1 = metrics(srv.port)
    touch_lock()
    out = {"label": label, "concurrency": concurrency, "rate_req_s": rate, "count_mode": count_mode,
           "temperature": temperature, "summary": summarize(recs, t0, t1),
           "metrics": metrics_diff(srv.engine, m0, m1), "gauges": gw.summary(), "telemetry": tel.window(t0w, t1w),
           "server": srv.describe()}
    if keep_tokens:
        out["requests"] = [{"prompt_len": r.get("prompt_len"), "out_len": r.get("out_len"),
                            "sent_ms": round((r["sent"] - t0) * 1e3, 3),
                            "chunks_ms": [[round((t - t0) * 1e3, 3), k] for t, k in r.get("chunks", [])],
                            "error": r.get("error")} for r in recs]
    return out


def run_mixed(srv, loads, count_mode="logprobs", temperature=0.0, keep_tokens=False):
    """Several loads at once against one server, each {"name", "reqs", "concurrency", "delay_s"} (a load starts
    delay_s after the first): e.g. streaming chats with long documents arriving among them (chunked prefill).
    Returns one summary per load plus the shared metrics, gauges and telemetry."""
    touch_lock()
    base = f"http://127.0.0.1:{srv.port}"
    gpus = [int(g) for g in srv.gpus.split(",")]

    async def all_loads():
        async def one(ld):
            await asyncio.sleep(ld.get("delay_s", 0))
            t = time.perf_counter()
            recs = await _drive(base, srv.model, ld["reqs"], ld["concurrency"], None, count_mode, temperature, 0)
            return recs, t, time.perf_counter()
        return await asyncio.gather(*[one(ld) for ld in loads])
    m0 = metrics(srv.port)
    with Telemetry(gpus) as tel, GaugeWatch(srv.engine, srv.port) as gw:
        t0w, t0 = time.time(), time.perf_counter()
        res = asyncio.run(all_loads())
        t1w = time.time()
    m1 = metrics(srv.port)
    touch_lock()
    out = {"loads": {}, "metrics": metrics_diff(srv.engine, m0, m1), "gauges": gw.summary(),
           "telemetry": tel.window(t0w, t1w), "server": srv.describe()}
    for ld, (recs, ta, tb) in zip(loads, res):
        o = {"concurrency": ld["concurrency"], "delay_s": ld.get("delay_s", 0), "summary": summarize(recs, ta, tb)}
        if keep_tokens:
            o["requests"] = [{"prompt_len": r.get("prompt_len"), "out_len": r.get("out_len"),
                              "sent_ms": round((r["sent"] - t0) * 1e3, 3),
                              "chunks_ms": [[round((t - t0) * 1e3, 3), k] for t, k in r.get("chunks", [])]}
                             for r in recs]
        out["loads"][ld["name"]] = o
    return out


def reset_prefix_cache(srv):
    """Empty vLLM's prefix cache between repeats (the server must run with VLLM_SERVER_DEV_MODE=1)."""
    req = urllib.request.Request(f"http://127.0.0.1:{srv.port}/reset_prefix_cache", data=b"", method="POST")
    return urllib.request.urlopen(req, timeout=30).status


def histograms(engine, a, b, names):
    """Mean of each histogram over a run, from the _sum and _count differences (vLLM's request phase timings)."""
    out = {}
    for n in names:
        s, c = b.get(n + "_sum", 0) - a.get(n + "_sum", 0), b.get(n + "_count", 0) - a.get(n + "_count", 0)
        if c:
            out[n.split(":")[-1] + "_mean_ms"] = 1e3 * s / c
            out[n.split(":")[-1] + "_count"] = c
    return out


def warmup(srv, n=4, prompt_len=64, out_len=16):
    """A few short requests (own seed) so the first measured request does not pay first-use costs."""
    reqs = random_requests(n, prompt_len, out_len, seed=seed_for("warmup", srv.tag, time.time()))
    asyncio.run(_drive(f"http://127.0.0.1:{srv.port}", srv.model, reqs, n, None, "logprobs", 0.0, 0))


# ------------------------------------------------------------------ repeats and saving
def med_spread(vals):
    v = [x for x in vals if x is not None]
    if not v:
        return {"median": None, "spread": None, "values": vals}
    m = statistics.median(v)
    return {"median": m, "spread": (max(v) - min(v)) / m if m else None, "values": v}


def combine(reps, keys=(("out_tok_s",), ("req_s",), ("ttft_ms", "median"), ("ttft_ms", "p99"), ("tpot_ms", "median"),
                        ("tpot_ms", "p99"), ("itl_ms", "median"), ("itl_ms", "p99"), ("itl_ms", "max"),
                        ("token_gap_ms", "p99"), ("e2e_ms", "median"))):
    """Median and spread ((max - min) / median) over repeats, for each summary number."""
    out = {}
    for k in keys:
        vals = []
        for r in reps:
            x = r["summary"]
            for p in k:
                x = x.get(p) if isinstance(x, dict) else None
            vals.append(x)
        out[".".join(k)] = med_spread(vals)
    return out


def environment():
    N = nvml()
    env = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "host_python": sys.version.split()[0],
           "driver": N.nvmlSystemGetDriverVersion(), "cuda_driver": N.nvmlSystemGetCudaDriverVersion_v2(),
           "gpus": [N.nvmlDeviceGetName(N.nvmlDeviceGetHandleByIndex(i)) for i in range(N.nvmlDeviceGetCount())],
           "power_limit_w": [N.nvmlDeviceGetPowerManagementLimit(N.nvmlDeviceGetHandleByIndex(i)) / 1000
                             for i in range(N.nvmlDeviceGetCount())]}
    try:
        import torch, transformers
        env["client_torch"], env["client_transformers"] = torch.__version__, transformers.__version__
    except Exception:
        pass
    return env


def save(name, data):
    os.makedirs(RUNS, exist_ok=True)
    data = {"name": name, "environment": environment()} | data
    p = os.path.join(RUNS, name + ".json")
    s = json.dumps(data, indent=1, default=str)
    if len(s) > 900_000:
        raise ValueError(f"{name}: {len(s)} bytes, over the 1 MB rule; drop per-token data")
    with open(p, "w") as f:
        f.write(s)
    print("saved", p, f"({len(s) // 1024} KiB)", flush=True)
    return p


def line(r):
    s = r["summary"]
    g = lambda k, p="median": (s.get(k) or {}).get(p, float("nan"))
    return (f"c={r['concurrency']:>4} n={s['completed']:>4} out_tok/s={s['out_tok_s']:8.0f} req/s={s['req_s']:6.2f} "
            f"ttft={g('ttft_ms'):8.1f} (p99 {g('ttft_ms', 'p99'):8.1f}) tpot={g('tpot_ms'):6.2f} (p99 {g('tpot_ms', 'p99'):6.2f}) "
            f"itl p99={g('itl_ms', 'p99'):7.2f} max={g('itl_ms', 'max'):7.1f} tok/chunk={s['tokens_per_chunk']['mean']}")
