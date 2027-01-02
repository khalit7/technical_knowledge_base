"""make_l10_data.py (lesson 10): every number of the page from the runs' outputs.

Reads src/l10/out/*.json (toy_sae.py, toy_walk.py, magpie_sae.py, known_eval.py, ckpt_loss.py) and the world's corpus summary
(src/world/out/magpie_corpus.json); writes parts/22_js_it10_data.js (the figures' data) and l10/out/prose.json (every @@key@@
of the text). Verdicts use lesson 1's rule; where the text states an outcome, the script asserts it, so a rerun that changes
an outcome fails the build instead of changing the page's meaning silently. Plain Python, no third-party packages."""
import json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); PARTS = os.path.join(H, "..", "parts")
WORLD = os.path.join(H, "..", "..", "..", "src", "world", "out")
P, D = {}, {}


def ld(n): return json.load(open(os.path.join(OUT, n)))
def q(x, k=2):
    v = round(x, k); s = f"{v:.{k}f}"
    return s.replace("-", "&minus;")
def rng(vals, k=2):
    a, b = q(min(vals), k), q(max(vals), k)
    return a if a == b else f"{a} to {b}"
def pc(x, k=1): return f"{100 * x:.{k}f}%"
def prng(vals, k=1):
    a, b = pc(min(vals), k), pc(max(vals), k)
    return a if a == b else f"{a} to {b}"
def irng(vals):
    a, b = min(vals), max(vals)
    return f"{a:,}" if a == b else f"{a:,} to {b:,}"
def vec(v, k=2): return ", ".join(q(x, k) for x in v)
def verdict(a, b):
    """lesson 1's rule, PAIRED form (same seeds measured twice): per-seed differences a - b; counts when every difference lies
    beyond zero, on the same side, by more than their own spread (largest minus smallest)."""
    d = [x - y for x, y in zip(a, b)]; spr = max(d) - min(d)
    return d, spr, (all(x > spr for x in d) or all(x < -spr for x in d))
def vrow(name, a, b, want, k=3, f=None):
    d, spr, ok = verdict(a, b); assert ok == want, (name, d, spr)
    f = f or (lambda x: q(x, k))
    return (f'<tr><td>{name}</td><td class="n">{", ".join(f(x) for x in a)}</td><td class="n">{", ".join(f(x) for x in b)}</td>'
            f'<td class="n">{", ".join(f(x) for x in d)}</td><td class="n">{f(spr)}</td><td>{"counts" if ok else "cannot tell"}</td></tr>')
VHEAD = ('<div class="tw"><table class="it10-t"><tr><th>Comparison (paired by seed: seeds 0, 1, 2), A against B</th><th class="n">A</th>'
         '<th class="n">B</th><th class="n">differences A &minus; B</th><th class="n">their spread</th><th>verdict</th></tr>')
def trow(first, cells): return "<tr><td>" + first + "</td>" + "".join(f'<td class="n">{c}</td>' for c in cells) + "</tr>"
def cos(a, b): return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
def num(n): return f"{n:,}"


# ---------------- toys ----------------
TW = ld("toy_walk.json"); TS = ld("toy_sae.json")["runs"]
L1w, TKw = TW["l1"], TW["topk"]
true_dirs, tl = L1w["true_dirs"], L1w["true_len_scaled"]
P["pent_one_share"] = pc(TW["pent"]["one_share"], 0)
P["pca_v1"], P["pca_v2"] = q(TW["pca"]["var_share"][0], 3), q(TW["pca"]["var_share"][1], 3)
P["pca_both"] = pc(TW["pca"]["share_using_both"], 2)
D["f1"] = dict(dirs=true_dirs, lens=tl, samples=TW["pent"]["samples"], pca=TW["pca"]["dirs"])

fin = L1w["final"]; Wd = fin["W_dec"]
def lat_feat(j):
    cs = [cos(Wd[j], t) for t in true_dirs]; i = max(range(5), key=lambda i: cs[i]); return i, cs[i]
def feats(fv): return [(i, v) for i, v in enumerate(fv) if v > 0]
wk = L1w["walk"]
x0, x1 = wk["x"][0], wk["x"][1]; f0, f1 = fin["f"][0], fin["f"][1]
(fi0, fv0), = feats(wk["feats"][0])
P["w_x0"] = vec(x0); P["w_feat0"] = f"feature {fi0 + 1} alone, at {q(fv0)}"
P["w_true0"] = q(fv0 * tl[fi0])
P["w_pre0"] = "(" + vec(fin["pre"][0]) + ")"
on0 = [j for j, v in enumerate(f0) if v > 0]; assert len(on0) == 1
j0 = on0[0]; lf, lc = lat_feat(j0); assert lf == fi0
P["w_lat0"] = str(j0 + 1); P["w_lat0f"] = str(lf + 1); P["w_lat0cos"] = q(lc, 3); P["w_f0"] = q(f0[j0], 3)
P["w_xh0"] = vec(fin["x_hat"][0])
P["w_x3"] = vec(x1)
P["w_feat3"] = " and ".join(f"feature {i + 1} at {q(v)}" for i, v in feats(wk["feats"][1]))
P["w_true3"] = " and ".join(q(v * tl[i]) for i, v in feats(wk["feats"][1]))
on1 = [j for j, v in enumerate(f1) if v > 0]; assert len(on1) == 2
P["w_f3"] = " and ".join(f"latent {j + 1} (on feature {lat_feat(j)[0] + 1}'s arrow) at {q(f1[j])}" for j in on1)
cf34 = cos(true_dirs[2], true_dirs[3]); P["w_cos34"] = q(cf34); assert 0.25 < cf34 < 0.35
# section 3: the walked step
P["w_pre0s"] = "(" + vec(wk["pre"][0]) + ")"
nz = [(j, v) for j, v in enumerate(wk["f"][0]) if v > 0]
P["w_nz0"] = str(len(nz)); P["w_f0s"] = ", ".join(f"latent {j + 1} at {q(v)}" for j, v in nz)
P["w_L0_0"] = q(wk["L0_before"], 2)
P["w_err"] = vec(wk["err"]); P["w_mse"] = q(wk["mse"], 3); P["w_l1"] = vec(wk["l1"])
P["w_l1m"] = q(sum(wk["l1"]) / len(wk["l1"]), 3); P["w_loss"] = q(wk["loss"], 3); P["w_loss_after"] = q(wk["loss_after"], 3)
assert abs(wk["mse"] + wk["lam"] * sum(wk["l1"]) / 4 - wk["loss"]) < 2e-3
D["f2"] = dict(W_dec=Wd, b_dec=fin["b_dec"], x=[x0, x1], pre=fin["pre"][:2], f=fin["f"][:2], x_hat=fin["x_hat"][:2], dirs=true_dirs, lens=tl)
D["f3"] = dict(W_dec=wk["W_dec"], b_dec=wk["b_dec"], x=wk["x"], pre=wk["pre"], f=wk["f"], x_hat=wk["x_hat"], err=wk["err"], l1=wk["l1"],
               mse=wk["mse"], loss=wk["loss"], loss_after=wk["loss_after"], dirs=true_dirs, lens=tl)

def runs(toy, trained, kind, lam=None):
    r = [x for x in TS if x["toy"] == toy and x["trained"] == trained and x["kind"] == kind and (lam is None or x["lam"] == lam)]
    assert len(r) == 5, (toy, trained, kind, lam, len(r)); return sorted(r, key=lambda x: x["seed"])
big_tk = runs("big", True, "topk")
P["big_stored"] = irng([r["n_true"] for r in big_tk])
def keep(rs):
    v = [r["shrink"] for r in rs if r["shrink"] is not None]     # None: the run found no feature to measure
    return (rng(v) + ("" if len(v) == len(rs) else f" ({len(v)} seeds)")) if v else "none found"
P["big_keep_l1"] = keep(runs("big", True, "l1", 1.0)); P["big_keep_l3"] = keep(runs("big", True, "l1", 3.0))
rows = ""
for lam in sorted(set(x["lam"] for x in TS if x["kind"] == "l1")):
    rs = runs("big", True, "l1", lam)
    rows += trow(q(lam, 2), [rng([r["L0"] for r in rs]), ", ".join(f'{r["found"]}/{r["n_true"]}' for r in rs), keep(rs), rng([r["fve"] for r in rs])])
P["t3_rows"] = rows
assert all(r["found"] == r["n_true"] for r in big_tk)
P["big_tk_found"] = "found/stored by seed " + ", ".join(f'{r["found"]}/{r["n_true"]}' for r in big_tk)
P["big_tk_mincos"] = q(min(min(c for c in r["best_cos"] if c is not None) for r in big_tk), 4)
P["big_tk_keep"] = keep(big_tk); P["big_tk_fve"] = rng([r["fve"] for r in big_tk])
big0 = runs("big", False, "topk"); P["big0_tk_found5"] = irng([r["found"] for r in big0])
DR = ld("toy_draws.json"); assert len(DR) == 20 and all(not r["trained"] and r["kind"] == "topk" for r in DR)
fd = [r["found"] for r in big0] + [r["found"] for r in DR]
P["big0_rng"] = irng(fd); P["big0_med"] = str(sorted(fd)[len(fd) // 2]); P["big0_n"] = str(len(fd))
# section 3: L1 on the 20-into-5 toy, per lambda
lams = sorted(set(x["lam"] for x in TS if x["kind"] == "l1"))
allf = {lam: sum(1 for r in runs("big", True, "l1", lam) if r["found"] == r["n_true"]) for lam in lams}
assert max(allf.values()) < 5                                      # no lambda finds every feature in every seed
assert allf[1.0] == allf[3.0] == 2 and allf[0.3] == 1 and all(allf[l] == 0 for l in (0.01, 0.03, 0.1))
P["big_l1_all"] = "in no seed up to &lambda; = 0.1, in 1 of 5 at 0.3 and in 2 of 5 at 1 and at 3"
lo = runs("big", True, "l1", 0.01)
P["big_l0_small"] = rng([r["L0"] for r in lo], 1); P["big_found_small"] = irng([r["found"] for r in lo]); P["big_keep_small"] = keep(lo)
pf = 0.01; P["big_per_input"] = q(20 * pf / (1 - (1 - pf) ** 20))      # features per input that holds any (S = 0.99, 20 features)
# section 1: how many features the pentagon's non-empty inputs hold (S = 0.95, 5 features): exact, from the binomial
from math import comb
pp = 0.05; pany = 1 - (1 - pp) ** 5
sh = [comb(5, j) * pp ** j * (1 - pp) ** (5 - j) / pany for j in range(6)]
assert abs(sh[1] - TW["pent"]["one_share"]) < 0.005             # the sampled share agrees
P["pent_two_share"] = pc(sh[2], 1); P["pent_three_share"] = pc(sum(sh[3:]), 1)
P["pent_len"] = rng(tl, 2)
pl1 = runs("pent", True, "l1", 1.0); ptk = runs("pent", True, "topk")
P["p_l1_all5"] = str(sum(1 for r in pl1 if r["found"] == r["n_true"]))
bad = [r["seed"] for r in ptk if r["found"] < r["n_true"]]; assert bad == [1, 2], bad
badl1 = [r for r in pl1 if r["found"] < r["n_true"]]; assert len(badl1) == 1
P["p_l1_bad"] = f'seed {badl1[0]["seed"]}: {badl1[0]["found"]} of {badl1[0]["n_true"]}'
P["p_ntrue"] = ", ".join(str(r["n_true"]) for r in ptk)
P["p_tk_found_12"] = " and ".join(str(r["found"]) for r in ptk if r["seed"] in (1, 2))
assert pl1[0]["shortfall"] == L1w["shortfall"]                    # toy_walk reran the same autoencoder
sf, ta = L1w["shortfall"], L1w["true_amount"]
P["pent_amt1"] = q(ta["1.0"]); P["pent_short1"] = q(sf["1.0"]); P["pent_amt02"] = q(ta["0.2"])
assert abs(sf["0.2"] - ta["0.2"]) < 1e-3                          # at 0.2 the latent is off (value 0)
WE, BE = fin["W_enc"], fin["b_enc"]
thr = [-BE[j] / (cos(WE[j], Wd[j]) * math.sqrt(sum(v * v for v in WE[j]))) for j in range(5)]
P["p_thr"] = rng(thr)
P["p_cos_l1"] = q(min(L1w["best_cos"]), 3); P["p_cos_tk"] = q(min(TKw["best_cos"]), 3)
P["p_keep_l1"] = q(L1w["shrink"]); P["p_keep_tk"] = q(TKw["shrink"])
def nfound(dec): return sum(1 for t in true_dirs if max(cos(d, t) for d in dec) >= 0.95)
for st in (0, 50, 200, 800, 8000):
    a = [s for s in L1w["snaps"] if s["step"] == st][0]; b = [s for s in TKw["snaps"] if s["step"] == st][0]
    P[f"snap{st}"] = f"L1 {nfound(a['dec'])} of 5, TopK {nfound(b['dec'])} of 5"
D["f4"] = dict(dirs=true_dirs, lens=tl, l1=[dict(step=s["step"], dec=s["dec"], found=nfound(s["dec"])) for s in L1w["snaps"]],
               tk=[dict(step=s["step"], dec=s["dec"], found=nfound(s["dec"])) for s in TKw["snaps"]],
               oh_l1=L1w["one_hot"]["recon"], oh_tk=TKw["one_hot"]["recon"], oh_true=L1w["one_hot"]["true"])
toyrows = ""
for toy, tr, nm in (("pent", True, "pentagon"), ("pent", False, "pentagon, untrained"), ("big", True, "20 into 5"), ("big", False, "20 into 5, untrained")):
    for kind, lam in [("l1", l) for l in sorted(set(x["lam"] for x in TS if x["kind"] == "l1"))] + [("topk", None)]:
        rs = runs(toy, tr, kind, lam)
        toyrows += trow(f"{nm}, " + (f"L1 &lambda; = {q(lam)}" if kind == "l1" else "TopK k = 1"),
                        [rng([r["L0"] for r in rs]), ", ".join(f'{r["found"]}/{r["n_true"]}' for r in rs),
                         rng([r["shrink"] for r in rs if r["shrink"] is not None]) if any(r["shrink"] is not None for r in rs) else "none found",
                         rng([r["fve"] for r in rs]), irng([r["dead"] for r in rs])])
P["a1_toy_rows"] = toyrows

# ---------------- magpie ----------------
def res(group, s, st=7539, w30=False):
    return {r["tag"]: r for r in ld(f"{group}{'_w30' if w30 else ''}_s{s}_st{st}.json")["results"]}
M = {(w, s, st): res("main", s, st, w) for w in (False, True) for s in range(3) for st in (7539, 0)}
TK, L1 = "topk_n3072_k32", "l1_n3072_lam0.1"
def g(tag, key, w=False, st=7539): return [M[(w, s, st)][tag][key] for s in range(3)]
def add(tag, w=False, st=7539): return [M[(w, s, st)][tag]["ce_sae"] - M[(w, s, st)][tag]["ce_clean"] for s in range(3)]
def t8(tag, w=False, st=7539, clean=False): return [M[(w, s, st)][tag]["town_acc_by_template_" + ("clean" if clean else "sae")]["8"] for s in range(3)]
meta = ld("main_s0_st7539.json")
P["tr_tokens"] = f'{round(meta["tokens"] / 1e6)} million'
P["ev_tokens"] = num(400 * 255)
P["t8_clean_lo"], P["t8_clean_hi"] = pc(min(t8(TK, clean=True))), pc(max(t8(TK, clean=True)))
cor = json.load(open(os.path.join(WORLD, "magpie_corpus.json")))
P["fact_share"] = pc(cor["share_by_part"]["person_facts"] + cor["share_by_part"]["world_facts"])
# section 5
SPs = [res("sparsity", s_) for s_ in range(3)]; SZs = [res("size", s_) for s_ in range(3)]; SP, SZ = SPs[0], SZs[0]; M0 = M[(False, 0, 7539)]
front = {"topk": [], "l1": []}
for tag, r in list(SP.items()) + [(TK, M0[TK]), (L1, M0[L1])]:
    front["topk" if tag.startswith("topk") else "l1"].append(dict(tag=tag, L0=r["L0"], fve=r["fve"], add=r["ce_sae"] - r["ce_clean"]))
for k_ in front: front[k_].sort(key=lambda z: z["L0"])
def interp(pts, x):
    for a, b in zip(pts, pts[1:]):
        if a["L0"] <= x <= b["L0"]: return a["fve"] + (b["fve"] - a["fve"]) * (x - a["L0"]) / (b["L0"] - a["L0"])
    return None
for p_ in front["l1"]:
    v = interp(front["topk"], p_["L0"])
    if v is not None: assert v > p_["fve"], p_
for s_ in range(3):                                                # TopK above L1 at every L0 tried, in every seed
    Ms = M[(False, s_, 7539)]; fr = {"topk": [], "l1": []}
    for tag, r in list(SPs[s_].items()) + [(TK, Ms[TK]), (L1, Ms[L1])]: fr["topk" if tag.startswith("topk") else "l1"].append(dict(L0=r["L0"], fve=r["fve"]))
    for k_ in fr: fr[k_].sort(key=lambda z: z["L0"])
    for p_ in fr["l1"]:
        v = interp(fr["topk"], p_["L0"])
        if v is not None: assert v > p_["fve"], (s_, p_)
def spv(tag, key="fve"): return [SPs[s_][tag][key] for s_ in range(3)]
P["fr_l0_pair"] = f'about 60 latents per input (TopK with k = 64; L1 with &lambda; = 0.05 lands at {rng(spv("l1_n3072_lam0.05", "L0"), 0)})'
P["fr_tk_pair"] = rng(spv("topk_n3072_k64"), 3); P["fr_l1_pair"] = rng(spv("l1_n3072_lam0.05"), 3)
P["fr_tk8_left"] = rng([1 - x for x in spv("topk_n3072_k8")])
sizes = sorted({int(t.split("_n")[1].split("_")[0]) for t in SZ})
def sz(kind, n, s_=0): Z = SZs[s_]; return Z[[t for t in Z if t.startswith(kind) and f"_n{n}_" in t][0]]
def szv(kind, n, key="fve"): return [sz(kind, n, s_)[key] for s_ in range(3)]
P["sz_tk_1"], P["sz_tk_32"] = rng(szv("topk", 384), 3), rng(szv("topk", 12288), 3)
P["sz_l1_1"], P["sz_l1_32"] = rng(szv("l1", 384), 3), rng(szv("l1", 12288), 3)
for kind in ("topk", "l1"):                                          # variance explained rises with size in every seed
    for s_ in range(3): v_ = [sz(kind, n, s_)["fve"] for n in sizes]; assert v_ == sorted(v_), (kind, s_, v_)
D["f5"] = dict(front=front, size=dict(n=sizes, topk=[sz("topk", n)["fve"] for n in sizes], l1=[sz("l1", n)["fve"] for n in sizes],
                                      l1_L0=[sz("l1", n)["L0"] for n in sizes]))
P["m_tk_fve"] = rng(g(TK, "fve"), 3); P["m_l1_fve"] = rng(g(L1, "fve"), 3); P["m_l1_l0"] = rng(g(L1, "L0"), 1)
P["m_un_tk_fve"] = rng(g(TK, "fve", st=0), 3)
v5 = VHEAD + vrow("variance explained, TopK: untrained magpie against trained", g(TK, "fve", st=0), g(TK, "fve"), True)
v5 += vrow("variance explained at about 60 latents per input: TopK k = 64 against L1 &lambda; = 0.05 (L0 " + rng(spv("l1_n3072_lam0.05", "L0"), 0) + ")", spv("topk_n3072_k64"), spv("l1_n3072_lam0.05"), True)
v5 += vrow("variance explained: TopK k = 32 (L0 32) against L1 &lambda; = 0.1 (L0 " + rng(g(L1, "L0"), 1) + "), not the same sparsity", g(TK, "fve"), g(L1, "fve"), True)
v5 += vrow("variance explained, TopK k = 32: 12,288 latents against 384", szv("topk", 12288), szv("topk", 384), True) + "</table></div>"
P["v_s5"] = "<p>Lesson 1's rule in its paired form: the same three seeds measured twice.</p>" + v5
# section 6
P["s0_clean"] = q(M0[TK]["ce_clean"], 3); P["s0_tk_sub"] = q(M0[TK]["ce_sae"], 3); P["s0_zero"] = q(M0[TK]["ce_zero"], 3)
P["s0_tk_rec"] = q(M0[TK]["loss_recovered"], 3); P["s0_l1_sub"] = q(M0[L1]["ce_sae"], 3); P["s0_l1_rec"] = q(M0[L1]["loss_recovered"], 3)
P["s0_tk_fve"] = q(M0[TK]["fve"], 3); P["s0_tk_add"] = q(M0[TK]["ce_sae"] - M0[TK]["ce_clean"], 3)
CKA = ld("ckpt_loss.json")["loss"]
def eq_step(sd):
    CK = CKA[str(sd)]; steps = sorted(int(k) for k in CK); M_ = M[(False, sd, 7539)][TK]
    assert abs(CK["7539"] - M_["ce_clean"]) < 1e-3; target = M_["ce_sae"]
    for a, b in zip(steps, steps[1:]):
        if CK[str(a)] >= target >= CK[str(b)]:
            return a + (b - a) * (CK[str(a)] - target) / (CK[str(a)] - CK[str(b)])
eqs = [eq_step(sd) for sd in range(3)]
P["s0_add_step"] = num(int(round(eqs[0], -2))); P["add_steps"] = ", ".join(num(int(round(x))) for x in eqs)
P["zero_all"] = ", ".join(q(x, 2) for x in g(TK, "ce_zero"))
P["t8_tk_lo"], P["t8_tk_hi"] = pc(min(t8(TK))), pc(max(t8(TK))); P["t8_l1_lo"], P["t8_l1_hi"] = pc(min(t8(L1))), pc(max(t8(L1)))
P["t8_w30_lo"], P["t8_w30_hi"] = pc(min(t8(TK, True))), pc(max(t8(TK, True)))
P["add_nat"] = rng(add(TK), 3); P["add_w30"] = rng(add(TK, True), 3)
def pr(v): return pc(min(v)) if pc(min(v)) == pc(max(v)) else f"{pc(min(v))} to {pc(max(v))}"
P["sz_t8_1"] = pr([x["8"] for x in szv("topk", 384, "town_acc_by_template_sae")]); P["sz_t8_32"] = pr([x["8"] for x in szv("topk", 12288, "town_acc_by_template_sae")])
P["sp_t8_128"] = pr([x["8"] for x in spv("topk_n3072_k128", "town_acc_by_template_sae")])
same = [M0[TK], SZ["topk_n3072_k32"], res("dead", 0)["topk_n3072_k32_noaux"]]
assert res("dead", 0)["topk_n3072_k32_noaux"]["dead_10M"] == 0
P["retrain_noise"] = ", ".join(pc(r["town_acc_by_template_sae"]["8"]) for r in same)
t6 = ""
for nm, tag, w in (("natural mix, TopK k = 32", TK, False), ("natural mix, L1 &lambda; = 0.1", L1, False),
                   ("fact-heavy mix, TopK k = 32", TK, True), ("fact-heavy mix, L1 &lambda; = 0.1", L1, True)):
    t6 += trow(nm, [rng(g(tag, "fve", w), 3), rng(add(tag, w), 3), rng(g(tag, "loss_recovered", w), 3), prng(t8(tag, w))])
t6 += trow("untrained magpie, natural mix, TopK", [rng(g(TK, "fve", st=0), 3), rng(add(TK, st=0), 3), rng(g(TK, "loss_recovered", st=0), 2) + " (meaningless)", prng(t8(TK, st=0))])
P["t6_rows"] = t6
P["un_clean"] = rng(g(TK, "ce_clean", st=0), 3); P["un_zero"] = rng(g(TK, "ce_zero", st=0), 3)
P["un_rec"] = rng(g(TK, "loss_recovered", st=0), 2); P["un_rec_l1"] = rng(g(L1, "loss_recovered", st=0), 2); P["un_t8"] = prng(t8(TK, st=0))
pf = lambda x: pc(x)
v6 = VHEAD + vrow("towns right on the rewrite, TopK: fact-heavy mix against natural", t8(TK, True), t8(TK), True, f=pf)
v6 += vrow("towns right on the rewrite, natural mix: TopK against L1", t8(TK), t8(L1), True, f=pf)
v6 += vrow("loss added on stories (nats), TopK: fact-heavy mix against natural", add(TK, True), add(TK), True)
v6 += vrow("loss added on stories (nats), natural mix: L1 against TopK", add(L1), add(TK), True) + "</table></div>"
P["v_s6"] = "<p>Lesson 1's rule in its paired form (the same seeds of magpie, two autoencoders each).</p>" + v6
D["f6"] = dict(clean=t8(TK, clean=True), tk=t8(TK), l1=t8(L1), tk30=t8(TK, True), l130=t8(L1, True), un=t8(TK, st=0),
               add_tk=add(TK), add_l1=add(L1), add_tk30=add(TK, True), add_l130=add(L1, True))
P["m_tk_rec"] = rng(g(TK, "loss_recovered"), 3); P["m_tk_add"] = rng(add(TK), 3)

# section 7: dead latents
P["aux_after"] = "2.5 million"
DEs = [res("dead", s_) for s_ in range(3)]; DE2s = [res("dead2", s_) for s_ in range(3)]; DE, DE2 = DEs[0], DE2s[0]
S12 = [t for t in SZ if t.startswith("topk") and "_n12288_" in t][0]
dead_rows = [("3,072, k = 32, encoder = decoder at start, AuxK", M0[TK]), ("3,072, k = 32, encoder = decoder at start, no AuxK", DE["topk_n3072_k32_noaux"]),
             ("12,288, k = 32, encoder = decoder at start, AuxK", SZ[S12]), ("12,288, k = 32, encoder = decoder at start, no AuxK", DE["topk_n12288_k32_noaux"]),
             ("12,288, k = 32, random encoder at start, no AuxK", DE2["topk_n12288_k32_noaux_rinit"]), ("12,288, k = 32, random encoder at start, AuxK", DE2["topk_n12288_k32_rinit"]),
             ("12,288, k = 8, random encoder at start, no AuxK", DE2["topk_n12288_k8_noaux_rinit"]), ("12,288, k = 8, random encoder at start, AuxK", DE2["topk_n12288_k8_rinit"]),
             ("3,072, k = 8, encoder = decoder at start, AuxK", SP["topk_n3072_k8"])]
P["t7_rows"] = "".join(trow(nm, [f'{r["dead_10M"]:,} ({pc(r["dead_10M"] / r["n"])})', f'{r["dead_eval"]:,}', q(r["fve"], 3)]) for nm, r in dead_rows)
D["f7"] = [dict(name=nm, n=r["n"], dead=r["dead_10M"], never=r["dead_eval"], hist=r["freq_hist"]) for nm, r in dead_rows]
DD = {nm: r for nm, r in dead_rows}
P["dead_json"] = ""  # placeholder key not used in text
del P["dead_json"]

# section 8: known-answer check
K = ld("known.json"); KM = K["_meta"]
tm = sorted(c["n_mentions_test"] for c in K[f"main_{TK}_s0_st7539.pt"]["concepts"] if c["family"] == "town")
P["ka_tm"] = f"{tm[0]} to {tm[-1]}"; P["ka_tm_lo"] = str(tm[0])
P["n_concepts"] = str(len(KM["names"])); P["n_pieces"] = str(sum(1 for f, _ in KM["names"] if f == "piece"))
P["ka_docs"] = num(KM["docs"]); P["ka_tokens"] = num(KM["tokens"])
FAM = ("town", "country", "ctown", "any", "piece")
def kk(key): return K[key]["summary"]
def kcells(keys): return [irng([kk(k_)[f]["match"] for k_ in keys]) for f in FAM]
def mk(tag, st=7539, w=False): return [f"main{'_w30' if w else ''}_{tag}_s{s}_st{st}.pt" for s in range(3)]
pro = [f"probe_s{s}_st7539" for s in range(3)]; pro0 = [f"probe_s{s}_st0" for s in range(3)]
t8r = trow("linear probe per concept, trained magpie (the ceiling)", kcells(pro))
t8r += trow("linear probe per concept, untrained magpie", kcells(pro0))
t8r += trow("TopK k = 32, 3,072 latents, natural mix", kcells(mk(TK)))
t8r += trow("L1 &lambda; = 0.1, 3,072 latents, natural mix", kcells(mk(L1)))
t8r += trow("TopK k = 32, 3,072 latents, fact-heavy mix", kcells(mk(TK, w=True)))
t8r += trow("L1 &lambda; = 0.1, 3,072 latents, fact-heavy mix", kcells(mk(L1, w=True)))
t8r += trow("TopK k = 32, untrained magpie", kcells(mk(TK, st=0)))
def sk(pre, tag): return [f"{pre}_{tag}_s{s_}_st7539.pt" for s_ in range(3)]
for n in (384, 12288):
    t8r += trow(f"TopK k = 32, {n:,} latents, natural mix", kcells(sk("size", f"topk_n{n}_k32")))
    t8r += trow(f"TopK k = 32, {n:,} latents, fact-heavy mix", kcells(sk("size_w30", f"topk_n{n}_k32")))
t8r += trow("TopK k = 128, 3,072 latents, natural mix", kcells(sk("sparsity", "topk_n3072_k128")))
for k_ in (32, 128):
    t8r += trow(f"block 4's feed-forward neurons (1,536 numbers), TopK k = {k_}, 6,144 latents", kcells(sk("mlp", f"topk_n6144_k{k_}")))
P["t8_rows"] = t8r
ptown = [kk(k_)["town"]["match"] for k_ in pro]
P["probe_town_lo"], P["probe_town_hi"] = str(min(ptown)), str(max(ptown)) + " of the 48"
D["known"] = {k_: v["summary"] for k_, v in K.items() if not k_.startswith("_")}
W0 = K[f"main_{TK}_s0_st7539.pt"]["wade"]
D["f0"] = dict(vec=W0["vec"])
P["wade_n"] = str(len(W0["latents"]))
P["wade_top"] = ", ".join(f"latent {j} at {q(v)}" for j, v, _ in W0["latents"][:3])
P["wade_err"] = pc(W0["err_share"], 0)
def lab_(l):
    m = re.match(r"(\w+) (.+) \(P ([\d.]+), R ([\d.]+)\)", l); assert m, l
    return f"{m.group(2) if m.group(1) != 'any' else 'any ' + m.group(2)} (precision {float(m.group(3)):.2f}, recall {float(m.group(4)):.2f})"
D["f8"] = dict(latents=[[j, v, [lab_(x) for x in l]] for j, v, l in W0["latents"]], summary={k_: K[k_]["summary"] for k_ in pro + pro0 + mk(TK) + mk(TK, w=True) + mk(TK, st=0)})

# section 7 text
mn, rn8, ra8, tn12 = DD[dead_rows[0][0]], DD[dead_rows[6][0]], DD[dead_rows[7][0]], DD[dead_rows[3][0]]
assert mn["dead_10M"] == 0 and tn12["dead_10M"] == 0 and rn8["dead_10M"] > 0.5 * rn8["n"] and ra8["dead_10M"] == 0
rn8s = [DE2s[s_]["topk_n12288_k8_noaux_rinit"]["dead_10M"] for s_ in range(3)]; ra8s = [DE2s[s_]["topk_n12288_k8_rinit"]["dead_10M"] for s_ in range(3)]
tied = [DEs[s_][t]["dead_10M"] for s_ in range(3) for t in DEs[s_]] + [M[(False, s_, 7539)][TK]["dead_10M"] for s_ in range(3)] + [sz("topk", 12288, s_)["dead_10M"] for s_ in range(3)]
assert max(tied) == 0 and min(rn8s) > 0.5 * 12288 and max(ra8s) == 0, (tied, rn8s, ra8s)
rn8f = [DE2s[s_]["topk_n12288_k8_noaux_rinit"]["fve"] for s_ in range(3)]; ra8f = [DE2s[s_]["topk_n12288_k8_rinit"]["fve"] for s_ in range(3)]
v7 = VHEAD + vrow("dead latents, random start, k = 8, 12,288 latents: no AuxK against AuxK", rn8s, ra8s, True, f=lambda x: f"{x:,}")
v7 += vrow("variance explained, same runs: AuxK against no AuxK", ra8f, rn8f, True) + "</table></div>"
P["v_s7"] = "<p>Lesson 1's rule in its paired form (the same three seeds of magpie, two runs each).</p>" + v7
P["dead_story"] = (f'None of its {mn["n"]:,} latents died. To see latents die we also trained with a random encoder at the start (rows independent of the directions) and '
                   f'fewer latents per input: with 12,288 latents, k = 8 and no AuxK, {rn8["dead_10M"]:,} ({pc(rn8["dead_10M"] / rn8["n"], 0)}) were dead by the end (the figure\'s other views; seed 0).')
P["dead_read"] = (f'With the random start and k = 8, AuxK also improves the rebuild, from {rng(rn8f, 3)} to {rng(ra8f, 3)} of the variance explained (seeds 0, 1, 2). The table is seed 0. '
                  f'"Never fired on evaluation" counts latents silent on only {num(400 * 255)} tokens: a latent alive in training can be too rare to fire there '
                  f'({ra8["dead_eval"]:,} of the AuxK run\'s), so the 10-million count is the one that defines dead.')
P["dead_short"] = (f'In all three seeds, with the encoder started equal to the decoder, no latent died, with or without AuxK, at 3,072 or 12,288 latents: on magpie\'s 384 numbers that start was enough. '
                   f'With a random start, AuxK mattered: {irng([round(x) for x in rn8s])} dead without it ({pr([x / 12288 for x in rn8s])}), 0 with it (the aside has every run).')
P["dead_sum"] = (f'3 seeds: none with the encoder started as the decoder; random start, k = 8, 12,288 latents: {pr([x / 12288 for x in rn8s])} dead without AuxK, '
                 f'0 with it')
# section 8 text
def fam(keys, f, what="match"): return [kk(k_)[f][what] for k_ in keys]
tkn, tkw, tku, l1n, l1w = mk(TK), mk(TK, w=True), mk(TK, st=0), mk(L1), mk(L1, w=True); tuw = mk(TK, st=0, w=True)
for ks in (tkn, tkw, tku, l1n, l1w):
    for f in ("town", "country", "any", "piece"): assert fam(ks, f) == [0, 0, 0], (ks, f)
ptown0 = fam(pro0, "town"); pc_ = fam(pro, "country"); pc0 = fam(pro0, "country")
def med(keys): return [kk(k_)["town"]["medF1"] for k_ in keys]
P["ka_read1"] = (f'No autoencoder on the residual stream at 3,072 latents has a latent for a single town, a single country, "any town", "any country" '
                 f'or even a shared last piece: 0 in every seed, both mixes, L1 and TopK. The probe on the same vectors reaches the bar for '
                 f'{irng(ptown)} of the 48 towns and {irng(pc_)} of the 8 countries; on untrained magpie for {irng(ptown0)} towns and {irng(pc0)} countries '
                 f'(a name is written in the sentence, and one distinctive piece is enough to tell a town or country apart, so even random vectors carry it). For those towns the information is in the vectors and the dictionary did not give it a latent. '
                 f'For the other {48 - max(ptown)} to {48 - min(ptown)}, no single direction reads the town at the 0.8 bar at this site; whether magpie holds them here in some other form, we cannot tell.')
def fm(keys, f="town"): return [kk(k_)[f]["match"] for k_ in keys]
s384, s12, w12 = sk("size", "topk_n384_k32"), sk("size", "topk_n12288_k32"), sk("size_w30", "topk_n12288_k32")
mlpk = {k_: sk("mlp", f"topk_n6144_k{k_}") for k_ in (16, 32, 64, 128)}; r128 = sk("sparsity", "topk_n3072_k128")
assert all(fm(s12)[i] >= fm(tkn)[i] for i in range(3)) and max(fm(r128)) == 0
mseries = "; ".join(f"seed {s_}: " + ", ".join(str(kk(mlpk[k_][s_])["town"]["match"]) for k_ in (16, 32, 64, 128)) for s_ in range(3))
def nt(v, one, many): r = irng(v); return f"{r} {one if r == '1' else many}"
P["ka_read2"] = (f'Three things move the score, in all three seeds (the aside has each): a larger dictionary (at 12,288 latents {nt(fm(s12), "town", "towns")} and {nt(fm(s12, "country"), "country", "countries")} pass), '
                 f'facts in the training mix (the best latents score higher in every seed, though half of that rise shows on untrained magpie too; with both, {nt(fm(w12), "town", "towns")} pass), '
                 f'and a different site. That last one is a separate autoencoder, on block 4\'s 1,536 feed-forward values with 6,144 latents (the residual stream\'s has 3,072): with k = 128 it gives {nt(fm(mlpk[128]), "town", "towns")} a latent, where the residual stream at k = 128 gives {irng(fm(r128))}, but the count swings too much between seeds for lesson 1\'s rule. '
                 f'The counts move between trainings too: three trainings of the same autoencoder on seed 0 put {P["retrain_noise"]} of the town answers right, so only results repeated over seeds are read as verdicts.')
P["ka_read3"] = (f'<p>Size: the median F1 of the best latent for a town (TopK, k = 32) goes from {rng(med(s384), 3)} at 384 latents to {rng(med(s12), 3)} at 12,288. '
                 f'Mix: at 3,072 latents it is {rng(med(tkw), 3)} on the fact-heavy mix against {rng(med(tkn), 3)} on the natural one; on untrained magpie {rng(med(tuw), 3)} against {rng(med(tku), 3)}. '
                 f'Size and mix together: {nt(fm(w12), "town", "towns")} and {nt(fm(w12, "country"), "country", "countries")}. '
                 f'Site: the autoencoder rebuilds block 4\'s 1,536 feed-forward values after the nonlinearity, with 6,144 latents. Towns with a latent at k = 16, 32, 64 and 128: {mseries}; '
                 f'at equal k = 32 the site adds {irng([a - b for a, b in zip(fm(mlpk[32]), fm(tkn))])} towns. We have no probe ceiling at that site. '
                 f'The three trainings of the 3,072-latent, k = 32 autoencoder on seed 0 are the main run, the size sweep\'s and one without AuxK (which had no dead latents to act on).</p>')
P["ka_sum"] = (f'residual stream, 3,072 latents: 0 towns, 0 countries in every seed and setting, where a probe finds {irng(ptown)} towns; '
               f'closer with a larger dictionary ({nt(fm(s12), "town", "towns")} at 12,288), facts in the training mix, and at block 4\'s neurons with a large k ({irng(fm(mlpk[128]))} towns at k = 128)')
lab = [(i, j, v, l) for i, (j, v, l) in enumerate(W0["latents"]) if l]
assert len(lab) == 1 and lab[0][3][0].startswith("any town"), lab
i_, j_, v_, l_ = lab[0]; cz = [c for c in K[f"main_{TK}_s0_st7539.pt"]["concepts"] if c["family"] == "any" and c["name"] == "town"][0]
assert cz["latent"] == j_
WA = {j: v for j, v, _ in W0["latents"]}
CN = {(c["family"], c["name"]): c for c in K[f"main_{TK}_s0_st7539.pt"]["concepts"]}
FACTS = json.load(open(os.path.expanduser("~/kb_data/interp/world/magpie/facts.json"))) if os.path.exists(os.path.expanduser("~/kb_data/interp/world/magpie/facts.json")) else None
wc = "Zeboa"; assert FACTS is None or FACTS["town_country"]["Wimden"] == wc
cw, cc, cd = CN[("town", "Wimden")], CN[("country", wc)], CN[("piece", "den")]
assert cw["latent"] not in WA and cc["latent"] not in WA and cd["latent"] in WA
P["wade_lab"] = (f'Only one is the best latent for a known concept with F1 above 0.5: latent {j_} (value {q(v_, 3)}), for "any town". It fires on '
                 f'{pc(cz["R"], 0)} of town mentions, but only {pc(cz["P"], 0)} of its tokens are inside a town name, short of the bar. The best latent for the piece "den" '
                 f'is here too (latent {cd["latent"]}, precision {q(cd["P"])}); those for Wimden and its country, {wc}, are not.')
v8 = VHEAD + vrow("towns with a probe at the bar: trained against untrained magpie", ptown, ptown0, True, f=lambda x: str(x))
v8 += vrow("towns at the bar: probe against TopK (natural mix), trained magpie", ptown, fam(tkn, "town"), True, f=lambda x: str(x))
v8 += vrow("median best-latent F1 for towns, TopK: fact-heavy against natural mix", med(tkw), med(tkn), True)
v8 += vrow("median best-latent F1 for towns, TopK natural mix: trained against untrained magpie", med(tkn), med(tku), True)
v8 += vrow("rise in median town F1 from the fact-heavy mix: trained against untrained magpie", [a - b for a, b in zip(med(tkw), med(tkn))], [a - b for a, b in zip(med(tuw), med(tku))], True)
v8 += vrow("median best-latent F1 for towns, TopK k = 32: 12,288 latents against 3,072", med(s12), med(tkn), True)
v8 += vrow("median best-latent F1 for towns, TopK k = 128: block 4's neurons against the residual stream", med(mlpk[128]), med(r128), True)
v8 += vrow("towns at the bar, TopK k = 128: block 4's neurons against the residual stream", fm(mlpk[128]), fm(r128), False, f=lambda x: str(x)) + "</table></div>"
P["v_s8"] = "<p>Lesson 1's rule in its paired form (the same three seeds of magpie). The last two rows compare two sites with different latent counts (6,144 and 3,072).</p>" + v8
# Advanced tables
def mrow(nm, r, tag=None):
    return trow(nm, [q(r["L0"], 1), q(r["fve"], 3), q(r["ce_sae"] - r["ce_clean"], 3), q(r["loss_recovered"], 3), pc(r["town_acc_by_template_sae"]["8"]), f'{r["dead_10M"]:,}', f'{r["dead_eval"]:,}'])
sw = ""
for s_ in range(3):
    for tag in sorted(SZs[s_], key=lambda t: (t.split("_")[0], int(t.split("_n")[1].split("_")[0]))): sw += mrow(f"seed {s_}, size sweep, {tag}", SZs[s_][tag])
    for tag in sorted(SPs[s_]): sw += mrow(f"seed {s_}, sparsity sweep, {tag}", SPs[s_][tag])
    for tag in sorted(DEs[s_]): sw += mrow(f"seed {s_}, dead, {tag}", DEs[s_][tag])
    for tag in sorted(DE2s[s_]): sw += mrow(f"seed {s_}, dead2, {tag}", DE2s[s_][tag])
P["a1_sweep_rows"] = sw
mr = ""
for w in (False, True):
    for st in (7539, 0):
        for tag in (TK, L1):
            for s_ in range(3):
                r = M[(w, s_, st)][tag]; kn = kk(f"main{'_w30' if w else ''}_{tag}_s{s_}_st{st}.pt")
                mr += trow(f'{"fact-heavy" if w else "natural"}, {"trained" if st else "untrained"}, {tag}, seed {s_}',
                           [q(r["L0"], 1), q(r["fve"], 3), q(r["ce_sae"] - r["ce_clean"], 3), q(r["loss_recovered"], 3), pc(r["town_acc_by_template_sae"]["8"]),
                            f'{kn["town"]["match"]}, {kn["country"]["match"]}, {kn["any"]["match"]}'])
P["a1_main_rows"] = mr
MLs = [res("mlp", s_) for s_ in range(3)]; ML = MLs[0]
P["a2_rows"] = "".join(trow(f"seed {s_}, {tag}", [q(r["L0"], 1), q(r["fve"], 3), q(r["ce_sae"] - r["ce_clean"], 3), q(r["loss_recovered"], 3), pc(r["town_acc_by_template_sae"]["8"]), f'{r["dead_10M"]:,}'])
                       for s_ in range(3) for tag, r in sorted(MLs[s_].items(), key=lambda z: (z[0].split("_")[0], z[1]["L0"])))
m32 = ML["topk_n6144_k32"]; m32s = [MLs[s_]["topk_n6144_k32"] for s_ in range(3)]
P["a2_read"] = (f'Two differences from the residual stream stand out. The loss added is small ({rng([r["ce_sae"] - r["ce_clean"] for r in m32s], 3)} nats at k = 32) though the variance '
                f'explained is lower ({rng([r["fve"] for r in m32s], 3)}, seeds 0, 1, 2): one layer\'s output matters less to the final answer than the whole stream does, so loss recovered, measured against '
                f'zeroing that one output, is lower too ({rng([r["loss_recovered"] for r in m32s], 3)}), a reminder that it depends on what "zero" removes. And the town answers survive the '
                f'rewrite ({pr([r["town_acc_by_template_sae"]["8"] for r in m32s])}), and town latents appear (section 8: {irng(fm(mlpk[128]))} towns at k = 128). One layer: a lead for lesson 11.')

for k_, v in P.items(): assert isinstance(v, str), k_
json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=0, ensure_ascii=False)
with open(os.path.join(PARTS, "22_js_it10_data.js"), "w") as f:
    f.write("// written by src/l10/make_l10_data.py from src/l10/out/*.json; do not edit by hand\n")
    f.write("window.IT10D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print("keys", len(P))
