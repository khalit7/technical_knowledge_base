"""train_wren.py: train wren (width 256, 6 blocks, 8 heads of 32) with RoPE instead of learned place rows, so it can be
read past its trained length at all, and record what it learned. Copied from lesson 2's src/lesson2/train_wren.py (same loop).
  variants: rope      RoPE (base 10,000), every block reads all earlier tokens, trained on windows of 256 tokens
            win64     the same, but every block reads only the last 64 tokens (a sliding window)
  python train_wren.py <variant> <seed> [tokens]      ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l7/
Continued training at a longer length (lesson 7, section 3):
  python train_wren.py cont <from_variant> <seed> <ctx> <scaling> [tokens]
            scaling: none | linear4 | yarn4 ; ctx 1024 (or 256 for the control: the same extra tokens at the old length)
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to
10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); held-out loss on all of TinyStories
validation at 256 tokens (common.heldout_loss). The continuation: batches of 16 windows of 1,024 tokens (the same 16,384 tokens a step),
peak lr 3e-4, 30 warmup steps, cosine to 10%, data order from seed + 100."""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

BIG = os.path.expanduser("~/kb_data/llm_architecture/l7"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
SCALE = {"none": None, "linear4": {"type": "linear", "factor": 4}, "yarn4": {"type": "yarn", "factor": 4, "orig_ctx": 256}}


def cfg_for(variant, ctx=C.CTX, scaling=None):
    return GPTConfig(vocab_size=C.VOCAB, ctx=ctx, pos="rope", window=64 if variant.startswith("win64") else None,
                     rope_scaling=scaling, **C.LADDER["wren"])


def train(m, ctx, B, steps, peak, warmup, seed):
    tr = C.load_bin("train"); n_win = (len(tr) - 1) // ctx; perm = np.random.default_rng(seed).permutation(n_win)
    opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    rows = []
    for s in range(steps):
        for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, warmup, "cosine")
        ix = perm[s * B:(s + 1) * B]
        xy = torch.from_numpy(np.stack([tr[i * ctx:i * ctx + ctx + 1].astype(np.int64) for i in ix])).to("cuda", non_blocking=True)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = m(xy[:, :-1], xy[:, 1:])[1]
        loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        if (s + 1) % 50 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4)])
    return rows


C.set_deterministic()
if sys.argv[1] == "cont":
    frm, seed, ctx, sc = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    tokens = float(sys.argv[6]) if len(sys.argv) > 6 else 4915200
    name = f"cont_{frm}_s{seed}_c{ctx}_{sc}"
    torch.manual_seed(seed + 100)
    m = GPT(cfg_for(frm, ctx, SCALE[sc])); m.load_state_dict(torch.load(os.path.join(BIG, f"{frm}_s{seed}.pt"))); m = m.cuda()
    B = 16384 // ctx; steps = int(tokens // (B * ctx)); t0 = time.time()
    rows = train(m, ctx, B, steps, 3e-4, 30, seed + 100)
    torch.cuda.synchronize(); wall = time.time() - t0
    out = dict(name=name, base=frm, seed=seed, ctx=ctx, scaling=sc, steps=steps, tokens=steps * B * ctx, train_s=round(wall, 1), rows=rows,
               heldout256=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
else:
    variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
    name = f"{variant}_s{seed}"
    torch.manual_seed(seed)
    m = GPT(cfg_for(variant)).cuda()
    n_params = sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)
    B = 64; steps = int(tokens // (B * C.CTX)); t0 = time.time()
    rows = train(m, C.CTX, B, steps, 3e-3, 300, seed)
    torch.cuda.synchronize(); wall = time.time() - t0
    out = dict(name=name, variant=variant, seed=seed, params=n_params, steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows,
               heldout256=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
torch.save(m.state_dict(), os.path.join(BIG, f"{name}.pt"))
json.dump(out, open(os.path.join(H, f"out/runs/{name}.json"), "w"), indent=1)
print(name, "heldout256", out["heldout256"], "train", out["train_s"], "s", flush=True)
