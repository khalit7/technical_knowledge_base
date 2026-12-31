"""Lesson 12: from the swarm to a mix. Rules fixed before the proxies ran:
  data      the 40 Dirichlet proxies: weights (four numbers summing to 1) -> bits per byte on C4, 100 domains
  models    linear:    bpb = sum_i b_i w_i                                (one number per source; no intercept, the weights sum to 1)
            quadratic: bpb = sum_i b_i w_i + sum_{i<j} b_ij w_i w_j       (adds one number per pair of sources: 10 in all)
            both by least squares
  choose    the model with the lower error in 5-fold cross-validation (each proxy predicted by a fit that did not see it)
  check     fitted on the 40 Dirichlet proxies only, predict the three baselines (natural, equal, web only), never seen
  also      (for the lesson's section 6, not part of the choice) the data mixing law's form, bpb = c + exp(a + sum_j t_j w_j)
            with t_web = 0, fitted by nonlinear least squares and cross-validated the same way; and each form's prediction
            along one line of mixes: the wiki weight from 0 to the cap, the rest split as natural shares split web, qa, edu
  best mix  the chosen model's lowest prediction over every mix on a grid of 0.01, with each source read at most 4 times in
            sparrow's 160M tokens (lesson 11: up to about 4 epochs costs little); rounded weights, summing to 1
Writes work/fit.json.  usage: python -B fit.py"""
import itertools, json, os
import numpy as np
WORK = os.path.expanduser(os.environ.get("L12_WORK", "~/kb_data/data/l12/work")); RUNS = os.path.expanduser(os.environ.get("L12_RUNS", "~/kb_data/data/l12/w/runs"))
S = ["web", "qa", "edu", "wiki"]; PAIRS = list(itertools.combinations(range(4), 2))
mixes = json.load(open(os.path.join(WORK, "swarm_mixes.json")))
res = {m["name"]: json.load(open(os.path.join(RUNS, "proxy_" + m["name"], "result.json"))) for m in mixes}
src = json.load(open(os.path.join(WORK, "sources.json")))["sources"]


def feats(w, kind):
    w = np.atleast_2d(np.asarray(w, float))
    return w if kind == "linear" else np.concatenate([w, np.stack([w[:, i] * w[:, j] for i, j in PAIRS], 1)], 1)


def fit(X, y, kind):
    return np.linalg.lstsq(feats(X, kind), y, rcond=None)[0]


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b)); return float(np.corrcoef(ra, rb)[0, 1])


D = [m for m in mixes if m["kind"] == "dirichlet"]
X = np.array([[m["weights"][s] for s in S] for m in D]); y = np.array([res[m["name"]]["final"]["bpb_c4_domains"] for m in D])
out = {"sources": S, "n_proxies": len(D), "y_min": float(y.min()), "y_max": float(y.max()), "models": {}}
folds = np.arange(len(D)) % 5
for kind in ("linear", "quadratic"):
    pred = np.zeros(len(D))
    for k in range(5):
        c = fit(X[folds != k], y[folds != k], kind); pred[folds == k] = feats(X[folds == k], kind) @ c
    c = fit(X, y, kind)
    base = {m["name"]: {"pred": float((feats([m["weights"][s] for s in S], kind) @ c)[0]), "proxy": res[m["name"]]["final"]["bpb_c4_domains"]}
            for m in mixes if m["kind"] == "baseline"}
    out["models"][kind] = {"coef": c.tolist(), "cv_rmse": float(np.sqrt(np.mean((pred - y) ** 2))), "cv_spearman": spearman(pred, y),
                           "cv_pred": pred.tolist(), "train_rmse": float(np.sqrt(np.mean((feats(X, kind) @ c - y) ** 2))), "baselines": base}
from scipy.optimize import curve_fit
def law(W, c, a, t1, t2, t3): return c + np.exp(a + W[:, 1] * t1 + W[:, 2] * t2 + W[:, 3] * t3)
def fit_law(Xf, yf):
    p0 = [float(yf.min()) - 0.05, float(np.log(max(yf.max() - yf.min(), 1e-3))), 0.0, 0.0, 0.0]
    return curve_fit(law, Xf, yf, p0=p0, maxfev=200000)[0]
pred = np.zeros(len(D))
for k in range(5):
    pl = fit_law(X[folds != k], y[folds != k]); pred[folds == k] = law(X[folds == k], *pl)
pl = fit_law(X, y)
out["law"] = {"params": dict(zip(["c", "a", "t_qa", "t_edu", "t_wiki"], pl.tolist())), "cv_rmse": float(np.sqrt(np.mean((pred - y) ** 2))),
              "cv_spearman": spearman(pred, y), "cv_pred": pred.tolist(),
              "baselines": {m["name"]: float(law(np.array([[m["weights"][s] for s in S]]), *pl)[0]) for m in mixes if m["kind"] == "baseline"}}
kind = min(out["models"], key=lambda k: out["models"][k]["cv_rmse"]); out["chosen"] = kind
c = np.array(out["models"][kind]["coef"])
# the grid: every mix with weights in steps of 0.01
g = np.array([(a, b, cc, 100 - a - b - cc) for a in range(101) for b in range(101 - a) for cc in range(101 - a - b)]) / 100
cap = np.array([4 * src[s]["tokens"] / 160e6 for s in S])                     # largest weight that reads a source at most 4 times
ok = (g <= cap).all(1)
pg = feats(g, kind) @ c
i = np.flatnonzero(ok)[np.argmin(pg[ok])]; j = int(np.argmin(pg))
out["best_mix"] = {s: round(float(v), 2) for s, v in zip(S, g[i])}; out["best_pred"] = float(pg[i])
out["best_uncapped"] = {s: round(float(v), 2) for s, v in zip(S, g[j])}; out["best_uncapped_pred"] = float(pg[j])
out["cap"] = dict(zip(S, cap.tolist()))
best_dir = int(np.argmin(y)); out["best_proxy"] = {"name": D[best_dir]["name"], "weights": D[best_dir]["weights"], "bpb": float(y[best_dir])}
nat = np.array([src[s]["tokens"] for s in S[:3]], float); nat /= nat.sum()
xs = np.round(np.arange(0, 0.7501, 0.025), 3); line = np.array([np.concatenate([(1 - x) * nat, [x]]) for x in xs])
out["slice_wiki"] = {"wiki": xs.tolist(), "law": law(line, *pl).tolist(),
                     **{k: (feats(line, k) @ np.array(v["coef"])).tolist() for k, v in out["models"].items()}}
out["y"] = y.tolist(); out["X"] = X.tolist(); out["names"] = [m["name"] for m in D]
json.dump(out, open(os.path.join(WORK, "fit.json"), "w"), indent=1)
print("law cv rmse", round(out["law"]["cv_rmse"], 4), "cv rho", round(out["law"]["cv_spearman"], 3), out["law"]["params"])
for k, v in out["models"].items(): print(k, "cv rmse", round(v["cv_rmse"], 4), "cv rho", round(v["cv_spearman"], 3), {n: (round(b["pred"], 4), round(b["proxy"], 4)) for n, b in v["baselines"].items()})
print("chosen", kind, "best", out["best_mix"], round(out["best_pred"], 4), "uncapped", out["best_uncapped"], "best proxy", out["best_proxy"]["name"], round(out["best_proxy"]["bpb"], 4))
