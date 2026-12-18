"""m_coll.py: lesson 8's NCCL collectives between the bench's two GPUs, against message size.

  cd <this page>/src/bench
  CUDA_VISIBLE_DEVICES=0,1 sh ../../../src/world/gpu.sh hw-l8 $P -m torch.distributed.run --standalone --nproc_per_node 2 m_coll.py <tag>
<tag> names the run (l8_coll_<tag>.json); NCCL settings come from the environment, so a variant is the same command with,
for example, NCCL_SHM_USE_CUDA_MEMCPY=1 (the shared-memory transport moves data with the GPUs' copy engines) or NCCL_PROTO=Simple.
For each collective (all-reduce, all-gather, reduce-scatter, broadcast) and each size, 5 repeats of a timed loop after a barrier,
the slowest rank's time per call (a collective ends when its last rank ends). Sizes are the bytes of each rank's full buffer
(all-reduce, broadcast), of the gathered output (all-gather) or of the input before scattering (reduce-scatter), so that every
collective is charged the same n as in nccl-tests. algbw = n / t; busbw = algbw x 2(p-1)/p for all-reduce, x (p-1)/p for all-gather
and reduce-scatter, x 1 for broadcast (nccl-tests' PERFORMANCE.md), p = 2 ranks.
Extra all-reduce sizes in bf16: 1,792 B (one token's activation, width 896, of the 0.5B guest) and 114,688 B (64 tokens).
Tag "warm" (added after review round 1, which found the first runs' small sizes logged GPU 0 at its idle clock, 195 MHz):
all four collectives, with both GPUs spun up by 1 s of bf16 matmuls (the world's bench.spin_up) before each size, so every
size is timed at working clocks. Rank 0 samples GPU 0's clock and power; NCCL's INFO log goes to ~/kb_data/hardware/logs/l8_nccl_<tag>.<pid>.log and the
transport and channel lines are kept (host names stripped).
"""
import glob, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
TAG = sys.argv[1] if len(sys.argv) > 1 else "default"
LOGDIR = os.path.expanduser("~/kb_data/hardware/logs")
os.makedirs(LOGDIR, exist_ok=True)
os.environ.setdefault("NCCL_DEBUG", "INFO")
os.environ.setdefault("NCCL_DEBUG_SUBSYS", "INIT,GRAPH,ENV,TUNING")
os.environ["NCCL_DEBUG_FILE"] = os.path.join(LOGDIR, f"l8_nccl_{TAG}.%p.log")

import torch
import torch.distributed as dist
import bench as W

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))


def timed(fn, nbytes):
    it = 300 if nbytes < 2 ** 20 else (60 if nbytes < 2 ** 26 else (8 if nbytes < 2 ** 29 else 4))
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
    dist.all_reduce(t, op=dist.ReduceOp.MAX)
    return [float(v) for v in t.tolist()], it


def make(op, nbytes, p, dtype=torch.float32):
    es = torch.tensor([], dtype=dtype).element_size()
    n_el = max(p, nbytes // es)
    n_el -= n_el % p
    if op == "all_reduce":
        x = torch.ones(n_el, device="cuda", dtype=dtype)
        return (lambda: dist.all_reduce(x)), n_el * es
    if op == "broadcast":
        x = torch.ones(n_el, device="cuda", dtype=dtype)
        return (lambda: dist.broadcast(x, 0)), n_el * es
    if op == "all_gather":
        x = torch.ones(n_el // p, device="cuda", dtype=dtype); out = torch.empty(n_el, device="cuda", dtype=dtype)
        return (lambda: dist.all_gather_into_tensor(out, x)), n_el * es
    if op == "reduce_scatter":
        x = torch.ones(n_el, device="cuda", dtype=dtype); out = torch.empty(n_el // p, device="cuda", dtype=dtype)
        return (lambda: dist.reduce_scatter_tensor(out, x)), n_el * es
    raise ValueError(op)


FACTOR = {"all_reduce": lambda p: 2 * (p - 1) / p, "all_gather": lambda p: (p - 1) / p,
          "reduce_scatter": lambda p: (p - 1) / p, "broadcast": lambda p: 1.0}


def main():
    W.require_lock()
    dist.init_process_group("nccl")
    r, p = dist.get_rank(), dist.get_world_size()
    torch.cuda.set_device(r)
    torch.set_num_threads(4)
    env = {k: v for k, v in os.environ.items() if k.startswith("NCCL_") and k not in ("NCCL_DEBUG_FILE",)}
    res = {"what": "lesson 8: NCCL collectives between the two RTX 5090s (PCIe x8 each, no peer-to-peer)", "tag": TAG, "ranks": p,
           "nccl_version": ".".join(map(str, torch.cuda.nccl.version())), "nccl_env": env}
    tel = W.Telemetry(idx=W.phys_gpu()) if r == 0 else None
    if tel:
        tel.__enter__()
    sizes = [4 * 4 ** i for i in range(15)]  # 4 B .. 1 GiB
    ops = ("all_reduce", "all_gather", "reduce_scatter", "broadcast") if TAG in ("default", "warm") else ("all_reduce",)
    spin = TAG == "warm"
    res["spin_up_s_before_each_size"] = 1.0 if spin else 0
    for op in ops:
        rows = []
        for nb in sizes:
            fn, actual = make(op, nb, p)
            if spin:
                W.spin_up(1.0); dist.barrier()
            t0 = time.time()
            ts, it = timed(fn, actual)
            st = W.stats(ts)
            alg = actual / st["median"] / 1e9
            row = {"bytes": actual, "iters": it, "s_per_call": st, "us_median": st["median"] * 1e6, "algbw_gbps": alg,
                   "busbw_gbps": alg * FACTOR[op](p)}
            if tel:
                row["telemetry_gpu0"] = tel.window(t0, time.time())
                W.log(f"{TAG} {op:14s} {actual:>11d} B {st['median'] * 1e6:10.1f} us algbw {alg:6.2f} busbw {row['busbw_gbps']:6.2f} spread {st['spread']:.3f}")
            rows.append(row)
            del fn
        res[op] = rows
    extra = []
    for nb in (1792, 114688):
        fn, actual = make("all_reduce", nb, p, torch.bfloat16)
        if TAG == "warm":
            W.spin_up(1.0); dist.barrier()
        t0 = time.time()
        ts, it = timed(fn, actual)
        st = W.stats(ts)
        extra.append({"bytes": actual, "dtype": "bf16", "iters": it, "s_per_call": st, "us_median": st["median"] * 1e6,
                      "telemetry_gpu0": tel.window(t0, time.time()) if tel else None})
        if r == 0:
            W.log(f"{TAG} all_reduce bf16 {actual} B {st['median'] * 1e6:.2f} us")
    res["all_reduce_bf16_extra"] = extra
    dist.barrier()
    if tel:
        tel.__exit__()
    if r == 0:
        keep = set()
        for f in glob.glob(os.path.join(LOGDIR, f"l8_nccl_{TAG}.*.log")):
            for line in open(f, errors="ignore"):
                line = re.sub(r"^\S+:\d+:\d+ ", "", line.strip())   # drop "host:pid:tid"
                if re.search(r"via SHM|via P2P|via NET|P2P is disabled|Channel \d+/\d+ :|nChannels|Pattern|Ring \d+ :|Tree \d+ :|Algo|Proto|threadThresholds|NCCL_", line):
                    keep.add(line[:160])
        res["nccl_log_lines"] = sorted(keep)[:60]
        W.save(f"l8_coll_{TAG}", res)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
