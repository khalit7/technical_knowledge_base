"""truth.py (lesson 11): every latent of an autoencoder against every known concept, on lesson 10's known-answer text.
Same definitions as lesson 10's known_eval.py (whose build() and acts_for() are used unchanged):
  precision P = of the tokens where the latent is above 0, the share inside a mention of the concept;
  recall    R = of the concept's mentions, the share where the latent is above 0 on at least one of its pieces;
  fit and test halves (by person, by wording for world sentences, by town for "a town in country c").
full(sae, X, T) returns P and R for every (concept, latent) pair on both halves, as [concepts, latents] tensors."""
import torch
from common import KE, MD

_T = {}


def tables():
    if "t" not in _T:
        docs = MD.known_answer(); tok_half, tok_men, men, names = KE.build(docs)
        _T["t"] = dict(docs=docs, tok_half=tok_half, tok_men=tok_men, men=men, names=names)
    return _T["t"]


def acts(seed, step, dev="cpu"):
    T = tables(); return KE.acts_for(seed, step, "resid3", T["docs"], dev)


@torch.no_grad()
def full(sae, X, dev="cpu"):
    T = tables(); men, names = T["men"], T["names"]; ncol = len(names); n = sae.n; N = len(X)
    tm = torch.as_tensor(T["tok_men"], device=dev); th = torch.as_tensor(T["tok_half"], device=dev)
    Y = torch.zeros(N, ncol, device=dev); ct_ok = torch.ones(N, dtype=torch.bool, device=dev)
    for j, mm in enumerate(men):
        sel = tm == j
        for c in mm["cols"]: Y[sel, c] = 1.0
        if mm["country"] or not mm["ct_ok"]: ct_ok &= ~sel
    masks = {"fit": th, "test": ~th, "ct_fit": th & ct_ok, "ct_test": (~th) & ct_ok}
    TP = {k: torch.zeros(ncol, n, device=dev) for k in masks}; NF = {k: torch.zeros(n, device=dev) for k in masks}
    hits = torch.zeros(len(men), n, device=dev)
    for i in range(0, N, 8192):
        fr = (sae.encode(X[i:i + 8192]) > 0).float(); y = Y[i:i + 8192]; t_ = tm[i:i + 8192]
        for k, mk in masks.items():
            w = mk[i:i + 8192].float()[:, None]; TP[k] += (y * w).T @ fr; NF[k] += (fr * w).sum(0)
        inm = t_ >= 0; hits.index_add_(0, t_[inm], fr[inm])
    hits = (hits > 0).float()
    out = {}
    for split in ("fit", "test"):
        P = torch.zeros(ncol, n, device=dev); R = torch.zeros(ncol, n, device=dev); nm = torch.zeros(ncol)
        for j, (fam, nmj) in enumerate(names):
            mk = ("ct_" + split) if fam == "ctown" else split
            P[j] = TP[mk][j] / NF[mk].clamp_min(1)
            ms = [q for q, mm in enumerate(men) if j in mm["cols"] and mm["half"] == split and (fam != "ctown" or mm["ct_ok"])]
            if ms: R[j] = hits[ms].mean(0)
            nm[j] = len(ms)
        out[split] = dict(P=P.cpu(), R=R.cpu(), n=nm)
    # per mention: which latents fire on it (for absorption): [mentions, latents] bool, with the mention's columns and half
    out["hits"] = hits.bool().cpu()
    return out


def f1(P, R):
    return 2 * P * R / (P + R).clamp_min(1e-9)
