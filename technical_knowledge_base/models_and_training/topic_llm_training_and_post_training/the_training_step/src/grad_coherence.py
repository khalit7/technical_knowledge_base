"""grad_coherence.py: why a new model's gradient is large (lesson 1, section 4; review round 4). CPU, fp32, a few minutes.
On wren's first batch (windows perm[0:64]), for wren at birth, robin at birth (seed 0) and robin-base:
  - pos_len: the mean length of one position's logit gradient, softmax(z) - onehot(target) (before the 1/16,384);
  - coherence: |mean over positions of those vectors| / pos_len: how much of one position's push survives averaging
    (1 if every position pushes the same way, about 1/sqrt(16,384) = 0.8% if they point in random directions);
  - grad_norm: the whole-model gradient norm of the mean loss.
Also, for wren and robin at birth: the target's logit minus its row's mean, and the softmax denominator's excess over ln V
(the two terms of section 3's aside). Writes out/grad_coherence.json.
"""
import json, math, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402

tr = C.load_bin("train"); T = C.CTX
perm = np.random.default_rng(0).permutation((len(tr) - 1) // T)
xy = torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in perm[:64]]))
x, y = xy[:, :-1], xy[:, 1:]
out = {}
for name, make in [("wren_birth", lambda: C.build("wren", "cpu", 0)), ("robin_birth", lambda: C.build("robin", "cpu", 0)),
                   ("robin_base", lambda: C.load("robin-base", "cpu"))]:
    m = make().float()
    res = m(x, y); logits, loss = res[0], res[1]
    loss.backward()
    gn = math.sqrt(sum(float(p.grad.pow(2).sum()) for p in m.parameters()))
    with torch.no_grad():
        z = logits.float().reshape(-1, C.VOCAB)
        g = z.softmax(-1); g[torch.arange(len(g)), y.reshape(-1)] -= 1
        pos_len = float(g.norm(dim=1).mean())
        coh = float(g.mean(0).norm()) / pos_len
        rec = {"loss": float(loss), "grad_norm": gn, "pos_len": pos_len, "coherence": coh,
               "p_target_mean": float(z.softmax(-1)[torch.arange(len(z)), y.reshape(-1)].mean())}
        if name in ("wren_birth", "robin_birth"):
            tgt = z[torch.arange(len(z)), y.reshape(-1)]
            rec["target_minus_row_mean"] = float((tgt - z.mean(1)).mean())
            rec["lse_excess_over_lnV"] = float((torch.logsumexp(z, 1) - z.mean(1)).mean() - math.log(C.VOCAB))
            rec["sigma_sq_half"] = float(z.std(1).pow(2).mean() / 2)
            rec["ln_V"] = math.log(C.VOCAB)
    out[name] = rec
    print(name, rec, flush=True)
json.dump(out, open(os.path.join(HERE, "out", "grad_coherence.json"), "w"), indent=1)
