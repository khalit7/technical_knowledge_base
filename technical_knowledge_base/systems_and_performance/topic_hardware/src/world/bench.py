"""bench.py: the hardware course's measurement library (README.md, "The measurement protocol").

Every lesson script imports it:

    import bench as W
    t = W.Telemetry()                  # NVML sampler thread on the GPU in use (clock, power, temperature, throttle reasons)
    with t:
        r = W.measure(fn, flops=2*n**3, nbytes=..., telemetry=t)   # warm-up, then 5 repeats timed with CUDA events
    W.save("my_run", {"rows": [r]})    # runs/my_run.json, with the environment recorded

What `measure` returns (one dict): per-call seconds for each repeat, their median and spread, FLOP/s and bytes/s from the
median, and the telemetry over exactly the timed window (median SM clock, median power, max temperature, the throttle
reasons seen, energy in joules from the NVML energy counter). Timings are rough (shared machine); the clock and power
beside each one say under what conditions it was taken.

Rules kept here so every script follows them:
  * one GPU (physical index from CUDA_VISIBLE_DEVICES, ordered by PCI bus: gpu.sh sets CUDA_DEVICE_ORDER=PCI_BUS_ID);
  * GPU work only under the bench lock (gpu.sh); `require_lock()` refuses to run without it unless BENCH_NO_LOCK=1;
  * CPU threads capped at 8 (resource-safety.md); warm-up before timing; 5 repeats by default.
"""
import datetime, json, math, os, platform, statistics, subprocess, sys, threading, time

os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "1")  # keep a*b+c fused into one FMA (Triton 3.9 default, made explicit)

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
DATA = os.environ.get("HW_DATA", os.path.expanduser("~/kb_data/hardware"))
REPO = os.path.abspath(os.path.join(HERE, "../../../../.."))
LOCKDIR = os.environ.get("KB_LOCK_DIR") or (os.path.join(os.environ["KB_SCRATCH"], "locks") if os.environ.get("KB_SCRATCH")
                                             else os.path.join(os.environ.get("TMPDIR", "/tmp"), "kb_locks"))
THREADS = 8
REPEATS = 5
SHORT_WINDOW_S = 1.0   # timed windows shorter than this report power from the energy counter (the reading lags ~1 s)
ENERGY_MIN_S = 0.2     # ... and no power at all below this (the counter steps about every 0.1 s)


def phys_gpu():
    """The physical GPU index (as nvidia-smi numbers it) of torch's cuda:0."""
    v = os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0].strip()
    return int(v) if v.isdigit() else 0


def require_lock():
    """Refuse GPU work unless the bench lock is held (gpu.sh takes it)."""
    if os.environ.get("BENCH_NO_LOCK") == "1":
        return
    p = os.path.join(LOCKDIR, "bench", "owner")
    if not os.path.exists(p):
        sys.exit("bench lock not held: run through sh gpu.sh <owner> <command> (or BENCH_NO_LOCK=1 for a dry run)")


# ------------------------------------------------------------------ NVML
_nv = None


def nvml():
    global _nv
    if _nv is None:
        import pynvml as N
        N.nvmlInit()
        _nv = N
    return _nv


def handle(idx=None):
    N = nvml()
    return N.nvmlDeviceGetHandleByIndex(phys_gpu() if idx is None else idx)


REASONS = {0x1: "gpu_idle", 0x2: "applications_clocks", 0x4: "sw_power_cap", 0x8: "hw_slowdown", 0x10: "sync_boost",
           0x20: "sw_thermal", 0x40: "hw_thermal", 0x80: "hw_power_brake", 0x100: "display_clocks"}


def reason_names(mask):
    return [v for k, v in REASONS.items() if mask & k]


def snapshot(idx=None, energy=True):
    """One reading of the GPU's state: SM and memory clock (MHz), power (W), temperature (C), throttle mask, energy (mJ).
    energy=False skips the energy counter: on this board, reading the counter often makes it under-count (README.md,
    "The measurement protocol", item 4), so the sampling thread never reads it."""
    N, h = nvml(), handle(idx)
    r = {"t": time.time(), "sm_mhz": N.nvmlDeviceGetClockInfo(h, N.NVML_CLOCK_SM),
         "mem_mhz": N.nvmlDeviceGetClockInfo(h, N.NVML_CLOCK_MEM), "power_w": N.nvmlDeviceGetPowerUsage(h) / 1000,
         "temp_c": N.nvmlDeviceGetTemperature(h, 0), "reasons": int(N.nvmlDeviceGetCurrentClocksEventReasons(h))}
    if energy:
        r["energy_mj"] = N.nvmlDeviceGetTotalEnergyConsumption(h)
    return r


def energy_mj(idx=None):
    """NVML's energy counter (mJ since the driver loaded). Read it only at the ends of a window: polling it every 1 to 50 ms
    makes this board's counter under-count (82 to 506 W read against a 600 W load; unpolled it reads 590 to 612 W)."""
    N, h = nvml(), handle(idx)
    return N.nvmlDeviceGetTotalEnergyConsumption(h)


class Telemetry:
    """Samples the GPU every `period` seconds in a thread (clocks, power reading, temperature, throttle reasons; never the
    energy counter, which polling disturbs). `window(t0, t1)` summarises the samples inside a wall-clock window; the energy
    counter is read only at the window's ends, by `measure` (or a script's own two reads)."""

    def __init__(self, period=0.02, idx=None):
        self.period, self.idx, self.samples, self._stop = period, idx, [], threading.Event()

    def __enter__(self):
        nvml()
        self._th = threading.Thread(target=self._run, daemon=True)
        self._th.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            self.samples.append(snapshot(self.idx, energy=False))
            self._stop.wait(self.period)

    def __exit__(self, *a):
        self._stop.set()
        self._th.join()

    def window(self, t0, t1):
        s = [x for x in self.samples if t0 <= x["t"] <= t1]
        if not s:  # a window shorter than the period: take the nearest sample
            s = [min(self.samples, key=lambda x: abs(x["t"] - (t0 + t1) / 2))] if self.samples else []
        if not s:
            return {}
        mask = 0
        for x in s:
            mask |= x["reasons"]
        return {"n_samples": len(s), "sm_mhz_median": statistics.median(x["sm_mhz"] for x in s),
                "sm_mhz_min": min(x["sm_mhz"] for x in s), "sm_mhz_max": max(x["sm_mhz"] for x in s),
                "mem_mhz_median": statistics.median(x["mem_mhz"] for x in s),
                "power_w_median": round(statistics.median(x["power_w"] for x in s), 1),
                "power_w_max": round(max(x["power_w"] for x in s), 1),
                "temp_c_max": max(x["temp_c"] for x in s), "temp_c_min": min(x["temp_c"] for x in s),
                "reasons": reason_names(mask)}

    def trace(self, t0=None, every=1):
        """The samples as compact rows [t - t0, sm_mhz, power_w, temp_c, reasons] for a run file."""
        t0 = self.samples[0]["t"] if t0 is None and self.samples else t0
        return [[round(x["t"] - t0, 3), x["sm_mhz"], round(x["power_w"], 1), x["temp_c"], x["reasons"]]
                for x in self.samples[::every] if x["t"] >= t0]


# ------------------------------------------------------------------ timing
def sync():
    import torch
    torch.cuda.synchronize()


def stats(xs):
    xs = list(xs)
    med = statistics.median(xs)
    return {"median": med, "min": min(xs), "max": max(xs), "spread": (max(xs) - min(xs)) / med if med else 0.0, "n": len(xs)}


def calibrate(fn, target_s=0.25, warm=3, cap=100000):
    """Warm up, then pick how many calls make one repeat last about target_s."""
    import torch
    for _ in range(warm):
        fn()
    sync()
    s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
    s.record(); fn(); e.record(); sync()
    one = max(s.elapsed_time(e) / 1e3, 1e-7)
    return max(1, min(cap, int(target_s / one)))


def time_cuda(fn, iters, repeats=REPEATS):
    """Per-call seconds for each repeat: `iters` calls between two CUDA events."""
    import torch
    out = []
    for _ in range(repeats):
        s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        s.record()
        for _ in range(iters):
            fn()
        e.record(); sync()
        out.append(s.elapsed_time(e) / 1e3 / iters)
    return out


def measure(fn, flops=None, nbytes=None, telemetry=None, repeats=REPEATS, iters=None, target_s=0.25, warm=3, **meta):
    """Time fn: warm-up, calibrate, `repeats` timed repeats. Returns seconds per call (median, spread), FLOP/s and B/s from
    the median, and the telemetry over the timed window (clock, power, temperature, throttle reasons, energy per call)."""
    if iters is None:
        iters = calibrate(fn, target_s, warm)
    else:
        for _ in range(warm):
            fn()
        sync()
    idx = telemetry.idx if telemetry else None
    e0 = energy_mj(idx) if _safe_nvml() else None
    t0 = time.time()
    ts = time_cuda(fn, iters, repeats)
    t1 = time.time()
    e1 = energy_mj(idx) if _safe_nvml() else None
    st = stats(ts)
    r = dict(meta)
    r.update({"iters": iters, "repeats": repeats, "s_per_call": st, "us_median": st["median"] * 1e6})
    if flops:
        r["flops"] = flops
        r["tflops_median"] = flops / st["median"] / 1e12
        r["tflops_all"] = [flops / x / 1e12 for x in ts]
    if nbytes:
        r["bytes"] = nbytes
        r["gbps_median"] = nbytes / st["median"] / 1e9
        r["gbps_all"] = [nbytes / x / 1e9 for x in ts]
    wall = t1 - t0
    if e0 is not None and e1 is not None:
        joules = (e1 - e0) / 1e3
        calls = iters * repeats
        r["energy"] = {"joules": joules, "wall_s": wall, "avg_w": joules / wall if wall > 0 else None,
                       "joules_per_call": joules / calls}
        if wall < ENERGY_MIN_S:  # the counter steps every ~0.1 s: too coarse for this window
            r["energy"].update({"avg_w": None, "joules_per_call": None, "note": f"window under {ENERGY_MIN_S} s: counter too coarse"})
    if telemetry is not None:
        w = telemetry.window(t0, t1)
        if w and wall < SHORT_WINDOW_S:
            # NVML's power reading lags by about a second, so in a short window it still shows the previous run: report
            # the energy counter's average instead (good to about 10 to 20% from 0.3 s), or no power under ENERGY_MIN_S.
            w["power_w_sampled"] = w["power_w_median"]
            w["power_w_median"] = round(r["energy"]["avg_w"], 1) if r.get("energy", {}).get("avg_w") is not None else None
            w["power_source"] = "energy counter" if w["power_w_median"] is not None else "none (window too short)"
        elif w:
            w["power_source"] = "power reading"
        r["telemetry"] = w
    return r


def _safe_nvml():
    try:
        nvml()
        return True
    except Exception:
        return False


def spin_up(seconds=1.5):
    """Run bf16 matmuls for a moment so the GPU leaves its idle clocks before the first timed point (an idle GPU sits at
    a few hundred MHz and needs about a second to reach boost)."""
    import torch
    a = torch.randn(2048, 2048, device="cuda", dtype=torch.bfloat16)
    t0 = time.time()
    while time.time() - t0 < seconds:
        for _ in range(20):
            a @ a
        sync()
    del a


def gpu_ready(max_used_mib=2000, max_util=10):
    """Check no one else is using our GPU (memory and utilisation); returns (ok, message)."""
    N, h = nvml(), handle()
    mem = N.nvmlDeviceGetMemoryInfo(h).used / 2**20
    util = N.nvmlDeviceGetUtilizationRates(h).gpu
    procs = [p.pid for p in N.nvmlDeviceGetComputeRunningProcesses(h)]
    ok = mem < max_used_mib and util <= max_util and not [p for p in procs if p != os.getpid()]
    return ok, f"gpu{phys_gpu()} used {mem:.0f} MiB, util {util}%, compute processes {procs}"


def cool(target_c=45, max_wait_s=60):
    """Wait (polling NVML, at most max_wait_s) until the GPU is at or below target_c, so sustained runs start alike."""
    t0 = time.time()
    while time.time() - t0 < max_wait_s:
        if snapshot()["temp_c"] <= target_c:
            break
        time.sleep(2)
    return snapshot()["temp_c"]


# ------------------------------------------------------------------ environment and output
def environment():
    e = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "python": platform.python_version(),
         "script": os.path.basename(sys.argv[0]), "argv": sys.argv[1:], "cpu_threads_cap": THREADS}
    try:
        e["git_commit"] = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        pass
    try:
        import torch
        e["torch"] = torch.__version__
        e["cuda_runtime"] = torch.version.cuda
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            e["gpu_name"] = p.name
            e["sm_count"] = p.multi_processor_count
            e["total_memory_bytes"] = p.total_memory
            e["l2_bytes"] = getattr(p, "L2_cache_size", None)
            e["compute_capability"] = f"{p.major}.{p.minor}"
        try:
            import triton
            e["triton"] = triton.__version__
        except Exception:
            pass
    except Exception:
        pass
    try:
        N, h = nvml(), handle()
        e["gpu_index"] = phys_gpu()
        e["driver"] = N.nvmlSystemGetDriverVersion()
        e["pci_bus"] = N.nvmlDeviceGetPciInfo(h).busId if isinstance(N.nvmlDeviceGetPciInfo(h).busId, str) else N.nvmlDeviceGetPciInfo(h).busId.decode()
        e["power_limit_w"] = N.nvmlDeviceGetPowerManagementLimit(h) / 1000
        e["max_sm_mhz"] = N.nvmlDeviceGetMaxClockInfo(h, N.NVML_CLOCK_SM)
        e["max_mem_mhz"] = N.nvmlDeviceGetMaxClockInfo(h, N.NVML_CLOCK_MEM)
        e["temp_c_at_start"] = N.nvmlDeviceGetTemperature(h, 0)
    except Exception:
        pass
    return e


def _clean(o):
    if isinstance(o, float):
        if not math.isfinite(o):
            return None
        if o.is_integer() and abs(o) < 2 ** 53:  # whole numbers stay exact (448 x 448 x 64 = 12,845,056 once read 12,845,100)
            return o
        return float(f"{o:.6g}")
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    return o


def save(name, data, env=None):
    """Write runs/<name>.json (floats to 6 significant digits, whole numbers exact; refuses files over 1 MB)."""
    os.makedirs(RUNS, exist_ok=True)
    out = {"environment": env or environment()}
    out.update(data)
    s = json.dumps(_clean(out), indent=1)
    if len(s) > 1_000_000:
        raise ValueError(f"{name}.json would be {len(s)} bytes: downsample before saving")
    p = os.path.join(RUNS, name + ".json")
    with open(p, "w") as f:
        f.write(s + "\n")
    print("wrote", p, f"({len(s)} bytes)", flush=True)
    return p


def load(name):
    return json.load(open(os.path.join(RUNS, name + ".json")))


def setup_torch():
    """Common torch settings: threads capped, TF32 off unless a script turns it on, cuda:0."""
    import torch
    torch.set_num_threads(THREADS)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    return torch.device("cuda:0")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)
