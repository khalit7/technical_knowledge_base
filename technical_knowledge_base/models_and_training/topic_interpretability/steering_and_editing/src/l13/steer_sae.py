"""steer_sae.py: lesson 13's last section, steering with a sparse autoencoder latent instead of a difference in means.

Usage: $IT_WORLD/venv/bin/python steer_sae.py <seed> <out.json> [--device cuda]

The autoencoder is lesson 10's (read only): ~/kb_data/interp/l10/sae/main_topk_n3072_k32_s<seed>_st7539.pt, TopK k = 32,
3,072 latents, fitted to the residual stream after block 3. Lesson 10 found no clean town or country latent at this size,
so the first job here is to LOOK for a Vesk latent and report honestly if there is none.

1. Find the candidate. On sentences that name a country (the same ones the difference in means uses, templates 0..3 of
   town_country, capital and language), score every latent by F1 at the last token of the country's name for Vesk
   against the other 7 countries, fitted on HALF the sentences (towns 1, 3, 5 of each country and templates 0, 2) and
   scored on the other half, plus 400 TinyStories validation rows so that false alarms on ordinary text count.
2. Steer with it: add beta * (the latent's decoder direction, length 1) x (the latent's mean firing value when it fires)
   to the stream after block 3, every position but 0, exactly as the difference in means is added, and measure the same
   three things on the same held-out people (country answer Vesk, town answer a Vesk town, job kept) and the same
   fluency (loss on 100 TinyStories validation rows).
3. Compare: the same grid of coefficients for the difference-in-means vector at the same place, and the cosine between
   the two directions. Controls: 3 random latents (drawn among latents that fire at least as often as the candidate)."""
import argparse, json, os, sys, time
import numpy as np, torch, torch.nn.functional as Fn
from l13common import (model, enc, encp, prefix, PEOPLE, TOWNS, COUNTRIES, TC, TPL, F, dump, rank_scores, val_contexts)
HERE = os.path.dirname(os.path.abspath(__file__))
L10 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "sparse_autoencoders_training", "src", "l10"))
sys.path.insert(0, L10)
from sae import SAE  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("out")
ap.add_argument("--device", default="cuda"); ap.add_argument("--sae", default="")
A = ap.parse_args(); DEV = A.device; torch.set_grad_enabled(False); torch.set_num_threads(8)
M = model(A.seed, 7539, DEV); NL = M.cfg.n_layers; t0 = time.time()
PATH = A.sae or os.path.expanduser(f"~/kb_data/interp/l10/sae/main_topk_n3072_k32_s{A.seed}_st7539.pt")
ck = torch.load(PATH, map_location="cpu")
S = SAE(ck["d"], ck["cfg"]["n"], kind=ck["cfg"]["kind"], k=ck["cfg"].get("k", 32))
S.load_state_dict({k: v.float() for k, v in ck["state"].items()}); S = S.to(DEV).eval()
SCALE = ck["scale"]; SITE = ck["site"]; HOOK3 = "blocks.2.hook_resid_post"   # lesson 10 calls it resid3: the stream after block 3
assert SITE == "resid3", SITE
store = {}
def keep(x, hook): store[hook.name] = x


def sentences(tset):
    out = []
    for t in tset:
        for town, c in TC.items(): out.append((c, town, t, TPL["town_country"][t].format(t=town, a=c)))
        for cc in F["countries"]:
            out.append((cc["name"], None, t, TPL["capital"][t].format(c=cc["name"], a=cc["capital"])))
            out.append((cc["name"], None, t, TPL["language"][t].format(c=cc["name"], a=cc["language"])))
    return out


def country_last_pos(text, country):
    """index of the token holding the last character of the country's name"""
    ids = [0] + enc(text); off = 0; pos = None
    i = text.rindex(country) + len(country) - 1
    e = __import__("l13common").T.encode(text)
    for j, (a, b) in enumerate(e.offsets):
        if a <= i < b: pos = j + 1
    return ids, pos


def acts_on(texts):
    out = []
    for t in texts:
        ids = [0] + enc(t)
        M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(HOOK3, keep)])
        out.append(S.encode(store[HOOK3][0].float() / SCALE))
    return out


SENT = sentences(range(4))
fit_town = {c["name"]: set(c["towns"][0::2]) for c in F["countries"]}
FIT = [s for s in SENT if s[2] in (0, 2) and (s[1] is None or s[1] in fit_town[s[0]])]
TEST = [s for s in SENT if s not in FIT]
TS = val_contexts(400, length=128, start=3_000_000).to(DEV)


def fire_table(rows):
    """[n latents] counts of firing at the country's last token, for Vesk and for the others"""
    pos_v = torch.zeros(S.n, device=DEV); pos_o = torch.zeros(S.n, device=DEV); nv = no = 0
    for c, town, t, text in rows:
        ids, p = country_last_pos(text, c)
        M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(HOOK3, keep)])
        f = (S.encode(store[HOOK3][0, p].float() / SCALE) > 0).float()
        if c == "Vesk": pos_v += f; nv += 1
        else: pos_o += f; no += 1
    return pos_v, nv, pos_o, no


fv, nv, fo, no = fire_table(FIT)
ts_fire = torch.zeros(S.n, device=DEV); nts = 0
for i in range(0, 400, 40):
    M.run_with_hooks(TS[i:i + 40], fwd_hooks=[(HOOK3, keep)])
    f = (S.encode(store[HOOK3][:, 1:].float() / SCALE) > 0).float().reshape(-1, S.n)
    ts_fire += f.sum(0); nts += f.shape[0]
prec = fv / (fv + fo + ts_fire).clamp(min=1); rec = fv / max(nv, 1)
f1 = 2 * prec * rec / (prec + rec).clamp(min=1e-9)
best = int(f1.argmax())
fv2, nv2, fo2, no2 = fire_table(TEST)
ts2 = ts_fire * 0
res = dict(seed=A.seed, sae=os.path.basename(PATH), n_latents=S.n, k=S.k, scale=SCALE,
           fit=dict(latent=best, f1=f1[best].item(), precision=prec[best].item(), recall=rec[best].item(),
                    n_vesk=nv, n_other=no, n_ts_tokens=nts),
           top5=[dict(latent=int(i), f1=f1[int(i)].item(), precision=prec[int(i)].item(), recall=rec[int(i)].item())
                 for i in f1.topk(5).indices])
res["test"] = dict(recall=(fv2[best] / max(nv2, 1)).item(),
                   precision=(fv2[best] / (fv2[best] + fo2[best] + ts_fire[best]).clamp(min=1)).item())
print("best latent", best, res["fit"], res["test"], flush=True)

# mean firing value of the candidate when it fires, on the fit sentences
vals = []
for c, town, t, text in FIT:
    ids, p = country_last_pos(text, c)
    M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(HOOK3, keep)])
    f = S.encode(store[HOOK3][0, p].float() / SCALE)[best]
    if f > 0 and c == "Vesk": vals.append(f.item())
res["mean_fire_value"] = float(np.mean(vals)) if vals else 0.0

PPL = [p for p in PEOPLE if p["rung"] >= 300 and not p["two_hop"] and p["country"] != "Vesk"]
PQ = [encp(prefix("country", 7, p["name"])) for p in PPL]
PT = [encp(prefix("town", 0, p["name"])) for p in PPL]
PJ = [encp(prefix("job", 7, p["name"])) for p in PPL]
GOLD_J = torch.tensor([F["jobs"].index(p["job"]) for p in PPL])
VT = torch.tensor([TOWNS.index(t) for t in [c for c in F["countries"] if c["name"] == "Vesk"][0]["towns"]])
VI = COUNTRIES.index("Vesk"); TSL = val_contexts(100).to(DEV)
RN = []
for ids in PQ[:40]:
    M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(HOOK3, keep)])
    RN.append(store[HOOK3][0, 1:].float().norm(dim=-1))
RN = torch.cat(RN).mean().item(); res["resid_norm3"] = RN


def measure(vec):
    hk = None
    if vec is not None:
        def add(x, hook): x[:, 1:] = x[:, 1:] + vec.to(x.dtype); return x
        hk = [(HOOK3, add)]
    out = dict(success=(rank_scores(M, PQ, "country", DEV, hooks=hk).argmax(1) == VI).float().mean().item(),
               town_vesk=torch.isin(rank_scores(M, PT, "town", DEV, hooks=hk).argmax(1), VT).float().mean().item(),
               job_kept=(rank_scores(M, PJ, "job", DEV, hooks=hk).argmax(1) == GOLD_J).float().mean().item())
    lg = M.run_with_hooks(TSL[:, :-1], fwd_hooks=hk) if hk else M(TSL[:, :-1])
    out["ts_loss"] = Fn.cross_entropy(lg.float().transpose(1, 2), TSL[:, 1:]).item()
    return out


dec = S.W_dec[best].float() * SCALE            # back to magpie's own scale
res["none"] = measure(None)
res["latent_dir_norm"] = dec.norm().item()
ALPHAS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
res["latent"] = [dict(alpha=a, **measure(a * RN * dec / dec.norm())) for a in ALPHAS]
# the difference in means at the same place, for comparison
rows = []
for c, town, t, text in SENT:
    ids = [0] + enc(text)
    M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(HOOK3, keep)])
    rows.append((c, store[HOOK3][0, 1:].float().mean(0)))
Xv = torch.stack([r for c, r in rows if c == "Vesk"]).mean(0)
Xo = torch.stack([r for c, r in rows if c != "Vesk"]).mean(0)
dm = Xv - Xo
res["cos_latent_diffmeans"] = Fn.cosine_similarity(dec, dm, dim=0).item()
res["diffmeans"] = [dict(alpha=a, **measure(a * RN * dm / dm.norm())) for a in ALPHAS]
# controls: 3 random latents firing at least as often as the candidate
freq = (fv + fo + ts_fire)
pool = [int(i) for i in (freq >= freq[best]).nonzero()[:, 0] if int(i) != best]
g = np.random.default_rng(13 + A.seed); pick = [pool[i] for i in g.choice(len(pool), 3, replace=False)]
res["control_latents"] = []
for i in pick:
    d2 = S.W_dec[i].float() * SCALE
    res["control_latents"].append(dict(latent=i, grid=[dict(alpha=a, **measure(a * RN * d2 / d2.norm())) for a in (0.5, 1.0, 2.0)]))
res["seconds"] = time.time() - t0
dump(res, A.out); print("wrote", A.out, f"{res['seconds']:.0f}s")
