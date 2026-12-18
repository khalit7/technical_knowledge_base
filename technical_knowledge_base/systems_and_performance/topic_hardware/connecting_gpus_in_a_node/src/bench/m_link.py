"""m_link.py: lesson 8's measurements of the wires in the bench (PCIe), one process, both GPUs.

  cd <this page>/src/bench
  CUDA_VISIBLE_DEVICES=0,1 sh ../../../src/world/gpu.sh hw-l8 $P m_link.py      # about 2 minutes
Writes ../runs/l8_link.json:
  link:        each GPU's PCIe generation and width as NVML reports them under load, the slot's maximum, peer access both ways;
  h2d, d2h:    GPU 0, host to GPU and back, 64 B to 1 GiB, pinned (page-locked) and pageable (ordinary) host memory,
               5 repeats timed with CUDA events (the course world's bench.measure);
  gpu1:        the same pinned copy on GPU 1 at 1 GiB (are the two links alike?);
  concurrent:  256 MiB copies started together on separate streams and timed by the wall clock with both GPUs synchronised:
               GPU 0 both directions at once (is the link full duplex?), both GPUs host to GPU at once, both GPUs both
               directions at once (four copies: what an exchange through host memory can get);
  p2p:         GPU 0 to GPU 1 copies, 64 KiB to 1 GiB (no peer-to-peer: the driver stages them through host memory);
  host_copy:   a 1 GiB copy inside host memory by the CPU (8 threads), for the host memory's own speed.
Clock and power of GPU 0 beside each timing (bench.Telemetry); timings rough.
"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
import torch
import bench as W

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))   # this page's runs, not the world's
MiB, GiB = 2 ** 20, 2 ** 30


def wall(fn, iters, repeats=W.REPEATS, warm=2):
    for _ in range(warm):
        fn()
    torch.cuda.synchronize(0); torch.cuda.synchronize(1)
    ts = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        for _ in range(iters):
            fn()
        torch.cuda.synchronize(0); torch.cuda.synchronize(1)
        ts.append((time.perf_counter() - t0) / iters)
    return W.stats(ts)


def main():
    W.require_lock()
    torch.set_num_threads(W.THREADS)
    assert torch.cuda.device_count() == 2, "needs CUDA_VISIBLE_DEVICES=0,1"
    N = W.nvml()
    for i in (0, 1):
        if N.nvmlDeviceGetComputeRunningProcesses(N.nvmlDeviceGetHandleByIndex(i)):
            raise SystemExit(f"GPU {i} busy")
    d0, d1 = torch.device("cuda:0"), torch.device("cuda:1")
    res = {"what": "lesson 8: PCIe copies host <-> GPU, concurrency, GPU 0 -> GPU 1 staged, host memory copy",
           "peer_access": {"0_to_1": torch.cuda.can_device_access_peer(0, 1), "1_to_0": torch.cuda.can_device_access_peer(1, 0)}}
    try:
        topo = subprocess.run(["nvidia-smi", "topo", "-m"], capture_output=True, text=True, timeout=20).stdout
        res["topo_m"] = [l.rstrip() for l in topo.splitlines() if l.strip()][:12]
    except Exception as e:
        res["topo_m"] = [f"failed: {e}"]

    hbig = torch.empty(GiB, dtype=torch.uint8, pin_memory=True); hbig.fill_(1)
    gbig = torch.empty(GiB, dtype=torch.uint8, device=d0)
    link = {}
    for i in (0, 1):
        x = torch.empty(256 * MiB, dtype=torch.uint8, device=torch.device(f"cuda:{i}"))
        for _ in range(20):
            x.copy_(hbig[: 256 * MiB], non_blocking=True)
        h = N.nvmlDeviceGetHandleByIndex(i)
        link[i] = {"gen_current": N.nvmlDeviceGetCurrPcieLinkGeneration(h), "width_current": N.nvmlDeviceGetCurrPcieLinkWidth(h),
                   "gen_max": N.nvmlDeviceGetMaxPcieLinkGeneration(h), "width_max": N.nvmlDeviceGetMaxPcieLinkWidth(h)}
        torch.cuda.synchronize(i); del x
    res["link"] = link
    W.log("link", link, "peer", res["peer_access"])

    sizes = [64 * 4 ** i for i in range(12)] + [GiB]   # 64 B .. 256 MiB, 1 GiB
    sizes = sorted(set(sizes))
    with W.Telemetry(idx=W.phys_gpu()) as tel:
        W.spin_up(1.0)
        for direction in ("h2d", "d2h"):
            rows = []
            for pinned in (True, False):
                hp = torch.empty(GiB, dtype=torch.uint8); hp.fill_(1)
                for n in sizes:
                    if not pinned and n < 4096:
                        continue
                    h = hbig[:n] if pinned else hp[:n]
                    g = gbig[:n]
                    fn = (lambda: g.copy_(h, non_blocking=pinned)) if direction == "h2d" else (lambda: h.copy_(g, non_blocking=pinned))
                    r = W.measure(fn, nbytes=n, telemetry=tel, target_s=0.15, pinned=pinned, n=n)
                    rows.append(r)
                    W.log(f"{direction} pinned={pinned!s:5} {n:>11d} B {r['gbps_median']:7.2f} GB/s {r['us_median']:10.2f} us")
                del hp
            res[direction] = rows

        # small copy: GPU-side time and wall-clock round trip with a synchronise
        hs = torch.ones(4, pin_memory=True); ds = torch.empty(4, device=d0)
        ev = W.measure(lambda: ds.copy_(hs, non_blocking=True), iters=400, telemetry=tel)
        walls = []
        for _ in range(W.REPEATS):
            t0 = time.perf_counter()
            for _ in range(400):
                ds.copy_(hs); torch.cuda.synchronize()
            walls.append((time.perf_counter() - t0) / 400)
        res["small"] = {"bytes": 16, "gpu_side": ev, "round_trip_s": W.stats(walls)}
        W.log(f"16 B: {ev['us_median']:.2f} us GPU side, {W.stats(walls)['median'] * 1e6:.2f} us round trip")

        # GPU 1's link, pinned, 1 GiB
        g1 = torch.empty(GiB, dtype=torch.uint8, device=d1)
        def c1():
            with torch.cuda.device(1):
                g1.copy_(hbig, non_blocking=True)
        st = wall(c1, 3)
        res["gpu1"] = {"h2d_pinned_1gib": {"s_per_call": st, "gbps_median": GiB / st["median"] / 1e9}}
        def c1b():
            with torch.cuda.device(1):
                hbig.copy_(g1, non_blocking=True)
        st = wall(c1b, 3)
        res["gpu1"]["d2h_pinned_1gib"] = {"s_per_call": st, "gbps_median": GiB / st["median"] / 1e9}
        W.log("gpu1", res["gpu1"])

        # concurrency: separate host buffers and streams, 256 MiB each
        n = 256 * MiB
        hA = torch.empty(n, dtype=torch.uint8, pin_memory=True); hB = torch.empty(n, dtype=torch.uint8, pin_memory=True)
        hC = torch.empty(n, dtype=torch.uint8, pin_memory=True); hD = torch.empty(n, dtype=torch.uint8, pin_memory=True)
        for t in (hA, hB, hC, hD):
            t.fill_(2)
        gA = torch.empty(n, dtype=torch.uint8, device=d0); gB = torch.empty(n, dtype=torch.uint8, device=d0)
        gC = torch.empty(n, dtype=torch.uint8, device=d1); gD = torch.empty(n, dtype=torch.uint8, device=d1)
        s0a, s0b = torch.cuda.Stream(d0), torch.cuda.Stream(d0)
        s1a, s1b = torch.cuda.Stream(d1), torch.cuda.Stream(d1)
        ops = {"g0_h2d": (s0a, lambda: gA.copy_(hA, non_blocking=True)), "g0_d2h": (s0b, lambda: hB.copy_(gB, non_blocking=True)),
               "g1_h2d": (s1a, lambda: gC.copy_(hC, non_blocking=True)), "g1_d2h": (s1b, lambda: hD.copy_(gD, non_blocking=True))}
        cases = {"g0_h2d_alone": ["g0_h2d"], "g0_d2h_alone": ["g0_d2h"], "g0_both_directions": ["g0_h2d", "g0_d2h"],
                 "both_gpus_h2d": ["g0_h2d", "g1_h2d"], "both_gpus_d2h": ["g0_d2h", "g1_d2h"],
                 "both_gpus_both_directions": ["g0_h2d", "g0_d2h", "g1_h2d", "g1_d2h"]}
        conc = {}
        for name, keys in cases.items():
            def fn(keys=keys):
                for k in keys:
                    s, f = ops[k]
                    with torch.cuda.stream(s):
                        f()
            t0 = time.time()
            st = wall(fn, 4)
            w = tel.window(t0, time.time())
            conc[name] = {"copies": keys, "bytes_each": n, "s_per_round": st,
                          "gbps_each_median": n / st["median"] / 1e9, "gbps_total_median": len(keys) * n / st["median"] / 1e9,
                          "telemetry_gpu0": w}
            W.log(f"{name:28s} each {n / st['median'] / 1e9:6.2f} GB/s total {len(keys) * n / st['median'] / 1e9:6.2f} spread {st['spread']:.3f}")
        res["concurrent"] = conc
        del gA, gB, gC, gD, hA, hB, hC, hD

        # GPU 0 -> GPU 1 (driver stages through host memory)
        p2p = []
        for n in [64 * 1024 * 4 ** i for i in range(7)] + [GiB]:   # 64 KiB .. 256 MiB, 1 GiB
            a = gbig[:n]; b = g1[:n]
            it = max(3, min(200, int(2 * GiB // n)))
            t0 = time.time()
            st = wall(lambda: b.copy_(a), it)
            p2p.append({"n": n, "iters": it, "s_per_call": st, "gbps_median": n / st["median"] / 1e9, "us_median": st["median"] * 1e6,
                        "telemetry_gpu0": tel.window(t0, time.time())})
            W.log(f"gpu0->gpu1 {n:>11d} B {n / st['median'] / 1e9:6.2f} GB/s {st['median'] * 1e6:9.1f} us")
        res["p2p"] = p2p

    # host memory: a 1 GiB copy by the CPU (torch, 8 threads), read + write
    a = torch.empty(GiB, dtype=torch.uint8); a.fill_(3); b = torch.empty(GiB, dtype=torch.uint8)
    for _ in range(2):
        b.copy_(a)
    ts = []
    for _ in range(W.REPEATS):
        t0 = time.perf_counter()
        for _ in range(4):
            b.copy_(a)
        ts.append((time.perf_counter() - t0) / 4)
    st = W.stats(ts)
    res["host_copy"] = {"bytes": GiB, "threads": torch.get_num_threads(), "s_per_call": st,
                        "copy_gbps": GiB / st["median"] / 1e9, "read_plus_write_gbps": 2 * GiB / st["median"] / 1e9}
    W.log("host copy", res["host_copy"]["copy_gbps"], "GB/s copied,", res["host_copy"]["read_plus_write_gbps"], "read+write")
    W.save("l8_link", res)


if __name__ == "__main__":
    main()
