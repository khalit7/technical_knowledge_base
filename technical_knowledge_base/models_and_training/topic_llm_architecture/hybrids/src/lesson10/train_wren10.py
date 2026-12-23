"""train_wren10.py: train wren-width hybrids: 8 blocks of width 256 (8 heads of 32), each block's mixer either softmax attention
("a", tiny_gpt's own, as lesson 2 built it) or the gated fixed-size layer of lesson 9 ("g", fixed_mixers.py, copied unchanged from
beyond_attention/src/lesson9/). The feed-forward layers, norms, embeddings and learned positions are the same in every pattern.
Copied from lesson 2's train_wren.py (the_transformer_from_zero/src/lesson2/), with the layer pattern added and 8 blocks instead of
wren's 6, so that 1 in 4 and 1 in 8 are exact ratios.
  patterns (name: mixer per block, first block first)
    attn    aaaaaaaa   all attention
    gate    gggggggg   all fixed-size
    r4      gggaggga   1 in 4 attention, at blocks 4 and 8 (Qwen3-Next's place: the last of each group of 4)
    r8mid   ggggaggg   1 in 8 attention, at block 5 (Jamba's place: offset 4 of each 8)
    r8last  ggggggga   1 in 8 attention, the last block (MiniMax-01's place: every 8th)
    r8first aggggggg   1 in 8 attention, the first block
  python train_wren10.py <pattern name> <seed> [tokens]  ->  out/runs/<name>_s<seed>.json, weights in ~/kb_data/llm_architecture/l10/
The loop is the training course's pretrain.py exactly as lesson 2 (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3,
300 warmup steps, cosine to 10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed);
the held-out loss is on all of TinyStories validation (common.heldout_loss). Run on card 1 through runs.sh (the "gpu1" lock)."""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world")
sys.path.insert(0, WORLD); sys.path.insert(0, H)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig
from fixed_mixers import FixedState

BIG = os.path.expanduser("~/kb_data/llm_architecture/l10")
PATTERNS = dict(attn="aaaaaaaa", gate="gggggggg", r4="gggaggga", r8mid="ggggaggg", r8last="ggggggga", r8first="aggggggg")
N_LAYER = 8


def build(name, seed):
    torch.manual_seed(seed)
    kw = dict(C.LADDER["wren"], n_layer=N_LAYER)
    cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **kw)
    m = GPT(cfg)
    pat = PATTERNS[name]
    for b, k in zip(m.blocks, pat):
        if k == "g":
            b.mix = FixedState(cfg, "gate")
    return m, cfg


def n_params(m):
    return sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)


def load(name, seed, dev="cuda"):
    m, cfg = build(name, seed)
    m.load_state_dict(torch.load(os.path.join(BIG, f"{name}_s{seed}.pt"), map_location=dev))
    return m.to(dev).eval(), cfg


if __name__ == "__main__":
    name, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
    os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
    C.set_deterministic(); dev = "cuda"
    m, cfg = build(name, seed); m = m.to(dev)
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
    out = dict(name=name, pattern=PATTERNS[name], seed=seed, params=n_params(m), steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1),
               rows=rows, heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
    torch.save(m.state_dict(), os.path.join(BIG, f"{name}_s{seed}.pt"))
    json.dump(out, open(os.path.join(H, f"out/runs/{name}_s{seed}.json"), "w"), indent=1)
    print(name, seed, "params", out["params"], "heldout", out["heldout"], "train", out["train_s"], "s", flush=True)
