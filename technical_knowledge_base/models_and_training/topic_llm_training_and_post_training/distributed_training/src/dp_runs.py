#!/usr/bin/env python3
"""dp_runs.py: data parallelism and sharding on the course's world, two RTX 5090s (lesson 5).

Run from src/ under the bench lock, both GPUs, one experiment per job (each a few minutes at most):
  CUDA_VISIBLE_DEVICES=0,1 KB_LOCK_DIR=/tmp/kb_locks sh ../../src/world/gpu.sh l5 <world venv python> dp_runs.py <exp>
Experiments (each writes out/<exp>.json):
  equal   robin, the first 1,000 steps of robin-base's own recipe (global batch 64 windows of 256 tokens), five ways:
          one GPU 1 x 64; one GPU 2 x 32 accumulated; DDP 2 ranks x 32; one GPU 4 x 16 accumulated;
          DDP 2 ranks x (2 x 16 accumulated). Every step's loss, gradient norm, and the final weights compared.
  coll    the collectives (all-reduce, reduce-scatter, all-gather) timed on 1 MB to 1 GB of fp32 numbers:
          algorithm bandwidth and bus bandwidth (nccl-tests' definitions), and all-reduce against reduce-scatter
          followed by all-gather on robin's and heron's gradient sizes.
  speed   robin and heron: tokens per second on one GPU and on two with DDP (same batch per GPU, and same global
          batch), DDP's bucket size from 1 MB to one bucket (no overlap), backward time, all-reduce time alone.
  zero    heron, two ranks: DDP (stage 0, and with gradient_as_bucket_view), ZeRO-1 and ZeRO-2 written out here
          by hand with reduce-scatter and all-gather, ZeRO-3 as PyTorch's FSDP2 (fully_shard), and FSDP2 without
          resharding after the forward pass; memory per rank at fixed points of a step, peak, step time, losses.
  big     a 2.3-billion-weight model of the same design (width 3,072, 20 layers; built only for this, never
          trained beyond 20 steps): one GPU runs out of memory; FSDP2 over two GPUs trains it (20 steps).
  overlap robin (64 windows per GPU) and heron (32): plain DDP, the hand-written hook, DDP with the waiting moved,
          DDP with no sending; one step of each profiled; the stream test (matrix products beside an all-reduce).
  overlap32  plain DDP and the hook at robin-base's 32 windows per GPU, with a one-GPU reference (review round 3).
  timeline   one step's timeline at 32 and 64 windows per GPU from CUDA events, all rows and the one-GPU reference
          in one job; the all-reduce alone (review round 4).
  resume  robin under FSDP2: a run of 300 steps; a run saved at step 150 with torch.distributed.checkpoint (each
          rank writes its own shard) and killed at step 200; a new run resumed from the checkpoint to 300.
          Compared bit for bit; then resumed without the optimizer state, and with the data position lost.
Data: robin-base's own window order (the world's seed-0 permutation of the training windows); step k takes windows
k*64 .. k*64+63 and rank r (or micro-batch r) its share of them in order, so every variant sees the same tokens.
Settings: the world's (bf16 autocast, fp32 weights, AdamW 0.9/0.95 fused, weight decay 0.1 on matrices, clip 1.0,
peak 1.5e-3 for robin and 4e-4 for heron, 300 warmup steps, cosine over robin-base's 29,651 steps; TF32 off).
Timings are rough: a shared machine, two consumer GPUs on PCIe, no NVLink.
"""
import hashlib, json, math, os, signal, sys, time

import numpy as np
import torch
import torch.distributed as dist
import torch.multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
from pretrain import lr_at, param_groups  # noqa: E402

OUT = os.path.join(HERE, "out")
SCR = os.path.join(C.KB, "l5")                 # big scratch (checkpoints, weights for comparison), outside the repo
PEAK = {"robin": 1.5e-3, "heron": 4e-4, "big": 1e-4}
TOTAL = 29651                                  # robin-base's step count: the schedule the first steps follow
GB = 1e9


# ------------------------------------------------------------------------------------------------ helpers
def setup(rank, world, port):
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port))
    dev = torch.device("cuda", rank)
    torch.cuda.set_device(dev)
    dist.init_process_group("nccl", rank=rank, world_size=world, device_id=dev)
    C.set_deterministic()
    return dev


_tr, _perm = None, None


def windows(step, lo, hi, B=64, dev="cuda"):
    """Windows lo..hi-1 of step `step` (robin-base's order), as a (hi-lo, 257) int64 tensor."""
    global _tr, _perm
    if _tr is None:
        _tr = C.load_bin("train")
        _perm = np.random.default_rng(0).permutation((len(_tr) - 1) // C.CTX)
    ix = _perm[step * B + lo: step * B + hi]
    return torch.from_numpy(np.stack([_tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev)


def fwd_loss(model, xy):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        return model(xy[:, :-1], xy[:, 1:])[1]


def sha(model):
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode()); h.update(v.detach().float().cpu().numpy().tobytes())
    return h.hexdigest()


def full_sha(model):
    """sha256 of the whole weights of an FSDP2 model (gathered), same as sha() of an ordinary model."""
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        t = v.full_tensor() if hasattr(v, "full_tensor") else v
        h.update(k.encode()); h.update(t.detach().float().cpu().numpy().tobytes())
    return h.hexdigest()


def mb(x):
    return round(x / 2**20, 2)


def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump(obj, f, indent=1)
    print("wrote", name, flush=True)


def gather_losses(vals):
    """Every rank's per-micro-batch losses (float32), on rank order; the logged loss is their mean (float64)."""
    t = torch.tensor(vals, dtype=torch.float32, device="cuda")
    out = [torch.empty_like(t) for _ in range(dist.get_world_size())]
    dist.all_gather(out, t)
    return [float(x) for o in out for x in o.tolist()]


# ------------------------------------------------------------------------------------------------ equal
STEPS_EQ = 1000


def train_eq(model, opt, step_fn, steps, log):
    for k in range(steps):
        lr = lr_at(k, TOTAL, PEAK["robin"], 300, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        mbl = step_fn(k)
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        log["loss"].append(float(np.mean(np.array(mbl, dtype=np.float64))))
        log["mb_losses"].append(mbl); log["grad_norm"].append(float(gn))


def eq_single(n_micro, steps=STEPS_EQ):
    torch.cuda.set_device(0)
    C.set_deterministic()
    model = C.build("robin", "cuda", 0)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK["robin"], betas=(0.9, 0.95), eps=1e-8, fused=True)
    per = 64 // n_micro

    def step_fn(k):
        out = []
        for j in range(n_micro):
            loss = fwd_loss(model, windows(k, j * per, (j + 1) * per))
            (loss / n_micro).backward(); out.append(float(loss))
        return out
    log = {"loss": [], "mb_losses": [], "grad_norm": []}
    t0 = time.time(); train_eq(model, opt, step_fn, steps, log); log["wall_s"] = round(time.time() - t0, 1)
    log["sha"] = sha(model); log["heldout_512"] = C.heldout_loss(model, 512)
    torch.save(model.state_dict(), os.path.join(SCR, f"eq_single_{n_micro}.pt"))
    return log


def eq_ddp_worker(rank, world, n_micro, res):
    from torch.nn.parallel import DistributedDataParallel as DDP
    setup(rank, world, 29571 + n_micro)
    model = C.build("robin", "cuda", 0)
    ddp = DDP(model, device_ids=[rank])
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK["robin"], betas=(0.9, 0.95), eps=1e-8, fused=True)
    per_rank = 64 // world; per = per_rank // n_micro

    def step_fn(k):
        out = []
        for j in range(n_micro):
            lo = rank * per_rank + j * per
            xy = windows(k, lo, lo + per)
            if j < n_micro - 1:
                with ddp.no_sync():
                    loss = fwd_loss(ddp, xy); (loss / n_micro).backward()
            else:
                loss = fwd_loss(ddp, xy); (loss / n_micro).backward()
            out.append(float(loss))
        return gather_losses(out)
    log = {"loss": [], "mb_losses": [], "grad_norm": []}
    t0 = time.time(); train_eq(model, opt, step_fn, STEPS_EQ, log); log["wall_s"] = round(time.time() - t0, 1)
    log["sha"] = sha(model)
    w1 = [p.detach().clone() for p in model.parameters()]
    same = torch.tensor([1.0], device="cuda")
    other = [torch.empty_like(p) for p in w1]
    # do the two ranks hold the same weights at the end? (they must: every step applies the same averaged gradient)
    for p, o in zip(w1, other):
        o.copy_(p); dist.broadcast(o, 0)
        if not torch.equal(o, p):
            same[0] = 0.0
    dist.all_reduce(same, op=dist.ReduceOp.MIN)
    log["ranks_identical"] = bool(same.item() == 1.0)
    if rank == 0:
        log["heldout_512"] = C.heldout_loss(model, 512)
        torch.save(model.state_dict(), os.path.join(SCR, f"eq_ddp_{n_micro}.pt"))
        res.update(log)
    dist.destroy_process_group()


def run_equal():
    os.makedirs(SCR, exist_ok=True)
    out = {"steps": STEPS_EQ, "global_batch_windows": 64, "torch": torch.__version__,
           "gpu": torch.cuda.get_device_name(0)}
    out["one_gpu_1x64"] = eq_single(1)
    out["one_gpu_2x32"] = eq_single(2)
    out["one_gpu_4x16"] = eq_single(4)
    for n_micro, key in [(1, "ddp_2x32"), (2, "ddp_2x2x16")]:
        with mp.Manager() as m:
            res = m.dict()
            mp.spawn(eq_ddp_worker, args=(2, n_micro, res), nprocs=2, join=True)
            out[key] = dict(res)
    # compare
    ref = json.load(open(os.path.join(WORLD, "runs", "robin-base.json")))
    out["robin_base_rows"] = [r for r in ref["rows"] if r["step"] <= STEPS_EQ]
    cmp = {}
    for a, b in [("one_gpu_2x32", "ddp_2x32"), ("one_gpu_1x64", "one_gpu_2x32"), ("one_gpu_4x16", "ddp_2x2x16"),
                 ("one_gpu_2x32", "one_gpu_4x16"), ("ddp_2x32", "ddp_2x2x16")]:
        la, lb = np.array(out[a]["loss"]), np.array(out[b]["loss"])
        d = np.abs(la - lb)
        first = int(np.argmax(d > 0)) if (d > 0).any() else None
        wa = torch.load(os.path.join(SCR, ("eq_single_%d.pt" % {"one_gpu_1x64": 1, "one_gpu_2x32": 2, "one_gpu_4x16": 4}[a])
                                          if a.startswith("one") else ("eq_ddp_%d.pt" % {"ddp_2x32": 1, "ddp_2x2x16": 2}[a])))
        wb = torch.load(os.path.join(SCR, ("eq_single_%d.pt" % {"one_gpu_1x64": 1, "one_gpu_2x32": 2, "one_gpu_4x16": 4}[b])
                                          if b.startswith("one") else ("eq_ddp_%d.pt" % {"ddp_2x32": 1, "ddp_2x2x16": 2}[b])))
        rel = max(float((wa[k].float() - wb[k].float()).norm() / wb[k].float().norm()) for k in wa)
        cmp[a + "_vs_" + b] = {"identical_losses": bool((d == 0).all()), "max_abs_loss_diff": float(d.max()),
                               "first_step_differing": first, "mean_abs_loss_diff_last100": float(d[-100:].mean()),
                               "weights_identical": out[a]["sha"] == out[b]["sha"], "max_rel_weight_diff": rel,
                               "heldout_512": [out[a]["heldout_512"], out[b]["heldout_512"]]}
    out["compare"] = cmp
    # does one GPU 1 x 64 reproduce robin-base's own logged losses (100-step means)?
    la = np.array(out["one_gpu_1x64"]["loss"])
    out["vs_robin_base_log"] = [{"step": r["step"], "robin_base": r["loss"], "here": round(float(la[r["step"] - 100:r["step"]].mean()), 5)}
                                for r in out["robin_base_rows"]]
    for k in ("one_gpu_1x64", "one_gpu_2x32", "one_gpu_4x16", "ddp_2x32", "ddp_2x2x16"):
        out[k].pop("mb_losses", None)
    write("equal", out)


# ------------------------------------------------------------------------------------------------ coll
def coll_worker(rank, world, res):
    setup(rank, world, 29581)
    out = {"sizes": []}
    sizes = [2**k for k in range(20, 31)]               # 1 MiB .. 1 GiB of fp32 numbers
    sizes += [27_435_520 * 4, 205_882_368 * 4]          # robin's and heron's gradients, fp32
    for S in sizes:
        n = S // 4 // world * world
        x = torch.ones(n, device="cuda"); shard = torch.empty(n // world, device="cuda")
        full = torch.empty(n, device="cuda")
        row = {"bytes": n * 4}
        for name, fn in [("all_reduce", lambda: dist.all_reduce(x)),
                         ("reduce_scatter", lambda: dist.reduce_scatter_tensor(shard, x)),
                         ("all_gather", lambda: dist.all_gather_into_tensor(full, shard)),
                         ("rs_then_ag", lambda: (dist.reduce_scatter_tensor(shard, x), dist.all_gather_into_tensor(full, shard)))]:
            iters = 20 if n * 4 <= 2**28 else 8
            for _ in range(3):
                fn()
            torch.cuda.synchronize(); dist.barrier(); torch.cuda.synchronize()
            t0 = time.perf_counter()
            for _ in range(iters):
                fn()
            torch.cuda.synchronize()
            t = (time.perf_counter() - t0) / iters
            row[name + "_ms"] = round(t * 1e3, 4)
        S_ = n * 4
        row["algbw_GBs_all_reduce"] = round(S_ / row["all_reduce_ms"] / 1e6, 3)
        row["busbw_GBs_all_reduce"] = round(S_ / row["all_reduce_ms"] / 1e6 * 2 * (world - 1) / world, 3)
        row["busbw_GBs_reduce_scatter"] = round(S_ / row["reduce_scatter_ms"] / 1e6 * (world - 1) / world, 3)
        row["busbw_GBs_all_gather"] = round(S_ / row["all_gather_ms"] / 1e6 * (world - 1) / world, 3)
        out["sizes"].append(row)
        del x, shard, full
    # a simple one-way copy GPU 0 -> GPU 1 through NCCL send/recv (the link's one-direction rate)
    n = 2**28 // 4
    t = torch.ones(n, device="cuda")
    for _ in range(3):
        (dist.send(t, 1) if rank == 0 else dist.recv(t, 0))
    torch.cuda.synchronize(); dist.barrier()
    t0 = time.perf_counter()
    for _ in range(10):
        (dist.send(t, 1) if rank == 0 else dist.recv(t, 0))
    torch.cuda.synchronize()
    out["sendrecv_256MiB_GBs"] = round(2**28 * 10 / (time.perf_counter() - t0) / 1e9, 3)
    out["p2p_access"] = torch.cuda.can_device_access_peer(0, 1) if rank == 0 else None
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def run_coll():
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(coll_worker, args=(2, res), nprocs=2, join=True)
        out = dict(res)
    out["note"] = ("busbw = algbw x 2(n-1)/n for all-reduce, x (n-1)/n for reduce-scatter and all-gather, with algbw = "
                   "bytes of the whole tensor / time (nccl-tests PERFORMANCE.md); n = 2 here. Rough: shared machine.")
    import subprocess
    out["nvidia_smi_topo"] = subprocess.run(["nvidia-smi", "topo", "-m"], capture_output=True, text=True).stdout
    out["pcie"] = subprocess.run(["nvidia-smi", "--query-gpu=pcie.link.gen.max,pcie.link.width.max,pcie.link.width.current",
                                  "--format=csv"], capture_output=True, text=True).stdout
    write("coll", out)


# ------------------------------------------------------------------------------------------------ speed
def time_steps(step, n=20, warm=5):
    for _ in range(warm):
        step()
    torch.cuda.synchronize()
    if dist.is_initialized():
        dist.barrier(); torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(n):
        step()
    torch.cuda.synchronize()
    return (time.perf_counter() - t0) / n


def make_step(model, opt, xy, wrapped=None):
    m = wrapped or model

    def step():
        loss = fwd_loss(m, xy); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
    return step


def speed_single(size, b):
    torch.cuda.set_device(0)
    model = C.build(size, "cuda", 0)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-5, betas=(0.9, 0.95), fused=True)
    xy = windows(0, 0, b)
    t = time_steps(make_step(model, opt, xy))
    # forward and backward alone (CUDA events), to know how much time an all-reduce could hide behind
    ev = [torch.cuda.Event(enable_timing=True) for _ in range(3)]
    fw, bw = [], []
    for _ in range(10):
        ev[0].record(); loss = fwd_loss(model, xy); ev[1].record(); loss.backward(); ev[2].record()
        torch.cuda.synchronize(); fw.append(ev[0].elapsed_time(ev[1])); bw.append(ev[1].elapsed_time(ev[2]))
        opt.zero_grad(set_to_none=True)
    return {"step_ms": round(t * 1e3, 2), "tok_per_s": round(b * C.CTX / t), "forward_ms": round(float(np.median(fw)), 2),
            "backward_ms": round(float(np.median(bw)), 2)}


def speed_worker(rank, world, size, b, res):
    from torch.nn.parallel import DistributedDataParallel as DDP
    setup(rank, world, 29591 + (size == "heron"))
    out = {}
    nparam = C.n_params(size)["total"]
    for cap in [1, 5, 25, 100, 100000]:
        model = C.build(size, "cuda", 0)
        ddp = DDP(model, device_ids=[rank], bucket_cap_mb=cap, gradient_as_bucket_view=True)
        opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-5, betas=(0.9, 0.95), fused=True)
        for per, key in [(b, "same_per_gpu"), (b // 2, "same_global")]:
            xy = windows(0, rank * per, (rank + 1) * per)
            t = time_steps(make_step(model, opt, xy, ddp))
            out[f"cap{cap}_{key}"] = {"step_ms": round(t * 1e3, 2), "tok_per_s_total": round(world * per * C.CTX / t)}
        del ddp, opt, model
        torch.cuda.empty_cache()
    # the all-reduce of the whole gradient alone (one flat fp32 tensor)
    g = torch.ones(nparam, device="cuda")
    t = time_steps(lambda: dist.all_reduce(g), n=10, warm=3)
    out["allreduce_all_grads_ms"] = round(t * 1e3, 2)
    out["grad_bytes"] = nparam * 4
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def run_speed():
    out = {"note": "rough timings, shared machine; two RTX 5090 on PCIe (no NVLink); bf16 autocast, fused AdamW"}
    for size, b in [("robin", 64), ("heron", 32)]:
        r = {"batch_per_gpu": b, "one_gpu": speed_single(size, b), "one_gpu_half": speed_single(size, b // 2)}
        torch.cuda.empty_cache()
        with mp.Manager() as m:
            res = m.dict()
            mp.spawn(speed_worker, args=(2, size, b, res), nprocs=2, join=True)
            r["ddp"] = dict(res)
        out[size] = r
    write("speed", out)


# ------------------------------------------------------------------------------------------------ zero
class Zero12:
    """ZeRO stage 1 or 2, written out: every weight stays whole on every rank (fp32); rank r owns elements
    [r*k, (r+1)*k) of each weight tensor (k = numel / n). The optimizer is given only those elements (views into
    the whole weight, so updating them updates the weight in place) and so keeps AdamW's m and v for them only;
    after the update the ranks all-gather the updated pieces in place into every rank's whole weight.
    Stage 1: backward builds the whole gradient, kept until zero_grad; after backward an in-place reduce-scatter
    leaves each rank the averaged gradient of its own elements in its own slice of that gradient.
    Stage 2: as soon as backward has finished a weight's gradient, it is reduce-scattered into a new tensor of 1/n
    of its size and the whole gradient is freed, so the whole gradient never exists all at once."""

    def __init__(self, model, stage, lr, wd=0.1):
        self.model, self.stage = model, stage
        self.n, self.r = dist.get_world_size(), dist.get_rank()
        self.params = list(model.parameters())
        self.shard = {}
        dec, nod = [], []
        for p in self.params:
            assert p.numel() % self.n == 0
            k = p.numel() // self.n
            s = p.detach().reshape(-1)[self.r * k:(self.r + 1) * k]       # a view: this rank's own elements
            self.shard[p] = s
            (dec if p.dim() >= 2 else nod).append(s)
            if stage == 2:
                p.register_post_accumulate_grad_hook(self._hook)
        self.opt = torch.optim.AdamW([{"params": dec, "weight_decay": wd}, {"params": nod, "weight_decay": 0.0}],
                                     lr=lr, betas=(0.9, 0.95), eps=1e-8, fused=True)

    def _hook(self, p):                              # stage 2: reduce-scatter now, then free the whole gradient
        s = self.shard[p]
        g = torch.empty_like(s)
        dist.reduce_scatter_tensor(g, p.grad.reshape(-1), op=dist.ReduceOp.AVG)
        s.grad = g
        p.grad = None

    def step(self, clip=1.0):
        if self.stage == 1:                          # stage 1: in-place reduce-scatter after backward
            for p in self.params:
                flat = p.grad.reshape(-1)
                k = flat.numel() // self.n
                own = flat[self.r * k:(self.r + 1) * k]
                dist.reduce_scatter_tensor(own, flat, op=dist.ReduceOp.AVG)
                self.shard[p].grad = own
        sq = torch.zeros((), device="cuda")          # global gradient norm from the shards
        for s in self.shard.values():
            sq += s.grad.float().pow(2).sum()
        dist.all_reduce(sq)
        norm = sq.sqrt()
        coef = torch.clamp(clip / (norm + 1e-6), max=1.0)
        for s in self.shard.values():
            s.grad.mul_(coef)
        self.opt.step()
        for p in self.params:                        # all-gather the updated pieces into every rank's whole weight
            dist.all_gather_into_tensor(p.data.reshape(-1), self.shard[p])
        return float(norm)

    def zero_grad(self):
        for p in self.params:
            p.grad = None
        for s in self.shard.values():
            s.grad = None

    def set_lr(self, lr):
        for g in self.opt.param_groups:
            g["lr"] = lr


def zero_worker(rank, world, mode, b, steps, res):
    from torch.nn.parallel import DistributedDataParallel as DDP
    setup(rank, world, 29601 + ["ddp", "ddp_view", "zero1", "zero2", "fsdp", "fsdp_noreshard"].index(mode))
    size = "heron"
    model = C.build(size, "cuda", 0)
    torch.cuda.synchronize()
    mem = {"weights_only": torch.cuda.memory_allocated()}
    if mode.startswith("ddp"):
        fwdm = DDP(model, device_ids=[rank], gradient_as_bucket_view=(mode == "ddp_view"))
        opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK[size], betas=(0.9, 0.95), eps=1e-8, fused=True)
        z = None
    elif mode in ("zero1", "zero2"):
        fwdm = model
        z = Zero12(model, int(mode[-1]), PEAK[size])
    else:                                            # fsdp: ZeRO-3 (reshard after forward) or without resharding
        from torch.distributed.fsdp import fully_shard
        from torch.distributed.device_mesh import init_device_mesh
        mesh = init_device_mesh("cuda", (world,))
        rf = (mode == "fsdp")
        for blk in model.blocks:
            fully_shard(blk, mesh=mesh, reshard_after_forward=rf)
        fully_shard(model, mesh=mesh, reshard_after_forward=rf)
        fwdm = model
        opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK[size], betas=(0.9, 0.95), eps=1e-8, fused=True)
        z = None
    torch.cuda.synchronize()
    mem["after_wrap"] = torch.cuda.memory_allocated()
    losses, gns, times = [], [], []
    for k in range(steps):
        lr = lr_at(k, TOTAL, PEAK[size], 300, "cosine")
        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats(); t0 = time.perf_counter()
        xy = windows(k, rank * b, (rank + 1) * b)
        loss = fwd_loss(fwdm, xy)
        if k == steps - 1:
            torch.cuda.synchronize(); mem["after_forward"] = torch.cuda.memory_allocated()
        loss.backward()
        if k == steps - 1:
            torch.cuda.synchronize(); mem["after_backward"] = torch.cuda.memory_allocated()
        if z is not None:
            z.set_lr(lr); gn = z.step()
        else:
            for g in opt.param_groups:
                g["lr"] = lr
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            gn = float(gn.full_tensor()) if hasattr(gn, "full_tensor") else float(gn)
            opt.step()
        torch.cuda.synchronize()
        if k == steps - 1:
            mem["after_step"] = torch.cuda.memory_allocated()      # weights, gradients, m and v: the model states
        (z.zero_grad() if z is not None else opt.zero_grad(set_to_none=True))
        torch.cuda.synchronize(); times.append(time.perf_counter() - t0)
        if k == steps - 1:
            mem["after_zero_grad"] = torch.cuda.memory_allocated()
            mem["peak_step"] = torch.cuda.max_memory_allocated()
        losses.append(gather_losses([float(loss.detach())]))
        gns.append(gn)
    out = {"mode": mode, "batch_per_rank": b, "mem_bytes": mem, "mem_GB": {k: round(v / GB, 3) for k, v in mem.items()},
           "step_ms_median_after_2": round(float(np.median(times[2:])) * 1e3, 1), "losses": losses, "grad_norms": gns,
           "params": sum(p.numel() for p in model.parameters()) if not mode.startswith("fsdp") else 205882368}
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def run_zero():
    out = {"size": "heron", "params": 205882368, "note": "memory from torch.cuda.memory_allocated on rank 0, in bytes "
           "and GB (10^9); at the last of the steps; step time rough (shared machine, PCIe)"}
    b, steps = 32, 8
    for mode in ["ddp", "ddp_view", "zero1", "zero2", "fsdp", "fsdp_noreshard"]:
        with mp.Manager() as m:
            res = m.dict()
            mp.spawn(zero_worker, args=(2, mode, b, steps, res), nprocs=2, join=True)
            out[mode] = dict(res)
        print(mode, out[mode]["mem_GB"], out[mode]["step_ms_median_after_2"], flush=True)
    write("zero", out)


# ------------------------------------------------------------------------------------------------ big
BIG = dict(d_model=3072, n_layer=20, n_head=24)
BIG_STEPS = 20


def big_config():
    from tiny_gpt import GPTConfig
    return GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **BIG)


def big_single():
    from tiny_gpt import GPT
    torch.cuda.set_device(0)
    C.set_deterministic()
    torch.manual_seed(0)
    model = GPT(big_config())
    n = sum(p.numel() for p in model.parameters())
    out = {"params": n, "phase": None}
    try:
        model.cuda(); out["after_weights_GB"] = round(torch.cuda.memory_allocated() / GB, 2); out["phase"] = "forward"
        opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK["big"], betas=(0.9, 0.95), fused=True)
        for k in range(2):
            out["phase"] = f"step {k + 1} forward"
            loss = fwd_loss(model, windows(k, 0, 8))
            out["phase"] = f"step {k + 1} backward"; loss.backward()
            out["after_backward_GB"] = round(torch.cuda.memory_allocated() / GB, 2)
            out["phase"] = f"step {k + 1} optimizer step"; opt.step(); opt.zero_grad(set_to_none=True)
        out["phase"] = "fitted"
    except torch.OutOfMemoryError as e:
        out["oom"] = True
        out["oom_message"] = str(e).split("\n")[0][:300]
        out["allocated_at_oom_GB"] = round(torch.cuda.memory_allocated() / GB, 2)
    out["gpu_total_GB"] = round(torch.cuda.get_device_properties(0).total_memory / GB, 2)
    return out


def big_worker(rank, world, res):
    from tiny_gpt import GPT
    from torch.distributed.fsdp import fully_shard
    from torch.distributed.device_mesh import init_device_mesh
    setup(rank, world, 29661)
    torch.manual_seed(0)
    model = GPT(big_config())                         # built on the CPU (9 GB of fp32), then sharded onto the GPU
    mesh = init_device_mesh("cuda", (world,))
    for blk in model.blocks:
        fully_shard(blk, mesh=mesh)
    fully_shard(model, mesh=mesh)
    torch.cuda.synchronize()
    out = {"after_shard_GB": round(torch.cuda.memory_allocated() / GB, 3)}
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK["big"], betas=(0.9, 0.95), eps=1e-8, fused=True)
    losses, times = [], []
    for k in range(BIG_STEPS):
        lr = lr_at(k, 300, PEAK["big"], 20, "cosine")  # warmup over the 20 steps run
        for g in opt.param_groups:
            g["lr"] = lr
        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats(); t0 = time.perf_counter()
        loss = fwd_loss(model, windows(k, rank * 8, rank * 8 + 8))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        torch.cuda.synchronize()
        if k == BIG_STEPS - 1:
            out["after_step_GB"] = round(torch.cuda.memory_allocated() / GB, 3)
        opt.zero_grad(set_to_none=True)
        torch.cuda.synchronize(); times.append(time.perf_counter() - t0)
        losses.append(gather_losses([float(loss.detach())]))
        if k == BIG_STEPS - 1:
            out["peak_GB"] = round(torch.cuda.max_memory_allocated() / GB, 3)
    out.update(losses=losses, step_s_median=round(float(np.median(times[2:])), 3))
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def big_single_proc(rank, res):
    res.update(big_single())


def run_big():
    out = {"config": BIG, "note": "a size made only for this measurement, never trained beyond 20 steps"}
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(big_single_proc, args=(res,), nprocs=1, join=True)
        out["one_gpu"] = dict(res)
    print(out["one_gpu"], flush=True)
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(big_worker, args=(2, res), nprocs=2, join=True)
        out["fsdp_two_gpus"] = dict(res)
    write("big", out)


# ------------------------------------------------------------------------------------------------ resume
R_STEPS, R_SAVE, R_KILL = 300, 150, 200


def resume_worker(rank, world, mode, res):
    """mode: full (0..300), save (0..200, checkpoint at 150, then killed), resume (150..300 from the checkpoint),
    resume_no_opt (weights only, a fresh AdamW), resume_no_data (data position lost: restarts at window 0)."""
    import torch.distributed.checkpoint as dcp
    from torch.distributed.checkpoint.state_dict import (get_state_dict, set_state_dict, get_model_state_dict,
                                                         set_model_state_dict)
    from torch.distributed.fsdp import fully_shard
    from torch.distributed.device_mesh import init_device_mesh
    setup(rank, world, 29701 + ["full", "save", "resume", "resume_no_opt", "resume_no_data"].index(mode))
    mesh = init_device_mesh("cuda", (world,))
    model = C.build("robin", "cuda", 0)
    for blk in model.blocks:
        fully_shard(blk, mesh=mesh)
    fully_shard(model, mesh=mesh)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=PEAK["robin"], betas=(0.9, 0.95), eps=1e-8, fused=True)
    ck = os.path.join(SCR, "ckpt_step150")
    start, data_off = 0, 0
    if mode.startswith("resume"):
        if mode == "resume_no_opt":                   # weights only: a fresh AdamW (no m, v, step count)
            state = {"model": get_model_state_dict(model)}
            dcp.load(state, checkpoint_id=ck)
            set_model_state_dict(model, state["model"])
        else:
            sd_m, sd_o = get_state_dict(model, opt)
            state = {"model": sd_m, "optim": sd_o}
            dcp.load(state, checkpoint_id=ck)
            set_state_dict(model, opt, model_state_dict=state["model"], optim_state_dict=state["optim"])
        tr = torch.load(os.path.join(ck, f"trainer_rank{rank}.pt"), weights_only=False)
        start = tr["step"]
        torch.set_rng_state(tr["rng_cpu"]); torch.cuda.set_rng_state(tr["rng_cuda"])
        if mode == "resume_no_data":
            data_off = -start                         # the data position is lost: windows from the start again
    losses = {}
    end = R_KILL if mode == "save" else R_STEPS
    for k in range(start, end):
        lr = lr_at(k, TOTAL, PEAK["robin"], 300, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        loss = fwd_loss(model, windows(k + data_off, rank * 32, rank * 32 + 32))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        losses[k + 1] = float(np.mean(np.array(gather_losses([float(loss.detach())]), dtype=np.float64)))
        if mode == "save" and k + 1 == R_SAVE:
            sd_m, sd_o = get_state_dict(model, opt)
            t0 = time.perf_counter()
            dcp.save({"model": sd_m, "optim": sd_o}, checkpoint_id=ck)
            torch.save({"step": k + 1, "rng_cpu": torch.get_rng_state(), "rng_cuda": torch.cuda.get_rng_state()},
                       os.path.join(ck, f"trainer_rank{rank}.pt"))
            dist.barrier()
            if rank == 0:
                files = sorted(os.listdir(ck))
                res["ckpt_files"] = {f: os.path.getsize(os.path.join(ck, f)) for f in files}
                res["save_s"] = round(time.perf_counter() - t0, 3)
    if mode == "save":                               # killed: no clean shutdown, nothing saved after step 150
        if rank == 0:
            res["losses"] = losses
        time.sleep(1)
        os.kill(os.getpid(), signal.SIGKILL)
    sha_ = full_sha(model)
    if rank == 0:
        res["losses"] = losses; res["sha"] = sha_
    dist.destroy_process_group()


def run_resume():
    import shutil
    shutil.rmtree(os.path.join(SCR, "ckpt_step150"), ignore_errors=True)
    out = {"steps": R_STEPS, "save_at": R_SAVE, "killed_at": R_KILL}
    for mode in ["full", "save", "resume", "resume_no_opt", "resume_no_data"]:
        with mp.Manager() as m:
            res = m.dict()
            try:
                mp.spawn(resume_worker, args=(2, mode, res), nprocs=2, join=True)
                out[mode] = dict(res); out[mode]["exit"] = "clean"
            except Exception as e:                    # the "save" run is killed on purpose
                out[mode] = dict(res); out[mode]["exit"] = type(e).__name__ + ": " + str(e)[:200]
        print(mode, out[mode].get("exit"), flush=True)
    full = {int(k): v for k, v in out["full"]["losses"].items()}
    for mode in ["save", "resume", "resume_no_opt", "resume_no_data"]:
        l = {int(k): v for k, v in out[mode]["losses"].items()}
        common_steps = sorted(set(l) & set(full))
        d = [abs(l[s] - full[s]) for s in common_steps]
        out[mode]["vs_full"] = {"steps_compared": [common_steps[0], common_steps[-1]], "identical": all(x == 0 for x in d),
                                "max_abs_diff": max(d), "diff_at": {s: l[s] - full[s] for s in common_steps if s in (151, 152, 160, 200, 250, 300)}}
    out["resume"]["weights_identical_to_full"] = out["resume"]["sha"] == out["full"]["sha"]
    for mode in ["full", "save", "resume", "resume_no_opt", "resume_no_data"]:
        out[mode]["losses"] = {k: v for k, v in out[mode]["losses"].items() if int(k) % 10 == 0 or int(k) in (151, 152, 153)}
    write("resume", out)


# ------------------------------------------------------------------------------------------------ overlap
def overlap_worker(rank, world, res, configs=(("robin", 64), ("heron", 32)), modes=("ddp", "hand", "ddp_eager_hook", "ddp_no_comm"), plain=True):
    """Does the gradient all-reduce run while backward computes? On robin and heron (batch 64 and 32 per GPU):
    DDP as it comes (25 MB buckets); every gradient all-reduced by hand from a hook as soon as backward finishes it,
    waiting for all of them only before the optimizer step; DDP's buckets kept but with a comm hook that launches the
    bucket's all-reduce and hands DDP an already-finished future (the waiting moved to the end of backward); DDP
    with a hook that sends nothing (no communication at all). One step of DDP and of the hand-written version
    profiled: how many compute kernels started while an all-reduce kernel was running. Plus a plain test: 40 big
    matrix products with the all-reduce of robin's gradient running beside them."""
    from torch.nn.parallel import DistributedDataParallel as DDP
    setup(rank, world, 29611)
    out = {}
    a = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
    g = torch.ones(27_435_520, device="cuda")

    def mm():
        for _ in range(40):
            a @ a

    def both():
        w = dist.all_reduce(g, async_op=True); mm(); w.wait()
    if plain:                                        # the stream test, once
        out["plain"] = {"matmuls_ms": round(time_steps(mm, n=10, warm=3) * 1e3, 2),
                    "allreduce_ms": round(time_steps(lambda: dist.all_reduce(g), n=10, warm=3) * 1e3, 2),
                    "both_ms": round(time_steps(both, n=10, warm=3) * 1e3, 2)}
    del a, g

    def profile_overlap(step):
        from torch.profiler import profile, ProfilerActivity
        torch.cuda.synchronize()
        with profile(activities=[ProfilerActivity.CUDA]) as pr:
            step(); torch.cuda.synchronize()
        ev = [e for e in pr.events() if e.device_type.name == "CUDA"]
        nccl = [(e.time_range.start, e.time_range.end) for e in ev if "nccl" in e.name.lower()]
        comp = [e.time_range.start for e in ev if "nccl" not in e.name.lower()]
        return {"allreduce_kernels": len(nccl), "compute_kernels": len(comp),
                "compute_kernels_started_during_allreduce": sum(1 for c in comp if any(a0 <= c < a1 for a0, a1 in nccl))}

    for size, b in configs:
        xy = windows(0, rank * b, (rank + 1) * b)
        r = {}
        for mode in modes:
            model = C.build(size, "cuda", 0)
            opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-5, betas=(0.9, 0.95), fused=True)
            works, hooks = [], []
            if mode == "hand":
                def hk(p):
                    p.grad.div_(world); works.append(dist.all_reduce(p.grad, async_op=True))
                hooks = [p.register_post_accumulate_grad_hook(hk) for p in model.parameters()]
                fm = model
            else:
                fm = DDP(model, device_ids=[rank], gradient_as_bucket_view=True)
                if mode == "ddp_eager_hook":
                    def eager(state, bucket):
                        buf = bucket.buffer(); buf.div_(world)
                        works.append(dist.all_reduce(buf, async_op=True))
                        fut = torch.futures.Future(); fut.set_result(buf); return fut
                    fm.register_comm_hook(None, eager)
                if mode == "ddp_no_comm":
                    def noop(state, bucket):
                        fut = torch.futures.Future(); fut.set_result(bucket.buffer()); return fut
                    fm.register_comm_hook(None, noop)

            def step():
                loss = fwd_loss(fm, xy); loss.backward()
                for wk in works:
                    wk.wait()
                works.clear()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); opt.zero_grad(set_to_none=True)
            r[mode] = {"step_ms": round(time_steps(step) * 1e3, 2)}
            if mode in ("ddp", "hand"):
                r[mode]["profile"] = profile_overlap(step)
            for h in hooks:
                h.remove()
            del fm, model, opt
            torch.cuda.empty_cache()
        out[size] = r
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def run_overlap():
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(overlap_worker, args=(2, res), nprocs=2, join=True)
        out = dict(res)
    out["note"] = "rough timings, shared machine; batch 64 (robin) and 32 (heron) windows per GPU; bf16 autocast"
    write("overlap", out)

def run_overlap32():
    """Round 3 of the review: the hand-written overlap at robin-base's own batch (32 windows per GPU, 64 in all),
    beside plain DDP at the same batch, with one GPU's 64-window step measured in the same job."""
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(overlap_worker, args=(2, res, (("robin", 32),), ("ddp", "hand"), False), nprocs=2, join=True)
        out = dict(res)
    out["one_gpu_64"] = speed_single("robin", 64)          # the reference, in the same job
    out["note"] = "rough timings, shared machine; robin, 32 windows per GPU (robin-base's global batch of 64); bf16 autocast"
    write("overlap32", out)


# ------------------------------------------------------------------------------------------------ timeline
def timeline_worker(rank, world, res):
    """One step's timeline at robin-base's batch, in one job, so every row shares one one-GPU reference.
    CUDA events on the compute stream mark: step start, end of forward, end of backward (loss.backward() returned
    and its kernels done), for the hook version the moment the first gradient was ready (the first all-reduce
    could start), the moment every all-reduce had finished (after the waits), and the end of the optimiser step.
    Rows: one GPU at 64 windows (the reference) and at 32 (the parts of a two-GPU step's arithmetic), the
    gradient all-reduce alone, plain DDP and the hand-written hook at 32 and at 64 windows per GPU. Each interval
    is the median of 20 steps after 5 warm-up steps; the profile counts compute kernels started while an
    all-reduce kernel ran."""
    from torch.nn.parallel import DistributedDataParallel as DDP
    from torch.profiler import profile, ProfilerActivity
    setup(rank, world, 29621)
    out = {}

    def run(fm, model, opt, xy, works, first, n=20, warm=5):
        names = ["fwd", "bwd", "first", "comm", "opt"]
        rec = {k: [] for k in names + ["step"]}
        for it in range(warm + n):
            ev = {k: torch.cuda.Event(enable_timing=True) for k in ["s"] + names}
            first.clear(); first.append(ev["first"])
            dist.barrier(); torch.cuda.synchronize()
            ev["s"].record()
            loss = fwd_loss(fm, xy); ev["fwd"].record()
            loss.backward(); ev["bwd"].record()
            for wk in works:
                wk.wait()
            works.clear(); ev["comm"].record()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); ev["opt"].record()
            torch.cuda.synchronize()
            if it >= warm:
                for k in names:
                    if k == "first" and len(first) > 1 and first[1] is not None:
                        rec[k].append(ev["s"].elapsed_time(ev["first"]))
                    elif k != "first":
                        rec[k].append(ev["s"].elapsed_time(ev[k]))
                rec["step"].append(ev["s"].elapsed_time(ev["opt"]))
        return {k: round(float(np.median(v)), 3) for k, v in rec.items() if v}

    def prof(step):
        torch.cuda.synchronize()
        with profile(activities=[ProfilerActivity.CUDA]) as pr:
            step(); torch.cuda.synchronize()
        ev = [e for e in pr.events() if e.device_type.name == "CUDA"]
        nccl = [(e.time_range.start, e.time_range.end) for e in ev if "nccl" in e.name.lower()]
        comp = [e.time_range.start for e in ev if "nccl" not in e.name.lower()]
        return {"allreduce_kernels": len(nccl), "compute_kernels": len(comp),
                "compute_kernels_started_during_allreduce": sum(1 for c in comp if any(a0 <= c < a1 for a0, a1 in nccl))}

    # one GPU (rank 0 alone, rank 1 waits): 64 windows, the reference; 32 windows, the parts
    for b in (64, 32):
        if rank == 0:
            model = C.build("robin", "cuda", 0)
            opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-5, betas=(0.9, 0.95), fused=True)
            xy = windows(0, 0, b)
            rec = {k: [] for k in ["fwd", "bwd", "opt", "step"]}
            for it in range(25):
                ev = [torch.cuda.Event(enable_timing=True) for _ in range(4)]
                ev[0].record(); loss = fwd_loss(model, xy); ev[1].record(); loss.backward(); ev[2].record()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
                ev[3].record(); torch.cuda.synchronize()
                if it >= 5:
                    rec["fwd"].append(ev[0].elapsed_time(ev[1])); rec["bwd"].append(ev[0].elapsed_time(ev[2]))
                    rec["opt"].append(ev[0].elapsed_time(ev[3])); rec["step"].append(ev[0].elapsed_time(ev[3]))
            out[f"one_gpu_{b}"] = {k: round(float(np.median(v)), 3) for k, v in rec.items()}
            del model, opt; torch.cuda.empty_cache()
        dist.barrier()
    g = torch.ones(27_435_520, device="cuda")
    out["allreduce_alone_ms"] = round(time_steps(lambda: dist.all_reduce(g), n=20, warm=5) * 1e3, 3)
    del g
    for b in (32, 64):
        xy = windows(0, rank * b, (rank + 1) * b)
        for mode in ("ddp", "hand"):
            model = C.build("robin", "cuda", 0)
            opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-5, betas=(0.9, 0.95), fused=True)
            works, first, hooks = [], [], []
            if mode == "hand":
                def hk(p):
                    if len(first) == 1:
                        first[0].record(); first.append(True)
                    p.grad.div_(world); works.append(dist.all_reduce(p.grad, async_op=True))
                hooks = [p.register_post_accumulate_grad_hook(hk) for p in model.parameters()]
                fm = model
            else:
                fm = DDP(model, device_ids=[rank], gradient_as_bucket_view=True)
            r = run(fm, model, opt, xy, works, first)

            def step():
                loss = fwd_loss(fm, xy); loss.backward()
                for wk in works:
                    wk.wait()
                works.clear(); first.clear(); first.append(torch.cuda.Event(enable_timing=True))
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
            first.clear(); first.append(torch.cuda.Event(enable_timing=True))
            r["profile"] = prof(step)
            for h in hooks:
                h.remove()
            out[f"{mode}_{b}"] = r
            del fm, model, opt; torch.cuda.empty_cache()
    if rank == 0:
        res.update(out)
    dist.destroy_process_group()


def run_timeline():
    with mp.Manager() as m:
        res = m.dict()
        mp.spawn(timeline_worker, args=(2, res), nprocs=2, join=True)
        out = dict(res)
    out["note"] = ("rough timings, shared machine; robin; times in ms from the step's start (medians of 20 steps): "
                   "fwd, bwd, comm (all all-reduces finished), opt (step end); first: first gradient ready (hook only)")
    write("timeline", out)


if __name__ == "__main__":
    os.makedirs(SCR, exist_ok=True)
    {"equal": run_equal, "coll": run_coll, "speed": run_speed, "zero": run_zero, "big": run_big,
     "resume": run_resume, "overlap": run_overlap, "overlap32": run_overlap32, "timeline": run_timeline}[sys.argv[1]]()
