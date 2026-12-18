"""m_overlap.py: lesson 8, can the bench run an all-reduce and matmuls at the same time?

  CUDA_VISIBLE_DEVICES=0,1 sh ../../../src/world/gpu.sh hw-l8 $P -m torch.distributed.run --standalone --nproc_per_node 2 m_overlap.py
On each rank: (a) an all-reduce of 988,065,536 bytes of bf16 (the 0.5B guest's gradients) alone; (b) 16 bf16 matmuls of 4096 x 4096
x 4096 alone, on a second stream; (c) both started together on their two streams, the all-reduce launched first, and (c') the matmuls launched first; (d) the same all-reduce cut into 38 buckets of
25 MiB (as DDP sends it), alone. Wall clock, both ranks synchronised, 2 warm-ups, 5 repeats, slowest rank. If the GPU and the
wire overlapped perfectly, (c) would take the longer of (a) and (b).
Argument "warm" (added after review round 1: the first run's all-reduce-alone case logged GPU 0 at 195 MHz): both GPUs are spun
up by 1 s of bf16 matmuls before each case; saved as l8_overlap_warm.json.
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
import torch
import torch.distributed as dist
import bench as W

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))
GB = 988065536


def wall(fn, repeats=W.REPEATS, warm=2):
    for _ in range(warm):
        fn()
    torch.cuda.synchronize()
    ts = []
    for _ in range(repeats):
        dist.barrier(); torch.cuda.synchronize()
        t0 = time.perf_counter()
        fn()
        torch.cuda.synchronize()
        ts.append(time.perf_counter() - t0)
    t = torch.tensor(ts, device="cuda")
    dist.all_reduce(t, op=dist.ReduceOp.MAX)
    return W.stats([float(v) for v in t.tolist()])


def main():
    W.require_lock()
    dist.init_process_group("nccl")
    r = dist.get_rank()
    torch.cuda.set_device(r)
    flat = torch.zeros(GB // 2, dtype=torch.bfloat16, device="cuda")
    a = torch.randn(4096, 4096, dtype=torch.bfloat16, device="cuda"); b = torch.randn_like(a); c = torch.empty_like(a)
    s_mm = torch.cuda.Stream()
    s_cc = torch.cuda.Stream()
    bucket = 25 * 2 ** 20 // 2
    pieces = list(flat.split(bucket))

    def ar():
        with torch.cuda.stream(s_cc):
            dist.all_reduce(flat)

    def mm():
        with torch.cuda.stream(s_mm):
            for _ in range(16):
                torch.matmul(a, b, out=c)

    def both():
        ar(); mm()

    def both_mm_first():
        mm(); ar()

    def buckets():
        with torch.cuda.stream(s_cc):
            for x in pieces:
                dist.all_reduce(x)

    tel = W.Telemetry(idx=W.phys_gpu()) if r == 0 else None
    if tel:
        tel.__enter__()
    res = {"what": "lesson 8: all-reduce and matmuls together on the bench", "allreduce_bytes": GB, "matmuls": "16 x bf16 4096^3",
           "buckets": len(pieces), "bucket_bytes": bucket * 2}
    warm = len(sys.argv) > 1 and sys.argv[1] == "warm"
    for name, fn in (("allreduce", ar), ("matmuls", mm), ("both", both), ("both_matmuls_first", both_mm_first), ("allreduce_in_buckets", buckets)):
        if warm:
            W.spin_up(1.0); dist.barrier()
        t0 = time.time()
        st = wall(fn)
        res[name] = {"s": st, "telemetry_gpu0": tel.window(t0, time.time()) if tel else None}
        if r == 0:
            W.log(f"{name:22s} {st['median'] * 1e3:8.1f} ms spread {st['spread']:.3f}")
    if tel:
        tel.__exit__()
    if r == 0:
        W.save("l8_overlap_warm" if warm else "l8_overlap", res)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
