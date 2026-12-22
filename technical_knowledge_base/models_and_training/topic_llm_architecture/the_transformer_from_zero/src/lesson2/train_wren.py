"""train_wren.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with one part of attention changed, and record what it learned.
  variants: base (as built), noattn (every attention layer removed), onehead (1 head of width 256: the same parameters as 8 heads of 32), onehead_noscale,
            noscale (scores not divided by the square root of the head width).
  python train_wren.py <variant> <seed> [tokens]      ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l2/
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to 10%,
clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); the held-out loss is on all of TinyStories
validation (common.heldout_loss). Run with  sh <root>/src/lesson0/gpu1.sh arch-l2 <venv>/bin/python train_wren.py base 0"""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT

variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
BIG = os.path.expanduser("~/kb_data/llm_architecture/l2"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
from tiny_gpt import GPTConfig
cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], n_head=1 if variant.startswith("onehead") else 8))   # built whole, so head width = 256 / heads


class NoMix(torch.nn.Module):
    def forward(self, x, pos, cache=None, record=False): return torch.zeros_like(x), None


m = GPT(cfg)
if variant == "noattn":
    for b in m.blocks: b.mix = NoMix()
if variant.endswith("noscale"):
    for b in m.blocks: b.mix.scale = 1.0
m = m.to(dev)
n_params = sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)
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
out = dict(variant=variant, seed=seed, params=n_params, n_head=cfg.n_head, head_width=cfg.head_dim, steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows,
           heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
# what it guesses after the last "the" of two sentences of the same length
m.eval(); say = lambda i: C.decode([int(i)])
with torch.no_grad():
    for k, s in dict(threw="The dog wanted the bone, so Tim threw the", ate="The cat wanted the fish, so Tim ate the").items():
        ids = [C.EOT] + C.encode(s); p = m(torch.tensor([ids], device=dev))[0][0, -1].float().softmax(-1); t = p.topk(5)
        out[k] = dict(n=len(ids), top=[[say(i), round(float(v), 4)] for v, i in zip(*t)], p_bone=round(float(p[C.encode(" bone")[0]]), 4), p_fish=round(float(p[C.encode(" fish")[0]]), 4))
torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
print(variant, seed, "heldout", out["heldout"], "train", out["train_s"], "s", out["threw"]["top"][:3], out["ate"]["top"][:3], flush=True)
