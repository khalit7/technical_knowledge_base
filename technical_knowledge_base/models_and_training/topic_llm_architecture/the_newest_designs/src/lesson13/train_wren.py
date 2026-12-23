"""train_wren.py: the size wren (width 256, 8 heads of 32) with its blocks run once each, or a few blocks run several times (a looped model).
  variants  plain<n>       n distinct blocks, each run once                      (plain2, plain6)
            loop<n>x<k>    n distinct blocks, the whole group run k times         (loop2x3, loop1x6, loop6x2)
            loop<n>x<k>r   as loop<n>x<k>, but each training step draws k from 1 to 2k-1 (mean k), so the model meets many depths
  python train_wren.py <variant> <seed> [tokens]   ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l13/
Copied from lesson 2's train_wren.py: the training course's loop (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps,
cosine to 10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); the held-out loss on all of
TinyStories validation (common.heldout_loss). Residual-branch outputs start at std 0.02 / sqrt(2 x block applications), as GPT-2 scales by depth.
After training it also records the quick held-out loss (first 512 validation windows) when the stack is run 1 to 8 times (looped variants),
and the logit lens (the final norm and output layer applied to the stream) after every block application.
Run with  sh <root>/src/lesson0/gpu1.sh arch-l13 <venv>/bin/python train_wren.py loop2x3 0"""
import json, os, re, sys, time, random
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
m_ = re.fullmatch(r"plain(\d+)|loop(\d+)x(\d+)(r?)", variant)
if m_.group(1): n, k, rnd = int(m_.group(1)), 1, False
else: n, k, rnd = int(m_.group(2)), int(m_.group(3)), m_.group(4) == "r"
BIG = os.path.expanduser("~/kb_data/llm_architecture/l13"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)


class Looped(torch.nn.Module):
    """A wren whose n blocks are run k times in a row on the same stream (k = 1: an ordinary model of n blocks)."""
    def __init__(self, n, k):
        super().__init__()
        cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], n_layer=n * k))   # init scaled for n x k applications
        g = GPT(cfg); g.blocks = g.blocks[:n]; self.g, self.k = g, k
    def forward(self, idx, targets=None, k=None, lens=False):
        g = self.g; x, pos = g.embed(idx); outs = []
        for r in range(k or self.k):
            for b in g.blocks:
                x = b(x, pos, None, False)[0]
                if lens: outs.append(g.lm_head(g.ln_f(x)))
        logits = g.lm_head(g.ln_f(x))
        loss = None if targets is None else F.cross_entropy(logits.float().view(-1, logits.shape[-1]), targets.reshape(-1))
        return (outs if lens else logits), loss


m = Looped(n, k).to(dev)
n_params = sum(p.numel() for p in m.parameters())   # tied embeddings counted once
tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX; perm = np.random.default_rng(seed).permutation(n_win)
B = 64; steps = int(tokens // (B * C.CTX)); peak = 3e-3; kr = random.Random(seed)
opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
t0 = time.time(); rows = []; applied = 0
for s in range(steps):
    for gr in opt.param_groups: gr["lr"] = lr_at(s, steps, peak, 300, "cosine")
    ks = kr.randint(1, 2 * k - 1) if rnd else k; applied += ks * n
    ix = perm[s * B:(s + 1) * B]
    xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = m(xy[:, :-1], xy[:, 1:], k=ks)[1]
    loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
    if (s + 1) % 250 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4)])
torch.cuda.synchronize(); wall = time.time() - t0
out = dict(variant=variant, seed=seed, n_blocks=n, k=k, random_k=rnd, params=n_params, block_params=sum(p.numel() for p in m.g.blocks.parameters()),
           mean_applications_per_step=round(applied / steps, 3), steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows,
           heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())


@torch.no_grad()
def quick(kk=None, lens=False, nwin=512):
    """Mean next-token loss on the first nwin validation windows: at kk passes, or (lens) after every block application."""
    m.eval(); va = C.load_bin("val"); tot = None; cnt = 0
    for b0 in range(0, nwin, 128):
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(b0, b0 + 128)])).to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            res = m(xy[:, :-1], k=kk, lens=lens)[0]
        res = res if lens else [res]
        ls = [F.cross_entropy(r.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="sum").item() for r in res]
        tot = ls if tot is None else [a + b for a, b in zip(tot, ls)]; cnt += xy[:, 1:].numel()
    m.train(); return [round(t / cnt, 4) for t in tot]


out["quick_by_passes"] = {str(kk): quick(kk)[0] for kk in range(1, 9)} if (k > 1 or rnd) else None
out["lens_by_application"] = quick(None, lens=True)
torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
print(variant, seed, "params", n_params, "heldout", out["heldout"], "train", out["train_s"], "s", "passes", out["quick_by_passes"], flush=True)
