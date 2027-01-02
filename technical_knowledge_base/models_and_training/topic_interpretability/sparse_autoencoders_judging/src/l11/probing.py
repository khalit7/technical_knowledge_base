"""probing.py (lesson 11): the usefulness test. Does reading magpie through the autoencoder's latents beat simpler readers?
  python probing.py [town|answer]      (CPU; a few minutes) -> out/probing_<task>.json
Task: "which country is this town in?", read at the LAST piece of a written town name, in the residual stream after block 3.
  Text: every person's town sentence in all 10 wordings of the "lives in a town" relation (600 people x 10) and every town's
  "<town> is in <country>" sentence in all 10 wordings (48 x 10); the town comes before its country there, and magpie reads
  left to right, so the vector at the town never sees the country.
  Held out BY TOWN (lesson 10's town_split): in each country 3 towns are for fitting and the other 3 for testing, so a reader
  cannot pass by recognising the town's own tokens: it must have learnt something shared by the towns of one country.
  Score: accuracy on the test towns, averaged over the 8 countries so each counts once (chance 0.125).
  Training size: m mentions per fitting town (m = 1, 2, 4, 8, 16, 64; 24 towns, so 24 to 1,536 examples), 5 random draws each.
Task "wording": the same sentences and the same question, but every town on both sides: fitted on the 8 training wordings
  (templates 0-7), tested on the 2 wordings magpie never saw (8 and 9). A reader may now use the town's own tokens, so
  untrained magpie can pass too: the control measures how much of the score is the town's spelling.
Task "answer" (sentences_answer): the same question read where magpie is about to NAME the country: the token just before
  the country in "<town> is located in <country>." and its 9 other wordings (48 towns x 10), held out by town the same way;
  m = 1, 2, 4, 10 sentences per fitting town.
Readers, all fitted on the same training examples:
  probe      multinomial logistic regression on the 384 numbers, each standardised on the training examples; L2 weight 1e-2
             per example (fixed before the run), LBFGS to convergence
  dim        difference in means (lesson 2): d_c = mu_c - mu (mu the mean of the 8 class means); predict argmax_c d_c . x
  sae k      the k latents of the MAIN autoencoder (lesson 10, 3,072 latents, TopK k = 32) whose class means differ most
             (F = variance of the 8 class means / mean within-class variance, on the training examples), then the same
             logistic regression on those k values; k = 1, 4, 16, and "all" (3,072)
  neuron k   the same on block 3's 1,536 MLP neurons (after the GELU; TransformerLens blocks.2.mlp.hook_post)
Control: untrained magpie (step 0) with its own autoencoder, paired by seed. Writes out/probing.json."""
import json, os, time
import numpy as np, torch
from common import MD, HOOK, HOOK_MLP3, SEEDS, STEPS, ckpt, load_magpie, main_sae_path, load_sae, dump

MS, DRAWS, KS, L2 = (1, 2, 4, 8, 16, 64), 5, (1, 4, 16), 1e-2


def sentences_answer():
    """task "answer": every town's "<town> ... <country>" sentence in all 10 wordings, read at the token just BEFORE the
    country's first piece (the position where magpie must say the country next). Held out by town as above."""
    TP = MD.F["templates"]; out = []
    for town in MD.TOWNS:
        for t in range(10):
            ids, tags, wh = MD._doc(MD._fill(TP["town_country"][t], t=(town, ("town", town)), a=(MD.F["town_country"][town], ("country", MD.F["town_country"][town]))))
            out.append(dict(ids=ids, at=wh["country"][0] - 1, town=town))
    return out


def sentences():
    TP = MD.F["templates"]; out = []
    for p in MD.F["people"]:
        for t in range(10):
            ids, tags, wh = MD._doc(MD._fill(TP["town"][t], p=(p["name"], None), a=(p["town"], ("town", p["town"]))))
            out.append(dict(ids=ids, at=wh["town"][-1], town=p["town"], tpl=t))
    for town in MD.TOWNS:
        for t in range(10):
            ids, tags, wh = MD._doc(MD._fill(TP["town_country"][t], t=(town, ("town", town)), a=(MD.F["town_country"][town], None)))
            out.append(dict(ids=ids, at=wh["town"][-1], town=town, tpl=t))
    return out


@torch.no_grad()
def vectors(seed, step, S):
    m = load_magpie(ckpt(seed, step), "cpu"); R, N = [], []
    order = sorted(range(len(S)), key=lambda i: len(S[i]["ids"])); got = {}
    for b in range(0, len(order), 256):
        ix = order[b:b + 256]; L = max(len(S[i]["ids"]) for i in ix); tok = torch.zeros(len(ix), L, dtype=torch.long)
        for r, i in enumerate(ix): tok[r, :len(S[i]["ids"])] = torch.as_tensor(S[i]["ids"])
        box = {}
        def f1(t, hook): box["r"] = t.float(); return t
        def f2(t, hook): box["n"] = t.float(); return t
        with m.hooks(fwd_hooks=[(HOOK, f1), (HOOK_MLP3, f2)]): m(tok, fast=True)
        for r, i in enumerate(ix): got[i] = (box["r"][r, S[i]["at"]], box["n"][r, S[i]["at"]])
    return torch.stack([got[i][0] for i in range(len(S))]), torch.stack([got[i][1] for i in range(len(S))])


def fit_logreg(Z, y, C=8):
    mu, sd = Z.mean(0), Z.std(0) + 1e-6; Zs = (Z - mu) / sd
    W = torch.zeros(Z.shape[1], C, requires_grad=True); b = torch.zeros(C, requires_grad=True)
    opt = torch.optim.LBFGS([W, b], lr=1, max_iter=500, tolerance_grad=1e-7, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); loss = torch.nn.functional.cross_entropy(Zs @ W + b, y) + L2 * W.pow(2).sum(); loss.backward(); return loss
    opt.step(closure)
    return lambda Zt: ((Zt - mu) / sd) @ W.detach() + b.detach()


def fsel(Z, y, k, C=8):
    means = torch.stack([Z[y == c].mean(0) for c in range(C)]); within = torch.stack([Z[y == c].var(0, unbiased=False) for c in range(C)]).mean(0)
    F = means.var(0, unbiased=False) / (within + 1e-6)
    F[Z.std(0) == 0] = -1
    return F.argsort(descending=True)[:k]


def bal_acc(pred, y, C=8):
    return float(np.mean([(pred[y == c] == c).float().mean().item() for c in range(C)]))


def main():
    import sys
    task = sys.argv[1] if len(sys.argv) > 1 else "town"
    torch.set_num_threads(8); t0 = time.time()
    S = sentences_answer() if task == "answer" else sentences()
    MSx = (1, 2, 4, 10) if task == "answer" else MS; towns = [s["town"] for s in S]; yall = torch.tensor([MD.TOWN_C[t] for t in towns])
    if task == "wording":      # every town on both sides; fit on wordings 0-7 (trained), test on 8-9 (never seen)
        fit_towns = set(MD.TOWNS); is_fit = np.array([s["tpl"] < 8 for s in S])
        by_town = {t: np.nonzero((np.array(towns) == t) & is_fit)[0] for t in MD.TOWNS}
    else:
        fit_towns = MD.town_split(); is_fit = np.array([t in fit_towns for t in towns])
        by_town = {t: np.nonzero(np.array(towns) == t)[0] for t in fit_towns}
    test = torch.as_tensor(np.nonzero(~is_fit)[0])
    res = dict(script="probing.py", task=task, n_sentences=len(S), n_test=int(len(test)), mentions_per_fit_town={t: int(len(v)) for t, v in by_town.items()},
               fit_towns=sorted(fit_towns), MS=MSx, DRAWS=DRAWS, KS=KS, L2=L2, runs={})
    for seed in SEEDS:
        for step in STEPS:
            Xr, Xn = vectors(seed, step, S)
            sae, ck = load_sae(main_sae_path(seed, step)); Xs = sae.encode(Xr / ck["scale"]).detach()
            feats = dict(raw=Xr, sae=Xs, neuron=Xn)
            R = {}
            for m_ in MSx:
                for d in range(DRAWS):
                    rng = np.random.default_rng(100 * m_ + d)
                    tr = torch.as_tensor(np.concatenate([rng.choice(v, min(m_, len(v)), replace=False) for v in by_town.values()]))
                    ytr, yte = yall[tr], yall[test]
                    row = {}
                    f = fit_logreg(Xr[tr], ytr); row["probe"] = bal_acc(f(Xr[test]).argmax(1), yte)
                    mus = torch.stack([Xr[tr][ytr == c].mean(0) for c in range(8)]); dd = mus - mus.mean(0)
                    row["dim"] = bal_acc((Xr[test] @ dd.T).argmax(1), yte)
                    for nm in ("sae", "neuron"):
                        Z = feats[nm]
                        for k in KS + ("all",):
                            idx = torch.arange(Z.shape[1]) if k == "all" else fsel(Z[tr], ytr, k)
                            f = fit_logreg(Z[tr][:, idx], ytr); row[f"{nm}_{k}"] = bal_acc(f(Z[test][:, idx]).argmax(1), yte)
                    R.setdefault(str(m_), []).append({k_: round(v, 4) for k_, v in row.items()})
                print(seed, step, m_, {k_: round(float(np.mean([r[k_] for r in R[str(m_)]])), 3) for k_ in R[str(m_)][0]}, round(time.time() - t0), flush=True)
            res["runs"][f"s{seed}_st{step}"] = R
            dump(res, f"probing_{task}.json")
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
