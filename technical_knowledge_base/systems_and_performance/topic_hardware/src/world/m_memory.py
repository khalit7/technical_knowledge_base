"""m_memory.py: (c) the memory hierarchy measured three ways on GPU 0.

  sh gpu.sh hw-world $P m_memory.py            # about 3 minutes
Writes runs/memory.json:
  dram:   big-buffer bandwidth with torch: read only (x.sum(), bytes = buffer) and copy (b.copy_(a), bytes = read + write),
          at 1, 2 and 4 GiB; the datasheet says 1,792 GB/s (512-bit bus x 28 Gbit/s per pin / 8).
  sweep:  read bandwidth against working-set size, 1 MiB to 2 GiB: a Triton kernel reads the same buffer over and over
          (passes chosen so each call reads about 8 GiB), loads marked .cg (cache in L2, not L1), random data, exactly one
          wave of programs (170 SMs x 8 programs of 128 threads, all resident at once). Below 96 MiB the buffer lives in L2;
          above, every pass comes from DRAM: the cliff sits at the L2's size.
  chase:  latency of one dependent load (pointer chase: one thread follows a random cyclic chain, one 8-byte entry per
          32-byte sector), against working-set size 8 KiB to 1 GiB; L2 flushed (1 GiB written), one warm lap, then 200,000
          timed steps. Plateaus: L1 (up to 64 KiB), L2 (to 48 MiB), DRAM (from 112 MiB). Also given in SM clock cycles.
Controls the probe found necessary (keep them): without .cg the sweep measures L1 (47 TB/s "at 16 MiB"); with more
programs than fit at once the cliff moves to about 128 MiB (each wave touches only part of the buffer); a chase without
the flush and warm lap mixes cold misses into the L2 plateau.
"""
import torch
import triton
import triton.language as tl

import bench as W

BLK = 1024
GRID = 170 * 8  # one resident wave: 8 programs (4 warps each) per SM


@triton.jit
def read_k(x, out, nblk, passes, G: tl.constexpr, B: tl.constexpr):
    pid = tl.program_id(0)
    acc = tl.zeros([B], dtype=tl.float32)
    for p in range(passes):
        for b in range(pid, nblk, G):
            acc += tl.load(x + b * B + tl.arange(0, B), cache_modifier=".cg")
    tl.store(out + pid * B + tl.arange(0, B), acc)


@triton.jit
def chase_k(nxt, out, start, steps):
    i = tl.zeros([], dtype=tl.int64) + start
    for s in range(steps):
        i = tl.load(nxt + i).to(tl.int64)
    tl.store(out, i)


SWEEP_MIB = [1, 2, 4, 8, 12, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 128, 160, 192, 256, 512, 1024, 2048]
CHASE_KIB = [8, 16, 32, 64, 96, 128, 256, 1024, 8192, 32768, 49152, 65536, 81920, 98304, 114688, 131072, 196608, 262144, 1048576]


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    W.spin_up()
    res = {"what": "GPU 0 memory: DRAM bandwidth, read bandwidth against working set, dependent-load latency",
           "datasheet": {"dram_gbps": 1792, "l2_mib": 96, "bus_bits": 512, "gbps_per_pin": 28}}
    g = torch.Generator(device=dev).manual_seed(0)
    with W.Telemetry() as tel:
        dram = []
        for gib in (1, 2, 4):
            n = gib * 2 ** 30 // 4
            a = torch.rand(n, device=dev, generator=g); b = torch.empty_like(a)
            r = W.measure(lambda: a.sum(), nbytes=n * 4, telemetry=tel, kind="read (sum)", gib=gib)
            dram.append(r); W.log(f"read {gib} GiB {r['gbps_median']:.0f} GB/s")
            r = W.measure(lambda: b.copy_(a), nbytes=2 * n * 4, telemetry=tel, kind="copy (read + write)", gib=gib)
            dram.append(r); W.log(f"copy {gib} GiB {r['gbps_median']:.0f} GB/s")
            del a, b; torch.cuda.empty_cache()
        res["dram"] = dram

        out = torch.empty(GRID * BLK, device=dev)
        sweep = []
        for mib in SWEEP_MIB:
            n = mib * 2 ** 20 // 4
            nblk = max(1, n // BLK); n = nblk * BLK
            x = torch.rand(n, device=dev, generator=g)
            passes = max(1, min(4000, int(8 * 2 ** 30 // (n * 4))))
            r = W.measure(lambda: read_k[(GRID,)](x, out, nblk, passes, G=GRID, B=BLK), nbytes=passes * n * 4, telemetry=tel,
                          target_s=0.1, mib=mib, passes=passes)
            sweep.append(r); W.log(f"sweep {mib:5d} MiB {r['gbps_median']:7.0f} GB/s")
            del x; torch.cuda.empty_cache()
        res["sweep"] = sweep
        res["sweep_setup"] = {"grid": GRID, "block_elems": BLK, "cache_modifier": ".cg", "data": "uniform random fp32"}

        o1 = torch.zeros(1, dtype=torch.int64, device=dev)
        flush = torch.empty(2 ** 28, device=dev)
        chase, per = [], 32 // 8
        cg = torch.Generator().manual_seed(0)
        for kib in CHASE_KIB:
            m = kib * 1024 // 32
            perm = torch.randperm(m, generator=cg)
            nxt = torch.zeros(m * per, dtype=torch.int64)
            nxt[perm * per] = torch.roll(perm, -1) * per
            nxt = nxt.to(dev)
            steps = 200000
            st = {"start": 0}

            def fn():
                chase_k[(1,)](nxt, o1, st["start"], steps)
            rows = []
            for rep in range(W.REPEATS):
                flush.fill_(1.0); W.sync()
                chase_k[(1,)](nxt, o1, 0, min(m, 8_000_000)); W.sync()  # one warm lap
                st["start"] = int(o1.item())
                rows.append(W.measure(fn, iters=1, repeats=1, warm=0, telemetry=tel))
            ns = [x["s_per_call"]["median"] / steps * 1e9 for x in rows]
            clk = [x["telemetry"]["sm_mhz_median"] for x in rows]
            s = W.stats(ns)
            c = sorted(clk)[len(clk) // 2]
            chase.append({"kib": kib, "ns": s, "ns_median": s["median"], "sm_mhz_median": c,
                          "cycles_median": s["median"] * c / 1e3, "steps": steps})
            W.log(f"chase {kib:8d} KiB {s['median']:6.1f} ns ({s['median'] * c / 1e3:.0f} cycles at {c} MHz)")
            del nxt; torch.cuda.empty_cache()
        res["chase"] = chase
    W.save("memory", res)


if __name__ == "__main__":
    main()
