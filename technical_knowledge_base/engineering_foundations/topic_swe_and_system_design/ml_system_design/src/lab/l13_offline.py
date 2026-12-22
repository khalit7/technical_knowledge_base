"""Sections 1 to 4 without a database: the same generator, features and model, in memory. Three seeds each.
Writes ../runs/l13_offline.json. CPU only, no GPU used."""
import json
import os

import numpy as np
import sklearn

import l13_model as M
import l13_synth as S

HERE = os.path.dirname(os.path.abspath(__file__))
N = 20000


def part_a(seed):
    train, live = S.make(N, seed), S.make(N, seed + 1)
    Xt, yt = M.table(train)
    X, y = M.table(live)
    a = M.fit(Xt, yt)
    p = lambda m, Z: m.predict_proba(Z)[:, 1] > M.THRESHOLD
    Xw, _ = M.table(train, whole=True)
    b = M.fit(Xw, yt)
    held = S.make(N, seed + 2)
    Xh, yh = M.table(held)
    Xhw, _ = M.table(held, whole=True)
    now, end = p(b, X), p(b, M.table(live, whole=True)[0])
    c = a.predict_proba(X)[:, 1]
    calib = [[lo, hi, int(g.sum()), round(float(c[g].mean()), 4), round(float(y[g].mean()), 4)]
             for lo, hi in ((0, .1), (.1, .2), (.2, .4), (.4, .7), (.7, 1)) for g in [(c > lo) & (c <= hi)]]
    three = (X == [3, 0, 0, 0]).all(axis=1)
    return {"seed": seed, "disagree": int((p(a, X) != now).sum()), "b_missed_then_flagged_at_the_end": int((end & ~now & (y == 1)).sum()),
            "calibration": calib, "three_messages_no_sign": int(three.sum()), "two_messages_still": int((X == [2, 1, 0, 0]).all(axis=1).sum()), "chance_of_two_still": round(float(a.predict_proba([[2, 1, 0, 0]])[0, 1]), 4),
            "chance_of_six": round(float(a.predict_proba([[6, 0, 0, 0]])[0, 1]), 4),
            "only_a_flags": int((p(a, X) & ~now).sum()), "only_a_flags_needed": int((p(a, X) & ~now & (y == 1)).sum()), "coef": [round(float(c), 3) for c in a.coef_[0]], "intercept": round(float(a.intercept_[0]), 3),
            "nothing": M.bill(np.zeros(N), y), "everything": M.bill(np.ones(N), y), "rule": M.bill(X[:, 2] > 0, y),
            "model": M.bill(p(a, X), y), "skew": M.bill(p(a, M.table(live, all_rows=True)[0]), y),
            "offline_a": M.bill(p(a, Xh), yh), "offline_b": M.bill(p(b, Xhw), yh), "live_b": M.bill(p(b, X), y)}


def part_b(seed, weeks=8, bug_from=4, share=0.02):
    """Weekly traffic; from week `bug_from` on a billing bug sends a new kind of conversation. Three ways of learning."""
    X0, y0 = M.table(S.make(N, seed))
    first = M.fit(X0, y0)
    models = {"frozen": first, "flagged_only": first, "with_random": first}
    data = {k: ([X0], [y0], [np.ones(N)]) for k in models}
    rng = np.random.default_rng(seed)
    out = {k: [] for k in models}
    for w in range(1, weeks + 1):
        X, y = M.table(S.make(N, seed * 100 + w, bug=w >= bug_from))
        for k in models:
            flag = models[k].predict_proba(X)[:, 1] > M.THRESHOLD
            pick = (~flag) & (rng.random(N) < share) if k == "with_random" else np.zeros(N, bool)
            r = M.bill(flag, y)
            r["precision"] = round(r["right"] / max(1, r["flagged"]), 4)
            r["missed_share"] = round(r["missed"] / r["needed"], 4)
            r["looks_random"], r["found_random"] = int(pick.sum()), int((pick & (y == 1)).sum())
            r["cost_with_random"] = round(float(M.LOOK * (flag.sum() + pick.sum()) + M.MISS * ((~flag & ~pick) & (y == 1)).sum()) / N * 1000, 1)
            r["charged"], r["charged_flagged"] = int((X[:, 3] == 1).sum()), int((flag & (X[:, 3] == 1)).sum())
            r["charge_weight"] = round(float(models[k].coef_[0][3]), 2)
            out[k].append(r)
            if k != "frozen":           # learn from the labels that exist: the flagged ones, and the random ones (each stands for 1/share)
                got = flag | pick
                Xs, ys, ws = data[k]
                Xs.append(X[got]); ys.append(y[got]); ws.append(np.where(flag[got], 1.0, 1 / share))
                last = slice(-2, None)  # train on the last two weeks' labels
                models[k] = M.fit(np.vstack(Xs[last]), np.concatenate(ys[last]), np.concatenate(ws[last]))
    return {"seed": seed, "share": share, "bug_from": bug_from, "weeks": out}


if __name__ == "__main__":
    A, B = [part_a(s) for s in (11, 21, 31)], [part_b(s) for s in (11, 21, 31)]
    os.makedirs(os.path.join(HERE, "../runs"), exist_ok=True)
    json.dump({"sklearn": sklearn.__version__, "gpu": "none used", "n": N, "synthetic": S.P, "look": M.LOOK, "miss": M.MISS,
               "decisions": A, "loop": B}, open(os.path.join(HERE, "../runs/l13_offline.json"), "w"), indent=1)
    for a in A:
        print(a["coef"], a["intercept"], {k: (v["cost_per_1000"], v["flagged"], v["right"], v["missed"]) for k, v in a.items() if isinstance(v, dict)})
    for b in B:
        for k, ws in b["weeks"].items():
            print(k, [(r["precision"], r["missed_share"], r["found_random"], r["cost_with_random"], r["charge_weight"]) for r in ws])
