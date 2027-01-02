"""probe_town.py <seed> <step>: is the person's town linearly readable from the stream at the prompt's last token, at each
reading, where the lens does not show it? (CPU)

Rows: the last token of the 600 two-hop questions ("Q: Which country does <person> live in? A:") and of the 600 town
prompts ("<person> lives in the town of"), from read_s<seed>_<step>.npz (extract.py). Label: the person's town (48
classes). Probe: multinomial logistic regression on the raw stream (centred with the training mean), L2 penalty 1e-3,
full-batch L-BFGS (lesson 2's linear probe). 5 folds split by person: the probe never sees the person it is tested on, so
it cannot pass by remembering people; it must read a town direction shared by the people of that town. Chance 1/48.
Controls: untrained magpie (step 0), and a control task (each person gets a fixed random town, the same in every fold).
The "blank" count joins the probe with the logit lens (eval_logit_s<seed>_<step>.npz): rows where the lens ranks the
town's first token worse than 100 and the held-out probe names the town.
Writes src/l4/out/probe_s<seed>_<step>.json.
"""
import os, sys, json, numpy as np, torch
from lens_lib import *
torch.set_num_threads(8)
seed, step = int(sys.argv[1]), int(sys.argv[2]); LAB = sys.argv[3] if len(sys.argv) > 3 else "town"
K = 48 if LAB == "town" else 8
R = load_reads(seed, step); E = np.load(os.path.join(L4, f"eval_logit_s{seed}_{step}.npz"))

def fit(X, y, l2=1e-3):
    X = torch.as_tensor(X, dtype=torch.float32); y = torch.as_tensor(y); mu = X.mean(0); Xc = X - mu
    W = torch.zeros(K, X.shape[1], requires_grad=True); b = torch.zeros(K, requires_grad=True)
    opt = torch.optim.LBFGS([W, b], lr=1, max_iter=200, history_size=20, line_search_fn="strong_wolfe")
    def cl():
        opt.zero_grad(); l = torch.nn.functional.cross_entropy(Xc @ W.T + b, y) + l2 * (W * W).sum(); l.backward(); return l
    opt.step(cl); return lambda Z: ((torch.as_tensor(Z, dtype=torch.float32) - mu) @ W.detach().T + b.detach()).argmax(1).numpy()

rng = np.random.default_rng(0); fold = rng.permutation(600) % 5            # person i -> fold (same people in both prompt sets)
ctrl_lab = np.random.default_rng(1).integers(0, K, 600)                    # control task: a fixed random town per person
out = dict(seed=seed, step=step)
th = R["two_hop"][600:].astype(bool)
sets = (("q", slice(600, 1200), np.ones(600, bool)), ("town", slice(0, 600), np.ones(600, bool)))
if LAB == "country":
    sets = (("q_twohop", slice(600, 1200), th), ("q_known", slice(600, 1200), ~th), ("town", slice(0, 600), np.ones(600, bool)))
for nm, sl, use in sets:
    X = R["world"][sl].astype(np.float32)[use]; town = R[LAB][sl][use]; person = R["person"][sl]
    assert (person == np.arange(600)).all(); fold_ = fold[use]; ctrl_ = ctrl_lab[use]; n = int(use.sum())
    res = dict(acc=[], acc_ctrl=[], acc_by_rung={}, blank=[], lens_far=[], correct=[])
    for b in range(7):
        pred = np.zeros(n, int); predc = np.zeros(n, int)
        for k in range(5):
            tr, te = fold_ != k, fold_ == k
            pred[te] = fit(X[tr, b], town[tr])(X[te, b]); predc[te] = fit(X[tr, b], ctrl_[tr])(X[te, b])
        ok = pred == town; res["acc"].append(float(ok.mean())); res["acc_ctrl"].append(float((predc == ctrl_).mean()))
        far = E["rank_" + LAB][sl][use][:, b] > 100
        res["lens_far"].append(int(far.sum())); res["blank"].append(int((far & ok).sum())); res["correct"].append(ok.astype(int).tolist())
        for r in (1, 10, 100, 300, 1000):
            res["acc_by_rung"].setdefault(str(r), []).append(float(ok[R["rung"][sl][use] == r].mean()))
    out[nm] = res
    print(nm, seed, step, "acc", [round(x, 3) for x in res["acc"]], "ctrl", [round(x, 3) for x in res["acc_ctrl"]],
          "blank", res["blank"], "of lens-far", res["lens_far"], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"probe_{LAB}_s{seed}_{step}.json"), "w"))
