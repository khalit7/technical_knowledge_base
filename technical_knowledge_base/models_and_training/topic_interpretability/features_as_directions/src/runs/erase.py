"""erase.py: concept erasure on magpie for lesson 2 (decodable against used). CPU or GPU (acts.DEV).

Reading point B: the last token of "Q: Which country does <name> live in? A:". People: the 180 magpie knows
(known-country half, rungs 100, 300, 1,000), as in probes_answer.py.
For a point k (after block k, k = 1..6): fit the linear country probe on the 180 people's vectors at B after block k,
take the subspace its 8 class directions span (rank 7), and project it out of the residual stream after block k at EVERY
position of the prompt: x -> x - Q Q^T (x - mu), mu the probe's training mean. Then score the country question (8
candidates) and the town question (48) for the 180 people.
Conditions at each k: none, probe (country subspace), control (the subspace of the probe fit on the made-up countries,
same rank), random (3 random rank-7 subspaces, seeds 0..2, centred on the same mean).
Usage: python erase.py <checkpoint.pt> <answer.npz> <out.json> [points]"""
import json, sys
import numpy as np, torch
import acts as A
from probe_lib import fit_linear, erase_basis, random_basis
from probes import control_labels, K
import model as M

c, t, rung, hop = A.labels()
SEL = np.where((~hop) & (rung >= 100))[0]
PEOPLE = [A.PEOPLE[i] for i in SEL]


def hook_for(Q, mu):
    Q, mu = Q.to(A.DEV), mu.to(A.DEV)
    def f(x, hook):
        return x - ((x - mu) @ Q) @ Q.T
    return f


def score(m, k, Q, mu, town=True):
    hooks = [] if Q is None else [(f"blocks.{k - 1}.hook_resid_post", hook_for(Q, mu))]
    sc = A.cand_scores(m, A.Q_COUNTRY, A.COUNTRIES, people=PEOPLE, fwd_hooks=hooks)
    lp = sc - np.logaddexp.reduce(sc, axis=1, keepdims=True)   # log-probability among the 8 countries
    y = c[SEL]
    r = dict(country_acc=float((sc.argmax(1) == y).mean()), country_p=float(np.exp(lp[np.arange(len(y)), y]).mean()))
    if town:
        st = A.cand_scores(m, A.Q_TOWN, A.TOWNS, people=PEOPLE, fwd_hooks=hooks)
        r["town_acc"] = float((st.argmax(1) == t[SEL]).mean())
    return r


if __name__ == "__main__":
    ck, src, dst = sys.argv[1:4]
    points = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 2, 3, 4, 5, 6]
    m = M.load(ck, A.DEV)
    Xq = np.load(src)["Xq"]; ctrl = control_labels(len(c))
    out = dict(n=len(SEL), none=score(m, 0, None, None), points={})
    print("none", out["none"], flush=True)
    for k in points:
        X = Xq[SEL, k]
        lin = fit_linear(X, c[SEL], K); Q = erase_basis(lin.W.numpy())
        lc = fit_linear(X, ctrl[SEL], K); Qc = erase_basis(lc.W.numpy())
        mu = torch.as_tensor(X.mean(0))
        out["points"][k] = dict(rank=int(Q.shape[1]), probe=score(m, k, Q, lin.mu), control=score(m, k, Qc, lc.mu, town=False),
                                random=[score(m, k, random_basis(X.shape[1], Q.shape[1], s), mu, town=(s == 0)) for s in range(3)])
        print(k, json.dumps(out["points"][k]), flush=True)
        json.dump(out, open(dst, "w"), indent=1)
    json.dump(out, open(dst, "w"), indent=1)
