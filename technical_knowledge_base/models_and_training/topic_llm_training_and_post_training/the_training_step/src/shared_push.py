"""shared_push.py: what direction a new model's positions push in, and what the first steps learn (lesson 1, sections 4
and 7 and the whole step; review round 5, item 1). Writes out/shared_push.json.

Run from this folder (GPU, under the bench lock): sh ../../src/world/gpu.sh l1 <world venv python> shared_push.py
A. wren at birth (and robin-base) on the first batch, fp32: the average over the 16,384 positions of the logit gradient
   p - onehot equals pbar - f (pbar: the average predicted distribution; f: the batch's target frequencies). How close
   pbar is to uniform, the cosine between pbar - f and uniform - f, and how much of the whole-model gradient the shared
   part alone gives: G_s, the gradient with every position's push replaced by pbar - f (cosine with G, length ratio).
B. Two wren runs, seed 0, peak 0.003, warmup 300 and none (the world's step, bf16, clipping 1.0), 60 steps. After each
   step, on 64 held-out windows: the loss; the cost of predicting every position with the model's average distribution
   (pbar's cross-entropy: what the model would score using no context); the context gain (their difference); and
   KL(f_train || pbar), the distance of the average prediction from the training set's token frequencies.
"""
import json, math, os
import numpy as np, torch, torch.nn.functional as F
import trace_step as TS
from trace_step import C, PT, DEV, r, batch_for
import spike as SP

V = C.VOCAB
tr = C.load_bin("train"); T = TS.T
perm = np.random.default_rng(0).permutation((len(tr) - 1) // T)
cnt = np.bincount(tr, minlength=V).astype(np.float64)
f_train = torch.tensor((cnt + 1) / (cnt + 1).sum(), device=DEV, dtype=torch.float32)  # add-one, as the world's floor
va = C.load_bin("val")
ev = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(64)])).to(DEV)


def flat_grad(m):
    return torch.cat([p.grad.flatten() for p in m.parameters() if p.grad is not None])


def part_a(model):
    model = model.float(); xy = batch_for(0, perm, tr); x, y = xy[:, :-1], xy[:, 1:]
    z = model(x)[0].float().reshape(-1, V); yt = y.reshape(-1)
    p = z.softmax(-1); pbar = p.mean(0).detach()
    f = torch.bincount(yt, minlength=V).float() / yt.numel()
    u = torch.full_like(f, 1.0 / V)
    loss = F.cross_entropy(z, yt); model.zero_grad(); loss.backward(retain_graph=True); G = flat_grad(model).clone()
    model.zero_grad(); (z * (pbar - f)).sum(-1).mean().backward(); Gs = flat_grad(model).clone(); model.zero_grad()
    g = p.detach().clone(); g[torch.arange(len(g)), yt] -= 1
    own = (g - (pbar - f)).norm(dim=1).mean()  # each position's own part, beyond the shared push
    top = torch.topk(f, 5)
    return {"pbar_minus_u_over_f_minus_u": r(float((pbar - u).norm() / (f - u).norm()), 4),
            "cos_shared_push_vs_u_minus_f": r(float(F.cosine_similarity(pbar - f, u - f, 0)), 4),
            "shared_push_len": r(float((pbar - f).norm()), 4), "own_part_len_mean": r(float(own), 4),
            "cos_G_Gs": r(float(F.cosine_similarity(G, Gs, 0)), 4), "Gs_over_G": r(float(Gs.norm() / G.norm()), 4),
            "G_norm": r(float(G.norm()), 4),
            "batch_top5": [[C.tokenizer().decode([int(i)]), r(float(v), 4)] for v, i in zip(top.values, top.indices)]}


@torch.no_grad()
def probe(model):
    model.eval()
    with torch.autocast("cuda", dtype=torch.bfloat16):
        z = model(ev[:, :-1])[0]
    lp = z.float().reshape(-1, V).log_softmax(-1); yt = ev[:, 1:].reshape(-1)
    pbar = lp.exp().mean(0)
    loss = float(-lp[torch.arange(len(yt)), yt].mean())
    nocontext = float(-pbar.log()[yt].mean())
    kl = float((f_train * (f_train.log() - pbar.log())).sum())
    model.train()
    return [r(loss, 4), r(nocontext, 4), r(nocontext - loss, 4), r(kl, 4)]


def part_b(warmup, steps=60, peak=3e-3):
    model, opt = SP.make(0, peak); rows = [[0] + probe(model)]
    for k in range(steps):
        l, gn, mv = SP.step(model, opt, batch_for(k, perm, tr), PT.lr_at(k, 1000, peak, warmup, "cosine"))
        rows.append([k + 1, r(l, 4)] + probe(model))
    return rows


out = {"A_wren_birth": part_a(C.build("wren", DEV, 0)), "A_robin_base": part_a(C.load("robin-base", DEV)),
       "B_cols": ["step", "train_loss", "eval_loss", "eval_nocontext", "context_gain", "kl_ftrain_pbar"] ,
       "unigram_floor_world": 6.00549}
print(out["A_wren_birth"], out["A_robin_base"], flush=True)
out["B_warm300"] = part_b(300); out["B_warm0"] = part_b(0)
json.dump(out, open(os.path.join(TS.OUT, "shared_push.json"), "w"))
print("written", flush=True)
