"""m_fp8.py: the fp8 puzzle. The probe measured fp8 matmuls at 648 TFLOP/s, above the whitepaper's dense 419 TFLOP/s for
"FP8 with FP32 accumulate" at 2,407 MHz (about 435 at 2.5 GHz). Which accumulator does torch._scaled_mm use here, and at
which rate does the tensor core run?

  sh gpu.sh hw-world $P m_fp8.py               # about 1 minute on GPU 0
Writes runs/fp8.json with three kinds of evidence:
  1. kernels: the cuBLAS kernel each matmul variant launches (torch profiler), whose name states the accumulator type;
  2. numerics: (a) range: 448 x 448 products (e4m3's largest value) summed over K=64 give 12,845,056, far above FP16's largest
     finite value 65,504, so an FP16 accumulator would return inf; (b) precision: the relative error of each variant on random
     inputs with K=8192 against a float64 reference of the same (exactly representable) values, next to a known FP32-accumulate
     path (fp32 matmul, TF32 off) and a known FP16-accumulate path (fp16 matmul with allow_fp16_accumulation);
  3. rates per clock: TFLOP/s at n=8192 divided by the SM clock measured during the repeats, against the datasheet's rate per
     clock for each accumulator (peak / 2,407 MHz), and the power drawn (the 600 W cap decides the clock).
"""
import torch
from torch.profiler import ProfilerActivity, profile

import bench as W

BOOST = 2407
N = 8192


def kernels(fn):
    fn(); W.sync()
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        fn(); W.sync()
    ks = [e for e in pr.events() if e.device_type.name == "CUDA"]
    return [{"name": e.name, "us": e.device_time} for e in ks]


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    W.spin_up()
    g = torch.Generator(device=dev).manual_seed(0)
    s1 = torch.tensor(1.0, device=dev)
    out = {"what": "fp8 matmul: which accumulator torch._scaled_mm uses on the RTX 5090 (sm_120), and at what rate"}

    # ---- variants at n = 8192
    a32 = torch.randn(N, N, device=dev, generator=g)
    b32 = torch.randn(N, N, device=dev, generator=g)
    a8, b8 = a32.to(torch.float8_e4m3fn), b32.to(torch.float8_e4m3fn).t().contiguous().t()
    abf, bbf = a32.bfloat16(), b32.bfloat16()
    a16, b16 = a32.half(), b32.half()

    def fp16acc(x, y):
        torch.backends.cuda.matmul.allow_fp16_accumulation = True
        try:
            return x @ y
        finally:
            torch.backends.cuda.matmul.allow_fp16_accumulation = False

    variants = {
        "bf16": lambda: abf @ bbf,
        "fp16": lambda: a16 @ b16,
        "fp16_fp16acc": lambda: fp16acc(a16, b16),
        "fp8_out_bf16": lambda: torch._scaled_mm(a8, b8, scale_a=s1, scale_b=s1, out_dtype=torch.bfloat16),
        "fp8_out_bf16_fastacc": lambda: torch._scaled_mm(a8, b8, scale_a=s1, scale_b=s1, out_dtype=torch.bfloat16, use_fast_accum=True),
        "fp8_out_fp32": lambda: torch._scaled_mm(a8, b8, scale_a=s1, scale_b=s1, out_dtype=torch.float32),
    }
    rate_per_mhz = {"fp32_accumulate": 209.5 / BOOST, "fp16_accumulate_fp16": 419.0 / BOOST,
                    "fp8_fp32_accumulate": 419.0 / BOOST, "fp8_fp16_accumulate": 838.0 / BOOST}
    rows = {}
    with W.Telemetry() as tel:
        for name, fn in variants.items():
            r = W.measure(fn, flops=2 * N ** 3, telemetry=tel, variant=name)
            r["kernels"] = kernels(fn)
            clk = r["telemetry"]["sm_mhz_median"]
            r["tflops_per_ghz"] = r["tflops_median"] / (clk / 1000)
            rows[name] = r
            W.log(f"{name:22s} {r['tflops_median']:6.1f} TFLOP/s at {clk:.0f} MHz {r['telemetry']['power_w_median']:.0f} W "
                  f"-> {r['tflops_per_ghz']:.1f} TFLOP/s per GHz; kernel {r['kernels'][-1]['name'][:90]}")
    out["variants"] = rows
    out["datasheet_tflops_per_ghz"] = {k: v * 1000 for k, v in rate_per_mhz.items()}

    # ---- numerics (a): range of the accumulator
    k = 64
    big8 = torch.full((128, k), 448.0, device=dev).to(torch.float8_e4m3fn)
    bigB = torch.full((128, k), 448.0, device=dev).to(torch.float8_e4m3fn).t()
    rng = {}
    for od in (torch.float32, torch.bfloat16):
        y = torch._scaled_mm(big8, bigB, scale_a=s1, scale_b=s1, out_dtype=od)
        rng[str(od).split(".")[-1]] = float(y[0, 0])
    big16 = torch.full((128, k), 448.0, device=dev, dtype=torch.float16)
    y16 = fp16acc(big16, big16.t().contiguous())
    y16_32 = big16 @ big16.t().contiguous()
    out["range_test"] = {"products": "448 x 448 = 200,704 each, K = 64", "exact": 448.0 * 448.0 * k, "fp16_max": 65504.0,
                         "fp8_scaled_mm": rng, "fp16_with_fp16_accumulate": float(y16[0, 0]), "fp16_with_fp32_accumulate": float(y16_32[0, 0])}
    W.log("range test:", out["range_test"])

    # ---- numerics (b): precision on random inputs, K = 8192, a 256 x 256 output block checked against float64
    m = 256
    x8 = torch.randn(m, N, device=dev, generator=g).to(torch.float8_e4m3fn)
    w8 = torch.randn(m, N, device=dev, generator=g).to(torch.float8_e4m3fn)
    ref = x8.double() @ w8.double().t()
    scale = (x8.double().abs() @ w8.double().abs().t())  # sum of |products|: the natural size of rounding error
    def err(y):
        e = (y.double() - ref).abs() / scale
        return {"median": float(e.median()), "mean": float(e.mean()), "max": float(e.max()), "exact_fraction": float((e == 0).double().mean())}
    prec = {
        "fp8_scaled_mm_out_fp32": err(torch._scaled_mm(x8, w8.t(), scale_a=s1, scale_b=s1, out_dtype=torch.float32)),
        "fp8_scaled_mm_out_fp32_fastacc": err(torch._scaled_mm(x8, w8.t(), scale_a=s1, scale_b=s1, out_dtype=torch.float32, use_fast_accum=True)),
        "fp32_matmul_fp32_accumulate": err(x8.float() @ w8.float().t()),
        "fp16_matmul_fp32_accumulate_out_fp16": err(x8.half() @ w8.half().t()),
        "fp16_matmul_fp16_accumulate_out_fp16": err(fp16acc(x8.half(), w8.half().t())),
    }
    out["precision_test"] = {"what": "over a 256 x 256 block: |result - float64| / sum|products| (median, mean, max) and the fraction exactly equal, K = 8192, inputs fp8 e4m3 values",
                             "errors": prec}
    W.log("precision:", prec)

    # ---- numerics (c): mantissa width of the accumulator. Row i holds two nonzero products: 2^16 (256 x 256) and 2^-i;
    # an accumulator keeps 2^16 + 2^-i exactly only if it has at least 16 + i fraction bits (FP32 has 23, so i <= 7).
    kk = 32
    rows_i = list(range(0, 16))  # 16 rows: _scaled_mm needs dimensions divisible by 16
    xa = torch.zeros(len(rows_i), kk, device=dev)
    wb = torch.zeros(len(rows_i), kk, device=dev)
    for r_, i in enumerate(rows_i):
        xa[r_, 0], wb[r_, 0] = 256.0, 256.0
        xa[r_, 1], wb[r_, 1] = 2.0 ** -(i // 2), 2.0 ** -(i - i // 2)
    x8m, w8m = xa.to(torch.float8_e4m3fn), wb.to(torch.float8_e4m3fn)
    assert torch.equal(x8m.float(), xa) and torch.equal(w8m.float(), wb)
    y8 = torch.diagonal(torch._scaled_mm(x8m, w8m.t(), scale_a=s1, scale_b=s1, out_dtype=torch.float32))
    y32 = torch.diagonal(xa @ wb.t())
    kept8 = [i for r_, i in enumerate(rows_i) if float(y8[r_]) == 65536.0 + 2.0 ** -i]
    kept32 = [i for r_, i in enumerate(rows_i) if float(y32[r_]) == 65536.0 + 2.0 ** -i]
    out["mantissa_test"] = {"what": "2^16 + 2^-i computed by the matmul (two nonzero products in K=32); which i survive",
                            "fp8_scaled_mm_out_fp32_kept_i": kept8, "fp32_matmul_kept_i": kept32,
                            "fp8_fraction_bits_at_least": 16 + max(kept8) if kept8 else None,
                            "fp32_fraction_bits": 23}
    W.log("mantissa:", out["mantissa_test"])

    # ---- the verdict, computed from the numbers above
    v = rows["fp8_out_bf16"]
    clk = v["telemetry"]["sm_mhz_median"]
    out["verdict"] = {
        "fp8_tflops": v["tflops_median"], "sm_mhz": clk, "power_w": v["telemetry"]["power_w_median"],
        "fp32acc_peak_at_this_clock": 419.0 * clk / BOOST, "fp16acc_peak_at_this_clock": 838.0 * clk / BOOST,
        "fraction_of_fp32acc_peak": v["tflops_median"] / (419.0 * clk / BOOST),
        "fraction_of_fp16acc_peak": v["tflops_median"] / (838.0 * clk / BOOST),
        "accumulator_holds_fp32_range": rng["float32"] == 448.0 * 448.0 * k,
    }
    W.log("verdict:", out["verdict"])
    W.save("fp8", out)


if __name__ == "__main__":
    main()
