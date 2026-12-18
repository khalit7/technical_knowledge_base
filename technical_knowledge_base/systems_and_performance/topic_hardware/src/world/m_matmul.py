"""m_matmul.py: (a) achieved matmul throughput by number format and size, against the datasheet peak scaled to the clock.

  sh gpu.sh hw-world $P m_matmul.py            # about 2 minutes on GPU 0
Writes runs/matmul.json:
  rows: one per (format, size) for square n x n x n, torch/cuBLAS, FLOPs counted as 2 n^3 (one multiply and one add per
        multiply-add); seconds per call over 5 repeats, TFLOP/s from the median, SM clock and power during the repeats, and
        the datasheet dense peak for that format scaled from its 2,407 MHz boost clock to the measured median clock.
  fine: bf16 at sizes 3840 to 4352 in steps of 16, plus 4095, 4097, 4099, 4101, 4105, 4113: sizes that are not a multiple
        of 8 elements lose the aligned fast kernels; sizes just above a tile multiple pay for a mostly empty extra tile.
Formats: fp32 (CUDA cores, TF32 off), tf32, bf16 and fp16 (FP32 accumulate, torch's default), fp16 with FP16 accumulate
(torch.backends.cuda.matmul.allow_fp16_accumulation), fp8 e4m3 (torch._scaled_mm, bf16 output), int8 (torch._int_mm).
Inputs are random normal (int8: uniform in [-8, 8)); data affects power, not the FLOP count.
"""
import torch

import bench as W

BOOST_MHZ = 2407
# dense peaks of the RTX 5090 at the 2,407 MHz boost clock (whitepaper Appendix A, Table 3); TFLOP/s (TOPS for int8)
PEAK = {"fp32": 104.8, "tf32": 104.8, "bf16": 209.5, "fp16": 209.5, "fp16acc16": 419.0, "fp8": 419.0, "int8": 838.0}
PEAK_NOTE = {"fp32": "Peak FP32 TFLOPS (non-Tensor)", "tf32": "Peak TF32 Tensor TFLOPS (dense)",
             "bf16": "Peak BF16 Tensor TFLOPS with FP32 Accumulate (dense)", "fp16": "Peak FP16 Tensor TFLOPS with FP32 Accumulate (dense)",
             "fp16acc16": "Peak FP16 Tensor TFLOPS with FP16 Accumulate (dense)",
             "fp8": "Peak FP8 Tensor TFLOPS with FP32 Accumulate (dense); 838 with FP16 Accumulate",
             "int8": "Peak INT8 Tensor TOPS (dense)"}
SIZES = [256, 512, 1024, 2048, 4096, 8192]


def make(fmt, n, dev):
    torch.backends.cuda.matmul.allow_tf32 = fmt == "tf32"
    torch.backends.cuda.matmul.allow_fp16_accumulation = fmt == "fp16acc16"
    g = torch.Generator(device=dev).manual_seed(0)
    if fmt in ("fp32", "tf32"):
        a, b = torch.randn(n, n, device=dev, generator=g), torch.randn(n, n, device=dev, generator=g)
        return lambda: a @ b
    if fmt in ("bf16", "fp16", "fp16acc16"):
        dt = torch.bfloat16 if fmt == "bf16" else torch.float16
        a, b = torch.randn(n, n, device=dev, dtype=dt, generator=g), torch.randn(n, n, device=dev, dtype=dt, generator=g)
        return lambda: a @ b
    if fmt == "fp8":
        a = torch.randn(n, n, device=dev, generator=g).to(torch.float8_e4m3fn)
        b = torch.randn(n, n, device=dev, generator=g).to(torch.float8_e4m3fn).t()  # column-major second operand, as _scaled_mm needs
        s = torch.tensor(1.0, device=dev)
        return lambda: torch._scaled_mm(a, b, scale_a=s, scale_b=s, out_dtype=torch.bfloat16)
    if fmt == "int8":
        a = torch.randint(-8, 8, (n, n), device=dev, dtype=torch.int8, generator=g)
        b = torch.randint(-8, 8, (n, n), device=dev, dtype=torch.int8, generator=g).t()
        return lambda: torch._int_mm(a, b)
    raise ValueError(fmt)


def row(fmt, n, dev, tel):
    f = make(fmt, n, dev)
    r = W.measure(f, flops=2 * n ** 3, telemetry=tel, format=fmt, n=n)
    clk = r["telemetry"]["sm_mhz_median"]
    r["peak_at_boost"] = PEAK[fmt]
    r["peak_at_clock"] = PEAK[fmt] * clk / BOOST_MHZ
    r["fraction_of_peak_at_clock"] = r["tflops_median"] / r["peak_at_clock"]
    W.log(f"{fmt:9s} {n:5d} {r['tflops_median']:7.1f} TFLOP/s (spread {r['s_per_call']['spread']*100:.1f}%) "
          f"{clk:.0f} MHz {r['telemetry']['power_w_median']:.0f} W  peak at clock {r['peak_at_clock']:.0f}")
    del f
    torch.cuda.empty_cache()
    return r


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready()
    W.log(msg)
    if not ok:
        raise SystemExit("GPU busy: " + msg)
    W.spin_up()
    rows, fine = [], []
    with W.Telemetry() as tel:
        for fmt in ["fp32", "tf32", "bf16", "fp16", "fp16acc16", "fp8", "int8"]:
            for n in SIZES:
                rows.append(row(fmt, n, dev, tel))
        for n in sorted(set(range(3840, 4352 + 1, 16)) | {4095, 4097, 4099, 4101, 4105, 4113}):
            fine.append(row("bf16", n, dev, tel))
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cuda.matmul.allow_fp16_accumulation = False
    W.save("matmul", {"what": "square matmul throughput by format and size (torch/cuBLAS), FLOPs = 2 n^3",
                      "boost_mhz": BOOST_MHZ, "peaks_dense_at_boost": PEAK, "peak_source": PEAK_NOTE, "rows": rows, "fine": fine})


if __name__ == "__main__":
    main()
