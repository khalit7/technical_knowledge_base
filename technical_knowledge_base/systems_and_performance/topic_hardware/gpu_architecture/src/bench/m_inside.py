"""m_inside.py: lesson 2's own runs on the bench (GPU 0, RTX 5090), on top of the world's (../../src/world/README.md).

  cd src/bench && sh ../../../src/world/gpu.sh hw-l2 $P m_inside.py [profile|waves|inflight]   # about 3 minutes in all

Writes ../runs/<name>.json (small JSON), using the world's measurement library (bench.py: lock check, NVML telemetry,
warm-up, 5 repeats timed with CUDA events, median and spread, clock and power over the timed window).

  profile   which cuBLAS kernel torch's a @ b runs for square bf16 sizes 256, 4095, 4096, 8192 and fp32 8192, with the
            launch shape the PyTorch profiler records (grid of thread blocks, threads per block, registers per thread,
            shared memory per block, blocks per SM, warps per SM); the tile size is read from the kernel's name.
  waves     a matmul kernel written in Triton with ONE fixed tile (128 x 128 output tile, 64-deep k slices, 8 warps per
            block), so every output tile is one block: (M x 4096) @ (4096 x 4096) for M = 128 to 4096 in steps of 128,
            i.e. 32 to 1,024 tiles over 170 SMs. Time per call should step up each time the tile count passes a multiple of
            the number of blocks the GPU runs at once (a "wave"). cuBLAS on the same shapes for comparison.
  sweep     (review round 3) the inflight run with U = 1 at 340 to 680 warps in steps of 34, plus 1,360: where the limit arrives
  inflight  a read kernel (sum of a 512 MiB fp32 buffer, far larger than the 96 MiB L2) launched with 1 to 8,160 warps,
            each thread issuing U = 1 or 4 independent 16-byte loads per source loop step; ptxas unrolls the loop 4 times,
            so a thread really keeps 4 or 16 loads in flight (counted in the cubin by sass_inflight.py): bandwidth against
            warps, to set beside Little's law (bytes in flight = bandwidth x latency).
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, WORLD)
import bench as W  # noqa: E402

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))  # this page's runs, not the world's

import torch  # noqa: E402
import triton  # noqa: E402
import triton.language as tl  # noqa: E402


# ------------------------------------------------------------------ profile: what cuBLAS launches
def profile(dev):
    from torch.profiler import profile as prof, ProfilerActivity
    import tempfile
    rows = []
    for fmt, n in [("bf16", 256), ("bf16", 4095), ("bf16", 4096), ("bf16", 8192), ("fp32", 8192)]:
        dt = torch.bfloat16 if fmt == "bf16" else torch.float32
        g = torch.Generator(device=dev).manual_seed(0)
        a = torch.randn(n, n, device=dev, dtype=dt, generator=g)
        b = torch.randn(n, n, device=dev, dtype=dt, generator=g)
        for _ in range(5):
            a @ b
        torch.cuda.synchronize()
        with prof(activities=[ProfilerActivity.CUDA]) as p:
            a @ b
            torch.cuda.synchronize()
        with tempfile.TemporaryDirectory() as td:
            f = os.path.join(td, "t.json")
            p.export_chrome_trace(f)
            ev = json.load(open(f))["traceEvents"]
        ks = [e for e in ev if e.get("cat") == "kernel"]
        for e in ks:
            a_ = e.get("args", {})
            rows.append({"format": fmt, "n": n, "kernel": e["name"], "us": e.get("dur"),
                         "grid": a_.get("grid"), "block": a_.get("block"),
                         "registers_per_thread": a_.get("registers per thread"),
                         "shared_memory_bytes": a_.get("shared memory"),
                         "blocks_per_sm": a_.get("blocks per SM"), "warps_per_sm": a_.get("warps per SM"),
                         "est_occupancy_pct": a_.get("est. achieved occupancy %")})
            W.log(fmt, n, e["name"][:90], a_.get("grid"), a_.get("block"), a_.get("registers per thread"), a_.get("shared memory"))
        del a, b
        torch.cuda.empty_cache()
    W.save("l2_profile", {"what": "cuBLAS kernels behind torch a @ b, with the launch shape recorded by the PyTorch profiler (Kineto)",
                          "rows": rows})


# ------------------------------------------------------------------ waves: one fixed tile, many tiles
@triton.jit
def mm_fixed(a, b, c, M, N, K, sam, sak, sbk, sbn, scm, scn,
             BM: tl.constexpr, BN: tl.constexpr, BK: tl.constexpr):
    pid = tl.program_id(0)
    npn = tl.cdiv(N, BN)
    pm = pid // npn
    pn = pid % npn
    rm = pm * BM + tl.arange(0, BM)
    rn = pn * BN + tl.arange(0, BN)
    rk = tl.arange(0, BK)
    pa = a + rm[:, None] * sam + rk[None, :] * sak
    pb = b + rk[:, None] * sbk + rn[None, :] * sbn
    acc = tl.zeros((BM, BN), dtype=tl.float32)
    for k in range(0, K, BK):
        acc += tl.dot(tl.load(pa), tl.load(pb))
        pa += BK * sak
        pb += BK * sbk
    tl.store(c + rm[:, None] * scm + rn[None, :] * scn, acc.to(tl.bfloat16))


def waves(dev):
    N = K = 4096
    BM, BN, BK, WARPS, STAGES = 128, 128, 64, 8, 3
    g = torch.Generator(device=dev).manual_seed(0)
    b = torch.randn(K, N, device=dev, dtype=torch.bfloat16, generator=g)
    a_full = torch.randn(4096, K, device=dev, dtype=torch.bfloat16, generator=g)
    c_full = torch.empty(4096, N, device=dev, dtype=torch.bfloat16)
    # correctness and the compiled kernel's resources
    a = a_full[:256]
    c = c_full[:256]
    k = mm_fixed[(256 // BM * N // BN,)](a, b, c, 256, N, K, a.stride(0), a.stride(1), b.stride(0), b.stride(1),
                                         c.stride(0), c.stride(1), BM=BM, BN=BN, BK=BK, num_warps=WARPS, num_stages=STAGES)
    torch.cuda.synchronize()
    err = (c.float() - (a.float() @ b.float())).abs().max().item()
    ref = (a.float() @ b.float()).abs().max().item()
    res = {"n_regs": getattr(k, "n_regs", None), "n_spills": getattr(k, "n_spills", None),
           "shared_bytes": getattr(getattr(k, "metadata", None), "shared", None), "max_abs_err": err, "max_abs_ref": ref}
    W.log("triton kernel", res)
    tel = W.Telemetry()
    rows = []
    with tel:
        W.spin_up()
        for M in range(128, 4096 + 1, 128):
            a = a_full[:M]
            c = c_full[:M]
            tiles = (M // BM) * (N // BN)
            fn = lambda: mm_fixed[(tiles,)](a, b, c, M, N, K, a.stride(0), a.stride(1), b.stride(0), b.stride(1),
                                           c.stride(0), c.stride(1), BM=BM, BN=BN, BK=BK, num_warps=WARPS, num_stages=STAGES)
            r = W.measure(fn, flops=2 * M * N * K, telemetry=tel, target_s=0.15, impl="triton_fixed_tile", M=M, tiles=tiles)
            fc = lambda: a @ b
            rc = W.measure(fc, flops=2 * M * N * K, telemetry=tel, target_s=0.15, impl="cublas", M=M, tiles=tiles)
            W.log(f"M {M} tiles {tiles}: triton {r['us_median']:.1f} us {r['tflops_median']:.1f} TF; cublas {rc['us_median']:.1f} us {rc['tflops_median']:.1f} TF; "
                  f"{r['telemetry']['sm_mhz_median']} MHz {r['telemetry']['power_w_median']} W")
            rows += [r, rc]
    W.save("l2_waves", {"what": "(M x 4096) @ (4096 x 4096) bf16: a Triton kernel with one fixed 128 x 128 x 64 tile (8 warps, 3 stages; "
                                "one block per output tile) against cuBLAS, M = 128 to 4096", "kernel": res,
                        "tile": {"BM": BM, "BN": BN, "BK": BK, "warps": WARPS, "stages": STAGES}, "rows": rows})


# ------------------------------------------------------------------ inflight: bandwidth against warps
@triton.jit
def read_sum(x, out, n_per_prog, U: tl.constexpr, V: tl.constexpr, THREADS: tl.constexpr):
    # each program (one block of THREADS threads) sums its own contiguous slice; each loop step every thread loads U
    # independent vectors of V fp32 (16 bytes when V = 4)
    pid = tl.program_id(0)
    base = x + pid.to(tl.int64) * n_per_prog
    STEP: tl.constexpr = THREADS * V
    offs = tl.arange(0, STEP)
    acc = tl.zeros((STEP,), dtype=tl.float32)
    for i in range(0, n_per_prog, STEP * U):
        for u in tl.static_range(U):
            acc += tl.load(base + i + u * STEP + offs, cache_modifier=".cg")
    tl.store(out + pid * STEP + offs, acc)


def inflight(dev, progs_list=None, us=(1, 4), name="l2_inflight"):
    n = 512 * 2**20 // 4  # 512 MiB of fp32
    x = torch.randn(n, device=dev)
    rows = []
    tel = W.Telemetry()
    WARPS = 1
    THREADS = 32 * WARPS
    V = 4
    progs_list = progs_list or [1, 2, 4, 8, 17, 34, 85, 170, 340, 680, 1360, 2720, 4080, 5440, 8160]
    with tel:
        W.spin_up()
        for U in us:
            for progs in progs_list:
                per = n // progs
                per -= per % (THREADS * V * U)
                out = torch.empty(progs * THREADS * V, device=dev)
                fn = lambda: read_sum[(progs,)](x, out, per, U=U, V=V, THREADS=THREADS, num_warps=WARPS, num_stages=1)
                fn()
                torch.cuda.synchronize()
                if progs in (1, 170):
                    got = out.double().sum().item()
                    want = x[: per * progs].double().sum().item()
                    W.log(f"check U {U} progs {progs}: {got:.3f} vs {want:.3f}")
                r = W.measure(fn, nbytes=per * progs * 4, telemetry=tel, target_s=0.15, U=U, warps=progs * WARPS,
                              bytes_in_flight_if_one_round=progs * THREADS * V * 4 * U)
                W.log(f"U {U} warps {progs * WARPS}: {r['gbps_median']:.1f} GB/s, {r['telemetry']['sm_mhz_median']} MHz {r['telemetry']['power_w_median']} W")
                rows.append(r)
    W.save(name, {"what": "read 512 MiB of fp32 (.cg loads) with 1 to 8,160 warps (one warp per block), each thread keeping U "
                                   "independent 16-byte loads per loop step; GB/s against warps", "rows": rows})


def sweep(dev):
    """Review round 3: where between 340 and 680 warps the read reaches its limit (U = 1, 4 loads per thread, 2 KiB per warp)."""
    inflight(dev, progs_list=[340, 374, 408, 442, 476, 510, 544, 578, 612, 646, 680, 1360], us=(1,), name="l2_inflight_sweep")


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready()
    W.log(msg)
    if not ok:
        sys.exit("GPU busy: " + msg)
    which = sys.argv[1:] or ["profile", "waves", "inflight"]
    for w in which:
        {"profile": profile, "waves": waves, "inflight": inflight, "sweep": sweep}[w](dev)


if __name__ == "__main__":
    main()
