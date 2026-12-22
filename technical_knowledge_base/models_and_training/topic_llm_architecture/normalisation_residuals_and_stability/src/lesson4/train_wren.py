"""train_wren.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with one change to the residual connections or the norms,
and record what goes wrong in training. Copied from lesson 2's src/lesson2/train_wren.py (the same loop), with these variants:
  base       as built: pre-norm LayerNorm (no bias), residual connections, a last norm before the output layer
  noresid    no residual connections: each sub-layer's output REPLACES the stream (x = a, then x = f), norms kept
  nonorm     no norms anywhere (the two in every block and the last one)
  post       post-norm: the norm after each addition, x = norm(x + a), as in the 2017 transformer; no last norm (it already ends normalised)
  rms        RMSNorm in every place instead of LayerNorm
  nofinal    pre-norm without the last norm before the output layer
  Suffix _w0: no warmup (the learning rate starts at its peak); suffix _lr<x>: another peak learning rate (default 3e-3).
  python train_wren.py <variant> <seed> [tokens]  ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l4/
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to 10%,
clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); held-out loss on all of TinyStories validation.
Recorded besides: training loss every 25 steps, the gradient size (L2 norm, before clipping) of each block's parameters at chosen steps,
and the stream's size (the median token's vector length) after the embedding and after every block, at the end, on 8 held-out windows.
Run with  sh <root>/src/lesson0/gpu1.sh arch-l4 <venv>/bin/python train_wren.py base 0"""
import json, math, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig, Block

name, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
parts = name.split("_"); variant = parts[0]; warm = 300; peak = 3e-3
for p in parts[1:]:
    if p == "w0": warm = 0
    elif p.startswith("w"): warm = int(p[1:])
    elif p.startswith("lr"): peak = float(p[2:])
BIG = os.path.expanduser("~/kb_data/llm_architecture/l4"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
kw = dict(C.LADDER["wren"])
if variant == "post": kw["norm_pos"] = "post"
if variant == "rms": kw["norm"] = "rmsnorm"
cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **kw)


def fwd_noresid(self, x, pos, cache=None, record=False):     # each sub-layer replaces the stream instead of adding to it
    a, w = self.mix(self.n1(x), pos, cache, record)
    x = a
    f, aux = self._ffn(self.n2(x))
    return f, w, aux


m = GPT(cfg)
if variant == "noresid":
    import types
    for b in m.blocks: b.forward = types.MethodType(fwd_noresid, b)
if variant == "nonorm":
    for b in m.blocks: b.n1 = torch.nn.Identity(); b.n2 = torch.nn.Identity()
    m.ln_f = torch.nn.Identity()
if variant == "nofinal":
    m.ln_f = torch.nn.Identity()
m = m.to(dev)
n_params = sum(p.numel() for p in m.parameters())    # tied: the output table is the embedding, counted once by parameters()
tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX; perm = np.random.default_rng(seed).permutation(n_win)
B = 64; steps = int(tokens // (B * C.CTX))
opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
gsteps = {1, 2, 5, 10, 25, 50, 100, 200, 300, 500, 1000, 2000, steps}
t0 = time.time(); rows = []; grads = {}; nan_at = None; gtot = []


def stream_sizes(model):
    """median vector length of the stream after the embedding and after every block, on 8 held-out windows (bf16 off: fp32)"""
    va = C.load_bin("val"); xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX].astype(np.int64) for i in range(8)])).to(dev)
    model.eval(); out = []
    with torch.no_grad():
        x, pos = model.embed(xy); out.append(float(x.norm(dim=-1).median()))
        for b in model.blocks:
            x, _, _ = b(x, pos); out.append(float(x.norm(dim=-1).median()))
    model.train(); return out


init_sizes = stream_sizes(m)
for s in range(steps):
    for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, warm, "cosine")
    ix = perm[s * B:(s + 1) * B]
    xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = m(xy[:, :-1], xy[:, 1:])[1]
    loss.backward()
    if (s + 1) in gsteps:
        grads[s + 1] = [round(math.sqrt(sum(float(p.grad.float().pow(2).sum()) for p in b.parameters() if p.grad is not None)), 6) for b in m.blocks]
    gn = float(torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)); opt.step(); opt.zero_grad(set_to_none=True)
    lv = loss.item()
    if (s + 1) % 25 == 0 or s == steps - 1:
        rows.append([s + 1, round(lv, 4)]); gtot.append([s + 1, round(gn, 4)])
    if not math.isfinite(lv) and nan_at is None: nan_at = s + 1; break
torch.cuda.synchronize(); wall = time.time() - t0
out = dict(name=name, variant=variant, seed=seed, warmup=warm, peak_lr=peak, params=n_params, steps=steps, tokens=steps * B * C.CTX,
           train_s=round(wall, 1), rows=rows, grad_total=gtot, grad_blocks={str(k): v for k, v in sorted(grads.items())}, nan_at=nan_at,
           stream_init=[round(v, 3) for v in init_sizes], stream_end=[round(v, 3) for v in stream_sizes(m)] if nan_at is None else None,
           heldout=round(C.heldout_loss(m), 4) if nan_at is None else None, torch=torch.__version__, gpu=torch.cuda.get_device_name())
m.eval(); say = lambda i: C.decode([int(i)])
if nan_at is None:
    with torch.no_grad():
        ids = [C.EOT] + C.encode("The dog wanted the bone, so Tim threw the"); p = m(torch.tensor([ids], device=dev))[0][0, -1].float().softmax(-1); t = p.topk(5)
        out["threw"] = dict(top=[[say(i), round(float(v), 4)] for v, i in zip(*t)], p_bone=round(float(p[C.encode(" bone")[0]]), 4))
torch.save(m.state_dict(), os.path.join(BIG, f"{name}_s{seed}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{name}_s{seed}.json"), "w"), indent=1)
print(name, seed, "heldout", out["heldout"], "train", out["train_s"], "s", "nan" if nan_at else out["threw"]["top"][:3], flush=True)
