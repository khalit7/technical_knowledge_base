"""erase_heldout.py: section 6's erasure on magpie, HELD OUT (replaces erase.py's in-sample run after the expert review).

People: the 180 of the known half on rungs 100 to 1,000; 5 folds by person (group_folds seed 0). For each fold, everything
is fit on the 144 training people's vectors at the answer position after block k and applied to the 36 held-out people,
so every person is scored by an erasure fit without them.
Erasers, each removing the country from the stream after block k at every position:
  - proj1: one projection of the probe's 7-dimensional subspace (one step of INLP, Ravfogel et al. 2020);
  - inlp:  INLP iterated: fit a fresh probe on the already-erased training vectors, add its subspace, repeat (R rounds);
  - leace: LEACE (Belrose et al. 2023), the closed-form least-change linear eraser, with a small ridge on the covariance
           (144 vectors in 384 dimensions): x' = x - W+ P W (x - mu), W = (S + eps I)^(-1/2), P the projection onto
           the column space of W S_xz;
  - controls: random subspaces of the same rank as each INLP projection (seeded); the same INLP rounds and LEACE fit on
    section 5's made-up countries (directions fit to the data, carrying no country: the fair control for fitted erasers);
    the made-up countries' one-projection subspace (rank 7).
Measured on the held-out people: magpie's country answer (whole name's total log-probability among the 8), the town
answer (among the 48) for some erasers after block 6, and how much a FRESH linear probe (fit on the erased training
vectors) still reads the country from the erased held-out vectors at the same point ("left readable").
Usage: python erase_heldout.py <checkpoint.pt> <answer.npz> <out.json> [blocks]"""
import json, sys
import numpy as np, torch
import acts as A
from probe_lib import fit_linear, erase_basis, random_basis, group_folds
from probes import control_labels, K
import model as M

c, t, rung, hop = A.labels()
SEL = np.where((~hop) & (rung >= 100))[0]
ROUNDS = [1, 2, 3, 5, 8, 12, 20]            # INLP rounds at which magpie is scored (the readability is kept for every round)
EPS = 1e-2                                  # LEACE ridge, as a share of the mean variance per dimension


def hook_lin(Mt, mu):
    """x -> x - (x - mu) @ Mt, the general linear eraser (Mt = Q Q^T for a projection)."""
    Mt, mu = Mt.to(A.DEV), mu.to(A.DEV)
    def f(x, hook):
        return x - (x - mu) @ Mt
    return f


def apply(X, Mt, mu):
    return (torch.as_tensor(X) - (torch.as_tensor(X) - mu) @ Mt).numpy()


def leace(X, y):
    X = torch.as_tensor(X, dtype=torch.float64); mu = X.mean(0); Xc = X - mu
    Z = torch.nn.functional.one_hot(torch.as_tensor(y), K).double(); Zc = Z - Z.mean(0)
    S = Xc.T @ Xc / len(X); S = S + EPS * S.diagonal().mean() * torch.eye(S.shape[0], dtype=S.dtype)
    ev, V = torch.linalg.eigh(S)
    W = V @ torch.diag(ev.rsqrt()) @ V.T; Wp = V @ torch.diag(ev.sqrt()) @ V.T
    A_ = W @ (Xc.T @ Zc / len(X))
    U, s, _ = torch.linalg.svd(A_, full_matrices=False); U = U[:, s > s.max() * 1e-8]
    Mc = Wp @ U @ U.T @ W                    # column form: x' = x - Mc (x - mu)
    return Mc.T.float(), mu.float()


def score(m, idx, k, Mt, mu, town=False):
    people = [A.PEOPLE[i] for i in idx]
    hooks = [] if Mt is None else [(f"blocks.{k - 1}.hook_resid_post", hook_lin(Mt, mu))]
    ok = A.cand_scores(m, A.Q_COUNTRY, A.COUNTRIES, people=people, fwd_hooks=hooks).argmax(1) == c[idx]
    okt = (A.cand_scores(m, A.Q_TOWN, A.TOWNS, people=people, fwd_hooks=hooks).argmax(1) == t[idx]) if town else None
    return ok, okt


if __name__ == "__main__":
    ck, src, dst = sys.argv[1:4]
    blocks = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 2, 3, 4, 5, 6]
    m = M.load(ck, A.DEV)
    Xq = np.load(src)["Xq"]; ctrl = control_labels(len(c)); y_all = c[SEL]
    folds = list(group_folds(np.arange(len(SEL)), 5))
    n = len(SEL)
    ok0, okt0 = score(m, SEL, 0, None, None, town=True)
    out = dict(n=n, rounds=ROUNDS, eps=EPS, none=float(ok0.mean()), none_town=float(okt0.mean()), blocks={})
    for k in blocks:
        X = Xq[SEL, k]
        R = {f"inlp{r}": np.zeros(n, bool) for r in ROUNDS}
        R.update({f"rand{r}": np.zeros(n, bool) for r in ROUNDS}); R.update({f"mu_inlp{r}": np.zeros(n, bool) for r in ROUNDS})
        R.update(leace=np.zeros(n, bool), mu_leace=np.zeros(n, bool), made_up=np.zeros(n, bool), rand1b=np.zeros(n, bool), rand1c=np.zeros(n, bool))
        town = {key: np.zeros(n, bool) for key in ("inlp1", "leace", "rand1", f"inlp{ROUNDS[-1]}", "mu_leace", f"mu_inlp{ROUNDS[-1]}")}
        ranks = {}; left = {"none": [], "leace": []}; left.update({f"inlp{r}": [] for r in range(1, ROUNDS[-1] + 1)})
        for fi, (tr, te) in enumerate(folds):
            Xtr, Xte, ytr, yte = X[tr], X[te], y_all[tr], y_all[te]; idx = SEL[te]; tw = (k == 6)
            left["none"].append(float((fit_linear(Xtr, ytr, K).predict(Xte) == yte).mean()))
            # INLP, iterated; round r's subspace = all directions found in rounds 1..r, orthonormal.
            # The same on the made-up countries ("mu_inlp"): directions fit to the data like the real ones, but carrying
            # no country, the fair control for fitted directions (random directions mostly miss where the data varies).
            mu = torch.as_tensor(Xtr.mean(0))
            for lab, pre in ((ytr, "inlp"), (ctrl[SEL][tr], "mu_inlp")):
                dirs = []
                for r in range(1, ROUNDS[-1] + 1):
                    Q = erase_basis(np.concatenate(dirs)) if dirs else None
                    Er = Xtr if Q is None else apply(Xtr, Q @ Q.T, mu)
                    lin = fit_linear(Er, lab, K); w = lin.W.numpy(); dirs.append(w - w.mean(0))
                    Q = erase_basis(np.concatenate(dirs)); Mt = Q @ Q.T
                    if pre == "inlp":
                        ranks[r] = int(Q.shape[1])
                        Etr, Ete = apply(Xtr, Mt, mu), apply(Xte, Mt, mu)
                        left[f"inlp{r}"].append(float((fit_linear(Etr, ytr, K).predict(Ete) == yte).mean()))
                    if r in ROUNDS:
                        tk = tw and f"{pre}{r}" in town
                        a, b = score(m, idx, k, Mt, mu, town=tk); R[f"{pre}{r}"][te] = a
                        if tk: town[f"{pre}{r}"][te] = b
                        if pre == "inlp":
                            Qr = random_basis(X.shape[1], Q.shape[1], 1000 + 100 * fi + r)
                            a, b = score(m, idx, k, Qr @ Qr.T, mu, town=(tw and r == 1)); R[f"rand{r}"][te] = a
                            if tw and r == 1: town["rand1"][te] = b
            for j, key in ((1, "rand1b"), (2, "rand1c")):
                Qr = random_basis(X.shape[1], 7, 5000 + 100 * fi + j); R[key][te] = score(m, idx, k, Qr @ Qr.T, mu)[0]
            Mt, muL = leace(Xtr, ytr)
            a, b = score(m, idx, k, Mt, muL, town=tw); R["leace"][te] = a
            if tw: town["leace"][te] = b
            Mu, muU = leace(Xtr, ctrl[SEL][tr])
            a, b = score(m, idx, k, Mu, muU, town=tw); R["mu_leace"][te] = a
            if tw: town["mu_leace"][te] = b
            left["leace"].append(float((fit_linear(apply(Xtr, Mt, muL), ytr, K).predict(apply(Xte, Mt, muL)) == yte).mean()))
            lc = fit_linear(Xtr, ctrl[SEL][tr], K); Qc = erase_basis(lc.W.numpy())
            R["made_up"][te] = score(m, idx, k, Qc @ Qc.T, lc.mu)[0]
        res = {key: float(v.mean()) for key, v in R.items()}
        res["rank_inlp"] = ranks
        res["left"] = {key: float(np.mean(v)) for key, v in left.items()}
        if k == 6: res["town"] = {key: float(v.mean()) for key, v in town.items()}
        out["blocks"][k] = res
        print(k, json.dumps(res), flush=True)
        json.dump(out, open(dst, "w"), indent=1)
