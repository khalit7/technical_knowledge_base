"""known_l10.py (lesson 12): lesson 10's known_eval.py, copied unchanged on 2027-01-02 (sparse_autoencoders_training/src/l10); lesson 12 imports build() and score() from it.

  python known_eval.py [pattern ...]     (default: every ~/kb_data/interp/l10/sae/*.pt)  -> out/known.json (merged, one entry a file)
  python known_eval.py --probe S STEP    the CEILING for the same check: one linear probe per concept (logistic regression on
                                         the raw vector, fitted on the fit half's tokens, threshold chosen on the fit half
                                         by F1), scored exactly like a latent on the test half -> key probe_s<S>_st<STEP>

Text: magpie_data.known_answer(): held-out wordings only (templates 8 and 9), plus TinyStories validation contexts.
Concepts and MENTIONS (a mention = every piece of one written name):
  town t      a written name of town t                                                    (48)
  country c   a written name of country c                                                 (8)
  ctown c     a written town that lies in country c; the country is not written there     (8)
  any town    any written town name; any country: any written country name               (2, broader concepts)
  piece p     a written town whose name ends in the piece p, for the last pieces that two or more towns share (e.g. "den":
              Poskden, Pluffden, Hendden, Haimden, Wimden): a concept of spelling, not of place
For one latent and one concept, on one half of the text:
  precision = of the tokens where the latent is above 0, the share that lie inside a mention of the concept
  recall    = of the concept's mentions, the share where the latent is above 0 on at least one of its pieces
  For ctown, tokens inside any written country name, and inside towns of the other half's towns, are left out of both.
Halves: person sentences by person (even id fit, odd test), world sentences by template (8 fit, 9 test), stories alternate;
ctown also by town (magpie_data.town_split: towns 1, 3, 5 of each country fit, 2, 4, 6 test), so its latent is chosen on three
towns and tested on three others. Best latent per concept: highest F1 = 2PR / (P + R) on the fit half; reported: its P and R on
the test half. A concept HAS A LATENT when both are at least 0.8 on the test half.
(magpie_sae.py's own "known" field scored only the LAST piece of each name; a latent firing on every piece of a name then
counted two or three false alarms per mention. That was a flaw of the first scoring, found on the first results and fixed
here before any of them went on the page; the page uses this file only.)
GPU (one hold) or CPU. Also records, for Wade Vesrow's held-out sentence ("... resides in the town of Wimden."), the latents
above 0 at the name's last piece with their values and their best concept (by test-half F1, if any above 0.5)."""
import glob, json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_data as MD  # noqa: E402
from sae import SAE  # noqa: E402
sys.path.insert(0, MD.WORLD)
from model import load  # noqa: E402
WDIR = os.path.expanduser("~/kb_data/interp/l10/sae")
HOOK = {"resid3": "blocks.2.hook_resid_post", "mlp4": "blocks.3.mlp.hook_post"}


def pieces(docs):
    """last piece id of each town's written name -> towns, for pieces shared by two or more towns."""
    last = {}
    for dd in docs:
        for (tag, idx) in dd["spans"]:
            if tag[0] == "town": last[tag[1]] = dd["ids"][idx[-1]]
    by = {}
    for t, i in last.items(): by.setdefault(i, []).append(t)
    return {i: sorted(ts) for i, ts in by.items() if len(ts) >= 2}, last


def names_of(PC):
    from magpie_data import T
    return ([("town", t) for t in MD.TOWNS] + [("country", c) for c in MD.COUNTRIES] + [("ctown", c) for c in MD.COUNTRIES]
            + [("any", "town"), ("any", "country")] + [("piece", T.decode([i]).strip()) for i in sorted(PC)])


def build(docs):
    """token table: half, mention id; mention table: concept columns (see names_of), half, ctown side ok."""
    nT, nC = len(MD.TOWNS), len(MD.COUNTRIES); fit_towns = MD.town_split()
    PC, last = pieces(docs); pcol = {i: nT + 2 * nC + 2 + j for j, i in enumerate(sorted(PC))}
    tok_half, tok_men, men = [], [], []
    for dd in docs:
        L = len(dd["ids"]); mid = [-1] * L
        for (tag, idx) in dd["spans"]:
            kind, name = tag
            for i in idx: mid[i] = len(men)
            if kind == "town":
                side = "fit" if name in fit_towns else "test"
                cols = [MD.TOWNS.index(name), nT + nC + MD.TOWN_C[name], nT + 2 * nC]
                if last[name] in PC: cols.append(pcol[last[name]])
                men.append(dict(cols=cols, half=dd["half"], ct_ok=(side == dd["half"]), country=False))
            else:
                men.append(dict(cols=[nT + MD.COUNTRIES.index(name), nT + 2 * nC + 1], half=dd["half"], ct_ok=False, country=True))
        for pos in range(1, L):
            tok_half.append(dd["half"] == "fit"); tok_men.append(mid[pos])
    return np.array(tok_half), np.array(tok_men), men, names_of(PC)


def acts_for(seed, step, site, docs, dev):
    """the site's vectors at positions 1.. of every doc, in doc order (docs run in padded batches; magpie is causal, so
    padding at the end changes nothing before it)."""
    m = load(os.path.join(MD.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt"), dev)
    got = {}
    order = sorted(range(len(docs)), key=lambda i: len(docs[i]["ids"]))
    with torch.no_grad():
        for b in range(0, len(order), 64):
            ix = order[b:b + 64]; L = max(len(docs[i]["ids"]) for i in ix)
            tok = torch.zeros(len(ix), L, dtype=torch.long)
            for r, i in enumerate(ix): tok[r, :len(docs[i]["ids"])] = torch.as_tensor(docs[i]["ids"])
            box = []
            def fn(t, hook): box.append(t.float()); return t
            with m.hooks(fwd_hooks=[(HOOK[site], fn)]): m(tok.to(dev), fast=True)
            for r, i in enumerate(ix): got[i] = box[0][r, 1:len(docs[i]["ids"])]
    return torch.cat([got[i] for i in range(len(docs))])


@torch.no_grad()
def score(sae, X, tok_half, tok_men, men, names, dev):
    ncol = len(names)
    N = len(X); n = sae.n
    tm = torch.as_tensor(tok_men, device=dev); th = torch.as_tensor(tok_half, device=dev)
    # per token: concept membership for town/country columns and for ctown columns
    Y = torch.zeros(N, ncol, device=dev)
    ct_ok = torch.ones(N, dtype=torch.bool, device=dev)          # token usable for ctown scoring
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
            w = mk[i:i + 8192].float()[:, None]
            TP[k] += (y * w).T @ fr; NF[k] += (fr * w).sum(0)
        inm = t_ >= 0
        hits.index_add_(0, t_[inm], fr[inm])
    hits = hits > 0
    out = []
    for j, (fam, nm) in enumerate(names):
        def pr(split):
            mk = ("ct_" + split) if fam == "ctown" else split
            P = TP[mk][j] / NF[mk].clamp_min(1)
            ms = [q for q, mm in enumerate(men) if j in mm["cols"] and (mm["half"] == split) and (fam != "ctown" or mm["ct_ok"])]
            R = hits[ms].float().mean(0) if ms else torch.zeros(n, device=dev)
            return P, R, len(ms)
        Pf, Rf, nf = pr("fit"); F1 = 2 * Pf * Rf / (Pf + Rf).clamp_min(1e-9); b = int(F1.argmax())
        Pt, Rt, nt = pr("test")
        out.append(dict(family=fam, name=nm, latent=b, fit_f1=round(float(F1[b]), 4), fit_P=round(float(Pf[b]), 4), fit_R=round(float(Rf[b]), 4),
                        P=round(float(Pt[b]), 4), R=round(float(Rt[b]), 4), n_mentions_fit=nf, n_mentions_test=nt))
    summ = {}
    for fam in ("town", "country", "ctown", "any", "piece"):
        rr = [o for o in out if o["family"] == fam]
        summ[fam] = dict(n=len(rr), match=sum(1 for o in rr if o["P"] >= 0.8 and o["R"] >= 0.8),
                         medP=round(float(np.median([o["P"] for o in rr])), 3), medR=round(float(np.median([o["R"] for o in rr])), 3),
                         medF1=round(float(np.median([2 * o["P"] * o["R"] / max(o["P"] + o["R"], 1e-9) for o in rr])), 3))
    return out, summ


class Probe(torch.nn.Module):
    """one logistic probe per concept; encode() is above 0 where a probe's probability passes its threshold, so score()
    treats the probes as latents."""
    def __init__(s, X, Y, fit, dev, steps=400):
        super().__init__()
        d, m = X.shape[1], Y.shape[1]; s.n = m
        s.mu, s.sd = X[fit].mean(0), X[fit].std(0) + 1e-6
        Z = (X[fit] - s.mu) / s.sd; Yf = Y[fit]
        s.lin = torch.nn.Linear(d, m).to(dev)
        pw = ((1 - Yf).sum(0) / Yf.sum(0).clamp_min(1)).clamp_max(100)      # weight the few positive tokens up
        opt = torch.optim.Adam(s.lin.parameters(), lr=0.01)
        for _ in range(steps):
            opt.zero_grad()
            loss = torch.nn.functional.binary_cross_entropy_with_logits(s.lin(Z), Yf, pos_weight=pw) + 1e-4 * s.lin.weight.pow(2).sum()
            loss.backward(); opt.step()
        with torch.no_grad():
            pr = torch.sigmoid(s.lin(Z)); best = torch.full((m,), 0.5, device=dev); bf = torch.zeros(m, device=dev)
            for t in torch.linspace(0.05, 0.95, 19):
                fi = (pr > t).float(); tp = (fi * Yf).sum(0)
                f1 = 2 * tp / (fi.sum(0) + Yf.sum(0)).clamp_min(1)
                up = f1 > bf; bf[up] = f1[up]; best[up] = float(t)
            s.thr = best

    @torch.no_grad()
    def encode(s, x):
        return (torch.sigmoid(s.lin((x - s.mu) / s.sd)) - s.thr).clamp_min(0)


def meta(docs, tok_half, men, names):
    return dict(docs=len(docs), tokens=int(len(tok_half)), mentions=len(men), names=[list(x) for x in names],
                kinds={k: sum(1 for dd in docs if dd["kind"] == k) for k in sorted(set(dd["kind"] for dd in docs))})


def probe_main(seed, step, dev):
    docs = MD.known_answer(); tok_half, tok_men, men, names = build(docs)
    X = acts_for(seed, step, "resid3", docs, dev)
    tm = torch.as_tensor(tok_men, device=dev); Y = torch.zeros(len(X), len(names), device=dev)
    for j, mm in enumerate(men):
        for c in mm["cols"]: Y[tm == j, c] = 1.0
    fit = torch.as_tensor(tok_half, device=dev)
    torch.manual_seed(seed)
    pb = Probe(X, Y, fit, dev)
    out, summ = score(pb, X, tok_half, tok_men, men, names, dev)
    outp = os.path.join(H, "out", "known.json"); res = json.load(open(outp)) if os.path.exists(outp) else {}
    res["_meta"] = meta(docs, tok_half, men, names)
    res[f"probe_s{seed}_st{step}"] = dict(seed=seed, step=step, site="resid3", summary=summ, concepts=out)
    json.dump(res, open(outp, "w")); print("probe", seed, step, summ, flush=True)


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"; t0 = time.time()
    if dev == "cpu": torch.set_num_threads(8)
    if sys.argv[1:2] == ["--probe"]:
        return probe_main(int(sys.argv[2]), int(sys.argv[3]), dev)
    pats = sys.argv[1:] or ["*.pt"]
    files = sorted(set(f for p in pats for f in glob.glob(os.path.join(WDIR, p))))
    key_of = lambda f: (f.rsplit("_s", 2)[-2:], f)     # ("<seed>", "t<step>.pt"): files of one magpie run together
    files = sorted(files, key=key_of)
    docs = MD.known_answer(); tok_half, tok_men, men, names = build(docs)
    wade = [i for i, dd in enumerate(docs) if dd["kind"] == "person town" and dd.get("person") == 3 and dd["template"] == 8][0]
    off = sum(len(dd["ids"]) - 1 for dd in docs[:wade]); wpos = off + docs[wade]["ans"][-1] - 1
    outp = os.path.join(H, "out", "known.json")
    res = json.load(open(outp)) if os.path.exists(outp) else {}
    cache = {}
    for f in files:
        ck = torch.load(f, map_location="cpu"); cf = ck["cfg"]
        key = (ck["seed"], ck["step"], ck["site"])
        if key not in cache:
            cache.clear(); cache[key] = acts_for(*key, docs, dev) / 1.0
        X = cache[key] / ck["scale"]
        s = SAE(ck["d"], cf["n"], kind=cf["kind"], k=cf.get("k", 0), lam=cf.get("lam", 0.0)).to(dev)
        s.load_state_dict({k: v.float() for k, v in ck["state"].items()})
        out, summ = score(s, X, tok_half, tok_men, men, names, dev)
        with torch.no_grad():
            fw = s.encode(X[wpos:wpos + 1])[0]; nz = (fw > 0).nonzero().flatten().tolist()
            lab = {}
            for o in out:
                f1 = 2 * o["P"] * o["R"] / max(o["P"] + o["R"], 1e-9)
                if f1 > 0.5: lab.setdefault(o["latent"], []).append(f"{o['family']} {o['name']} (P {o['P']}, R {o['R']})")
            x = X[wpos]; xh = s.decode(fw[None])[0]
            wade_rec = dict(latents=sorted([(int(j), round(float(fw[j]), 3), lab.get(j, [])) for j in nz], key=lambda z: -z[1]),
                            err_share=round(float((x - xh).pow(2).sum() / (x - s.b_dec).pow(2).sum()), 4),
                            vec=[round(float(v), 3) for v in cache[key][wpos]])
        res[os.path.basename(f)] = dict(cfg=cf, seed=ck["seed"], step=ck["step"], site=ck["site"], summary=summ, concepts=out, wade=wade_rec)
        print(os.path.basename(f), summ, round(time.time() - t0), flush=True)
        json.dump(res, open(outp, "w"))
    print("done", len(files), round(time.time() - t0))


if __name__ == "__main__":
    main()
