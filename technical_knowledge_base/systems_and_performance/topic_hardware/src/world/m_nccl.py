"""m_nccl.py: (g, second half) NCCL collectives between the two GPUs, against message size.

  CUDA_VISIBLE_DEVICES=0,1 sh gpu.sh hw-world $P -m torch.distributed.run --standalone --nproc_per_node 2 m_nccl.py   # ~1 min
Writes runs/nccl.json (rank 0):
  transport: what NCCL chose (from its own INFO log): with no peer-to-peer and no NVLink, the two ranks exchange through
             shared host memory (SHM), crossing each GPU's PCIe link;
  all_reduce, all_gather: for messages of 4 B to 1 GiB (each rank's buffer for all-reduce; the gathered output for
             all-gather), 5 repeats of a timed loop after a barrier, median time per call; algorithm bandwidth
             algbw = size / time and bus bandwidth busbw as nccl-tests define it: all-reduce algbw x 2(n-1)/n, all-gather
             algbw x (n-1)/n, with n = 2 ranks (so all-reduce busbw = algbw, all-gather busbw = algbw / 2).
build_numbers.py fits time = latency + size / bandwidth to the all-reduce points (the alpha-beta model).
"""
import glob, os, re, time

LOGDIR = os.path.expanduser("~/kb_data/hardware/logs")
os.makedirs(LOGDIR, exist_ok=True)
os.environ.setdefault("NCCL_DEBUG", "INFO")
os.environ.setdefault("NCCL_DEBUG_FILE", os.path.join(LOGDIR, "nccl.%p.log"))

import torch
import torch.distributed as dist

import bench as W


def run(op, nbytes, world):
    n_el = max(1, nbytes // 4)
    if op == "all_reduce":
        x = torch.ones(n_el, device="cuda")
        fn = lambda: dist.all_reduce(x)
    else:
        per = max(1, n_el // world)
        x = torch.ones(per, device="cuda")
        out = torch.empty(per * world, device="cuda")
        fn = lambda: dist.all_gather_into_tensor(out, x)
    it = 200 if nbytes < 2 ** 20 else (40 if nbytes < 2 ** 26 else 5)
    for _ in range(5):
        fn()
    torch.cuda.synchronize()
    ts = []
    for _ in range(W.REPEATS):
        dist.barrier(); torch.cuda.synchronize()
        t0 = time.perf_counter()
        for _ in range(it):
            fn()
        torch.cuda.synchronize()
        ts.append((time.perf_counter() - t0) / it)
    t = torch.tensor(ts, device="cuda")
    dist.all_reduce(t, op=dist.ReduceOp.MAX)  # a collective ends when its slowest rank ends
    return [float(v) for v in t.tolist()], it


def main():
    W.require_lock()
    dist.init_process_group("nccl")
    r, world = dist.get_rank(), dist.get_world_size()
    torch.cuda.set_device(r)
    torch.set_num_threads(4)
    res = {"what": "NCCL all-reduce and all-gather between the two RTX 5090s (PCIe, no peer-to-peer)", "ranks": world,
           "nccl_version": ".".join(map(str, torch.cuda.nccl.version()))}
    sizes = [4 * 4 ** i for i in range(15)]  # 4 B .. 1 GiB
    for op in ("all_reduce", "all_gather"):
        rows = []
        for nb in sizes:
            ts, it = run(op, nb, world)
            st = W.stats(ts)
            alg = nb / st["median"] / 1e9
            bus = alg * (2 * (world - 1) / world if op == "all_reduce" else (world - 1) / world)
            rows.append({"bytes": nb, "iters": it, "s_per_call": st, "us_median": st["median"] * 1e6, "algbw_gbps": alg, "busbw_gbps": bus})
            if r == 0:
                W.log(f"{op:10s} {nb:>11d} B {st['median'] * 1e6:9.1f} us algbw {alg:6.2f} busbw {bus:6.2f} GB/s")
        res[op] = rows
    dist.barrier()
    if r == 0:
        tr = set()
        for f in glob.glob(os.path.join(LOGDIR, f"nccl.{os.getpid()}.log")):
            for line in open(f):
                m = re.search(r"(via (?:SHM|P2P|NET)[^\n]*|P2P is disabled[^\n]*|Channel \d+/\d+ : \d+\[\d+\] -> \d+\[\d+\] (?:via|\[)[^\n]*)", line)
                if m:
                    tr.add(m.group(1).strip()[:120])
        res["transport_log_lines"] = sorted(tr)[:12]
        W.save("nccl", res)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
