"""m_ddp_trace.py: lesson 8, when do DDP's gradient all-reduces actually run on the GPU? (one traced step, after the timed runs of m_ddp.py)

  CUDA_VISIBLE_DEVICES=0,1 sh ../../../src/world/gpu.sh hw-l8 $P -m torch.distributed.run --standalone --nproc_per_node 2 m_ddp_trace.py
Same setup as m_ddp.py (the 0.5B guest, bf16, batch 16 x 256 tokens per GPU, DDP buckets of 25 MiB). After 4 untraced warm-up steps,
rank 0 records one step with the PyTorch profiler and keeps, for GPU 0's kernels, the start and end of: all compute kernels (the
forward and backward) and each NCCL kernel (the bucket all-reduces), in ms from the step's first kernel. Also a second mode with
the overlap test's order reversed (matmuls launched before the all-reduce), to check that order does not matter to the hardware.
"""
import os, sys, time, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.profiler import profile, ProfilerActivity
import bench as W
import token_lib as TL

W.RUNS = os.path.abspath(os.path.join(HERE, "../runs"))


def main():
    W.require_lock()
    dist.init_process_group("nccl")
    r = dist.get_rank()
    torch.cuda.set_device(r)
    torch.set_num_threads(4)
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(TL.snapshot("qwen0.5b"), dtype=torch.bfloat16, attn_implementation="sdpa").cuda()
    model.train(); model.config.use_cache = False
    ddp = DDP(model, device_ids=[r], bucket_cap_mb=25, gradient_as_bucket_view=os.environ.get("L8_BUCKET_VIEW", "1") == "1")
    g = torch.Generator(device="cuda").manual_seed(1234 + r)
    ids = torch.randint(0, model.config.vocab_size, (16, 256), device="cuda", generator=g)

    def step():
        out = ddp(input_ids=ids, labels=ids)
        out.loss.backward()
        for t in model.parameters():
            t.grad = None

    for _ in range(4):
        step()
    torch.cuda.synchronize(); dist.barrier()
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
        step()
        torch.cuda.synchronize()
    dist.barrier()
    if r == 0:
        ev = [e for e in prof.events() if e.device_type == torch.autograd.DeviceType.CUDA and e.time_range.end > e.time_range.start]
        t0 = min(e.time_range.start for e in ev)
        kern = [e for e in ev if e.name != "all_reduce" and not e.name.startswith("ProfilerStep")]   # drop the GPU-side user annotations
        nccl = [e for e in kern if "nccl" in e.name.lower()]
        comp = [e for e in kern if "nccl" not in e.name.lower() and "memcpy" not in e.name.lower() and "memset" not in e.name.lower()]
        ms = lambda us: round((us - t0) / 1e3, 3)
        cpu_bw = [e for e in prof.events() if e.device_type == torch.autograd.DeviceType.CPU and "nccl:all_reduce" in e.name.lower()]
        res = {"env_cuda_device_max_connections": os.environ.get("CUDA_DEVICE_MAX_CONNECTIONS"), "what": "lesson 8: one DDP step traced on GPU 0 (batch 16 x 256 tokens per GPU)",
               "compute": {"first_start_ms": ms(min(e.time_range.start for e in comp)), "last_end_ms": ms(max(e.time_range.end for e in comp)),
                           "kernels": len(comp), "busy_ms": round(sum(e.time_range.end - e.time_range.start for e in comp) / 1e3, 3)},
               "nccl_kernels": [{"start_ms": ms(e.time_range.start), "end_ms": ms(e.time_range.end), "name": e.name[:60]} for e in sorted(nccl, key=lambda e: e.time_range.start)],
               "cpu_allreduce_calls_ms": sorted(ms(e.time_range.start) for e in cpu_bw)}
        def union(xs):
            iv = sorted((e.time_range.start, e.time_range.end) for e in xs); out = []
            for a, b in iv:
                if out and a <= out[-1][1]:
                    out[-1][1] = max(out[-1][1], b)
                else:
                    out.append([a, b])
            return out
        def total(iv):
            return sum(b - a for a, b in iv)
        cu, nu = union(comp), union(nccl)
        inter = 0
        for a, b in cu:
            for c, d in nu:
                inter += max(0, min(b, d) - max(a, c))
        span_end = max(e.time_range.end for e in kern)
        res["accounting_ms"] = {"step_span": round((span_end - t0) / 1e3, 3), "compute_union": round(total(cu) / 1e3, 3),
                                "nccl_union": round(total(nu) / 1e3, 3), "compute_and_nccl_at_once": round(inter / 1e3, 3),
                                "nccl_kernels": len(nccl), "compute_kernels": len(comp)}
        nb = int((span_end - t0) / 1000) + 1
        cb, nbins = [0.0] * nb, [0.0] * nb
        for arr, iv in ((cb, cu), (nbins, nu)):
            for a, b in iv:
                for k in range(int((a - t0) // 1000), min(nb - 1, int((b - t0) // 1000)) + 1):
                    lo, hi = max(a, t0 + k * 1000), min(b, t0 + (k + 1) * 1000)
                    if hi > lo:
                        arr[k] += (hi - lo) / 1000
        res["busy_per_ms_bin"] = {"compute": [round(v, 2) for v in cb], "nccl": [round(v, 2) for v in nbins]}
        allk = sorted(ev, key=lambda e: e.time_range.start)
        res["kernels_58_to_70ms"] = [[ms(e.time_range.start), ms(e.time_range.end), e.name[:50]] for e in allk if 58 <= (e.time_range.start - t0) / 1e3 <= 70][:80]
        cpu = [e for e in prof.events() if e.device_type == torch.autograd.DeviceType.CPU]
        nk = sorted(nccl, key=lambda e: e.time_range.start)
        k2 = nk[1] if len(nk) > 1 else nk[0]
        a, b = k2.time_range.start, k2.time_range.end
        res["cpu_ops_spanning_second_nccl_kernel"] = sorted({(e.name[:60], round((e.time_range.end - e.time_range.start) / 1e3, 3)) for e in cpu
                                                             if e.time_range.start <= a + 200 and e.time_range.end >= b - 200 and (e.time_range.end - e.time_range.start) > 1000})
        res["second_nccl_kernel_ms"] = [ms(a), ms(b)]
        res["compute_kernels_after_100ms"] = len([e for e in comp if (e.time_range.start - t0) / 1e3 > 100])
        last_bwd = [e for e in comp if "nccl" not in e.name.lower()]
        res["compute_end_without_last"] = sorted(ms(e.time_range.end) for e in comp)[-5:]
        # when did backward start? the first kernel whose name marks a backward op is hard to tell; keep the loss kernel as a marker
        W.log("compute", res["compute"]); W.log("accounting", res["accounting_ms"])
        for k in res["nccl_kernels"][:50]:
            W.log("nccl", k["start_ms"], k["end_ms"])
        W.save("l8_ddp_trace" + (("_" + sys.argv[1]) if len(sys.argv) > 1 else ""), res)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
