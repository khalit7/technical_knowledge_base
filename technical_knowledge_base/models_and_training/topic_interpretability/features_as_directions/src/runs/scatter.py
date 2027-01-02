"""scatter.py: the 2D picture of section 2, from one acts.npz (seed 0). CPU, seconds.
Training people = fold 0's training side of probes.group_folds over people (480); held out = the other 120.
The plane: the two directions along which the 8 countries' average vectors (training people only, all 8 frames)
differ most (the top 2 principal directions of the 8 centred class means). Every person is drawn once, at the mean of
their 8 frames' vectors, projected on that plane. Also: a linear probe fit on the training people's rows, scored on
the held-out people's rows (the accuracy printed under the figure).
Usage: python scatter.py <acts.npz> <out.json>"""
import json, sys
import numpy as np
import acts as A
from probe_lib import fit_linear, acc, group_folds

X = np.load(sys.argv[1])["X"]; P, F, NP, d = X.shape
c, *_ = A.labels()
tr_p, te_p = next(group_folds(np.arange(P), 5))
person = np.repeat(np.arange(P), F)
out = {"points": {}, "acc": {}}
for p in range(NP):
    Xp = X[:, :, p]
    M = np.stack([Xp[tr_p][c[tr_p] == k].reshape(-1, d).mean(0) for k in range(8)])
    Mc = M - M.mean(0)
    _, _, Vt = np.linalg.svd(Mc, full_matrices=False)
    Z = (Xp.mean(1) - M.mean(0)) @ Vt[:2].T
    Z = Z / np.abs(Z).max()
    out["points"][p] = [[round(float(z[0]), 3), round(float(z[1]), 3), int(c[i]), int(te_p[i])] for i, z in enumerate(Z)]
    rows = Xp.reshape(P * F, d); trr = np.isin(person, np.where(tr_p)[0])
    out["acc"][p] = acc(fit_linear(rows[trr], c[person][trr], 8), rows[~trr], c[person][~trr])
    print(p, out["acc"][p])
json.dump(out, open(sys.argv[2], "w"))
