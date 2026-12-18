"""m_l7.py: lesson 7's own runs on the bench (GPU 0, RTX 5090, 600 W board limit), on top of the world's power run
(../../../src/world/m_power.py, runs/power.json).

  cd src/bench && sh ../../../src/world/gpu.sh hw-l7 $P m_l7.py [counters idle warm data duty limit tokens ...]

Uses the world's measurement library (bench.py: lock check, environment record, spin-up, cool-down) and writes
../runs/l7_<mode>.json (small JSON). No root on the bench: the power limit and the clock cannot be set, only observed; the
work is what these runs vary (its data, its duty cycle, its kind).

Watts come from the driver's board power reading (NVML nvmlDeviceGetPowerUsage), taken as the median over the last 4 s of
runs of 8 s or more: the reading lags the card by up to about a second, so a window of seconds is needed. A second reading,
NVML's "instantaneous" power field (NVML_FI_DEV_POWER_INSTANT), is sampled beside it. The energy counter is never polled
(polling makes it under-count on this board: world README, measurement protocol item 4).

  counters  the driver's cumulative clock-event counters (microseconds spent power-capped, thermally slowed, ...) since it
            loaded; read at the start and end of every mode as well.
  idle      2 s of the 8192 matmul, then 25 s with nothing running: how power and clock fall back to idle.
  warm      the 8192 bf16 matmul on all-zero inputs (below the power limit) for 60 s from a cool card: the clock and the
            power at a held clock as the chip warms.
  data      the 8192 bf16 matmul for 8 s on inputs that switch more or fewer bits (zeros, ones, +-1, random with a fraction
            of zeros, random): same FLOPs, power and clock over the last 4 s.
  duty      the 8192 bf16 matmul on random inputs in bursts of 4 calls with idle gaps, busy a fraction d of the time,
            10 s per d: average power, the clock during bursts (NVML samples inside bursts) and the burst throughput.
  limit     instantaneous power sampled every 10 ms for 8 s of each of: the bf16 matmul on random data, lesson 3's L1
            stream (32 KiB per SM), fp16 with fp16 accumulate on zeros, a DRAM read: which runs hit the power-cap reason
            below 600 W, and what the fast reading shows.
  tokens    joules per token: the 0.5B guest's decode step (CUDA graph) at batch 1, 8, 64 and 256 and its prefill at
            batch 64; the 7B guest's decode step at batch 1 and 64; 10 s each, power and tokens over the last 4 s.
"""
import os, statistics, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, WORLD)
import bench as W  # noqa: E402

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))  # this page's runs, not the world's

import torch  # noqa: E402
import triton  # noqa: E402
import triton.language as tl  # noqa: E402

N = 8192
SMS = 170
GRID = SMS * 8
FLOPS = 2 * N ** 3


# ------------------------------------------------------------------ telemetry with the fast power field
class Tel:
    """Samples every `period` s: SM clock, board power reading, NVML's instantaneous power field, temperature, reasons."""

    def __init__(self, period=0.02):
        self.period, self.samples, self._stop = period, [], threading.Event()

    def __enter__(self):
        self.N, self.h = W.nvml(), W.handle()
        self.fi = self.N.NVML_FI_DEV_POWER_INSTANT
        self._th = threading.Thread(target=self._run, daemon=True)
        self._th.start()
        return self

    def _read(self):
        N, h = self.N, self.h
        inst = N.nvmlDeviceGetFieldValues(h, [self.fi])[0]
        return {"t": time.time(), "sm_mhz": N.nvmlDeviceGetClockInfo(h, N.NVML_CLOCK_SM),
                "power_w": N.nvmlDeviceGetPowerUsage(h) / 1000,
                "inst_w": inst.value.uiVal / 1000 if inst.nvmlReturn == 0 else None,
                "temp_c": N.nvmlDeviceGetTemperature(h, 0),
                "reasons": int(N.nvmlDeviceGetCurrentClocksEventReasons(h)),
                "mem_mhz": N.nvmlDeviceGetClockInfo(h, N.NVML_CLOCK_MEM), "fan_pct": self._fan()}

    def _fan(self):
        try:
            return max(self.N.nvmlDeviceGetFanSpeed_v2(self.h, i) for i in range(self.N.nvmlDeviceGetNumFans(self.h)))
        except Exception:
            return None

    def _run(self):
        while not self._stop.is_set():
            self.samples.append(self._read())
            self._stop.wait(self.period)

    def __exit__(self, *a):
        self._stop.set()
        self._th.join()

    def window(self, t0, t1, keep=None):
        s = [x for x in self.samples if t0 <= x["t"] <= t1 and (keep is None or keep(x["t"]))]
        if not s:
            return {}
        mask = 0
        for x in s:
            mask |= x["reasons"]
        inst = [x["inst_w"] for x in s if x["inst_w"] is not None]
        capped = sum(1 for x in s if x["reasons"] & 0x4) / len(s)
        return {"n_samples": len(s), "sm_mhz_median": statistics.median(x["sm_mhz"] for x in s),
                "sm_mhz_min": min(x["sm_mhz"] for x in s), "sm_mhz_max": max(x["sm_mhz"] for x in s),
                "power_w_median": round(statistics.median(x["power_w"] for x in s), 1),
                "power_w_min": round(min(x["power_w"] for x in s), 1), "power_w_max": round(max(x["power_w"] for x in s), 1),
                "inst_w_median": round(statistics.median(inst), 1) if inst else None,
                "inst_w_p95": round(sorted(inst)[int(0.95 * (len(inst) - 1))], 1) if inst else None,
                "inst_w_max": round(max(inst), 1) if inst else None,
                "temp_c_min": min(x["temp_c"] for x in s), "temp_c_max": max(x["temp_c"] for x in s),
                "reasons": W.reason_names(mask), "fraction_sw_power_cap": round(capped, 3)}

    def trace(self, t0, t1=None, every=1):
        return [[round(x["t"] - t0, 3), x["sm_mhz"], round(x["power_w"], 1),
                 round(x["inst_w"], 1) if x["inst_w"] is not None else None, x["temp_c"], x["reasons"],
                 x.get("mem_mhz"), x.get("fan_pct")]
                for x in self.samples[::every] if x["t"] >= t0 and (t1 is None or x["t"] <= t1)]


TRACE_COLS = ["t_s", "sm_mhz", "power_w", "inst_power_w", "temp_c", "reasons_mask", "mem_mhz", "fan_pct"]


def counters():
    """The driver's cumulative clock-event counters (microseconds since it loaded)."""
    N, h = W.nvml(), W.handle()
    names = {"sw_power_cap": "NVML_FI_DEV_CLOCKS_EVENT_REASON_SW_POWER_CAP",
             "hw_power_brake": "NVML_FI_DEV_CLOCKS_EVENT_REASON_HW_POWER_BRAKE_SLOWDOWN",
             "sw_thermal": "NVML_FI_DEV_CLOCKS_EVENT_REASON_SW_THERM_SLOWDOWN",
             "hw_thermal": "NVML_FI_DEV_CLOCKS_EVENT_REASON_HW_THERM_SLOWDOWN",
             "sync_boost": "NVML_FI_DEV_CLOCKS_EVENT_REASON_SYNC_BOOST"}
    out = {"t": time.time()}
    for k, v in names.items():
        if not hasattr(N, v):
            out[k] = None
            continue
        r = N.nvmlDeviceGetFieldValues(h, [getattr(N, v)])[0]
        out[k + "_us"] = int(r.value.ullVal) if r.nvmlReturn == 0 else None
    thr = {}
    for t in ("SHUTDOWN", "SLOWDOWN", "GPU_MAX"):
        try:
            thr[t.lower()] = N.nvmlDeviceGetTemperatureThreshold(h, getattr(N, "NVML_TEMPERATURE_THRESHOLD_" + t))
        except Exception:
            thr[t.lower()] = None
    out["temperature_thresholds_c"] = thr
    try:
        gc = sorted({int(c) for m in N.nvmlDeviceGetSupportedMemoryClocks(h) for c in N.nvmlDeviceGetSupportedGraphicsClocks(h, m)})
        out["supported_graphics_mhz"] = {"n": len(gc), "min": gc[0], "max": gc[-1], "top": gc[-12:]}
    except Exception as e:
        out["supported_graphics_mhz"] = str(e)
    try:
        lims = N.nvmlDeviceGetPowerManagementLimitConstraints(h)
        out["power_limit_w"] = N.nvmlDeviceGetPowerManagementLimit(h) / 1000
        out["power_limit_range_w"] = [lims[0] / 1000, lims[1] / 1000]
    except Exception:
        pass
    return out


# ------------------------------------------------------------------ helpers
def run_for(fn, seconds, chunk, per_call=0):
    """Call fn in chunks for `seconds`; keep each chunk's end time so a rate can be taken over any final window."""
    W.sync()
    t0 = time.time()
    ends, calls = [], 0
    while time.time() - t0 < seconds:
        for _ in range(chunk):
            fn()
        W.sync()
        calls += chunk
        ends.append((time.time(), calls))
    return {"t0": t0, "t1": time.time(), "ends": ends, "calls": calls, "per_call": per_call}


def rate_last(r, last):
    """Calls per second over the final `last` seconds (between chunk ends)."""
    t1 = r["t1"]
    first = next((e for e in r["ends"] if e[0] >= t1 - last), r["ends"][0])
    lastp = r["ends"][-1]
    if lastp[0] <= first[0]:
        return None
    return (lastp[1] - first[1]) / (lastp[0] - first[0])


def steady(tel, r, last=4.0):
    w = tel.window(r["t1"] - last, r["t1"])
    cps = rate_last(r, last)
    w["calls_per_s"] = cps
    if r["per_call"]:
        w["tflops"] = cps * r["per_call"] / 1e12 if cps else None
    return w


def mats(kind, dev, g):
    """Two 8192 x 8192 bf16 inputs whose bits switch more or less from one product to the next."""
    sh = (N, N)
    if kind == "zeros":
        return torch.zeros(sh, device=dev, dtype=torch.bfloat16), torch.zeros(sh, device=dev, dtype=torch.bfloat16)
    if kind == "ones":
        return torch.ones(sh, device=dev, dtype=torch.bfloat16), torch.ones(sh, device=dev, dtype=torch.bfloat16)
    if kind == "signs":  # +1 or -1 at random: only the sign bit changes
        a = torch.randint(0, 2, sh, device=dev, generator=g).to(torch.bfloat16) * 2 - 1
        b = torch.randint(0, 2, sh, device=dev, generator=g).to(torch.bfloat16) * 2 - 1
        return a, b
    if kind.startswith("random"):
        a = torch.randn(sh, device=dev, dtype=torch.bfloat16, generator=g)
        b = torch.randn(sh, device=dev, dtype=torch.bfloat16, generator=g)
        if kind != "random":
            p = float(kind.split("_")[1])  # fraction of entries kept nonzero
            a = a * (torch.rand(sh, device=dev, generator=g) < p)
            b = b * (torch.rand(sh, device=dev, generator=g) < p)
        return a, b
    raise ValueError(kind)


# ------------------------------------------------------------------ modes
def m_idle(dev, tel):
    a, b = mats("random", dev, torch.Generator(device=dev).manual_seed(0))
    r = run_for(lambda: a @ b, 2.0, 4, FLOPS)
    t_end = time.time()
    time.sleep(25)  # one observed window with nothing running (not a polling loop)
    return {"what": "2 s of the 8192 bf16 matmul (random data), then 25 s with nothing running",
            "trace_cols": TRACE_COLS, "trace": tel.trace(r["t0"] - 1.0, every=2), "work_end_s": round(t_end - (r["t0"] - 1.0), 3),
            "last_3s": tel.window(time.time() - 3, time.time()),
            "first_3s_after_work": tel.window(t_end + 1.0, t_end + 4.0)}


def m_warm(dev, tel):
    start_c = W.cool(40, max_wait_s=120)
    a, b = mats("zeros", dev, None)
    for _ in range(3):
        a @ b
    r = run_for(lambda: a @ b, 60.0, 10, FLOPS)
    tr = tel.trace(r["t0"], r["t1"], every=2)
    # power at each clock bin held for 3 s or more
    return {"what": "the 8192 bf16 matmul on all-zero inputs (below the 600 W limit) for 60 s from a cooled card",
            "start_temp_c": start_c, "trace_cols": TRACE_COLS, "trace": tr,
            "first_5s": tel.window(r["t0"] + 1, r["t0"] + 6), "last_5s": tel.window(r["t1"] - 5, r["t1"]),
            "calls": r["calls"], "seconds": r["t1"] - r["t0"],
            "tflops_first_5s": None, "tflops_last_5s": rate_last(r, 5) * FLOPS / 1e12}


DATA_KINDS = ["zeros", "ones", "signs", "random_0.1", "random_0.25", "random_0.5", "random_0.75", "random"]


def m_data(dev, tel):
    g = torch.Generator(device=dev).manual_seed(0)
    rows = []
    for kind in DATA_KINDS:
        a, b = mats(kind, dev, g)
        t_c = W.cool(50, max_wait_s=40)
        for _ in range(3):
            a @ b
        r = run_for(lambda: a @ b, 8.0, 4, FLOPS)
        s = steady(tel, r)
        s.update({"data": kind, "start_temp_c": t_c,
                  "nonzero_fraction": float((a != 0).float().mean()) if kind.startswith("random") else None})
        rows.append(s)
        W.log(f"data {kind:12s} {s['tflops']:.1f} TFLOP/s {s['sm_mhz_median']:.0f} MHz {s['power_w_median']:.0f} W "
              f"inst {s['inst_w_median']} capped {s['fraction_sw_power_cap']}")
        del a, b
        torch.cuda.empty_cache()
    return {"what": "the 8192 bf16 matmul for 8 s per input kind; power, clock and rate over the last 4 s", "rows": rows}


DUTIES = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]


def m_duty(dev, tel):
    a, b = mats("random", dev, torch.Generator(device=dev).manual_seed(0))
    for _ in range(5):
        a @ b
    W.sync()
    rows = []
    burst_calls = 4
    for d in DUTIES:
        t_c = W.cool(50, max_wait_s=40)
        bursts = []  # (t_start, t_end, gpu_seconds)
        t0 = time.time()
        while time.time() - t0 < 10.0:
            e0, e1 = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
            ts = time.time()
            e0.record()
            for _ in range(burst_calls):
                a @ b
            e1.record()
            e1.synchronize()
            te = time.time()
            gpu_s = e0.elapsed_time(e1) / 1e3
            bursts.append((ts, te, gpu_s))
            if d < 1.0:
                time.sleep(gpu_s * (1 - d) / d)
        t1 = time.time()
        last = [x for x in bursts if x[0] >= t1 - 5.0]
        busy = sum(x[2] for x in last)
        span = last[-1][1] - last[0][0] if len(last) > 1 else None
        inside = lambda t: any(x[0] + 0.002 <= t <= x[1] - 0.002 for x in last)
        w_all = tel.window(t1 - 5.0, t1)
        w_in = tel.window(t1 - 5.0, t1, keep=inside)
        row = {"duty_target": d, "start_temp_c": t_c, "bursts": len(last), "busy_fraction": busy / span if span else None,
               "burst_tflops": burst_calls * FLOPS * len(last) / busy / 1e12, "burst_ms_median": statistics.median(x[2] for x in last) * 1e3,
               "all": w_all, "inside_bursts": w_in}
        rows.append(row)
        W.log(f"duty {d:.1f} busy {row['busy_fraction']:.2f} burst {row['burst_tflops']:.1f} TFLOP/s, clock in bursts "
              f"{w_in.get('sm_mhz_median')} MHz, power {w_all['power_w_median']} W, capped {w_all['fraction_sw_power_cap']}")
    return {"what": "the 8192 bf16 matmul (random data) in bursts of 4 calls separated by idle gaps; 10 s per duty, the last 5 s "
                    "analysed: average board power, the clock sampled inside bursts, the burst throughput (CUDA events)",
            "burst_calls": burst_calls, "rows": rows}


@triton.jit
def l1_k(x, out, passes, CH: tl.constexpr, B: tl.constexpr):
    """Lesson 3's L1 stream (memory_technology/src/bench/m_l3.py): program pid re-reads its own chunk."""
    pid = tl.program_id(0)
    acc = tl.zeros([B], dtype=tl.float32)
    base = pid.to(tl.int64) * CH
    for p in range(passes):
        off = (p * B) % CH
        acc += tl.load(x + base + off + tl.arange(0, B))
    tl.store(out + pid * B + tl.arange(0, B), acc)


def m_limit(dev, tel):
    g = torch.Generator(device=dev).manual_seed(0)
    out = []
    a, b = mats("random", dev, g)
    z16 = torch.zeros(N, N, device=dev, dtype=torch.float16)
    x = torch.rand(2 ** 30, device=dev, generator=g)  # 4 GiB fp32
    ch, B = 32 * 1024 // 8 // 4, 512
    passes = max(2, int(8 * 2 ** 30 // (GRID * B * 4)))
    o = torch.empty(GRID * 1024, device=dev)
    l1 = lambda: l1_k[(GRID,)](x, o, passes, CH=ch, B=B, num_warps=4)

    def fp16acc16():
        torch.backends.cuda.matmul.allow_fp16_accumulation = True
        z16 @ z16

    runs = [("bf16_random", "the 8192 bf16 matmul, random data", lambda: a @ b, 4, FLOPS, None),
            ("l1_stream", "lesson 3's L1 stream, 32 KiB per SM, default loads", l1, 20, None, GRID * passes * B * 4),
            ("fp16acc16_zeros", "the 8192 fp16 matmul with fp16 accumulate, all-zero inputs", fp16acc16, 8, FLOPS, None),
            ("dram_read", "x.sum() over 4 GiB", lambda: x.sum(), 20, None, 2 ** 32)]
    for name, what, fn, chunk, flops, nbytes in runs:
        t_c = W.cool(50, max_wait_s=40)
        for _ in range(3):
            fn()
        r = run_for(fn, 8.0, chunk, flops or nbytes)
        torch.backends.cuda.matmul.allow_fp16_accumulation = False
        s = steady(tel, r)
        if nbytes:
            s["gbps"] = s.pop("tflops") * 1e3 if s.get("tflops") else None
        s.update({"run": name, "what": what, "start_temp_c": t_c,
                  "trace_cols": TRACE_COLS, "trace_last_2s": tel.trace(r["t1"] - 2.0, r["t1"])})
        out.append(s)
        W.log(f"limit {name:16s} {s['sm_mhz_median']:.0f} MHz board {s['power_w_median']} W inst median {s['inst_w_median']} "
              f"p95 {s['inst_w_p95']} max {s['inst_w_max']} capped {s['fraction_sw_power_cap']}")
    return {"what": "8 s of each run, telemetry every 10 ms (board power reading and NVML's instantaneous power field)",
            "rows": out}


def m_tokens(dev, tel):
    import token_lib as T
    rows = []

    def one(name, b, mode, fn, tokens_per_call):
        t_c = W.cool(50, max_wait_s=40)
        r = run_for(fn, 10.0, 20 if b < 64 else 5)
        s = steady(tel, r)
        tps = s["calls_per_s"] * tokens_per_call
        row = {"model": name, "batch": b, "mode": mode, "tokens_per_s": tps, "power_w": s["power_w_median"],
               "joules_per_token": s["power_w_median"] / tps, "start_temp_c": t_c, "steady": s}
        rows.append(row)
        W.log(f"tokens {name} {mode} batch {b}: {tps:.0f} tokens/s at {s['power_w_median']} W, "
              f"{row['joules_per_token'] * 1e3:.2f} mJ per token, {s['sm_mhz_median']} MHz")

    for name, batches, pre in (("qwen0.5b", (1, 8, 64, 256), 64), ("qwen7b", (1, 64), 8)):
        q = T.load(name)
        for b in batches:
            st = T.Step(q, b).capture()
            one(name, b, "decode, CUDA graph", st.graph, b)
            del st
            torch.cuda.empty_cache()
        p = T.Prefill(q, pre)
        one(name, pre, "prefill of 128 tokens", p.run, pre * T.PROMPT)
        del p, q
        torch.cuda.empty_cache()
    return {"what": "joules per token = median board power over the last 4 s / tokens per second over the same 4 s; 10 s runs",
            "rows": rows}


def main():
    modes = sys.argv[1:] or ["counters", "idle", "warm", "data", "duty", "limit", "tokens"]
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    for m in modes:
        c0 = counters()
        if m == "counters":
            W.save("l7_counters", {"what": "the driver's cumulative clock-event counters and limits, read once", "counters": c0})
            continue
        W.spin_up()
        with Tel(period=0.01 if m == "limit" else 0.02) as tel:
            res = {"idle": m_idle, "warm": m_warm, "data": m_data, "duty": m_duty, "limit": m_limit, "tokens": m_tokens}[m](dev, tel)
        res["counters_before"], res["counters_after"] = c0, counters()
        W.save("l7_" + m, res)
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
