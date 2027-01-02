"""probes_answer.py: probes at reading point B (last token of the country question), one vector per person.
Population: the people magpie knows, i.e. the known-country half (country written with the person in training) on rungs
100, 300 and 1,000 (180 people; magpie names their country for most of them). 5 folds by person (36 held out at a time). At each of the 7 points: linear probe (l2 1e-3), difference in means, and the
linear probe on the control task (made-up countries, probes.control_labels), held-out accuracy overall and by rung.
Also: the linear probe fit on all 180, applied to the known half's rungs 1 and 10 (120 people magpie mostly does not know)
and to the two-hop half (country never written with the person):
accuracy against the true country and agreement with magpie's own answer (behaviour json).
Also, for the same 180 people: cosine between the linear probe's and DIM's direction per country (fit on all 180), and
the linear probe at the NAME's last piece (acts.npz, 8 frames, 5 folds by person) for comparison.
Usage: python probes_answer.py <answer.npz> <behaviour.json> <out.json> [--scatter <scatter_out.json>] [--name <acts.npz>]"""
import json, sys
import numpy as np
import acts as A
from probe_lib import fit_linear, fit_dim, acc, group_folds
from probes import control_labels, K

Xq = np.load(sys.argv[1])["Xq"]; beh = json.load(open(sys.argv[2]))
c, t, rung, hop = A.labels(); ctrl = control_labels(len(c))
kn = np.where((~hop) & (rung >= 100))[0]; lo = np.where((~hop) & (rung < 100))[0]; th = np.where(hop)[0]
res = dict(n_known=len(kn), by_point={}, by_rung={}, twohop={}, low_rungs={})
for p in range(Xq.shape[1]):
    X = Xq[kn, p]; y = c[kn]; yk = ctrl[kn]; r = rung[kn]
    a = {"lin": [], "dim": [], "lin_ctrl": []}; ok = np.zeros(len(kn), bool)
    for tr, te in group_folds(np.arange(len(kn)), 5):
        lin = fit_linear(X[tr], y[tr], K); a["lin"].append(acc(lin, X[te], y[te])); ok[te] = lin.predict(X[te]) == y[te]
        a["dim"].append(acc(fit_dim(X[tr], y[tr], K), X[te], y[te]))
        a["lin_ctrl"].append(acc(fit_linear(X[tr], yk[tr], K), X[te], yk[te]))
    res["by_point"][p] = {k: float(np.mean(v)) for k, v in a.items()}
    res["by_rung"][p] = {str(v): float(ok[r == v].mean()) for v in A.FACTS["rungs"] if (r == v).any()}
    lin = fit_linear(X, y, K); pred = lin.predict(Xq[th, p])
    mp = np.array(beh["country_pred"])[th] if "country_pred" in beh else None
    res["low_rungs"][p] = float((lin.predict(Xq[lo, p]) == c[lo]).mean())
    hi = rung[th] >= 300
    res["twohop"][p] = dict(acc_true=float((pred == c[th]).mean()), acc_true_r300=float((pred == c[th])[hi].mean()),
                            agree_magpie=float((pred == mp).mean()) if mp is not None else None)
    print(p, res["by_point"][p], res["by_rung"][p], res["twohop"][p], flush=True)
for p in range(Xq.shape[1]):
    X = Xq[kn, p]; y = c[kn]
    W = fit_linear(X, y, K).W.numpy(); W = W - W.mean(0); Dd = fit_dim(X, y, K).D.numpy()
    res.setdefault("cos", {})[p] = [float(W[k] @ Dd[k] / np.linalg.norm(W[k]) / np.linalg.norm(Dd[k])) for k in range(K)]
if "--name" in sys.argv:
    Xn = np.load(sys.argv[sys.argv.index("--name") + 1])["X"][kn]; P, F = Xn.shape[:2]; person = np.repeat(np.arange(P), F)
    res["name_known"] = {}
    for p in range(Xn.shape[2]):
        Xp = Xn[:, :, p].reshape(P * F, -1); y = c[kn][person]
        res["name_known"][p] = float(np.mean([acc(fit_linear(Xp[tr], y[tr], K), Xp[te], y[te]) for tr, te in group_folds(person, 5)]))
    print("name_known", res["name_known"])
res["majority"] = float(np.bincount(c[kn]).max() / len(kn))
json.dump(res, open(sys.argv[3], "w"), indent=1)
if "--scatter" in sys.argv:
    # section 2's plane, for the same 180 people, at B and at the name (each person's 8 frames averaged)
    sel = kn
    tr_p, te_p = next(group_folds(np.arange(len(sel)), 5))
    srcs = {"answer": Xq[sel]}
    if "--name" in sys.argv: srcs["name"] = np.load(sys.argv[sys.argv.index("--name") + 1])["X"][sel].mean(1)
    out = {}
    for place, XX in srcs.items():
        out[place] = {"points": {}, "acc": {}}
        for p in range(XX.shape[1]):
            X = XX[:, p]; y = c[sel]
            M = np.stack([X[tr_p][y[tr_p] == k].mean(0) for k in range(K)])
            _, _, Vt = np.linalg.svd(M - M.mean(0), full_matrices=False)
            Z = (X - M.mean(0)) @ Vt[:2].T; Z = Z / np.abs(Z).max()
            out[place]["points"][p] = [[round(float(z[0]), 3), round(float(z[1]), 3), int(y[i]), int(te_p[i])] for i, z in enumerate(Z)]
            out[place]["acc"][p] = acc(fit_linear(X[tr_p], y[tr_p], K), X[te_p], y[te_p])
    json.dump(out, open(sys.argv[sys.argv.index("--scatter") + 1], "w"))
