"""m_formats.py: lesson 5's runs on the bench (GPU 0): what each number format buys in throughput, energy and bytes.

  cd ../../../src/world && sh gpu.sh hw-l5 $P ../../number_formats_in_silicon/src/bench/m_formats.py     # about 4 minutes

Uses the course world's harness (../../../src/world/bench.py: lock check, NVML telemetry, warm-up and 5 timed repeats) but
writes its own run file, ../runs/l5_formats.json (never the world's runs/).

Four parts:
  1. rate: the 8192 x 8192 x 8192 matmul in every format the bench's software reaches: fp32 (lanes), tf32, bf16, fp16
     (FP32 sums), fp16 with FP16 sums, fp8 e4m3 (one scale per tensor), MXFP8 (e4m3, one 8-bit power-of-two scale per 32
     values), NVFP4 (e2m1, one e4m3 scale per 16 values), int8; MXFP4 is tried and its refusal recorded. 5 timed repeats
     (the world's protocol) and the cuBLAS kernel each one runs (profiler names).
  2. sustained: each format run back to back for 6 s; TFLOP/s, SM clock and the board's power reading over the last 4 s
     (the reading lags about a second, so the first 2 s are dropped), and the energy counter read only at that window's two
     ends (never polled) as a cross-check. Energy per FLOP = watts / (FLOP/s).
  3. zeros: the full-rate formats (fp16 with FP16 sums, fp8, NVFP4) and bf16 on all-zero inputs for 6 s: far less power, so
     the clock is no longer held by the 600 W limit. If the rate per clock stays where it was on random data, the power
     limit is not what holds these formats below their datasheet row per clock.
     `m_formats.py zeros` repeats part 3 for every format (runs/l5_zeros.json; about 1 minute).
  4. bytes (`m_formats.py decode`, runs/l5_decode.json): a decode-like call, 16 rows times an 8192 x 8192 weight, in bf16, fp8, NVFP4 and int8: the weight is read once,
     so the time follows the weight's bytes (the memory-bound side of the slogan "half the bits: half the bytes").
     Eight different weights are used in turn so they cannot sit in the 96 MiB L2 (the first run reused one weight, which
     fits in L2 for the 8- and 4-bit formats; its numbers are not used).
     sh gpu.sh hw-l5 $P ../../number_formats_in_silicon/src/bench/m_formats.py decode     # about 20 s
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, WORLD)
import bench as W  # noqa: E402
import json  # noqa: E402

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch.profiler import ProfilerActivity, profile  # noqa: E402

N = 8192
BOOST = 2407
SMS = 170
# dense datasheet peaks at 2,407 MHz (RTX Blackwell whitepaper, Appendix A); NVFP4 and MXFP8 have no rows of their own:
# FP4 is listed once (1,676, "with FP32 Accumulate"), FP8 twice (419 with FP32 sums, 838 with FP16 sums)
PEAK = {"fp32": 104.8, "tf32": 104.8, "bf16": 209.5, "fp16": 209.5, "fp16acc16": 419.0, "fp8": 419.0, "mxfp8": 419.0,
        "nvfp4": 1676.0, "int8": 838.0}
PEAK_FULL = {"fp8": 838.0, "mxfp8": 838.0}  # the FP16-accumulate row: the full FP8 rate
OUT = os.path.abspath(os.path.join(HERE, "../runs/l5_formats.json"))


def ceil_div(a, b):
    return (a + b - 1) // b


def to_blocked(m):
    """cuBLAS's block-scale layout (cuBLAS docs, 'block scaling factors layout'; same as torch's test helper)."""
    rows, cols = m.shape
    nr, nc = ceil_div(rows, 128), ceil_div(cols, 4)
    p = m
    if (rows, cols) != (nr * 128, nc * 4):
        p = torch.zeros((nr * 128, nc * 4), device=m.device, dtype=m.dtype)
        p[:rows, :cols] = m
    return p.view(nr, 128, nc, 4).permute(0, 2, 1, 3).reshape(-1, 4, 32, 4).transpose(1, 2).reshape(-1, 32, 16).flatten()


def make(fmt, m, n, k, dev, g, zeros=False):
    """A callable doing one (m x k) @ (k x n) matmul in format fmt, and the bytes of its second operand (the weight)."""
    torch.backends.cuda.matmul.allow_tf32 = fmt == "tf32"
    torch.backends.cuda.matmul.allow_fp16_accumulation = fmt == "fp16acc16"
    S, Z = F.ScalingType, F.SwizzleType

    def rn(r, c):
        return torch.zeros(r, c, device=dev) if zeros else torch.randn(r, c, device=dev, generator=g)

    if fmt in ("fp32", "tf32", "bf16", "fp16", "fp16acc16"):
        dt = {"fp32": torch.float32, "tf32": torch.float32, "bf16": torch.bfloat16, "fp16": torch.float16,
              "fp16acc16": torch.float16}[fmt]
        a, b = rn(m, k).to(dt), rn(k, n).to(dt)
        return (lambda: a @ b), b.numel() * b.element_size()
    if fmt == "fp8":
        a = rn(m, k).to(torch.float8_e4m3fn)
        b = rn(n, k).to(torch.float8_e4m3fn).t()  # column-major second operand, as _scaled_mm needs
        s = torch.tensor(1.0, device=dev)
        return (lambda: torch._scaled_mm(a, b, scale_a=s, scale_b=s, out_dtype=torch.bfloat16)), n * k
    if fmt == "mxfp8":
        a = rn(m, k).to(torch.float8_e4m3fn)
        b = rn(n, k).to(torch.float8_e4m3fn)
        one = torch.full((1,), 127, device=dev, dtype=torch.uint8).view(torch.float8_e8m0fnu)  # 2^(127-127) = 1
        sa = to_blocked(one.expand(m, k // 32).contiguous())
        sb = to_blocked(one.expand(n, k // 32).contiguous())
        return (lambda: F.scaled_mm(a, b.t(), sa, S.BlockWise1x32, sb, S.BlockWise1x32, Z.SWIZZLE_32_4_4, Z.SWIZZLE_32_4_4,
                                    output_dtype=torch.bfloat16)), n * k + n * k // 32
    if fmt in ("nvfp4", "mxfp4"):
        def fp4(r, c):  # two e2m1 values per byte; every one of the 16 codes is a finite number
            if zeros:
                return torch.zeros(r, c // 2, device=dev, dtype=torch.uint8).view(torch.float4_e2m1fn_x2)
            return torch.randint(0, 256, (r, c // 2), device=dev, dtype=torch.uint8, generator=g).view(torch.float4_e2m1fn_x2)
        a, b = fp4(m, k), fp4(n, k)
        if fmt == "nvfp4":
            blk, rec = 16, S.BlockWise1x16
            one = torch.ones(1, device=dev).to(torch.float8_e4m3fn)
        else:
            blk, rec = 32, S.BlockWise1x32
            one = torch.full((1,), 127, device=dev, dtype=torch.uint8).view(torch.float8_e8m0fnu)
        sa = to_blocked(one.expand(m, k // blk).contiguous())
        sb = to_blocked(one.expand(n, k // blk).contiguous())
        return (lambda: F.scaled_mm(a, b.t(), sa, rec, sb, rec, Z.SWIZZLE_32_4_4, Z.SWIZZLE_32_4_4,
                                    output_dtype=torch.bfloat16)), n * k // 2 + n * k // blk
    if fmt == "int8":
        if zeros:
            a = torch.zeros(m, k, device=dev, dtype=torch.int8)
            b = torch.zeros(n, k, device=dev, dtype=torch.int8).t()
        else:
            a = torch.randint(-8, 8, (m, k), device=dev, dtype=torch.int8, generator=g)
            b = torch.randint(-8, 8, (n, k), device=dev, dtype=torch.int8, generator=g).t()
        return (lambda: torch._int_mm(a, b)), n * k
    raise ValueError(fmt)


def kernels(fn):
    fn(); W.sync()
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        fn(); W.sync()
    return [e.name for e in pr.events() if e.device_type.name == "CUDA"]


def sustained(fn, flops, tel, secs=6.0, drop=2.0):
    """Run fn back to back for secs; report the last secs - drop seconds (the power reading lags about a second)."""
    iters = W.calibrate(fn, 0.1)
    t0 = time.time()
    chunks, e_start, t_start = [], None, None
    while time.time() - t0 < secs:
        s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        s.record()
        for _ in range(iters):
            fn()
        e.record(); e.synchronize()
        now = time.time()
        if now - t0 >= drop and e_start is None:
            e_start, t_start = W.energy_mj(tel.idx), now  # the window starts after this chunk
            continue
        if e_start is not None:
            chunks.append(s.elapsed_time(e) / 1e3)
    t_end = time.time()
    e_end = W.energy_mj(tel.idx)
    gpu_s = sum(chunks)
    calls = iters * len(chunks)
    w = tel.window(t_start, t_end)
    return {"seconds": t_end - t_start, "calls": calls, "tflops": flops * calls / gpu_s / 1e12,
            "sm_mhz_median": w.get("sm_mhz_median"), "power_w_median": w.get("power_w_median"),
            "temp_c_max": w.get("temp_c_max"), "throttle_reasons": w.get("reasons"), "sm_mhz_min": w.get("sm_mhz_min"), "sm_mhz_max": w.get("sm_mhz_max"),
            "power_w_energy_counter_unpolled": (e_end - e_start) / 1e3 / (t_end - t_start),
            "n_samples": w.get("n_samples")}


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    g = torch.Generator(device=dev).manual_seed(0)
    W.spin_up()
    out = {"what": "lesson 5: the 8192 matmul in every format (rate, sustained power, zeros), and a decode-like call in four formats",
           "peak_dense_at_2407_mhz": PEAK, "peak_full_rate_fp8": PEAK_FULL}
    fmts = ["fp32", "tf32", "bf16", "fp16", "fp16acc16", "fp8", "mxfp8", "nvfp4", "int8"]
    rate, sus, zer, refused = {}, {}, {}, {}
    with W.Telemetry() as tel:
        # 1 and 2: rate (world protocol) then sustained, per format
        for f in fmts:
            fn, _ = make(f, N, N, N, dev, g)
            r = W.measure(fn, flops=2 * N ** 3, telemetry=tel, variant=f)
            r["kernels"] = kernels(fn)
            clk = r["telemetry"]["sm_mhz_median"]
            r["peak_at_clock"] = PEAK[f] * clk / BOOST
            r["fraction_of_peak_at_clock"] = r["tflops_median"] / r["peak_at_clock"]
            r["multiply_adds_per_sm_per_clock"] = r["tflops_median"] * 1e12 / 2 / SMS / (clk * 1e6)
            rate[f] = r
            s = sustained(fn, 2 * N ** 3, tel)
            s["multiply_adds_per_sm_per_clock"] = s["tflops"] * 1e12 / 2 / SMS / (s["sm_mhz_median"] * 1e6)
            s["pj_per_flop"] = s["power_w_median"] / (s["tflops"] * 1e12) * 1e12
            sus[f] = s
            W.log(f"{f:10s} rate {r['tflops_median']:7.1f} TFLOP/s at {clk:.0f} MHz ({r['multiply_adds_per_sm_per_clock']:.0f} MA/SM/clk)"
                  f" | sustained {s['tflops']:7.1f} at {s['sm_mhz_median']:.0f} MHz {s['power_w_median']:.0f} W"
                  f" (counter {s['power_w_energy_counter_unpolled']:.0f} W) {s['pj_per_flop']:.2f} pJ/FLOP; {r['kernels'][-1][:70]}")
            del fn
            torch.cuda.empty_cache()
        try:
            fn, _ = make("mxfp4", N, N, N, dev, g)
            fn(); W.sync()
            refused["mxfp4"] = "ran"
        except Exception as ex:  # torch 2.15 refuses MXFP4 on sm_120 (recorded, not hidden)
            refused["mxfp4"] = f"{type(ex).__name__}: {ex}"[:300]
        W.log("mxfp4:", refused["mxfp4"])
        # 3: zeros against random, sustained
        for f in ["bf16", "fp16acc16", "fp8", "nvfp4"]:
            fn, _ = make(f, N, N, N, dev, g, zeros=True)
            s = sustained(fn, 2 * N ** 3, tel)
            s["multiply_adds_per_sm_per_clock"] = s["tflops"] * 1e12 / 2 / SMS / (s["sm_mhz_median"] * 1e6)
            zer[f] = s
            W.log(f"zeros {f:10s} {s['tflops']:7.1f} at {s['sm_mhz_median']:.0f} MHz {s['power_w_median']:.0f} W, "
                  f"{s['multiply_adds_per_sm_per_clock']:.0f} MA/SM/clk (random: {sus[f]['multiply_adds_per_sm_per_clock']:.0f})")
            del fn
            torch.cuda.empty_cache()
        dec = {"note": "superseded by runs/l5_decode.json: in this first version each call reused one 8192 x 8192 weight, which "
                       "fits in the 96 MiB L2 for fp8, NVFP4 and int8, so those calls read the L2, not DRAM"}
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cuda.matmul.allow_fp16_accumulation = False
    out.update({"rate": rate, "sustained": sus, "zeros": zer, "refused": refused, "decode_like": dec})
    env = W.environment()
    s = json.dumps(W._clean({"environment": env, **out}), indent=1)
    assert len(s) < 1_000_000
    with open(OUT, "w") as fh:
        fh.write(s + "\n")
    print("wrote", OUT, len(s), "bytes")


def decode():
    """Part 4 (rerun): R rows times an 8192 x 8192 weight, cycling through 8 different weights so the working set
    (8 x the weight's bytes, at least 288 MiB) is far larger than the 96 MiB L2 and every call reads its weight from DRAM."""
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    g = torch.Generator(device=dev).manual_seed(0)
    W.spin_up()
    res = {"what": "decode-like calls: rows x (8192 x 8192) weight, 8 weights used in turn (working set >> 96 MiB L2), so each call "
                   "reads one weight from DRAM; time per call, weight bytes per call, GB/s", "rows": {}}
    with W.Telemetry() as tel:
        for rows in (16, 32):
            for f in ["bf16", "fp8", "nvfp4", "int8"]:
                if f == "int8" and rows <= 16:
                    continue  # torch._int_mm needs more than 16 rows
                try:
                    calls = [make(f, rows, N, N, dev, g) for _ in range(8)]
                    wbytes = calls[0][1]
                    fns = [c[0] for c in calls]
                    state = {"i": 0}

                    def fn():
                        state["i"] = (state["i"] + 1) % 8
                        return fns[state["i"]]()
                    r = W.measure(fn, flops=2 * rows * N * N, nbytes=wbytes, telemetry=tel, variant=f, rows=rows)
                    r["kernels"] = kernels(fns[0])
                    res["rows"][f"{f}_{rows}"] = r
                    W.log(f"decode-like {f:6s} {rows} rows: {r['us_median']:.1f} us, weight {wbytes/2**20:.1f} MiB, "
                          f"{r['gbps_median']:.0f} GB/s, {r['telemetry']['sm_mhz_median']:.0f} MHz; {r['kernels'][-1][:60]}")
                    del calls, fns
                except Exception as ex:
                    res["rows"][f"{f}_{rows}"] = {"error": f"{type(ex).__name__}: {ex}"[:300]}
                    W.log("decode-like", f, rows, "failed:", ex)
                torch.cuda.empty_cache()
    p = os.path.abspath(os.path.join(HERE, "../runs/l5_decode.json"))
    s = json.dumps(W._clean({"environment": W.environment(), **res}), indent=1)
    with open(p, "w") as fh:
        fh.write(s + "\n")
    print("wrote", p, len(s), "bytes")


def zeros_all():
    """Part 3 for every format (`m_formats.py zeros`, runs/l5_zeros.json): all-zero inputs draw less power, so where the run
    stays under the 600 W limit the clock is not held by it, and the rate per clock is the kernel's own."""
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    g = torch.Generator(device=dev).manual_seed(0)
    W.spin_up()
    res = {"what": "the 8192 matmul on all-zero inputs, 6 s back to back per format; clock, power reading and rate per clock over the last 4 s",
           "zeros": {}}
    with W.Telemetry() as tel:
        for f in ["fp32", "tf32", "bf16", "fp16", "fp16acc16", "fp8", "mxfp8", "nvfp4", "int8"]:
            fn, _ = make(f, N, N, N, dev, g, zeros=True)
            s = sustained(fn, 2 * N ** 3, tel)
            s["multiply_adds_per_sm_per_clock"] = s["tflops"] * 1e12 / 2 / SMS / (s["sm_mhz_median"] * 1e6)
            res["zeros"][f] = s
            W.log(f"zeros {f:10s} {s['tflops']:7.1f} at {s['sm_mhz_median']:.0f} MHz {s['power_w_median']:.0f} W "
                  f"{s['throttle_reasons']}: {s['multiply_adds_per_sm_per_clock']:.0f} MA/SM/clk")
            del fn
            torch.cuda.empty_cache()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cuda.matmul.allow_fp16_accumulation = False
    p = os.path.abspath(os.path.join(HERE, "../runs/l5_zeros.json"))
    s = json.dumps(W._clean({"environment": W.environment(), **res}), indent=1)
    with open(p, "w") as fh:
        fh.write(s + "\n")
    print("wrote", p, len(s), "bytes")


if __name__ == "__main__":
    {"decode": decode, "zeros": zeros_all}.get((sys.argv[1:] or ["all"])[0], main)()
