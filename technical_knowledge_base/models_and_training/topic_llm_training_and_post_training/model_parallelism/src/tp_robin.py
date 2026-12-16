#!/usr/bin/env python3
"""tp_robin.py: tensor parallelism on robin-base's real weights, two GPUs, Megatron-style (lesson 6, section 1).

Run from src/ under the bench lock, both GPUs (one heavy job):
  CUDA_VISIBLE_DEVICES=0,1 sh ../../src/world/gpu.sh l6 <world venv python> tp_robin.py
Writes out/tp.json.

Each of the two ranks loads robin-base and keeps only its share of every block's matrices:
  attention  q, k, v split by output columns (heads 0-3 on GPU 0, heads 4-7 on GPU 1); o split by input rows
  MLP        up (512 -> 2048) split by output columns (hidden units 0-1023 / 1024-2047); down split by input rows
Embedding, position table, LayerNorms and the output layer stay whole on both GPUs (replicated).
Two autograd functions do all the communication (Megatron-LM's f and g):
  f: identity forward, all-reduce of the gradient backward (at the start of each split region)
  g: all-reduce forward (sums the partial outputs of the row-split matrix), identity backward
Checked: loss and every gradient against the whole model on one GPU (fp32, TF32 off), the number and size of the
all-reduces, the weights each GPU holds; then rough timings in bf16 (shared machine, PCIe, no NVLink) and the
row-first mistake (GELU applied to partial sums).
"""
import json, os, sys, time
import numpy as np
import torch, torch.nn.functional as F
import torch.distributed as dist
import torch.multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common  # noqa: E402

CNT = {"fwd": 0, "bwd": 0, "fwd_numel": set(), "bwd_numel": set(), "comm_s": 0.0}
TIME_COMM = False


def _ar(x, kind):
    if TIME_COMM:
        torch.cuda.synchronize(); t = time.perf_counter()
    dist.all_reduce(x)
    if TIME_COMM:
        torch.cuda.synchronize(); CNT["comm_s"] += time.perf_counter() - t
    CNT[kind] += 1; CNT[kind + "_numel"].add(x.numel())
    return x


class f_op(torch.autograd.Function):          # enters a split region
    @staticmethod
    def forward(ctx, x): return x
    @staticmethod
    def backward(ctx, g): return _ar(g.contiguous(), "bwd")


class g_op(torch.autograd.Function):          # leaves a split region: sum the partial outputs
    @staticmethod
    def forward(ctx, x): return _ar(x.contiguous(), "fwd")
    @staticmethod
    def backward(ctx, g): return g


class TPBlock(torch.nn.Module):
    def __init__(self, blk, r, n):
        super().__init__()
        a, m = blk.mix, blk.ffn
        D = a.q.weight.shape[1]; c = D // n; hc = m.up.weight.shape[0] // n
        P = torch.nn.Parameter
        self.n1, self.n2 = blk.n1, blk.n2                         # replicated LayerNorms
        self.q = P(a.q.weight[r * c:(r + 1) * c].clone()); self.k = P(a.k.weight[r * c:(r + 1) * c].clone())
        self.v = P(a.v.weight[r * c:(r + 1) * c].clone()); self.o = P(a.o.weight[:, r * c:(r + 1) * c].clone())
        self.up = P(m.up.weight[r * hc:(r + 1) * hc].clone()); self.down = P(m.down.weight[:, r * hc:(r + 1) * hc].clone())
        self.h, self.hd, self.scale = a.H // n, a.hd, a.scale

    def forward(self, x):
        B, T, D = x.shape
        h = f_op.apply(self.n1(x))
        q = (h @ self.q.t()).view(B, T, self.h, self.hd).transpose(1, 2)
        k = (h @ self.k.t()).view(B, T, self.h, self.hd).transpose(1, 2)
        v = (h @ self.v.t()).view(B, T, self.h, self.hd).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True, scale=self.scale).transpose(1, 2).reshape(B, T, -1)
        x = x + g_op.apply(y @ self.o.t())                        # all-reduce 1 of the block
        h = f_op.apply(self.n2(x))
        u = F.gelu(h @ self.up.t(), approximate="tanh")
        return x + g_op.apply(u @ self.down.t())                  # all-reduce 2 of the block


class TPGPT(torch.nn.Module):
    def __init__(self, full, r, n):
        super().__init__()
        self.full = full                                          # embedding, positions, ln_f, tied head: replicated
        self.blocks = torch.nn.ModuleList(TPBlock(b, r, n) for b in full.blocks)

    def forward(self, idx, tgt):
        x, pos = self.full.embed(idx)
        for b in self.blocks:
            x = b(x)
        logits = self.full.lm_head(self.full.ln_f(x))
        return F.cross_entropy(logits.float().view(-1, logits.shape[-1]), tgt.reshape(-1))


def batch(n):
    va = common.load_bin("val")
    xy = torch.from_numpy(np.stack([va[i * 256:i * 256 + 257].astype(np.int64) for i in range(n)]))
    return xy[:, :-1], xy[:, 1:]


def worker(r, n, out):
    global TIME_COMM
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT="29561")
    torch.cuda.set_device(r); dev = torch.device("cuda", r)
    dist.init_process_group("nccl", rank=r, world_size=n, device_id=dev)
    common.set_deterministic()
    res = {}
    # ---------------- equality in fp32: the whole model on this GPU against the split model
    x, y = (t.to(dev) for t in batch(16))
    ref = common.load("robin-base", device=dev).float().train()
    loss_ref = ref(x, y)[1]; loss_ref.backward()
    full = common.load("robin-base", device=dev).float().train()
    tp = TPGPT(full, r, n).to(dev)
    for k in CNT: CNT[k] = 0 if k in ("fwd", "bwd") else (set() if "numel" in k else 0.0)
    loss = tp(x, y); fwd_n = CNT["fwd"]; loss.backward()
    errs = {}
    D, hc = 512 // n, 2048 // n
    for i, (b, rb) in enumerate(zip(tp.blocks, ref.blocks)):
        pairs = [("q", b.q.grad, rb.mix.q.weight.grad[r * D:(r + 1) * D]), ("k", b.k.grad, rb.mix.k.weight.grad[r * D:(r + 1) * D]),
                 ("v", b.v.grad, rb.mix.v.weight.grad[r * D:(r + 1) * D]), ("o", b.o.grad, rb.mix.o.weight.grad[:, r * D:(r + 1) * D]),
                 ("up", b.up.grad, rb.ffn.up.weight.grad[r * hc:(r + 1) * hc]), ("down", b.down.grad, rb.ffn.down.weight.grad[:, r * hc:(r + 1) * hc]),
                 ("ln1", b.n1.weight.grad, rb.n1.weight.grad), ("ln2", b.n2.weight.grad, rb.n2.weight.grad)]
        for name, g, gr in pairs:
            e = ((g - gr).norm() / gr.norm()).item()
            errs[name] = max(errs.get(name, 0.0), e)
    e_emb = ((full.wte.weight.grad - ref.wte.weight.grad).norm() / ref.wte.weight.grad.norm()).item()
    held = sum(p.numel() for b in tp.blocks for p in (b.q, b.k, b.v, b.o, b.up, b.down))
    whole = sum(p.numel() for b in ref.blocks for p in (b.mix.q.weight, b.mix.k.weight, b.mix.v.weight, b.mix.o.weight, b.ffn.up.weight, b.ffn.down.weight))
    res["fp32"] = dict(loss_one_gpu=loss_ref.item(), loss_tp=loss.item(), loss_absdiff=abs(loss.item() - loss_ref.item()),
                       grad_rel_err_max=errs, emb_grad_rel_err=e_emb, allreduce_fwd=fwd_n, allreduce_bwd=CNT["bwd"],
                       allreduce_numel=sorted(CNT["fwd_numel"] | CNT["bwd_numel"]), batch_windows=16,
                       block_mats_held=held, block_mats_whole=whole)
    # ---------------- the row-first mistake (local, no communication): split up by input rows, GELU each partial sum
    with torch.no_grad():
        blk = ref.blocks[0]; h = blk.n2(ref.embed(x)[0])
        W = blk.ffn.up.weight                                     # (2048, 512)
        right = F.gelu(h @ W.t(), approximate="tanh")
        a = h[..., :256] @ W[:, :256].t(); bb = h[..., 256:] @ W[:, 256:].t()
        wrong = F.gelu(a, approximate="tanh") + F.gelu(bb, approximate="tanh")
        res["row_first"] = dict(rel_err=((wrong - right).norm() / right.norm()).item(),
                                sum_then_gelu_rel_err=((F.gelu(a + bb, approximate="tanh") - right).norm() / right.norm()).item())
    del ref, full, tp; torch.cuda.empty_cache()
    # ---------------- rough timings in bf16, robin's training batch (64 windows): one GPU against two
    torch.backends.cuda.matmul.allow_tf32 = True
    x, y = (t.to(dev) for t in batch(64))
    one = common.load("robin-base", device=dev).train()
    def step_one():
        with torch.autocast("cuda", dtype=torch.bfloat16):
            l = one(x, y)[1]
        l.backward(); one.zero_grad(set_to_none=True)
    full = common.load("robin-base", device=dev).train(); tp = TPGPT(full, r, n).to(dev)
    def step_tp():
        with torch.autocast("cuda", dtype=torch.bfloat16):
            l = tp(x, y)
        l.backward(); tp.zero_grad(set_to_none=True)
    def timeit(f, k=20):
        for _ in range(5): f()
        torch.cuda.synchronize(); dist.barrier(); t = time.perf_counter()
        for _ in range(k): f()
        torch.cuda.synchronize(); return (time.perf_counter() - t) / k
    t_one = timeit(step_one)
    t_tp = timeit(step_tp)
    TIME_COMM = True; CNT["comm_s"] = 0.0
    k = 10
    for _ in range(k): step_tp()
    comm = CNT["comm_s"] / k
    TIME_COMM = False
    res["timing_bf16"] = dict(batch_windows=64, step_one_gpu_ms=1e3 * t_one, step_tp2_ms=1e3 * t_tp, comm_ms_per_step=1e3 * comm,
                              allreduce_bytes_bf16=64 * 256 * 512 * 2, gpu=torch.cuda.get_device_name(dev),
                              peak_mem_GB=torch.cuda.max_memory_allocated(dev) / 1e9)
    gathered = [None] * n
    dist.all_gather_object(gathered, res)
    if r == 0:
        json.dump(dict(ranks=gathered, torch=torch.__version__, note="rough timings on a shared machine; two RTX 5090 over PCIe, no NVLink"),
                  open(out, "w"), indent=1)
    dist.destroy_process_group()


if __name__ == "__main__":
    out = os.path.join(HERE, "out", "tp.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    mp.spawn(worker, args=(2, out), nprocs=2, join=True)
    print(open(out).read()[:3000])
