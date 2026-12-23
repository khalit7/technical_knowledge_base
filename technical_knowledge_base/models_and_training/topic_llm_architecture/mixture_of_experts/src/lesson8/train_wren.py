"""train_wren.py: train the size wren (width 256, 6 blocks, 8 heads of 32) with its feed-forward layers dense or as a mixture of experts.
Copied from lesson 2's src/lesson2/train_wren.py (the attention page), with these variants instead of its attention ones:
  base         as built: one feed-forward layer of 1,024 hidden units per block
  wide         one feed-forward layer of 4,096 hidden units: the same learned numbers as moe_aux (bar its small router)
  moe_aux      8 experts of 512 hidden units, the top 2 per token (so 1,024 hidden units used per token, as in base), Switch's balancing loss x 0.01
  moe_none     the same, no balancing at all
  moe_bias     the same, balanced by DeepSeek-V3's bias instead of a loss (step 0.001 a batch)
  fine         16 experts of 256, top 4 (the same used and total sizes), balancing loss
  fine_shared  16 routed experts of 256, top 3, plus 1 shared expert of 256 always used (the same used size), balancing loss
The model is the architecture topic's tiny_gpt.py, unchanged (its MoE class: softmax router, top-k, weights renormalised over the chosen).
  python train_wren.py <variant> <seed> [tokens]  ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l8/
The loop is the training course's pretrain.py (AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to 10%,
clipping at 1.0, bf16 autocast, batches of 64 windows of 256 tokens, data order from the seed); held-out loss on all of TinyStories validation.
Every 50 steps it records, per block, each expert's share of the batch's assignments (the load)."""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

VARIANTS = {
    "base": dict(),
    "wide": dict(ffn_hidden=4096),
    "moe_aux": dict(n_experts=8, top_k=2, moe_hidden=512, balance="aux"),
    "moe_none": dict(n_experts=8, top_k=2, moe_hidden=512, balance="none"),
    "moe_bias": dict(n_experts=8, top_k=2, moe_hidden=512, balance="bias", bias_rate=1e-3),
    "fine": dict(n_experts=16, top_k=4, moe_hidden=256, balance="aux"),
    "fine_shared": dict(n_experts=16, top_k=3, moe_hidden=256, n_shared=1, balance="aux"),
}
AUX_COEF = 0.01
if __name__ == "__main__":
    variant, seed = sys.argv[1], int(sys.argv[2]); tokens = float(sys.argv[3]) if len(sys.argv) > 3 else 50e6
    name = variant if tokens == 50e6 else f"{variant}_{int(tokens / 1e6)}m"   # longer runs are recorded under their own name
    BIG = os.path.expanduser("~/kb_data/llm_architecture/l8"); os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
    C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
    cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **C.LADDER["wren"], **VARIANTS[variant])
    m = GPT(cfg).to(dev)
    groups = m.param_groups()
    tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX; perm = np.random.default_rng(seed).permutation(n_win)
    B = 64; steps = int(tokens // (B * C.CTX)); peak = 3e-3
    opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    moes = [b.ffn for b in m.blocks if b.is_moe]
    t0 = time.time(); rows = []; loads = []
    for s in range(steps):
        for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, 300, "cosine")
        ix = perm[s * B:(s + 1) * B]
        xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            _, loss, aux, _ = m(xy[:, :-1], xy[:, 1:])
        total = loss + AUX_COEF * aux if cfg.balance == "aux" and moes else loss
        total.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        if moes and (s % 50 == 0 or s == steps - 1):
            loads.append([s, [[round(float(v), 4) for v in (f.last["load"].float() / f.last["load"].sum())] for f in moes]])
        if (s + 1) % 250 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4), round(float(aux) / max(1, len(moes)), 4) if moes else None])
    torch.cuda.synchronize(); wall = time.time() - t0
    out = dict(variant=name, seed=seed, config=VARIANTS[variant], aux_coef=AUX_COEF if cfg.balance == "aux" and moes else 0,
               params=groups, steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), rows=rows, loads=loads,
               heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
    # held-out load: each expert's share of the assignments on the first 200 validation windows, per block
    if moes:
        va = C.load_bin("val"); m.eval(); cnt = [torch.zeros(cfg.n_experts, device=dev) for _ in moes]
        with torch.no_grad():
            for b0 in range(0, 200, 50):
                xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(b0, b0 + 50)])).to(dev)
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    m(xy[:, :-1])
                for c, f in zip(cnt, moes): c += f.last["load"].float()
        out["heldout_load"] = [[round(float(v), 4) for v in (c / c.sum())] for c in cnt]
    torch.save(m.state_dict(), os.path.join(BIG, f"{name}_s{seed}.pt"))
    json.dump(out, open(os.path.join(H, f"out/runs/{name}_s{seed}.json"), "w"), indent=1)
    print(name, seed, "heldout", out["heldout"], "train", out["train_s"], "s", "total", groups["total"], "active", groups["active"], flush=True)
