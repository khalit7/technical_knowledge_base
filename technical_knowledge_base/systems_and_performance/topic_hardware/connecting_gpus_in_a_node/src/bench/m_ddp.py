"""m_ddp.py: lesson 8, what the wire costs a two-GPU training step on the bench (data parallel, PyTorch DDP over NCCL).

  cd <this page>/src/bench
  CUDA_VISIBLE_DEVICES=0,1 sh ../../../src/world/gpu.sh hw-l8 $P -m torch.distributed.run --standalone --nproc_per_node 2 m_ddp.py   # ~2 min
Each rank holds a full copy of the 0.5B guest (Qwen2.5-0.5B-Instruct, bf16 weights, the course world's revision) on its own GPU and
runs forward and backward (no optimizer step) on its own batch of random token ids, 256 tokens per sequence. For each batch size:
  local:  forward + backward inside DDP's no_sync(): no gradient traffic (what one GPU alone would do);
  ddp:    forward + backward with DDP's gradient all-reduce (buckets of 25 MiB, sent while backward still runs);
  serial: forward + backward in no_sync(), then one all-reduce of every gradient as one flat bf16 buffer (no overlap);
and once: the all-reduce of that flat buffer alone (988 MB, the gradient bytes of every step).
Times: wall clock with both GPUs synchronised, 3 warm-up steps, 5 repeats of 3 steps, the slowest rank; GPU 0's clock and power
from rank 0's sampler (bench.Telemetry). Timings rough.
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
import bench as W
import token_lib as TL

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))
SEQ = 256


def wall(fn, iters=3, repeats=W.REPEATS, warm=3):
    for _ in range(warm):
        fn()
    torch.cuda.synchronize()
    ts = []
    for _ in range(repeats):
        dist.barrier(); torch.cuda.synchronize()
        t0 = time.perf_counter()
        for _ in range(iters):
            fn()
        torch.cuda.synchronize()
        ts.append((time.perf_counter() - t0) / iters)
    t = torch.tensor(ts, device="cuda")
    dist.all_reduce(t, op=dist.ReduceOp.MAX)
    return W.stats([float(v) for v in t.tolist()])


def main():
    W.require_lock()
    dist.init_process_group("nccl")
    r, p = dist.get_rank(), dist.get_world_size()
    torch.cuda.set_device(r)
    torch.set_num_threads(4)
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(TL.snapshot("qwen0.5b"), dtype=torch.bfloat16, attn_implementation="sdpa").cuda()
    model.train()
    model.config.use_cache = False
    n_params = sum(t.numel() for t in model.parameters())
    grad_bytes = sum(t.numel() * t.element_size() for t in model.parameters() if t.requires_grad)
    ddp = DDP(model, device_ids=[r], bucket_cap_mb=25, gradient_as_bucket_view=os.environ.get("L8_BUCKET_VIEW", "1") == "1")
    res = {"env_cuda_device_max_connections": os.environ.get("CUDA_DEVICE_MAX_CONNECTIONS"), "what": "lesson 8: a data-parallel training step (forward + backward) of the 0.5B guest on the bench's two GPUs",
           "model": TL.MODELS["qwen0.5b"], "ranks": p, "params": n_params, "grad_bytes": grad_bytes, "seq": SEQ,
           "bucket_cap_mb": 25, "gradient_as_bucket_view": os.environ.get("L8_BUCKET_VIEW", "1") == "1", "nccl_version": ".".join(map(str, torch.cuda.nccl.version())), "rows": []}
    tel = W.Telemetry(idx=W.phys_gpu()) if r == 0 else None
    if tel:
        tel.__enter__()
    flat = torch.zeros(grad_bytes // 2, dtype=torch.bfloat16, device="cuda")
    t0 = time.time()
    st = wall(lambda: dist.all_reduce(flat), iters=2)
    res["grad_allreduce"] = {"bytes": grad_bytes, "s_per_call": st, "algbw_gbps": grad_bytes / st["median"] / 1e9,
                             "telemetry_gpu0": tel.window(t0, time.time()) if tel else None}
    if r == 0:
        W.log(f"all-reduce of {grad_bytes} B: {st['median'] * 1e3:.1f} ms, {grad_bytes / st['median'] / 1e9:.2f} GB/s")
    g = torch.Generator(device="cuda").manual_seed(1234 + r)
    for batch in (4, 16):
        ids = torch.randint(0, model.config.vocab_size, (batch, SEQ), device="cuda", generator=g)

        def step_local():
            with ddp.no_sync():
                out = ddp(input_ids=ids, labels=ids)
                out.loss.backward()
            for t in model.parameters():
                t.grad = None

        def step_ddp():
            out = ddp(input_ids=ids, labels=ids)
            out.loss.backward()
            for t in model.parameters():
                t.grad = None

        def step_serial():
            with ddp.no_sync():
                out = ddp(input_ids=ids, labels=ids)
                out.loss.backward()
            dist.all_reduce(flat)
            for t in model.parameters():
                t.grad = None

        row = {"batch": batch, "tokens_per_gpu": batch * SEQ}
        for name, fn in (("local", step_local), ("ddp", step_ddp), ("serial", step_serial)):
            t0 = time.time()
            st = wall(fn)
            row[name] = {"s_per_step": st, "telemetry_gpu0": tel.window(t0, time.time()) if tel else None}
            if r == 0:
                W.log(f"batch {batch:3d} ({batch * SEQ} tokens/GPU) {name:6s} {st['median'] * 1e3:8.1f} ms spread {st['spread']:.3f}")
        row["peak_mem_gib"] = torch.cuda.max_memory_allocated() / 2 ** 30
        res["rows"].append(row)
        torch.cuda.reset_peak_memory_stats()
    dist.barrier()
    if tel:
        tel.__exit__()
    if r == 0:
        W.save("l8_ddp" + (("_" + sys.argv[1]) if len(sys.argv) > 1 else ""), res)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
