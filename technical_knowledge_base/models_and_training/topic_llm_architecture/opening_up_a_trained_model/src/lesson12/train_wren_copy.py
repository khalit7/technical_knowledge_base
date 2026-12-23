"""train_wren_copy.py: train wren as built (width 256, 6 blocks, 8 heads; lesson 2's loop, copied from src/lesson2/train_wren.py) and measure,
all through training, how well it copies: does copying arrive gradually or at once?
Copying test (as lesson 2 did for robin): 50 common story tokens in random order, then the same 50 again, after the start token;
16 texts, fixed for all runs. Loss on the first copy (from its 2nd token) and on the second copy (from its 2nd token); the copying gain is
first minus second. Also the loss on the first 64 held-out windows. Measured at step 0, every 20 steps to 600, every 100 to the end.
python train_wren_copy.py <seed>  ->  out/wren_copy_s<seed>.json"""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
from tiny_gpt import GPT, GPTConfig

seed = int(sys.argv[1]); tokens = 50e6
C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], n_head=8))
m = GPT(cfg).to(dev)
tr = C.load_bin("train"); n_win = (len(tr) - 1) // C.CTX; perm = np.random.default_rng(seed).permutation(n_win)
va = C.load_bin("val")
# the copying test: 500 commonest tokens of the first 20M training tokens (special tokens excluded), 16 texts of 50 drawn without repeats
cnt = np.bincount(tr[:20_000_000].astype(np.int64), minlength=C.VOCAB); cnt[0] = 0; common = np.argsort(-cnt)[:500]
rng = np.random.default_rng(12); R = np.stack([rng.choice(common, 50, replace=False) for _ in range(16)])
X = torch.tensor(np.concatenate([np.zeros((16, 1), np.int64), R, R], 1), device=dev)        # (16, 101)
V = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(64)])).to(dev)


@torch.no_grad()
def probe():
    m.eval()
    lg = m(X[:, :-1])[0].float(); lp = -lg.log_softmax(-1).gather(-1, X[:, 1:, None])[..., 0]     # loss of predicting token t+1
    first = float(lp[:, 1:50].mean()); second = float(lp[:, 51:100].mean())                   # targets 2..50 of copy 1; 2..50 of copy 2
    held = float(m(V[:, :-1], V[:, 1:])[1]); m.train(); return [round(first, 4), round(second, 4), round(held, 4)]


B = 64; steps = int(tokens // (B * C.CTX)); peak = 3e-3
opt = torch.optim.AdamW(param_groups(m, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
at = set([0] + list(range(20, 601, 20)) + list(range(700, steps, 100)) + [steps])
t0 = time.time(); rows = [[0] + probe()]
for s in range(steps):
    for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, 300, "cosine")
    ix = perm[s * B:(s + 1) * B]
    xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = m(xy[:, :-1], xy[:, 1:])[1]
    loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
    if s + 1 in at: rows.append([s + 1] + probe())
torch.cuda.synchronize(); wall = time.time() - t0
out = dict(seed=seed, steps=steps, tokens=steps * B * C.CTX, train_s=round(wall, 1), cols=["step", "first_copy", "second_copy", "heldout64"], rows=rows,
           heldout=round(C.heldout_loss(m), 4), torch=torch.__version__, gpu=torch.cuda.get_device_name())
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(out, open(os.path.join(H, f"out/wren_copy_s{seed}.json"), "w"), indent=1)
print("seed", seed, "heldout", out["heldout"], "s", out["train_s"], [r for r in rows if r[0] in (0, 100, 200, 300, 400, 600, 1000, steps)], flush=True)
