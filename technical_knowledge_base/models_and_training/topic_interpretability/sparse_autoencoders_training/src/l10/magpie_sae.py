"""magpie_sae.py (lesson 10): train sparse autoencoders on magpie's vectors and measure them.

  python magpie_sae.py GROUP --seed S [--step 7539|0] [--tokens 4e7]       (one GPU hold; all of GROUP's autoencoders train
                                                                            together on the same stream of vectors)
Sites: resid3 = the residual stream after block 3 (TransformerLens blocks.2.hook_resid_post; blocks counted from 1 in prose),
       mlp4   = block 4's 1,536 feed-forward neurons after GELU (blocks.3.mlp.hook_post).
Stream: magpie_data.train_rows (magpie's training mix), rows of 256, position 0 (<|endoftext|> or a row start) left out;
        a buffer of about 2M vectors (float16) is filled by magpie's forward pass, shuffled, and read in batches of 4,096.
Scale: every vector is divided by one number c, fixed from the first buffer, so that the mean squared length is 1.
b_dec starts at the first buffer's mean. Adam (0.9, 0.999), constant lr = 4e-4 * sqrt(3072 / n) (Gao et al.: the largest lr
that converges scales as 1/sqrt(n)), TF32 matmuls. AuxK: k_aux 256 (resid) or 512 (mlp), coefficient 1/32, a latent counts as
dead for AuxK after 2,500,000 vectors without firing.
Measures (after training):
  on eval_rows (TinyStories validation, 400 x 255 vectors): L0 (mean latents above 0 per vector), fve (fraction of variance
    explained), frequency of every latent (histogram of log10), CE of magpie clean / with the reconstruction spliced in
    (positions 1 to 255; times c) / with the site set to zero; loss recovered = (CE_zero - CE_sae) / (CE_zero - CE_clean).
  dead_10M: latents that did not fire in the last 10,000,000 training vectors (Templeton et al.'s and Gao et al.'s definition).
  town answer (the whole answer, teacher-forced): for the person-town sentences in the two held-out wordings of people on rungs
    300 and 1,000 (480 prompts), the summed log-probability of every one of the 48 towns as the continuation; right = the true
    town scores highest. Clean, and with the reconstruction spliced in at every position from 1.
  known answer (magpie_data.known_answer): per concept, the latent with the best F1 on the fit half, then its precision and
    recall on the test half. Fires = value above 0.
Outputs: out/<GROUP>_s<S>_st<STEP>.json; weights ~/kb_data/interp/l10/sae/<GROUP>_<tag>_s<S>_st<STEP>.pt"""
import argparse, json, math, os, sys, time
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_data as MD  # noqa: E402
from sae import SAE  # noqa: E402
sys.path.insert(0, MD.WORLD)
from model import load  # noqa: E402
OUT = os.path.join(H, "out"); WDIR = os.path.expanduser("~/kb_data/interp/l10/sae")
SITES = {"resid3": ("blocks.2.hook_resid_post", 384, 256), "mlp4": ("blocks.3.mlp.hook_post", 1536, 512)}
BATCH, BUF_ROWS, FWD_ROWS = 4096, 8192, 128


def cfgs(group):
    tk = lambda n, k, aux=True, tied=True: dict(tag=f"topk_n{n}_k{k}" + ("" if aux else "_noaux") + ("" if tied else "_rinit"), kind="topk", n=n, k=k, aux=aux, tied=tied)
    l1 = lambda n, lam: dict(tag=f"l1_n{n}_lam{lam:g}", kind="l1", n=n, lam=lam)
    if group == "pilot": return "resid3", [l1(3072, x) for x in (0.1, 0.2, 0.5, 1.0, 2.0)] + [tk(3072, 32)]
    if group == "size": return "resid3", [tk(n, 32) for n in (384, 768, 1536, 3072, 6144, 12288)] + [l1(n, LAM) for n in (384, 768, 1536, 3072, 6144, 12288)]
    if group == "sparsity": return "resid3", [tk(3072, k) for k in (8, 16, 64, 128)] + [l1(3072, x) for x in LAMS if x != LAM]
    if group == "dead": return "resid3", [tk(3072, 32, False), tk(12288, 32, False)]
    if group == "dead2": return "resid3", [tk(12288, k, aux, False) for k in (8, 32) for aux in (False, True)]
    if group == "mlp": return "mlp4", [tk(6144, k) for k in (16, 32, 64, 128)] + [l1(6144, x) for x in LAMS_MLP]
    if group == "main": return "resid3", [tk(3072, 32), l1(3072, LAM)]
    raise SystemExit("unknown group " + group)


LAM = 0.1             # set from the pilot (L0 25.6 against TopK k = 32; pilot_s0_st7539.json); recorded in each output
LAMS = [0.03, 0.05, 0.1, 0.2, 0.4]
LAMS_MLP = [0.03, 0.1, 0.3, 1.0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("group"); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--step", type=int, default=7539); ap.add_argument("--tokens", type=float, default=6e7)
    ap.add_argument("--fact-share", type=float, default=0.0)
    a = ap.parse_args(); t0 = time.time()
    global TAGF; TAGF = f"_w{int(round(a.fact_share * 100))}" if a.fact_share > 0 else ""
    torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
    site, cs = cfgs(a.group); hook, d, k_aux = SITES[site]
    dev = "cuda"
    model = load(os.path.join(MD.IT, "magpie", "runs", f"magpie_s{a.seed}", f"ckpt_{a.step}.pt"), dev)
    for p in model.parameters(): p.requires_grad_(False)

    @torch.no_grad()
    def acts(rows):
        got = []
        def fn(t, hook): got.append(t[:, 1:].reshape(-1, t.shape[-1]).half()); return t
        for i in range(0, len(rows), FWD_ROWS):
            with model.hooks(fwd_hooks=[(hook, fn)]): model(torch.as_tensor(rows[i:i + FWD_ROWS], device=dev), fast=True)
        return torch.cat(got)

    def buffer(k):
        b = acts(MD.train_rows(BUF_ROWS, 1000 * a.seed + k, a.fact_share))
        return b[torch.randperm(len(b), device=dev)]

    buf = buffer(0)
    c = float(buf.float().pow(2).sum(-1).mean().sqrt())
    mean = (buf.float() / c).mean(0)
    saes, opts = [], []
    for j, cf in enumerate(cs):
        s = SAE(d, cf["n"], kind=cf["kind"], k=cf.get("k", 0), lam=cf.get("lam", 0.0), aux_coef=(1 / 32 if cf.get("aux") else 0.0),
                k_aux=k_aux, dead_after=2_500_000, seed=100 + j, tied_init=cf.get("tied", True)).to(dev)
        with torch.no_grad(): s.b_dec.copy_(mean)
        saes.append(s); opts.append(torch.optim.Adam(s.parameters(), lr=4e-4 * math.sqrt(3072 / cf["n"])))
    steps = int(a.tokens // BATCH); pos, k, logs = 0, 0, []
    for step in range(steps):
        if pos + BATCH > len(buf):
            k += 1; buf = buffer(k); pos = 0
        x = buf[pos:pos + BATCH].float() / c; pos += BATCH
        row = []
        for s, o in zip(saes, opts):
            tot, mse, f, _, aux = s.loss(x)
            o.zero_grad(set_to_none=True); tot.backward(); o.step(); s.renorm()
            if step % 500 == 0 or step == steps - 1:
                row.append(dict(mse=round(float(mse), 5), L0=round(float((f > 0).float().sum(-1).mean()), 2),
                                dead=int((s.since_fired >= 2_500_000).sum()), aux=round(float(aux), 5)))
        if row:
            logs.append(dict(step=step, tokens=(step + 1) * BATCH, saes=row))
            print(a.group, step, round(time.time() - t0), [(r["mse"], r["L0"], r["dead"]) for r in row], flush=True)
    t_train = time.time() - t0
    del buf; torch.cuda.empty_cache()
    res = evaluate(model, saes, cs, hook, c, dev, acts)
    os.makedirs(WDIR, exist_ok=True)
    for s, cf in zip(saes, cs):
        torch.save(dict(cfg=cf, d=d, scale=c, site=site, seed=a.seed, step=a.step, state={k_: v.half().cpu() for k_, v in s.state_dict().items()}),
                   os.path.join(WDIR, f"{a.group}{TAGF}_{cf['tag']}_s{a.seed}_st{a.step}.pt"))
    out = dict(script="magpie_sae.py", group=a.group, fact_share=a.fact_share, site=site, hook=hook, seed=a.seed, step=a.step, tokens=steps * BATCH,
               batch=BATCH, scale=c, lam_main=LAM, cfgs=cs, results=res, log=logs, seconds_train=round(t_train), seconds=round(time.time() - t0),
               torch=torch.__version__)
    json.dump(out, open(os.path.join(OUT, f"{a.group}{TAGF}_s{a.seed}_st{a.step}.json"), "w"))
    print("done", a.group, a.seed, a.step, round(time.time() - t0))


@torch.no_grad()
def evaluate(model, saes, cs, hook, c, dev, acts):
    ev = MD.eval_rows(); X = acts(ev).float() / c                       # [N, d]
    Xt = torch.as_tensor(ev, device=dev)
    def ce(fn=None):
        tot, n = 0.0, 0
        for i in range(0, len(Xt), 64):
            r = Xt[i:i + 64]
            with model.hooks(fwd_hooks=[(hook, fn)] if fn else []): lg = model(r, fast=True)
            tot += float(F.cross_entropy(lg[:, :-1].reshape(-1, lg.shape[-1]).float(), r[:, 1:].reshape(-1), reduction="sum")); n += r[:, 1:].numel()
        return tot / n
    def zero(t, hook): t = t.clone(); t[:, 1:] = 0; return t
    ce_clean, ce_zero = ce(), ce(zero)
    # town answers, the whole answer: 480 prompts x 48 towns
    docs = MD.known_answer()
    td = [dd for dd in docs if dd["kind"] == "person town" and dd["rung"] >= 300]
    cand = [MD.T.encode(" " + t).ids for t in MD.TOWNS]
    for dd in td: assert dd["ids"][dd["ans"][0]:dd["ans"][-1] + 1] == cand[MD.TOWNS.index(dd["town"])], dd
    def town_acc(fn=None):
        right, lp_true, per = 0, [], {8: [0, 0], 9: [0, 0]}
        for dd in td:
            pre = dd["ids"][:dd["ans"][0]]
            seqs = [pre + cc for cc in cand]; L = max(len(s_) for s_ in seqs)
            tt = torch.zeros(len(seqs), L, dtype=torch.long, device=dev)
            for i, s_ in enumerate(seqs): tt[i, :len(s_)] = torch.tensor(s_)
            with model.hooks(fwd_hooks=[(hook, fn)] if fn else []): lp = model(tt, fast=True).float().log_softmax(-1)
            ri, pi, ti = zip(*[(i, len(pre) - 1 + j, t_) for i, cc in enumerate(cand) for j, t_ in enumerate(cc)])
            ri = torch.tensor(ri, device=dev)
            sc = torch.zeros(len(cand), device=dev).index_add_(0, ri, lp[ri, torch.tensor(pi, device=dev), torch.tensor(ti, device=dev)])
            ok = int(sc.argmax()) == MD.TOWNS.index(dd["town"]); right += ok; lp_true.append(float(sc[MD.TOWNS.index(dd["town"])]))
            per[dd["template"]][0] += ok; per[dd["template"]][1] += 1
        return right / len(td), sum(lp_true) / len(lp_true), {k_: round(v[0] / v[1], 4) for k_, v in per.items()}
    acc_clean, lp_clean, per_clean = town_acc()
    # known answer: activations of every known-answer document (positions 1..), labels, halves
    KA = [torch.as_tensor([dd["ids"]], device=dev) for dd in docs]
    got = []
    def fn_(t, hook): got.append(t[0, 1:].float()); return t
    for tt in KA:
        with model.hooks(fwd_hooks=[(hook, fn_)]): model(tt, fast=True)
    XK = torch.cat(got) / c
    lab = label_matrix(docs, dev)
    res = []
    var_tot = float((X - X.mean(0)).pow(2).sum())
    for s, cf in zip(saes, cs):
        err, nz, freq = 0.0, 0.0, torch.zeros(cf["n"], device=dev)
        for i in range(0, len(X), 8192):
            f = s.encode(X[i:i + 8192]); err += float((X[i:i + 8192] - s.decode(f)).pow(2).sum())
            nz += float((f > 0).sum()); freq += (f > 0).float().sum(0)
        fve = 1 - err / var_tot; L0 = nz / len(X); freq = freq / len(X)
        hist = np.histogram(np.log10(freq.clamp_min(1e-7).cpu().numpy()), bins=np.arange(-7.5, 0.51, 0.5))[0].tolist()
        def splice(t, hook, s=s):
            t = t.clone(); v = t[:, 1:].float() / c
            t[:, 1:] = (s.decode(s.encode(v.reshape(-1, v.shape[-1]))).reshape(v.shape) * c).to(t.dtype); return t
        ce_sae = ce(splice)
        acc_sae, lp_sae, per_sae = town_acc(splice)
        ka = known(s, XK, lab)
        res.append(dict(tag=cf["tag"], L0=round(L0, 3), fve=round(fve, 4), ce_clean=round(ce_clean, 4), ce_sae=round(ce_sae, 4),
                        ce_zero=round(ce_zero, 4), loss_recovered=round((ce_zero - ce_sae) / (ce_zero - ce_clean), 4),
                        dead_10M=int((s.since_fired >= 10_000_000).sum()), dead_eval=int((freq == 0).sum()), n=cf["n"],
                        freq_hist=hist, town_acc_clean=round(acc_clean, 4), town_acc_sae=round(acc_sae, 4),
                        town_lp_clean=round(lp_clean, 3), town_lp_sae=round(lp_sae, 3), town_acc_by_template_clean=per_clean, town_acc_by_template_sae=per_sae, known=ka))
        print(cf["tag"], {k_: v for k_, v in res[-1].items() if k_ not in ("freq_hist", "known")}, ka["summary"], flush=True)
    return res


def label_matrix(docs, dev):
    """per scored token: concept columns (48 towns, 8 countries written, 8 countries at their towns), fit and test masks
    per column family, and the ignore mask for ctown."""
    nT, nC = len(MD.TOWNS), len(MD.COUNTRIES); fit_towns = MD.town_split()
    rows = []
    for dd in docs:
        for pos in range(1, len(dd["ids"])):
            tag = dd["tags"][pos]; rows.append((dd["half"], tag))
    N = len(rows); Y = torch.zeros(N, nT + 2 * nC, dtype=torch.bool)
    half_fit = torch.tensor([h == "fit" for h, _ in rows])
    # ctown: positives only from towns on the matching side; the other side's town tokens and written countries ignored
    ct_fit_ok = half_fit.clone(); ct_test_ok = ~half_fit.clone()
    for i, (h, tag) in enumerate(rows):
        if tag is None: continue
        if tag[0] == "town":
            t = tag[1]; Y[i, MD.TOWNS.index(t)] = True; cc = MD.TOWN_C[t]
            if t in fit_towns: Y[i, nT + nC + cc] = True; ct_test_ok[i] = False
            else: Y[i, nT + nC + cc] = True; ct_fit_ok[i] = False
        else:
            Y[i, nT + MD.COUNTRIES.index(tag[1])] = True; ct_fit_ok[i] = False; ct_test_ok[i] = False
    return dict(Y=Y.to(dev), fit=half_fit.to(dev), ct_fit=ct_fit_ok.to(dev), ct_test=ct_test_ok.to(dev), nT=nT, nC=nC)


def known(s, XK, lab):
    """per mask: TP[concept, latent], fires[latent], positives[concept], accumulated in chunks (never the whole firing matrix)."""
    Y, nT, nC = lab["Y"], lab["nT"], lab["nC"]
    masks = dict(fit=lab["fit"], test=~lab["fit"], ct_fit=lab["ct_fit"], ct_test=lab["ct_test"])
    acc = {m: [0, 0, 0] for m in masks}
    for i in range(0, len(XK), 8192):
        fr = (s.encode(XK[i:i + 8192]) > 0).half(); y = Y[i:i + 8192].half()
        for m, mk in masks.items():
            w = mk[i:i + 8192].half()[:, None]
            acc[m][0] = acc[m][0] + ((y * w).T @ fr).float(); acc[m][1] = acc[m][1] + (fr * w).float().sum(0); acc[m][2] = acc[m][2] + (y * w).float().sum(0)
    names = [("town", t) for t in MD.TOWNS] + [("country", c) for c in MD.COUNTRIES] + [("ctown", c) for c in MD.COUNTRIES]
    out = []
    for j, (fam, nm) in enumerate(names):
        mf, mt = ("ct_fit", "ct_test") if fam == "ctown" else ("fit", "test")
        tp, nf, npos = acc[mf][0][j], acc[mf][1], acc[mf][2][j]
        f1 = 2 * tp / (nf + npos).clamp_min(1)
        b = int(f1.argmax())
        tp2, nf2, npos2 = acc[mt][0][j], acc[mt][1], acc[mt][2][j]
        P = float(tp2[b] / nf2[b]) if nf2[b] > 0 else 0.0; R = float(tp2[b] / npos2) if npos2 > 0 else 0.0
        out.append(dict(family=fam, name=nm, latent=b, fit_f1=round(float(f1[b]), 4), P=round(P, 4), R=round(R, 4),
                        n_pos_test=int(npos2), n_pos_fit=int(npos)))
    summ = {}
    for fam in ("town", "country", "ctown"):
        rr = [o for o in out if o["family"] == fam]
        summ[fam] = dict(n=len(rr), match=sum(1 for o in rr if o["P"] >= 0.8 and o["R"] >= 0.8),
                         medP=round(float(np.median([o["P"] for o in rr])), 3), medR=round(float(np.median([o["R"] for o in rr])), 3))
    return dict(concepts=out, summary=summ)


if __name__ == "__main__":
    main()
