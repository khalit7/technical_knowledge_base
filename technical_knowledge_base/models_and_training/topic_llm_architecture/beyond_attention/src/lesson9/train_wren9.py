"""train_wren9.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with its attention layers replaced by a layer with a
memory of fixed size, and record what it learned. Copied from lesson 2's train_wren.py (the_transformer_from_zero/src/lesson2/).
  variants: attn (as built: softmax attention), linear, decay, gate (fixed_mixers.py: attention's four tables, read through a
            fixed-size state), ssm (tiny_gpt's own Mamba-2-style layer, layer_types "ssssss": a larger layer, for comparison)
  python train_wren9.py <variant> <seed> [tokens]   ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l9/
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps,
cosine to 10%, clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed), exactly as lesson 2;
the held-out loss is on all of TinyStories validation (common.heldout_loss). Run through runs.sh (card 0, the "bench" lock)."""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD); sys.path.insert(0, H)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig
from fixed_mixers import FixedState

BIG = os.path.expanduser("~/kb_data/llm_architecture/l9")


def build(variant, seed):
    torch.manual_seed(seed)
    kw = dict(C.LADDER["wren"])
    if variant == "ssm":
        kw["layer_types"] = "s" * kw["n_layer"]
    cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **kw)
    m = GPT(cfg)
    if variant in ("linear", "decay", "gate"):
        for b in m.blocks:
            b.mix = FixedState(cfg, variant)
    return m, cfg


def n_params(m):
    return sum(p.numel() for p in m.parameters()) - (m.lm_head.weight.numel() if m.lm_head.weight is not m.wte.weight else 0)


def load(variant, seed, dev="cuda"):
    m, cfg = build(variant, seed)
    m.load_state_dict(torch.load(os.path.join(BIG, f"{variant}_s{seed}.pt"), map_location=dev))
    return m.to(dev).eval(), cfg


if __name__ == "__main__":
    variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
    os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
    C.set_deterministic(); dev = "cuda"
    m, cfg = build(variant, seed); m = m.to(dev)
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
    out = dict(variant=variant, seed=seed, params=n_params(m), steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows,
               heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
    m.eval(); say = lambda i: C.decode([int(i)])
    with torch.no_grad():
        for k, s in dict(threw="The dog wanted the bone, so Tim threw the", ate="The cat wanted the fish, so Tim ate the").items():
            ids = [C.EOT] + C.encode(s); p = m(torch.tensor([ids], device=dev))[0][0, -1].float().softmax(-1); t = p.topk(5)
            out[k] = dict(n=len(ids), top=[[say(i), round(float(v), 4)] for v, i in zip(*t)], p_bone=round(float(p[C.encode(" bone")[0]]), 4), p_fish=round(float(p[C.encode(" fish")[0]]), 4))
    torch.save(m.state_dict(), os.path.join(BIG, f"{variant}_s{seed}.pt"))
    json.dump(out, open(os.path.join(H, f"out/runs/{variant}_s{seed}.json"), "w"), indent=1)
    print(variant, seed, "params", out["params"], "heldout", out["heldout"], "train", out["train_s"], "s", out["threw"]["top"][:3], out["ate"]["top"][:3], flush=True)
