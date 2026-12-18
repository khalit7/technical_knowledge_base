"""fma_gpu.py: lesson 1's multiply-add ladder on the bench's GPU 0 (RTX 5090), the counterpart of fma_cpu.c.

  cd src/bench && sh ../../../src/world/gpu.sh hw-l1 $P fma_gpu.py        # about 1 minute; P = the world's venv python
Uses the world's measurement library (bench.py: lock check, NVML telemetry, warm-up, 5 repeats timed with CUDA events,
median and spread, the SM clock and power over the timed window). Writes ../runs/gpu_fma.json.

A Triton kernel in which every thread runs C independent chains of fp32 multiply-adds, x = x * a + b, R x 32 times each
(the inner 32 unrolled). ptxas compiles each step to one FFMA (counted in the compiled code below). Configurations:
  1 warp (32 threads, one block), C = 1, 2, 3, 4, 6, 8       one quadrant's scheduler: latency, then 32 lanes' throughput
  1 block of 4 warps, C = 8                                   one SM (its 4 quadrants, one warp each)
  170 blocks of 4 warps, C = 8                                the whole GPU: 21,760 lanes; once with 0.25 s repeats and
                                                              once sustained (2 s repeats, about 10 s) for the power reading
(Exploring, not kept: with one chain per warp, more warps per SM stalled at about 64 multiply-adds per clock per SM,
half the lanes, while 2 or more chains per warp reached 122 to 125; this run cannot say why. Lesson 2 owns warps.)
Multiply-adds per clock = multiply-adds per second / the median SM clock over the timed window.
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, WORLD)
import bench as W  # noqa: E402

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))  # this page's runs, not the world's

import torch  # noqa: E402
import triton  # noqa: E402
import triton.language as tl  # noqa: E402

UNROLL = 32


@triton.jit
def fma_chains(out, a, b, R, C: tl.constexpr, BLOCK: tl.constexpr, UNROLL: tl.constexpr):
    offs = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    x0 = offs.to(tl.float32) * 1e-7 + 1.0
    x1 = x0 + 0.1
    x2 = x0 + 0.2
    x3 = x0 + 0.3
    x4 = x0 + 0.4
    x5 = x0 + 0.5
    x6 = x0 + 0.6
    x7 = x0 + 0.7
    for r in range(R):
        for u in tl.static_range(UNROLL):
            x0 = x0 * a + b
            if C > 1:
                x1 = x1 * a + b
            if C > 2:
                x2 = x2 * a + b
            if C > 3:
                x3 = x3 * a + b
            if C > 4:
                x4 = x4 * a + b
            if C > 5:
                x5 = x5 * a + b
            if C > 6:
                x6 = x6 * a + b
            if C > 7:
                x7 = x7 * a + b
    s = x0
    if C > 1:
        s += x1
    if C > 2:
        s += x2
    if C > 3:
        s += x3
    if C > 4:
        s += x4
    if C > 5:
        s += x5
    if C > 6:
        s += x6
    if C > 7:
        s += x7
    tl.store(out + offs, s)


CONFIGS = [  # (label, blocks, warps per block, chains, seconds per timed repeat)
    ("1 warp, 1 chain", 1, 1, 1, 0.25), ("1 warp, 2 chains", 1, 1, 2, 0.25), ("1 warp, 3 chains", 1, 1, 3, 0.25),
    ("1 warp, 4 chains", 1, 1, 4, 0.25), ("1 warp, 6 chains", 1, 1, 6, 0.25), ("1 warp, 8 chains", 1, 1, 8, 0.25),
    ("1 SM: 4 warps, 8 chains", 1, 4, 8, 0.25),
    ("whole GPU: 170 blocks of 4 warps, 8 chains", 170, 4, 8, 0.25),
    ("whole GPU, sustained: 170 blocks of 4 warps, 8 chains", 170, 4, 8, 2.0),
]


def sass_counts(k):
    """FFMA instructions in the compiled kernel, and in the main loop (the block ending in its backward branch)."""
    binp = os.path.join(os.path.dirname(triton.__file__), "backends", "nvidia", "bin", "cuobjdump")
    with tempfile.TemporaryDirectory() as td:
        c = os.path.join(td, "k.cubin")
        open(c, "wb").write(k.asm["cubin"])
        sass = subprocess.run([binp, "-sass", c], capture_output=True, text=True).stdout
    lines = [l for l in sass.splitlines() if re.search(r"/\*[0-9a-f]{4}\*/", l)]
    return {"ffma_total": sum("FFMA" in l for l in lines), "instructions_total": len(lines),
            "sample": [l.strip() for l in lines if "FFMA" in l][:4]}


def main():
    W.require_lock()
    W.setup_torch()
    ok, msg = W.gpu_ready()
    if not ok:
        raise SystemExit("GPU busy: " + msg)
    R = 40000
    a, b = 0.999999, 1e-7
    rows, sass = [], {}
    with W.Telemetry() as tel:
        W.spin_up()
        for label, blocks, warps, C, secs in CONFIGS:
            BLOCK = 32 * warps
            out = torch.empty(blocks * BLOCK, device="cuda")
            fn = lambda: fma_chains[(blocks,)](out, a, b, R, C=C, BLOCK=BLOCK, UNROLL=UNROLL, num_warps=warps)
            k = fn()
            torch.cuda.synchronize()
            key = f"C{C}_w{warps}"
            if key not in sass:
                sass[key] = sass_counts(k)
            fmas = blocks * BLOCK * C * R * UNROLL
            r = W.measure(fn, flops=2 * fmas, telemetry=tel, target_s=secs, label=label, blocks=blocks, warps_per_block=warps, chains=C,
                          threads=blocks * BLOCK, fmas_per_call=fmas)
            t = r["telemetry"]
            clk = t["sm_mhz_median"]
            rate = fmas / r["s_per_call"]["median"]
            r["fmas_per_s"] = rate
            r["sm_mhz"] = clk
            r["fmas_per_clock"] = rate / (clk * 1e6)
            r["fmas_per_clock_per_thread"] = r["fmas_per_clock"] / (blocks * BLOCK)
            r["clocks_per_fma_per_chain"] = (blocks * BLOCK * C) / r["fmas_per_clock"]
            rows.append(r)
            W.log(f"{label:45s} {rate/1e9:9.1f} G multiply-adds/s at {clk} MHz = {r['fmas_per_clock']:8.1f} per clock "
                  f"({r['clocks_per_fma_per_chain']:.2f} clocks per step of a chain), {r['tflops_median']:.2f} TFLOP/s, "
                  f"power {t.get('power_w_median')} ({t.get('power_source')})")
    W.save("gpu_fma", {"what": "chains of fp32 multiply-adds (FFMA) on GPU 0, from one warp to the whole GPU; FLOPs = 2 x multiply-adds",
                       "R": R, "unroll": UNROLL, "a": a, "b": b, "rows": rows, "sass": sass})


if __name__ == "__main__":
    main()
