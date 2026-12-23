"""train_wren.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with one way of marking position, and record what it learned.
  variants: learned (a learned row per place, as robin and the world's ladder are built), nope (no position signal at all, the causal mask kept),
            sin (fixed sinusoids added to the input; token rows multiplied by sqrt(256) = 16 first, as Vaswani et al. 2017 section 3.4 do),
            rope (queries and keys rotated, base 10,000), alibi (a distance penalty on the scores, Press et al. slopes).
  python train_wren.py <variant> <seed> [tokens]      ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l5/
Copied from lesson 2's src/lesson2/train_wren.py (the_transformer_from_zero), which copies the training course's pretrain.py loop:
AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to 10%, clipping at 1.0, bf16 autocast, batches of 64
windows of 256 tokens, data order from the seed; held-out loss on all of TinyStories validation (common.heldout_loss).
Run with  sh <root>/src/lesson0/gpu1.sh arch-l5 <venv>/bin/python train_wren.py nope 0"""
import json, math, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
import tiny_gpt
from tiny_gpt import GPT, GPTConfig

BIG = os.path.expanduser("~/kb_data/llm_architecture/l5")
POS = dict(learned="learned", nope="nope", sin="sinusoidal", rope="rope", alibi="alibi")


def patch_sin():
    """Vaswani et al. 3.4: token rows times sqrt(d_model) before the sinusoids are added (tiny_gpt.py adds them to rows of size 0.02)."""
    orig = tiny_gpt.GPT.embed
    def embed(self, idx, start=0):
        if self.cfg.pos != "sinusoidal":
            return orig(self, idx, start)
        T = idx.shape[1]; pos = torch.arange(start, start + T, device=idx.device)
        return self.drop(self.wte(idx) * math.sqrt(self.cfg.d_model) + self.wpe_table[pos].to(self.wte.weight.dtype)), pos
    tiny_gpt.GPT.embed = embed


patch_sin()


def build(variant):
    return GPT(GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, pos=POS[variant], **C.LADDER["wren"]))


def load(variant, seed, dev="cuda"):
    m = build(variant); m.load_state_dict(torch.load(os.path.join(BIG, f"{variant}_s{seed}.pt"), map_location="cpu", weights_only=True)); return m.to(dev).eval()


if __name__ == "__main__":
    variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
    os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
    C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
    m = build(variant).to(dev)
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
    out = dict(variant=variant, pos=POS[variant], seed=seed, params=n_params, steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows,
               heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
    torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
    json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
    print(variant, seed, "heldout", out["heldout"], "train", out["train_s"], "s", flush=True)
