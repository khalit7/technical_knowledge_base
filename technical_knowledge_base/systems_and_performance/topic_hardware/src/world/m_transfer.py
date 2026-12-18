"""m_transfer.py: (g, first half) moving bytes between the host and the GPUs, and between the two GPUs.

  CUDA_VISIBLE_DEVICES=0,1 sh gpu.sh hw-world $P m_transfer.py     # about 1 minute; uses both GPUs
Writes runs/transfer.json:
  link:     each GPU's PCIe link as NVML reports it while a copy runs (generation, width; this board gives each GPU 8 lanes),
            and whether the GPUs can reach each other's memory directly (peer-to-peer: no on this machine);
  h2d, d2h: host-to-GPU and GPU-to-host copies of 4 KiB to 1 GiB, from pageable memory (ordinary malloc'd pages: the driver
            first copies them into a pinned staging buffer) and from pinned memory (page-locked: the GPU's copy engine reads
            it directly), 5 repeats timed with CUDA events;
  small:    one 16-byte pinned copy: its GPU-side time (events) and the wall-clock round trip including the synchronise;
  p2p:      GPU 0 to GPU 1 copies of 1 MiB to 1 GiB; without peer-to-peer the driver stages them through host memory, so
            both PCIe links are crossed; timed by the wall clock with both GPUs synchronised.
build_numbers.py fits time = latency + size / bandwidth to the pinned host-to-GPU points.
"""
import time

import torch

import bench as W

SIZES = [4 * 2 ** 10 * 4 ** i for i in range(9)]  # 4 KiB .. 256 MiB
SIZES.append(2 ** 30)


def main():
    W.require_lock()
    torch.set_num_threads(W.THREADS)
    assert torch.cuda.device_count() == 2, "needs CUDA_VISIBLE_DEVICES=0,1"
    N = W.nvml()
    for i in (0, 1):
        h = N.nvmlDeviceGetHandleByIndex(i)
        if N.nvmlDeviceGetComputeRunningProcesses(h):
            raise SystemExit(f"GPU {i} busy")
    res = {"what": "host <-> GPU and GPU <-> GPU copies (PCIe)", "peer_access": {
        "0_to_1": torch.cuda.can_device_access_peer(0, 1), "1_to_0": torch.cuda.can_device_access_peer(1, 0)}}
    d0 = torch.device("cuda:0")
    big_h = torch.empty(2 ** 30, dtype=torch.uint8, pin_memory=True)
    big_d = torch.empty(2 ** 30, dtype=torch.uint8, device=d0)
    # link state under load
    link = {}
    for i in (0, 1):
        dev = torch.device(f"cuda:{i}")
        x = torch.empty(2 ** 28, dtype=torch.uint8, device=dev)
        hh = big_h[: 2 ** 28]
        for _ in range(20):
            x.copy_(hh, non_blocking=True)
        h = N.nvmlDeviceGetHandleByIndex(i)
        link[i] = {"gen_current": N.nvmlDeviceGetCurrPcieLinkGeneration(h), "width_current": N.nvmlDeviceGetCurrPcieLinkWidth(h),
                   "gen_max": N.nvmlDeviceGetMaxPcieLinkGeneration(h), "width_max": N.nvmlDeviceGetMaxPcieLinkWidth(h)}
        torch.cuda.synchronize(dev)
        del x
    res["link"] = link
    W.log("link", link, "peer", res["peer_access"])

    with W.Telemetry() as tel:
        for direction in ("h2d", "d2h"):
            rows = []
            for pinned in (False, True):
                for n in SIZES:
                    h = big_h[:n] if pinned else torch.empty(n, dtype=torch.uint8)
                    if not pinned:
                        h.fill_(1)
                    d = big_d[:n]
                    fn = (lambda: d.copy_(h, non_blocking=pinned)) if direction == "h2d" else (lambda: h.copy_(d, non_blocking=pinned))
                    r = W.measure(fn, nbytes=n, telemetry=tel, target_s=0.15, pinned=pinned, n=n)
                    rows.append(r)
                    W.log(f"{direction} pinned={pinned!s:5} {n / 2 ** 20:9.3f} MiB {r['gbps_median']:6.2f} GB/s {r['us_median']:9.1f} us")
            res[direction] = rows

        hs = torch.ones(4, pin_memory=True)
        ds = torch.empty(4, device=d0)
        ev = W.measure(lambda: ds.copy_(hs, non_blocking=True), iters=200, telemetry=tel)
        walls = []
        for _ in range(W.REPEATS):
            t0 = time.perf_counter()
            for _ in range(200):
                ds.copy_(hs); torch.cuda.synchronize()
            walls.append((time.perf_counter() - t0) / 200)
        res["small"] = {"bytes": 16, "gpu_side": ev, "round_trip_s": W.stats(walls)}
        W.log(f"16 B: {ev['us_median']:.2f} us GPU side, {W.stats(walls)['median'] * 1e6:.2f} us round trip with sync")

    p2p = []
    d1 = torch.device("cuda:1")
    for n in [2 ** 20 * 4 ** i for i in range(6)]:  # 1 MiB .. 1 GiB
        a = big_d[:n]
        b = torch.empty(n, dtype=torch.uint8, device=d1)
        for _ in range(3):
            b.copy_(a)
        torch.cuda.synchronize(0); torch.cuda.synchronize(1)
        it = max(2, min(50, int(2 ** 31 // n)))
        ts = []
        for _ in range(W.REPEATS):
            t0 = time.perf_counter()
            for _ in range(it):
                b.copy_(a)
            torch.cuda.synchronize(0); torch.cuda.synchronize(1)
            ts.append((time.perf_counter() - t0) / it)
        st = W.stats(ts)
        p2p.append({"n": n, "iters": it, "s_per_call": st, "gbps_median": n / st["median"] / 1e9})
        W.log(f"gpu0->gpu1 {n / 2 ** 20:7.0f} MiB {n / st['median'] / 1e9:6.2f} GB/s")
        del b
    res["p2p"] = p2p
    W.save("transfer", res)


if __name__ == "__main__":
    main()
