"""probes.py: every probe result of lesson 2 from one acts.npz (one magpie seed, one checkpoint). CPU.

Input: X [600 people, 8 frames, 7 points, 384] from acts.py (point 0 = after the embedding, point k = after block k).
Labels: country (8 classes), the control task (each person a fixed random country, drawn once with numpy seed 12345,
the same draw for every model), rung, two-hop half.
Experiments (all accuracies are on rows never trained on):
  by_point     person split (5 folds by person, all 8 frames of a person on the same side): linear probe, DIM, MLP probe
               (256 hidden units), each on real labels and on the control task; plus the linear probe's TRAINING accuracy
               on the control task (random labels can be fit).
  frame_split  the same people on both sides: 4 folds, each holding out 2 of the 8 frames (train on 6 frames of all 600
               people, test on the other 2), averaged over the folds: real and control, linear and MLP probes of 16, 64, 256, 1024 hidden units.
               selectivity = real minus control.
  cos          cosine between the DIM direction and the linear probe's direction, per country, at each point
  one_*        one vector per person (frame 2), no L2 penalty: train and test accuracy on real and control labels
  by_group     person split, linear probe at each point: accuracy on test people by rung and by half
Usage: python probes.py <acts.npz> <out.json>"""
import json, sys
import numpy as np
from probe_lib import fit_linear, fit_mlp, fit_dim, acc, group_folds
import acts as A

K = 8
CTRL_SEED = 12345


def control_labels(P):
    return np.random.default_rng(CTRL_SEED).integers(0, K, P)


def rows(X, p):
    P, F = X.shape[:2]
    return X[:, :, p].reshape(P * F, -1)


def run(path, points=None, mlp_hidden=(16, 64, 256, 1024), quick=False, mlp_at=None):
    X = np.load(path)["X"]
    P, F, NP, d = X.shape
    c, t, rung, hop = A.labels()
    ctrl = control_labels(P)
    person = np.repeat(np.arange(P), F); frame = np.tile(np.arange(F), P)
    yc, yk = c[person], ctrl[person]
    points = range(NP) if points is None else points
    res = dict(chance=1 / K, majority=float(np.bincount(c).max() / P), by_point={}, frame_split={}, cos={}, by_group={})
    for p in points:
        Xp = rows(X, p)
        q = quick or (mlp_at is not None and p not in mlp_at)   # MLP probes only at the chosen points (CPU time)
        r = {k: [] for k in ("lin", "dim", "mlp", "lin_ctrl", "mlp_ctrl", "lin_ctrl_train", "mlp_ctrl_train")}
        grp = {}
        for fi, (tr, te) in enumerate(group_folds(person, 5)):
            lin = fit_linear(Xp[tr], yc[tr], K); r["lin"].append(acc(lin, Xp[te], yc[te]))
            r["dim"].append(acc(fit_dim(Xp[tr], yc[tr], K), Xp[te], yc[te]))
            lc = fit_linear(Xp[tr], yk[tr], K); r["lin_ctrl"].append(acc(lc, Xp[te], yk[te])); r["lin_ctrl_train"].append(acc(lc, Xp[tr], yk[tr]))
            if not q:
                r["mlp"].append(acc(fit_mlp(Xp[tr], yc[tr], K, 256), Xp[te], yc[te]))
                mc = fit_mlp(Xp[tr], yk[tr], K, 256); r["mlp_ctrl"].append(acc(mc, Xp[te], yk[te])); r["mlp_ctrl_train"].append(acc(mc, Xp[tr], yk[tr]))
            pred = lin.predict(Xp[te]); ok = pred == yc[te]
            for name, g in (("rung", rung[person][te]), ("two_hop", hop[person][te])):
                for v in np.unique(g):
                    grp.setdefault(f"{name}={v}", []).append((ok[g == v].sum(), (g == v).sum()))
        # one vector per person (frame 2, the country question's prefix): 480 training people, 384 numbers each
        X1 = X[:, 2, p]
        for tr_p, te_p in group_folds(np.arange(P), 5):
            l1 = fit_linear(X1[tr_p], ctrl[tr_p], K, l2=0.0)
            r.setdefault("one_lin_ctrl_train", []).append(acc(l1, X1[tr_p], ctrl[tr_p])); r.setdefault("one_lin_ctrl_test", []).append(acc(l1, X1[te_p], ctrl[te_p]))
            l2 = fit_linear(X1[tr_p], c[tr_p], K, l2=0.0)
            r.setdefault("one_lin_train", []).append(acc(l2, X1[tr_p], c[tr_p])); r.setdefault("one_lin_test", []).append(acc(l2, X1[te_p], c[te_p]))
        res["by_point"][p] = {k: float(np.mean(v)) for k, v in r.items() if v}
        res["by_group"][p] = {k: float(sum(a for a, _ in v) / sum(b for _, b in v)) for k, v in grp.items()}
        # frame split: same people in train and test
        fs = {"lin": [], "lin_ctrl": []}
        for h in ([] if q else mlp_hidden): fs[f"mlp{h}"] = []; fs[f"mlp{h}_ctrl"] = []
        for f in range(0, F, 2):                      # 4 folds: frames (0,1), (2,3), (4,5), (6,7) held out in turn
            te = (frame == f) | (frame == f + 1); tr = ~te
            fs["lin"].append(acc(fit_linear(Xp[tr], yc[tr], K), Xp[te], yc[te]))
            fs["lin_ctrl"].append(acc(fit_linear(Xp[tr], yk[tr], K), Xp[te], yk[te]))
            if not q:
                for h in mlp_hidden:
                    fs[f"mlp{h}"].append(acc(fit_mlp(Xp[tr], yc[tr], K, h), Xp[te], yc[te]))
                    fs[f"mlp{h}_ctrl"].append(acc(fit_mlp(Xp[tr], yk[tr], K, h), Xp[te], yk[te]))
        res["frame_split"][p] = {k: float(np.mean(v)) for k, v in fs.items()}
        # directions: fit on all people
        lin = fit_linear(Xp, yc, K); dm = fit_dim(Xp, yc, K)
        W = lin.W.numpy(); W = W - W.mean(0); D = dm.D.numpy()
        res["cos"][p] = [float(W[k] @ D[k] / np.linalg.norm(W[k]) / np.linalg.norm(D[k])) for k in range(K)]
        print(p, res["by_point"][p], res["frame_split"][p], flush=True)
    return res


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    quick = "--quick" in sys.argv
    mlp_at = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--mlp-at=")] or None
    out = run(src, quick=quick, mlp_at=mlp_at)
    json.dump(out, open(dst, "w"), indent=1)
