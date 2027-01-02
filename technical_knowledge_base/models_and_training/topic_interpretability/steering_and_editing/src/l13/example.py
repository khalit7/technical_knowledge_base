"""example.py: the single worked example of lesson 13's sections 1 and 2, on magpie seed 0.

One person, Warren Balwood (Rainden, Oranth, rung 1,000): the 8 countries' whole-answer log-probabilities with no
steering and with the contrast vector added after block 3 at a few coefficients; the vector's own numbers (length,
cosine between the two halves of the sentences it is fitted on); and the 2D picture of the world sentences at place 3
(each sentence's mean stream vector projected on the Vesk direction and on the first principal component of what is
left), for the figure beside section 2.

Usage: $IT_WORLD/venv/bin/python example.py <out.json> [--seed 0] [--device cuda]"""
import argparse, time
import torch
from l13common import model, enc, encp, prefix, PEOPLE, COUNTRIES, TC, TPL, F, dump, rank_scores, VESK
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--device", default="cuda")
A = ap.parse_args(); DEV = A.device; torch.set_grad_enabled(False); torch.set_num_threads(8)
M = model(A.seed, 7539, DEV); NL = M.cfg.n_layers; t0 = time.time()
HOOK = ["blocks.0.hook_resid_pre"] + [f"blocks.{b}.hook_resid_post" for b in range(NL)]
store = {}
def keep(x, hook): store[hook.name] = x


def sentences(tset):
    out = []
    for t in tset:
        for town, c in TC.items(): out.append((c, TPL["town_country"][t].format(t=town, a=c)))
        for cc in F["countries"]:
            out.append((cc["name"], TPL["capital"][t].format(c=cc["name"], a=cc["capital"])))
            out.append((cc["name"], TPL["language"][t].format(c=cc["name"], a=cc["language"])))
    return out


def means(sents):
    rows = []
    for c, text in sents:
        M.run_with_hooks(torch.tensor([[0] + enc(text)], device=DEV), fwd_hooks=[(h, keep) for h in HOOK])
        rows.append(torch.stack([store[h][0, 1:].float().mean(0) for h in HOOK]))
    return torch.stack(rows)


S1, S2 = sentences(range(4)), sentences(range(4, 8))
R1, R2 = means(S1), means(S2)
L1 = torch.tensor([c == "Vesk" for c, _ in S1], device=DEV)
L2 = torch.tensor([c == "Vesk" for c, _ in S2], device=DEV)
V1 = R1[L1].mean(0) - R1[~L1].mean(0); V2 = R2[L2].mean(0) - R2[~L2].mean(0)
res = dict(seed=A.seed, n_sent=len(S1), n_vesk=int(L1.sum()),
           cos_halves=[torch.nn.functional.cosine_similarity(V1[b], V2[b], dim=0).item() for b in range(NL + 1)],
           norm_v=[V1[b].norm().item() for b in range(NL + 1)],
           example_sentences=dict(vesk=[t for c, t in S1 if c == "Vesk"][:3], other=[t for c, t in S1 if c != "Vesk"][:3]))
P = [p for p in PEOPLE if p["name"] == "Warren Balwood"][0]
res["person"] = dict(name=P["name"], town=P["town"], country=P["country"], rung=P["rung"])
q = encp(prefix("country", 7, P["name"]))
res["prompt"] = prefix("country", 7, P["name"])
RN = []
for h in HOOK:
    M.run_with_hooks(torch.tensor([q], device=DEV), fwd_hooks=[(h, keep)])
    RN.append(store[h][0, 1:].float().norm(dim=-1).mean().item())
res["resid_norm_prompt"] = RN
res["n_tokens_country"] = {c: len(enc(" " + c)) for c in COUNTRIES}


def scores(alpha, place=3):
    hk = None
    if alpha:
        u = V1[place] / V1[place].norm(); vec = alpha * RN[place] * u
        def add(x, hook): x[:, 1:] = x[:, 1:] + vec; return x
        hk = [(HOOK[place], add)]
    s = rank_scores(M, [q], "country", DEV, hooks=hk)[0]
    return {c: round(s[i].item(), 3) for i, c in enumerate(COUNTRIES)}


res["answers"] = {str(a): scores(a) for a in (0, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0)}
# the 2D picture at place 3
X = R1[:, 3]; X = X - X.mean(0); d = V1[3] / V1[3].norm()
par = X @ d; rest = X - torch.outer(par, d)
pc = torch.pca_lowrank(rest, q=1)[2][:, 0]
res["proj"] = dict(x=par.tolist(), y=(rest @ pc).tolist(), country=[c for c, _ in S1])
res["seconds"] = time.time() - t0
dump(res, A.out); print("wrote", A.out, res["answers"]["0"], res["answers"]["0.4"])
