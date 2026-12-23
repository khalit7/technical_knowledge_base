"""train_wren.py: train the size wren (width 256, 6 blocks, 8 query heads of 32) with a different way of keeping keys and values,
and record what it learned. Copied from lesson 2's src/lesson2/train_wren.py (the_transformer_from_zero), with the variants of lesson 6.
  variants (all with wren's learned place rows, as in lesson 2):
    mha     8 key-value heads (one per query head): wren as built
    gqa4    4 key-value heads, each shared by 2 query heads
    gqa2    2 key-value heads, each shared by 4 query heads
    mqa     1 key-value head for all 8 query heads
    mla64   a 64-number latent per token, from which every head rebuilds its own key and value (no RoPE key: wren has place rows)
    mla128  the same with a 128-number latent (as many numbers kept as gqa2)
    mlarope MLA with RoPE positions and a 16-number decoupled RoPE key (latent 64): used only for the absorption check (mla_check.py)
  python train_wren.py <variant> <seed> [tokens]  ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l6/
  python train_wren.py uptrain <seed> <kv> <steps>  ->  out/runs/up_kv<kv>_n<steps>_s<seed>.json
    converts the trained mha_s<seed> into <kv> key-value heads by averaging the key and value tables of the heads in each group
    (Ainslie et al. 2023, arXiv 2305.13245), then trains <steps> more steps; <kv> 8 is the control: the MHA model trained the same
    extra steps, unchanged. Extra steps use the next windows of the training data, never seen by the first run, at a constant
    learning rate of 3e-4 (the end of the first run's schedule) after 10 warmup steps.
  python train_wren.py uptrain <seed> <kv> <steps> hi  ->  out/runs/up_kv<kv>_n<steps>_hi_s<seed>.json
    the same with the first run's own peak learning rate: 3e-3 after 10 warmup steps, cosine down to 3e-4 over the extra steps.
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to
10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); the held-out loss is on all of
TinyStories validation (common.heldout_loss). Run on card 0 with  sh gpu0.sh arch-l6 <venv>/bin/python train_wren.py mha 0"""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

BIG = os.path.expanduser("~/kb_data/llm_architecture/l6"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
C.set_deterministic(); dev = "cuda"
VAR = dict(mha=dict(attn="mha"), gqa4=dict(attn="gqa", n_kv_head=4), gqa2=dict(attn="gqa", n_kv_head=2), mqa=dict(attn="mqa"),
           mla64=dict(attn="mla", mla_kv_latent=64), mla128=dict(attn="mla", mla_kv_latent=128), mlarope=dict(attn="mla", mla_kv_latent=64, mla_rope_dim=16, pos="rope"))
B, peak = 64, 3e-3
tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX


def cfg_of(v): return GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], **VAR[v]))
def count(m): return sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)
def cached(cfg): return (cfg.mla_kv_latent + (cfg.mla_rope_dim if cfg.pos == "rope" else 0)) if cfg.attn == "mla" else 2 * cfg.n_kv_head * cfg.head_dim
def batch(perm, s):
    ix = perm[s * B:(s + 1) * B]
    return torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)


def train(m, perm, steps, lr_fn, first=0):
    opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True); rows = []
    for s in range(steps):
        for g in opt.param_groups: g["lr"] = lr_fn(s)
        xy = batch(perm, first + s)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = m(xy[:, :-1], xy[:, 1:])[1]
        loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        if (s + 1) % 250 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4)])
    return rows


if sys.argv[1] == "uptrain":
    seed, kv, extra = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); hi = len(sys.argv) > 5 and sys.argv[5] == "hi"
    src = GPT(cfg_of("mha")); src.load_state_dict(torch.load(os.path.join(BIG, f"mha_s{seed}.pt"), map_location="cpu"))
    tgt_cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], attn="mha" if kv == 8 else ("mqa" if kv == 1 else "gqa"), **({} if kv in (8, 1) else dict(n_kv_head=kv))))
    m = GPT(tgt_cfg); sd = src.state_dict(); nd = m.state_dict(); hd = tgt_cfg.head_dim; g = 8 // kv
    for k in nd:
        if k.endswith("mix.k.weight") or k.endswith("mix.v.weight"):          # (8 heads x 32, 256) -> (kv heads x 32, 256): mean over each group
            nd[k] = sd[k].view(kv, g, hd, -1).mean(1).reshape(kv * hd, -1)
        else:
            nd[k] = sd[k]
    m.load_state_dict(nd); m = m.to(dev)
    out = dict(variant=f"up_kv{kv}", seed=seed, kv_heads=kv, extra_steps=extra, params=count(m), heldout_before=round(C.heldout_loss(m), 4))
    steps_main = int(50e6 // (B * C.CTX)); perm = np.random.default_rng(seed).permutation(n_win)
    torch.manual_seed(1000 + seed); t0 = time.time()
    lo_fn = lambda s: 3e-4 * min(1.0, (s + 1) / 10)
    hi_fn = lambda s: 3e-3 * (s + 1) / 10 if s < 10 else 3e-4 + 0.5 * (3e-3 - 3e-4) * (1 + np.cos(np.pi * (s - 10) / max(1, extra - 10)))
    out["lr"] = "hi" if hi else "lo"
    out["rows"] = train(m, perm, extra, hi_fn if hi else lo_fn, first=steps_main) if extra else []
    out["train_s"] = round(time.time() - t0, 1); out["heldout"] = round(C.heldout_loss(m), 4) if extra else out["heldout_before"]
    json.dump(out, open(os.path.join(H, f"out/runs/up_kv{kv}_n{extra}{'_hi' if hi else ''}_s{seed}.json"), "w"), indent=1)
    print(out["variant"], seed, extra, "before", out["heldout_before"], "after", out["heldout"], flush=True); sys.exit()

variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
torch.manual_seed(seed); cfg = cfg_of(variant); m = GPT(cfg).to(dev)
perm = np.random.default_rng(seed).permutation(n_win); steps = int(tokens // (B * C.CTX))
t0 = time.time()
rows = train(m, perm, steps, lambda s: lr_at(s, steps, peak, 300, "cosine"))
torch.cuda.synchronize(); wall = time.time() - t0
out = dict(variant=variant, seed=seed, params=count(m), attn_params=sum(p.numel() for n, p in m.named_parameters() if ".mix." in n),
           n_head=cfg.n_head, kv_heads=cfg.n_kv_head, head_width=cfg.head_dim, cached_per_layer=cached(cfg), layers=cfg.n_layer,
           steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows, heldout=round(C.heldout_loss(m), 4),
           torch=torch.__version__, gpu=torch.cuda.get_device_name())
torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
print(variant, seed, "params", out["params"], "cached", out["cached_per_layer"], "heldout", out["heldout"], "train", out["train_s"], "s", flush=True)
