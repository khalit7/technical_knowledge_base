"""m_roofline.py: (d) the roofline measured twice on GPU 0: arithmetic intensity (FLOPs per byte of DRAM traffic) against
achieved FLOP/s.

  sh gpu.sh hw-world $P m_roofline.py          # about 1 minute
Writes runs/roofline.json:
  tensor: bf16 tensor cores. One weight matrix of 8192 x 8192 (128 MiB, larger than the 96 MiB L2, so it streams from DRAM
          every call) times an input of M rows x 8192, for M = 1 to 8192. FLOPs 2 M K N; bytes 2 (M K + K N + M N) with
          K = N = 8192 (each matrix read or written once: the minimum traffic). M = 1 is one token of a decode step through a
          square layer; large M is prefill or a training batch.
  cuda:   fp32 CUDA cores, no tensor cores. A Triton kernel reads 256 MiB, does k dependent multiply-adds per element and
          writes 256 MiB: FLOPs 2 k per element, bytes 8 per element; k = 1 to 1024.
For each: the memory roof (the median bandwidth of the points left of the bend), the compute roof (the best FLOP/s), and the
ridge point (compute roof / memory roof, in FLOPs per byte).
"""
import torch
import triton
import triton.language as tl

import bench as W


@triton.jit
def fma_k(x, y, n, K: tl.constexpr, B: tl.constexpr):
    o = tl.program_id(0) * B + tl.arange(0, B)
    m = o < n
    a = tl.load(x + o, mask=m)
    for i in tl.static_range(K):
        a = a * 1.0000001 + 0.5
    tl.store(y + o, a, mask=m)


def roofs(points, ai_key="ai", f_key="tflops_median", b_key="gbps_median"):
    top = max(p[f_key] for p in points)
    low = [p[b_key] for p in points if p[f_key] < 0.5 * top]
    mem = sorted(low)[len(low) // 2] if low else None
    return {"compute_roof_tflops": top, "memory_roof_gbps": mem, "ridge_flop_per_byte": top * 1e12 / (mem * 1e9) if mem else None}


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    W.spin_up()
    g = torch.Generator(device=dev).manual_seed(0)
    res = {"what": "two rooflines on GPU 0: bf16 tensor cores (matmul with a growing number of input rows) and fp32 CUDA cores (k FMAs per element)"}
    with W.Telemetry() as tel:
        K = N = 8192
        Wt = torch.randn(K, N, device=dev, dtype=torch.bfloat16, generator=g)
        tens = []
        for m in (1, 2, 4, 8, 16, 32, 48, 64, 96, 128, 192, 256, 384, 512, 1024, 2048, 4096, 8192):
            X = torch.randn(m, K, device=dev, dtype=torch.bfloat16, generator=g)
            fl, by = 2 * m * K * N, 2 * (m * K + K * N + m * N)
            r = W.measure(lambda: X @ Wt, flops=fl, nbytes=by, telemetry=tel, m_rows=m, ai=fl / by)
            tens.append(r)
            W.log(f"tensor rows={m:5d} AI {fl / by:7.1f} {r['tflops_median']:6.1f} TFLOP/s {r['gbps_median']:6.0f} GB/s {r['us_median']:8.1f} us "
                  f"{r['telemetry']['sm_mhz_median']:.0f} MHz {r['telemetry']['power_w_median']:.0f} W")
            del X
        del Wt; torch.cuda.empty_cache()
        res["tensor"] = {"points": tens, "shape": "(rows x 8192) @ (8192 x 8192), bf16, cuBLAS", **roofs(tens)}

        n = 64 * 2 ** 20
        x = torch.rand(n, device=dev, generator=g); y = torch.empty_like(x)
        cuda = []
        for k in (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
            fl, by = 2 * k * n, 8 * n
            r = W.measure(lambda: fma_k[(triton.cdiv(n, 1024),)](x, y, n, K=k, B=1024), flops=fl, nbytes=by, telemetry=tel,
                          k_fma=k, ai=fl / by)
            cuda.append(r)
            W.log(f"cuda k={k:5d} AI {fl / by:7.2f} {r['tflops_median']:6.1f} TFLOP/s {r['gbps_median']:6.0f} GB/s "
                  f"{r['telemetry']['sm_mhz_median']:.0f} MHz {r['telemetry']['power_w_median']:.0f} W")
        res["cuda"] = {"points": cuda, "shape": "fp32, 256 MiB in and out, k dependent FMAs per element, Triton", **roofs(cuda)}
    W.log("tensor roofs", {k: v for k, v in res["tensor"].items() if k != "points"})
    W.log("cuda roofs", {k: v for k, v in res["cuda"].items() if k != "points"})
    W.save("roofline", res)


if __name__ == "__main__":
    main()
