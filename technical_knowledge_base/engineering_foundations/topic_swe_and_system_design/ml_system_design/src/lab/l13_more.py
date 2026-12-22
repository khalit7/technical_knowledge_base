"""Questions that need many data sets, in memory (sections 2 and 3). Writes ../runs/l13_more.json. CPU only, no GPU used.
skew:  how much of the model's gain over the rule does the wrong count cost, over 1,000 data sets?
quiet: eight weeks WITHOUT the billing bug, 40 data sets: does training on flagged conversations alone do harm by itself?
tree:  the same quiet weeks with a decision tree: does a more flexible model survive training on flagged conversations alone?
loop:  section 3's eight weeks with the bug, 600 data sets: do the alarm and the repair hold?
OMP_NUM_THREADS=1 python3 -B l13_more.py"""
import json
import os
from multiprocessing import Pool

import numpy as np

from sklearn.tree import DecisionTreeClassifier

import l13_model as M
import l13_offline as O
import l13_synth as S

HERE = os.path.dirname(os.path.abspath(__file__))
N = 20000
cost = lambda f, y: M.bill(f, y)["cost_per_1000"]


def skew(i):
    seed = 100_000 + 2 * i                                       # no conversation is shared between data sets
    a = M.fit(*M.table(S.make(N, seed)))
    live = S.make(N, seed + 1)
    X, y = M.table(live)
    p = lambda Z: a.predict_proba(Z)[:, 1] > M.THRESHOLD
    return [cost(X[:, 2] > 0, y), cost(p(X), y), cost(p(M.table(live, all_rows=True)[0]), y), round(float(a.predict_proba([[6, 0, 0, 0]])[0, 1]), 4)]


def loop(i):
    w = O.part_b(700_000 + i)["weeks"]
    r, a = w["with_random"], w["flagged_only"]
    return {"found": [x["found_random"] for x in r], "missed": [x["missed_share"] for x in r],
            "alone": [x["missed_share"] for x in a], "precision": [x["precision"] for x in a]}


tree_fit = lambda X, y: DecisionTreeClassifier(min_samples_leaf=50, random_state=0).fit(X, y)


def tree(i):
    return quiet(i, tree_fit, ("flagged", "complete"))


def quiet(i, fit=M.fit, arms=("first", "flagged", "complete")):
    seed = 500_000 + 100 * i
    X0, y0 = M.table(S.make(N, seed))
    # first: never trained again; flagged: on the flagged ones; complete: on everybody (what a team cannot pay for)
    m = {k: fit(X0, y0) for k in arms}
    data = {k: [(X0, y0)] for k in arms}
    out = {k: [] for k in arms}
    for w in range(1, 9):
        X, y = M.table(S.make(N, seed + w))
        for k in arms:
            c = m[k].predict_proba(X)[:, 1]
            f = c > M.THRESHOLD
            b = M.bill(f, y)
            low = ~f
            out[k].append({"cost": b["cost_per_1000"], "missed_share": round(b["missed"] / b["needed"], 4), "flagged": b["flagged"],
                           "mean_chance": round(float(c.mean()), 4), "needed": round(float(y.mean()), 4),
                           "chance_below": round(float(c[low].mean()), 4) if low.any() else None,      # None: everybody was flagged
                           "needed_below": round(float(y[low].mean()), 4) if low.any() else None})
            if k != "first":
                got = f if k == "flagged" else np.ones(N, bool)
                data[k].append((X[got], y[got]))
                last = data[k][-2:]                              # the last two weeks' labels, as in section 3
                out[k][-1]["yes_in_training"] = round(float(np.concatenate([v for _, v in last]).mean()), 4)
                m[k] = fit(np.vstack([v for v, _ in last]), np.concatenate([v for _, v in last]))
    return out


if __name__ == "__main__":
    with Pool(8) as pool:
        sk, q = pool.map(skew, range(1000), 8), pool.map(quiet, range(40), 1)
        t, l = pool.map(tree, range(40), 1), pool.map(loop, range(600), 4)
    t = {k: [[w["cost"] for w in x[k]] for x in t] for k in ("flagged", "complete")}      # cost per 1,000, week by week
    json.dump({"skew_columns": ["rule", "model", "skew", "chance of six messages"], "skew": sk, "quiet": q, "tree": t, "loop": l}, open(os.path.join(HERE, "../runs/l13_more.json"), "w"))
