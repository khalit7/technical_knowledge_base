"""m_l3.py: lesson 3's own runs on the bench (GPU 0, RTX 5090), on top of the world's memory run (../../../src/world/m_memory.py).

  cd src/bench && sh ../../../src/world/gpu.sh hw-l3 $P m_l3.py [gran|l1|power ...]   # about 2 minutes in all

Uses the world's measurement library (bench.py: lock check, NVML telemetry, warm-up, 5 repeats timed with CUDA events,
median and spread, clock and power over the timed window); writes ../runs/l3_<mode>.json (small JSON).

  gran   DRAM access granularity: a Triton kernel reads blocks of 4 B to 4 KiB from random places in a 4 GiB fp32 buffer
         (40 times the 96 MiB L2), the places drawn by a hash in the kernel (no index array to read), loads marked .cg;
         about 128 MiB of useful data per call, each call at fresh places (a seed moves on every call, so a call cannot find
         the previous call's blocks in the L2). The same kernel with consecutive blocks is the sequential reference.
         Reported: useful bytes per second (only the bytes asked for).
  l1     read bandwidth against the working set of each SM, 32 KiB to 1 MiB per SM: 8 programs of 4 warps per SM (one
         resident wave, 1,360 programs), each re-reading its own chunk 2 KiB at a time, rotating so no load can be hoisted out of the loop (a first try with
         one-step chunks let the compiler keep them in registers: 150 TB/s, not a memory),
         with the default (L1-caching) loads. Small chunks stay in each SM's L1; large ones spill to the L2.
  power  board power while streaming from each level for 8 s (median power reading over the last 4 s, which the 1 s lag of
         the reading cannot reach back past): DRAM (x.sum() over 4 GiB), L2 (the world's .cg read of a 64 MiB buffer),
         L1 (the l1 kernel at 32 KiB per SM), and the 8192 bf16 matmul for comparison; plus 3 s idle first. The energy
         counter is read only at each run's two ends.
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, WORLD)
import bench as W  # noqa: E402

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))  # this page's runs, not the world's

import torch  # noqa: E402
import triton  # noqa: E402
import triton.language as tl  # noqa: E402

SMS = 170
GRID = SMS * 8          # one resident wave: 8 programs of 4 warps per SM
ELEMS = 2 ** 30         # 4 GiB of fp32 for the DRAM runs


@triton.jit
def gran_k(x, out, mask, iters, seed, RANDOM: tl.constexpr, NB: tl.constexpr, BE: tl.constexpr):
    """Each program reads NB blocks of BE fp32 numbers per iteration; block g's row is hash(g) (RANDOM) or g. `seed` moves
    every call to fresh blocks, so a call does not find the previous call's blocks still in the L2."""
    pid = tl.program_id(0)
    acc = tl.zeros([NB, BE], dtype=tl.float32)
    base = seed + pid.to(tl.int64) * iters * NB
    for it in range(iters):
        g = base + it * NB + tl.arange(0, NB).to(tl.int64)
        if RANDOM:
            h = (g * 2654435761) & 0xFFFFFFFF
            h = h ^ (h >> 15)
            h = (h * 2246822519) & 0xFFFFFFFF
            h = h ^ (h >> 13)
            row = h & mask
        else:
            row = g & mask
        offs = row[:, None] * BE + tl.arange(0, BE)[None, :]
        acc += tl.load(x + offs, cache_modifier=".cg")
    tl.store(out + pid, tl.sum(acc))


@triton.jit
def l1_k(x, out, passes, CH: tl.constexpr, B: tl.constexpr):
    """Program pid re-reads its own chunk x[pid*CH : (pid+1)*CH], B numbers at a time, rotating through the chunk."""
    pid = tl.program_id(0)
    acc = tl.zeros([B], dtype=tl.float32)
    base = pid.to(tl.int64) * CH
    for p in range(passes):
        off = (p * B) % CH
        acc += tl.load(x + base + off + tl.arange(0, B))
    tl.store(out + pid * B + tl.arange(0, B), acc)


@triton.jit
def read_k(x, out, nblk, passes, G: tl.constexpr, B: tl.constexpr):
    """The world's sweep kernel (m_memory.py), for the L2 power run."""
    pid = tl.program_id(0)
    acc = tl.zeros([B], dtype=tl.float32)
    for p in range(passes):
        for b in range(pid, nblk, G):
            acc += tl.load(x + b * B + tl.arange(0, B), cache_modifier=".cg")
    tl.store(out + pid * B + tl.arange(0, B), acc)


GRAN_BYTES = [4, 8, 16, 32, 64, 128, 256, 1024, 4096]
L1_KIB_PER_SM = [32, 48, 64, 80, 96, 112, 128, 160, 192, 256, 512, 1024]


def gran(dev, tel):
    g = torch.Generator(device=dev).manual_seed(0)
    x = torch.rand(ELEMS, device=dev, generator=g)
    out = torch.empty(GRID, device=dev)
    rows = []
    for nbytes in GRAN_BYTES:
        be = nbytes // 4
        nb = max(1, 1024 // be)
        iters = 24
        useful = GRID * iters * nb * be * 4
        mask = ELEMS // be - 1
        per_call = GRID * iters * nb
        for random in (True, False):
            st = {"n": 0}

            def fn():
                st["n"] += 1
                gran_k[(GRID,)](x, out, mask, iters, st["n"] * per_call, RANDOM=random, NB=nb, BE=be, num_warps=4)
            r = W.measure(fn, nbytes=useful, telemetry=tel, target_s=0.25, block_bytes=nbytes,
                          order="random" if random else "sequential", blocks_per_iter=nb, iters_per_program=iters)
            rows.append(r)
            W.log(f"gran {nbytes:5d} B {'random' if random else 'seq   '} {r['gbps_median']:8.1f} GB/s useful")
    del x
    torch.cuda.empty_cache()
    return {"what": "useful read bandwidth for blocks of 4 B to 4 KiB, random places in 4 GiB, against consecutive blocks",
            "buffer_bytes": ELEMS * 4, "grid": GRID, "num_warps": 4, "cache_modifier": ".cg",
            "hash": "g*2654435761, xor >>15, *2246822519, xor >>13, mod 2^32, masked to the row count", "rows": rows}


def l1_run(x, out, kib):
    ch = kib * 1024 // 8 // 4  # numbers per program: 8 programs per SM
    b = 512                    # one 16-byte load per thread per step; ch is at least 2 b, so the address changes every pass
    assert ch % b == 0 and ch >= 2 * b
    passes = max(2, int(8 * 2 ** 30 // (GRID * b * 4)))
    fn = lambda: l1_k[(GRID,)](x, out, passes, CH=ch, B=b, num_warps=4)
    return fn, GRID * passes * b * 4, ch, b, passes


def l1(dev, tel):
    g = torch.Generator(device=dev).manual_seed(0)
    x = torch.rand(GRID * max(L1_KIB_PER_SM) * 1024 // 8 // 4, device=dev, generator=g)
    out = torch.empty(GRID * 1024, device=dev)
    rows = []
    for kib in L1_KIB_PER_SM:
        fn, nbytes, ch, b, passes = l1_run(x, out, kib)
        r = W.measure(fn, nbytes=nbytes, telemetry=tel, target_s=0.25, kib_per_sm=kib, total_mib=kib * SMS / 1024,
                      chunk_numbers=ch, load_numbers=b, passes=passes)
        rows.append(r)
        W.log(f"l1 {kib:5d} KiB per SM ({kib * SMS / 1024:7.1f} MiB in all) {r['gbps_median']:9.0f} GB/s")
    return {"what": "read bandwidth against working set per SM, default (L1-caching) loads, one resident wave",
            "grid": GRID, "programs_per_sm": 8, "num_warps": 4, "rows": rows}


def run_for(fn, seconds, bytes_per_call=None, flops_per_call=None, chunk=20):
    W.sync()
    t0 = time.time()
    e0 = W.energy_mj()
    calls = 0
    while time.time() - t0 < seconds:
        for _ in range(chunk):
            fn()
        W.sync()
        calls += chunk
    t1 = time.time()
    e1 = W.energy_mj()
    r = {"seconds": t1 - t0, "calls": calls, "joules": (e1 - e0) / 1e3, "t0": t0, "t1": t1}
    if bytes_per_call:
        r["gbps"] = bytes_per_call * calls / (t1 - t0) / 1e9
    if flops_per_call:
        r["tflops"] = flops_per_call * calls / (t1 - t0) / 1e12
    return r


def power(dev, tel):
    res = {"what": "board power while streaming from DRAM, L2 and L1, and during the 8192 bf16 matmul, 8 s each"}
    t = time.time()
    time.sleep(3)  # one idle window (not a polling loop)
    res["idle"] = tel.window(t, time.time())
    W.log("idle", res["idle"])
    g = torch.Generator(device=dev).manual_seed(0)
    runs = []

    x = torch.rand(ELEMS, device=dev, generator=g)
    runs.append(("dram", "x.sum() over 4 GiB", lambda: x.sum(), ELEMS * 4, None))

    n64 = 64 * 2 ** 20 // 4
    y = torch.rand(n64, device=dev, generator=g)
    o = torch.empty(GRID * 1024, device=dev)
    nblk = n64 // 1024
    runs.append(("l2", "the world's .cg read kernel over a 64 MiB buffer, one wave, 8 passes per call",
                 lambda: read_k[(GRID,)](y, o, nblk, 8, G=GRID, B=1024), 8 * n64 * 4, None))

    fn1, nb1, _, _, _ = l1_run(y, o, 32)
    runs.append(("l1", "the l1 kernel at 32 KiB per SM (5.3 MiB in all), default loads", fn1, nb1, None))

    a = torch.randn(8192, 8192, device=dev, dtype=torch.bfloat16, generator=g)
    bm = torch.randn(8192, 8192, device=dev, dtype=torch.bfloat16, generator=g)
    runs.append(("matmul", "8192 x 8192 x 8192 bf16 a @ b, random data", lambda: a @ bm, None, 2 * 8192 ** 3))

    out = []
    for name, what, fn, nbytes, flops in runs:
        for _ in range(3):
            fn()
        r = run_for(fn, 8.0, nbytes, flops, chunk=20 if name != "matmul" else 4)
        w = tel.window(r["t1"] - 4.0, r["t1"])
        row = {"level": name, "what": what, "seconds": r["seconds"], "calls": r["calls"],
               "gbps": r.get("gbps"), "tflops": r.get("tflops"),
               "avg_w_energy_counter": r["joules"] / r["seconds"], "last_4s": w, "trace": tel.trace(t0=r["t0"], every=5)}
        if nbytes:
            row["pj_per_byte_board"] = w["power_w_median"] / (r["gbps"] * 1e9) * 1e12
        if flops:
            row["pj_per_flop_board"] = w["power_w_median"] / (r["tflops"] * 1e12) * 1e12
        out.append(row)
        W.log(name, {k: row[k] for k in ("gbps", "tflops", "avg_w_energy_counter")}, w.get("power_w_median"), w.get("sm_mhz_median"))
    res["runs"] = out
    return res


def main():
    modes = sys.argv[1:] or ["gran", "l1", "power"]
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    W.spin_up()
    for m in modes:
        with W.Telemetry(period=0.02 if m != "power" else 0.05) as tel:
            res = {"gran": gran, "l1": l1, "power": power}[m](dev, tel)
        W.save("l3_" + m, res)
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
