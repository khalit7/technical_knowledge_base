"""train_tuned.py <seed> <step> [--device cuda|cpu] [--steps N]: train magpie's tuned lens (one affine translator per
reading 0..5), as Belrose et al. 2023 (arXiv 2303.08112v6, section 3): translators start at the identity, the loss is the
KL divergence from the model's own final distribution to the lens's, summed over the six readings, the model frozen.

Text: rows of 256 tokens: each draw is, with chance 0.06, one generated world document (gen.bin, short), otherwise 257 tokens of TinyStories (only the first 256 are used: the target is magpie's output, so no shifted copy is needed)
training text (ts_train.bin); so about 6% of rows but only about 0.6% of tokens are generated (numpy seed 11). This file header was corrected after the runs; the code is unchanged.

The two-hop question about a two-hop person never occurs in that text (the world's check_world.py: 0 leaks), and the
evaluation (lens_eval.py) uses TinyStories validation text and the evaluation prompts, none of which are trained on here.
Departures from the paper: Adam (lr 1e-3, cosine to 0), batch 32 rows x 256 tokens, weight decay 1e-3; the paper used SGD
with Nesterov momentum (lr 1.0, 250 steps of 2^18 tokens) and later Muon. Loss curve logged every 50 steps.
Writes ~/kb_data/interp/l4/tuned_s<seed>_<step>.pt (state, log) and src/l4/out/train_tuned_s<seed>_<step>.json (log).
"""
import os, sys, json, time, argparse, math, numpy as np, torch
from lens_lib import *
from model import load
ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("step", type=int)
ap.add_argument("--device", default="cuda"); ap.add_argument("--steps", type=int, default=1500); ap.add_argument("--bs", type=int, default=32)
a = ap.parse_args(); dev = a.device; torch.set_num_threads(8)
D = os.path.join(IT, "magpie", "data")
ts = np.memmap(os.path.join(D, "ts_train.bin"), dtype=np.uint16, mode="r")
gen = np.memmap(os.path.join(D, "gen.bin"), dtype=np.uint16, mode="r"); goff = np.load(os.path.join(D, "gen_off.npy"))
rng = np.random.default_rng(11)

def row():
    """256+1 tokens: documents packed as in training, <|endoftext|> (id 0) before each."""
    out = []
    while len(out) < 257:
        if rng.random() < 0.06:
            g = int(rng.integers(len(goff) - 1)); out += [0] + gen[goff[g]:goff[g + 1]].astype(int).tolist()
        else:
            s = int(rng.integers(len(ts) - 600)); out += ts[s:s + 257].astype(int).tolist()
    return out[:257]

M = load(ckpt(a.seed, a.step), dev); H = Head(a.seed, a.step).to(dev); T = Tuned().to(dev)
for p in list(M.parameters()) + list(H.parameters()): p.requires_grad_(False)
names = [f"blocks.{i}.hook_resid_pre" for i in range(6)] + ["blocks.5.hook_resid_post"]
opt = torch.optim.Adam(T.parameters(), lr=1e-3, weight_decay=1e-3)
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: 0.5 * (1 + math.cos(math.pi * min(i, a.steps) / a.steps)))
log, t0 = [], time.time()
for it in range(a.steps + 1):
    x = torch.tensor([row() for _ in range(a.bs)], device=dev)[:, :256]
    with torch.no_grad():
        _, cache = M.run_with_cache(x, names_filter=lambda n: n in names)
        hs = [cache[n].reshape(-1, 384).float() for n in names]
        lpf = H(hs[6]).log_softmax(-1); pf = lpf.exp()
    losses = []
    for b in range(6):
        lp = H(T(hs[b], b)).log_softmax(-1); losses.append((pf * (lpf - lp)).sum(-1).mean())
    loss = sum(losses)
    if it < a.steps:
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(T.parameters(), 1.0); opt.step(); sched.step()
    if it % 50 == 0 or it == a.steps:
        log.append(dict(step=it, kl=[round(float(l), 4) for l in losses], sec=round(time.time() - t0, 1)))
        print(log[-1], flush=True)
T = T.cpu()
torch.save(dict(state=T.state_dict(), log=log, args=vars(a)), os.path.join(L4, f"tuned_s{a.seed}_{a.step}.pt"))
json.dump(dict(log=log, args=vars(a)), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"train_tuned_s{a.seed}_{a.step}.json"), "w"))
print("saved", a.seed, a.step, "%.0fs" % (time.time() - t0))
