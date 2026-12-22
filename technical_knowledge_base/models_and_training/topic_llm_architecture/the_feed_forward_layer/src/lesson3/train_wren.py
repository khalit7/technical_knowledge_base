"""train_wren.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with its feed-forward layers changed, and record what it learned.
  variants: base (as built: hidden width 1,024 = 4 x 256, GELU), noffn (every feed-forward layer removed, 6 blocks),
            attn18 (no feed-forward layers, 18 attention layers instead of 6: the same learned numbers as base, up to the norms),
            linear (no activation: the layer is two matrices in a row), relu (ReLU instead of GELU),
            h256, h512, h2048 (hidden width 1 x, 2 x, 8 x the width), swiglu (the gated layer, hidden width 683: the same learned numbers as base, to 0.05%)
  python train_wren.py <variant> <seed> [tokens]      ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l3/
The loop is lesson 2's train_wren.py (the training course's pretrain.py: AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup
steps, cosine to 10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); held-out loss on all of
TinyStories validation (common.heldout_loss). Run with  sh <root>/src/lesson0/gpu1.sh arch-l3 <venv>/bin/python train_wren.py base 0"""
import json, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
BIG = os.path.expanduser("~/kb_data/llm_architecture/l3"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)


class FFN(nn.Module):
    """widen (up), bend (act), narrow (down); gated: act(gate x) * (up x), then down."""
    def __init__(self, D, hidden, act, gated=False):
        super().__init__()
        self.act, self.gated = act, gated
        if gated: self.gate = nn.Linear(D, hidden, bias=False)
        self.up = nn.Linear(D, hidden, bias=False); self.down = nn.Linear(hidden, D, bias=False); self.down.is_residual_out = True
    def forward(self, x):
        h = self.up(x)
        h = F.silu(self.gate(x)) * h if self.gated else self.act(h)
        return self.down(h)


class Zero(nn.Module):
    def forward(self, x): return torch.zeros_like(x)


ACT = dict(gelu=lambda h: F.gelu(h, approximate="tanh"), relu=F.relu, linear=lambda h: h)
n_layer = 18 if variant == "attn18" else 6
cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], n_layer=n_layer))
m = GPT(cfg)
hidden = dict(h256=256, h512=512, h2048=2048, swiglu=683).get(variant, 1024)
for b in m.blocks:
    if variant in ("noffn", "attn18"):
        b.ffn = Zero(); b.n2 = nn.Identity()
    elif variant != "base":
        b.ffn = FFN(256, hidden, ACT.get(variant, ACT["gelu"]), gated=variant == "swiglu"); b.ffn.apply(m._init)
m = m.to(dev)
n_params = sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)
n_ffn = sum(p.numel() for b in m.blocks for p in b.ffn.parameters())
tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX; perm = np.random.default_rng(seed).permutation(n_win)
B = 64; steps = int(tokens // (B * C.CTX)); peak = 3e-3
opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
t0 = time.time(); rows = []
for s in range(steps):
    for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, 300, "cosine")
    ix = perm[s * B:(s + 1) * B]
    xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = m(xy[:, :-1], xy[:, 1:])[1]
    loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
    if (s + 1) % 250 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4)])
torch.cuda.synchronize(); wall = time.time() - t0
out = dict(variant=variant, seed=seed, params=n_params, ffn_params=n_ffn, n_layer=n_layer, hidden=None if variant in ("noffn", "attn18") else hidden,
           steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows, heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
m.eval(); say = lambda i: C.decode([int(i)])
with torch.no_grad():
    for k, s in dict(threw="The dog wanted the bone, so Tim threw the", ate="The cat wanted the fish, so Tim ate the").items():
        ids = [C.EOT] + C.encode(s); p = m(torch.tensor([ids], device=dev))[0][0, -1].float().softmax(-1); t = p.topk(5)
        out[k] = dict(top=[[say(i), round(float(v), 4)] for v, i in zip(*t)], p_bone=round(float(p[C.encode(" bone")[0]]), 4), p_ball=round(float(p[C.encode(" ball")[0]]), 4))
torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
print(variant, seed, "params", n_params, "heldout", out["heldout"], "train", out["train_s"], "s", out["threw"]["top"][:3], flush=True)
