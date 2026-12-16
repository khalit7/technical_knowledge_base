#!/usr/bin/env python3
"""pp_robin.py: pipeline parallelism on robin-base, two GPUs, two stages of four blocks (lesson 6, sections 2 and 3).

Run from src/ under the bench lock, both GPUs (one heavy job):
  CUDA_VISIBLE_DEVICES=0,1 sh ../../src/world/gpu.sh l6 <world venv python> pp_robin.py
Writes out/pp.json.

Stage 0 (GPU 0): token embedding, position table, blocks 1 to 4. Stage 1 (GPU 1): blocks 5 to 8, the final LayerNorm,
the output layer (a copy of the tied embedding; its gradient is summed with stage 0's after the backward pass) and
the loss. The batch is cut into m micro-batches; each micro-batch's activations go forward from GPU 0 to GPU 1 and
their gradients come back (point-to-point send and receive). Two schedules:
  GPipe  every forward, then every backward: stage 0 keeps the activations of all m micro-batches
  1F1B   after one warm-up forward, stage 0 alternates one forward and one backward: at most 2 (the number of stages)
Measured: (1) the loss and every gradient against the whole model with gradient accumulation on one GPU (fp32);
(2) for m = 1, 2, 4, 8, 16 micro-batches of 32 windows (8,192 tokens) in bf16 autocast: the step's wall time, each
GPU's busy time (CUDA events around every forward and backward), so its idle share, and each GPU's peak memory above
its weights; (3) one GPU running the same step with gradient accumulation. Timings are rough (shared machine, PCIe).
"""
import json, os, sys, time, statistics
import numpy as np
import torch, torch.nn.functional as F
import torch.distributed as dist
import torch.multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common  # noqa: E402

D, T = 512, 256


class Stage(torch.nn.Module):
    def __init__(self, full, r):
        super().__init__()
        self.r = r
        if r == 0:
            self.wte, self.wpe = full.wte, full.wpe
            self.blocks = torch.nn.ModuleList(full.blocks[:4])
        else:
            self.blocks = torch.nn.ModuleList(full.blocks[4:])
            self.ln_f = full.ln_f
            self.head = torch.nn.Parameter(full.wte.weight.detach().clone())   # the tied embedding's copy

    def forward(self, inp, tgt=None):
        if self.r == 0:
            pos = torch.arange(inp.shape[1], device=inp.device)
            x = self.wte(inp) + self.wpe(pos)
        else:
            x, pos = inp, torch.arange(inp.shape[1], device=inp.device)
        for b in self.blocks:
            x = b(x, pos)[0]
        if self.r == 0:
            return x
        logits = self.ln_f(x) @ self.head.t()
        return F.cross_entropy(logits.float().view(-1, logits.shape[-1]), tgt.reshape(-1))


def windows(i0, n):
    va = common.load_bin("val")
    xy = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(i0, i0 + n)]))
    return xy[:, :-1], xy[:, 1:]


def run_step(st, r, xs, ys, sched, dtype, ev=None):
    """One pipeline step over the micro-batches xs (inputs) and ys (targets). Returns the summed loss (stage 1)."""
    m, dev = len(xs), xs[0].device
    shp = (xs[0].shape[0], T, D)
    keep, total, inflight, peak_inflight = {}, 0.0, 0, 0
    sends = []
    ac = torch.autocast("cuda", dtype=torch.bfloat16) if dtype == "bf16" else torch.autocast("cuda", enabled=False)

    def timed(fn):
        if ev is None:
            return fn()
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record(); out = fn(); b.record(); ev.append((a, b)); return out

    recvs = {}

    def post_recv(i):                       # stage 1 posts the receive of micro-batch i's activations
        buf = torch.empty(shp, device=dev, dtype=torch.float32)
        recvs[i] = (buf, dist.irecv(buf, 0))

    def fwd(i):
        nonlocal inflight, peak_inflight, total
        if r == 0:
            def f():
                with ac:
                    return st(xs[i])
            out = timed(f)
            keep[i] = out; inflight += 1; peak_inflight = max(peak_inflight, inflight)
            sends.append(dist.isend(out.detach().float().contiguous(), 1))
        else:
            if i not in recvs: post_recv(i)
            buf, h = recvs.pop(i); h.wait()
            buf.requires_grad_(True)
            def f():
                with ac:
                    return st(buf, ys[i]) / m
            loss = timed(f)
            keep[i] = (buf, loss); inflight += 1; peak_inflight = max(peak_inflight, inflight)
            total += loss.item() if ev is None else 0.0

    def bwd(i):
        nonlocal inflight
        if r == 0:
            g = torch.empty(shp, device=dev, dtype=torch.float32); dist.irecv(g, 1).wait()
            out = keep.pop(i)
            timed(lambda: out.backward(g.to(out.dtype)))
        else:
            buf, loss = keep.pop(i)
            timed(lambda: loss.backward())
            sends.append(dist.isend(buf.grad.contiguous(), 0))
        inflight -= 1

    if sched == "gpipe":
        for i in range(m): fwd(i)
        for i in range(m): bwd(i)
    else:                                   # 1F1B for two stages
        if r == 0:
            fwd(0)
            for i in range(m):
                if i + 1 < m: fwd(i + 1)
                bwd(i)
        else:
            # NCCL runs point-to-point operations in the order they are posted, so stage 1 must post its receive of
            # micro-batch i + 1 before it sends the gradient of micro-batch i (stage 0 sends forward i + 1 before it
            # receives gradient i); otherwise both GPUs block in a send.
            for i in range(m):
                fwd(i)
                if i + 1 < m: post_recv(i + 1)
                bwd(i)
    for s in sends: s.wait()
    return total, peak_inflight


def sync_tied(st, r):
    """The output layer on stage 1 is a copy of stage 0's embedding: sum their gradients on both GPUs."""
    g = st.wte.weight.grad if r == 0 else st.head.grad
    dist.all_reduce(g)


def worker(r, n, out):
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT="29562")
    torch.cuda.set_device(r); dev = torch.device("cuda", r)
    dist.init_process_group("nccl", rank=r, world_size=n, device_id=dev)
    common.set_deterministic()
    res = {"equality": {}, "sweep": {}}
    # ---------------- (1) equality in fp32: 4 micro-batches of 4 windows
    x, y = windows(0, 16)
    xs, ys = [t.to(dev) for t in x.chunk(4)], [t.to(dev) for t in y.chunk(4)]
    ref = common.load("robin-base", device=dev).float().train()
    lref = 0.0
    for a, b in zip(xs, ys):
        l = ref(a, b)[1] / 4; l.backward(); lref += l.item()
    for sched in ("gpipe", "1f1b"):
        full = common.load("robin-base", device=dev).float().train(); st = Stage(full, r).to(dev)
        tot, pk = run_step(st, r, xs, ys, sched, "fp32")
        sync_tied(st, r)
        lo = 0 if r == 0 else 4
        errs = []
        for j, b in enumerate(st.blocks):
            for p, pr in zip(b.parameters(), ref.blocks[lo + j].parameters()):
                errs.append(((p.grad - pr.grad).norm() / pr.grad.norm()).item())
        ge = st.wte.weight.grad if r == 0 else st.head.grad
        e_emb = ((ge - ref.wte.weight.grad).norm() / ref.wte.weight.grad.norm()).item()
        res["equality"][sched] = dict(loss_pipeline=tot if r == 1 else None, loss_one_gpu=lref, grad_rel_err_max=max(errs),
                                      emb_grad_rel_err=e_emb, peak_inflight=pk)
        del full, st; torch.cuda.empty_cache()
    del ref; torch.cuda.empty_cache()
    # ---------------- (2) the sweep in bf16: micro-batches of 32 windows
    torch.backends.cuda.matmul.allow_tf32 = True
    mb = 32
    full = common.load("robin-base", device=dev).train(); st = Stage(full, r).to(dev)
    for p in list(full.parameters()):
        if not any(p is q for q in st.parameters()):
            p.data = torch.empty(0, device=dev)          # free the parts of the model this stage does not hold
    torch.cuda.empty_cache()
    for sched in ("gpipe", "1f1b"):
        for m in (1, 2, 4, 8, 16):
            x, y = windows(0, mb * m)
            xs, ys = [t.to(dev) for t in x.chunk(m)], [t.to(dev) for t in y.chunk(m)]
            walls, busys, peaks = [], [], []
            for it in range(7):
                st.zero_grad(set_to_none=True); torch.cuda.synchronize(); dist.barrier()
                base = torch.cuda.memory_allocated(dev); torch.cuda.reset_peak_memory_stats(dev)
                ev = []; t0 = time.perf_counter()
                _, pk = run_step(st, r, xs, ys, sched, "bf16", ev)
                sync_tied(st, r)
                torch.cuda.synchronize(); wall = time.perf_counter() - t0
                busy = sum(a.elapsed_time(b) for a, b in ev) / 1e3
                if it >= 2:
                    walls.append(wall); busys.append(busy); peaks.append((torch.cuda.max_memory_allocated(dev) - base) / 1e9)
                dist.barrier()
            w = statistics.median(walls); bz = statistics.median(busys)
            res["sweep"][f"{sched}_m{m}"] = dict(sched=sched, m=m, mb_windows=mb, wall_ms=1e3 * w, busy_ms=1e3 * bz,
                                                 idle_share=1 - bz / w, peak_above_weights_GB=max(peaks), peak_inflight=pk,
                                                 formula_idle=1 / (m + 1))
            del xs, ys; torch.cuda.empty_cache()
    del full, st; torch.cuda.empty_cache()
    # ---------------- (3) one GPU, the same steps with gradient accumulation (rank 0 only)
    if r == 0:
        one = common.load("robin-base", device=dev).train()
        res["one_gpu"] = {}
        for m in (1, 2, 4, 8, 16):
            x, y = windows(0, mb * m)
            xs, ys = [t.to(dev) for t in x.chunk(m)], [t.to(dev) for t in y.chunk(m)]
            walls = []
            for it in range(7):
                one.zero_grad(set_to_none=True); torch.cuda.synchronize(); t0 = time.perf_counter()
                for a, b in zip(xs, ys):
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        l = one(a, b)[1] / m
                    l.backward()
                torch.cuda.synchronize()
                if it >= 2: walls.append(time.perf_counter() - t0)
            res["one_gpu"][f"m{m}"] = dict(m=m, wall_ms=1e3 * statistics.median(walls))
    res["msg_bytes_fp32"] = mb * T * D * 4
    gathered = [None] * n
    dist.all_gather_object(gathered, res)
    if r == 0:
        json.dump(dict(ranks=gathered, torch=torch.__version__, gpu=torch.cuda.get_device_name(dev),
                       note="timings rough: shared machine, two RTX 5090 over PCIe; activations sent in fp32"),
                  open(out, "w"), indent=1)
    dist.destroy_process_group()


if __name__ == "__main__":
    out = os.path.join(HERE, "out", "pp.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    mp.spawn(worker, args=(2, out), nprocs=2, join=True)
    print(open(out).read()[:4000])
