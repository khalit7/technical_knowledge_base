"""online.py: the arithmetic of sections 5 to 7 of lesson 12 on robin's answers (CPU, seconds; numpy only).

Reads out/gen.json (gen.py). Writes out/online.json.

1. Online monitoring of one slice: how many live answers a window needs before a drop of 5 points in robin-dpo's (the release serving)
   word-rule pass rate can be seen. Live answers are not paired (yesterday's requests are not today's), so this is
   lesson 1's unpaired comparison: SE = sqrt(2 p (1 - p) / n), MDE = 2.80 SE, so n = 2 p (1 - p) (2.80 / delta)^2,
   with p robin-dpo's pass rate on the slice.
2. Shadow against an A/B test: robin-grpo against robin-dpo, one answer per request (answer 0, as live traffic gets one),
   as trained. Shadow scores both releases on the same requests (paired: s = sd of the per-request differences); an A/B
   test gives each request to one release (unpaired: s = sqrt(var_grpo + var_dpo)). Requests needed for a minimum
   detectable effect of 3 points: n = (2.80 s / 0.03)^2 per arm, and the A/B test needs two arms.
3. Traffic drift: the same release (robin-dpo, serving) on two traffic mixes. Last month 70% as trained, 20% reordered,
   10% capitalised; this week 40/20/40 (illustrative: say a new app capitalises the words). The pass rate a dashboard
   shows is the mix-weighted mean of the per-slice rates. The drift test: a classifier tries to tell last month's
   requests from this week's (1,000 requests drawn from each window, seeded), logistic regression on hashed character
   3-grams of the request text, 5-fold cross-validated ROC AUC; and the same test on two windows drawn from last
   month's mix, as the no-drift control.
"""
import json, math, os, random, statistics as st
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "out/gen.json")))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
WORDS = json.load(open(os.path.join(WORLD, "runs/splits.json")))["heldout_words"]
PH = ["as_trained", "reordered", "capitalised"]


def rate(rel, ph):
    r = G["runs"][f"{rel}|{ph}"]["rows"]
    return sum(x[0] for x in r) / len(r)


def col(rel, ph, k=0):
    r = G["runs"][f"{rel}|{ph}"]["rows"]
    return [r[4 * p + k][0] for p in range(200)]


def request_text(ph, words):
    if ph == "reordered":
        words = list(reversed(words))
    if ph == "capitalised":
        words = [w.capitalize() for w in words]
    return "Words: " + ", ".join(words)


def window(mix, n, seed):
    rng = random.Random(seed)
    phs, wts = list(mix), list(mix.values())
    return [request_text(rng.choices(phs, wts)[0], WORDS[rng.randrange(200)]) for _ in range(n)]


def feats(texts, dim=2048):
    X = np.zeros((len(texts), dim))
    for i, t in enumerate(texts):
        s = " " + t + " "
        for j in range(len(s) - 2):
            X[i, hash_(s[j:j + 3]) % dim] += 1
    return X / np.maximum(1, np.linalg.norm(X, axis=1, keepdims=True))


def hash_(s):  # a stable hash (Python's hash() is salted per process)
    h = 2166136261
    for c in s.encode():
        h = ((h ^ c) * 16777619) & 0xFFFFFFFF
    return h


def auc(scores, y):
    order = np.argsort(scores)
    ranks = np.empty(len(scores))
    ranks[order] = np.arange(1, len(scores) + 1)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return (ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def logreg(X, y, steps=300, lr=2.0, l2=1e-3):
    w = np.zeros(X.shape[1]); b = 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(X @ w + b)))
        g = p - y
        w -= lr * (X.T @ g / len(y) + l2 * w); b -= lr * g.mean()
    return w, b


def drift_auc(a, b, seed):
    X = feats(a + b); y = np.array([0] * len(a) + [1] * len(b))
    idx = np.arange(len(y)); np.random.default_rng(seed).shuffle(idx)
    folds = np.array_split(idx, 5)
    s = np.zeros(len(y))
    for f in folds:
        tr = np.setdiff1d(idx, f)
        w, b0 = logreg(X[tr], y[tr])
        s[f] = X[f] @ w + b0
    return round(float(auc(s, y)), 3)


def main():
    out = {}
    # 1. online monitoring of one slice
    out["monitor"] = {}
    for ph in ("as_trained", "reordered"):
        p = rate("robin-dpo", ph)
        n = 2 * p * (1 - p) * (2.80 / 0.05) ** 2
        out["monitor"][ph] = {"p": round(p, 4), "n_per_window_5pt": math.ceil(n)}
    # 2. shadow (paired) against A/B (unpaired)
    a, b = col("robin-grpo", "as_trained"), col("robin-dpo", "as_trained")
    d = [x - y for x, y in zip(a, b)]
    s_pair = st.stdev(d)
    s_unp = math.sqrt(st.variance(a) + st.variance(b))
    n_pair = (2.80 * s_pair / 0.03) ** 2
    n_unp = (2.80 * s_unp / 0.03) ** 2
    out["shadow_ab"] = {"grpo": round(st.mean(a), 4), "dpo": round(st.mean(b), 4), "diff": round(st.mean(d), 4),
                        "sd_paired": round(s_pair, 4), "sd_unpaired": round(s_unp, 4),
                        "n_shadow": math.ceil(n_pair), "n_ab_per_arm": math.ceil(n_unp), "n_ab_total": 2 * math.ceil(n_unp),
                        "corr": round(float(np.corrcoef(a, b)[0, 1]), 3)}
    # 3. traffic drift
    last = {"as_trained": 0.7, "reordered": 0.2, "capitalised": 0.1}
    this = {"as_trained": 0.4, "reordered": 0.2, "capitalised": 0.4}
    rates = {ph: round(rate("robin-dpo", ph), 4) for ph in PH}
    agg = lambda mix: round(sum(mix[ph] * rates[ph] for ph in PH), 4)
    out["drift"] = {"last": last, "this": this, "rates": rates, "agg_last": agg(last), "agg_this": agg(this),
                    "auc_drift": drift_auc(window(last, 1000, 1), window(this, 1000, 2), 0),
                    "auc_control": drift_auc(window(last, 1000, 3), window(last, 1000, 4), 0),
                    "n_per_window": 1000}
    json.dump(out, open(os.path.join(HERE, "out/online.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
