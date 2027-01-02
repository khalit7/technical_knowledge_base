"""erase_sizematch.py: is section 6's erasure drop bigger than its made-up twin's only because the real eraser edits the
vectors more? (expert review v2). Same people, folds and erasers as erase_heldout.py, after blocks 5 and 6.
For each eraser (one projection, LEACE) and fold: the twin (the same eraser fit on the made-up countries) is scaled so its
edit is as large as the real eraser's: x' = x - a (x - mu) Mt_twin, with a = median over the training people of
|edit_real| / median of |edit_twin| at the answer position. Edit size = |x' - x| / |x - mu|, median over the held-out people.
Usage: python erase_sizematch.py <checkpoint.pt> <answer.npz> <out.json> [blocks, default 5,6; the figure also uses 1,2,3,4]"""
import json, sys
import numpy as np, torch
import acts as A
from probe_lib import fit_linear, erase_basis, group_folds
from probes import control_labels, K
import model as M
from erase_heldout import leace, score, SEL, c

def size(X, Mt, mu):
    """median over people of |x' - x| / |x - mu|, in float64 (float32 moved one borderline person; expert review v3)"""
    X = torch.as_tensor(X).double(); mu = torch.as_tensor(mu).double(); e = (X - mu) @ torch.as_tensor(Mt).double()
    return float(torch.median(e.norm(dim=1) / (X - mu).norm(dim=1)))

if __name__ == "__main__":
    ck, src, dst = sys.argv[1:4]
    m = M.load(ck, A.DEV); Xq = np.load(src)["Xq"]; ctrl = control_labels(len(c)); y = c[SEL]; yc = ctrl[SEL]
    folds = list(group_folds(np.arange(len(SEL)), 5)); n = len(SEL); out = {}
    for k in [int(b) for b in (sys.argv[4] if len(sys.argv) > 4 else "5,6").split(",")]:
        X = Xq[SEL, k]; R = {key: np.zeros(n, bool) for key in ("proj", "proj_twin", "proj_twin_sized", "leace", "leace_twin", "leace_twin_sized")}
        S = {key: [] for key in R}
        for tr, te in folds:
            idx = SEL[te]; mu = torch.as_tensor(X[tr].mean(0))
            Q = erase_basis(fit_linear(X[tr], y[tr], K).W.numpy()); Qc = erase_basis(fit_linear(X[tr], yc[tr], K).W.numpy())
            Lr, muL = leace(X[tr], y[tr]); Lc, muC = leace(X[tr], yc[tr])
            sets = {"proj": (Q @ Q.T, mu), "proj_twin": (Qc @ Qc.T, mu), "leace": (Lr, muL), "leace_twin": (Lc, muC)}
            for base in ("proj", "leace"):
                Mr, mr = sets[base]; Mt, mt = sets[base + "_twin"]
                a = size(X[tr], Mr, mr) / size(X[tr], Mt, mt); sets[base + "_twin_sized"] = ((a * Mt.double()).float(), mt)
            for key, (Mt_, mu_) in sets.items():
                R[key][te] = score(m, idx, k, Mt_, mu_)[0]; S[key].append(size(X[te], Mt_, mu_))
        out[k] = {key: float(v.mean()) for key, v in R.items()}
        out[k]["size"] = {key: float(np.mean(v)) for key, v in S.items()}
        print(k, json.dumps(out[k]), flush=True)
    json.dump(out, open(dst, "w"), indent=1)
