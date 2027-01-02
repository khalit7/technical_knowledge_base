"""erase_rerun5.py: the block-5 LEACE test rerun fresh (cold read v4, item 1; lesson 1's at-the-edge rule). Same people and
erasers as erase_sizematch.py, but a new split into 5 folds by person (seed 1 instead of 0) and new made-up countries
(numpy seed 54321 instead of 12345). After block 5: LEACE, its made-up twin scaled to the same edit size (factor = real
eraser's median edit size on the training people / the twin's), nothing erased.
Usage: python erase_rerun5.py <checkpoint.pt> <answer.npz> <out.json>"""
import json, sys
import numpy as np, torch
import acts as A
from probe_lib import group_folds
from probes import K
import model as M
from erase_heldout import leace, score, SEL, c
from erase_sizematch import size

if __name__ == "__main__":
    ck, src, dst = sys.argv[1:4]
    m = M.load(ck, A.DEV); Xq = np.load(src)["Xq"]; y = c[SEL]
    yc = np.random.default_rng(54321).integers(0, K, len(c))[SEL]
    n = len(SEL); k = 5; X = Xq[SEL, k]; R = {key: np.zeros(n, bool) for key in ("leace", "twin_sized")}
    for tr, te in group_folds(np.arange(n), 5, seed=1):
        idx = SEL[te]; Lr, muL = leace(X[tr], y[tr]); Lc, muC = leace(X[tr], yc[tr])
        a = size(X[tr], Lr, muL) / size(X[tr], Lc, muC)
        R["leace"][te] = score(m, idx, k, Lr, muL)[0]; R["twin_sized"][te] = score(m, idx, k, (a * Lc.double()).float(), muC)[0]
    out = {key: float(v.mean()) for key, v in R.items()}; out["n_leace"] = int(R["leace"].sum()); out["n_twin"] = int(R["twin_sized"].sum())
    print(json.dumps(out)); json.dump(out, open(dst, "w"), indent=1)
