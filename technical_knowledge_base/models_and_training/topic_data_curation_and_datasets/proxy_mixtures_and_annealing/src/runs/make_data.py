"""Lesson 12: the page's numbers from the runs. Reads the lesson's work folder (~/kb_data/data/l12: work/sources.json,
work/swarm_mixes.json, work/fit.json, w/runs/*/result.json) and the world's three FineWeb-row runs (~/kb_data/data/world/runs/
fineweb_s0..s2, a loader contrast only). Writes src/data/l12_data.json (window.PM, for the figures) and src/data/l12_facts.json (the @@key@@ numbers,
sentences and tables of the prose). A result not there yet is written "queued".
usage: python -B make_data.py   (world venv; CPU, seconds)"""
import json, math, os, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data")
L = os.environ.get("L12_ROOT") or os.path.expanduser("~/kb_data/data/l12"); WR = os.path.expanduser("~/kb_data/data/world/runs")
S = ["web", "qa", "edu", "wiki"]
MAIN = ["bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]
CONTRA = ["bpb_wikipedia", "bpb_fineweb_edu"]
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053,
         "bpb_wikipedia": 0.0139, "bpb_fineweb_edu": 0.0102}
CHANCE = {"hellaswag_acc": 0.25, "arc_easy_acc": 0.25, "piqa_acc": 0.5, "sciq_acc": 0.25}
LABEL = {"bpb_c4_domains": "C4", "hellaswag_acc": "HellaSwag", "arc_easy_acc": "ARC-Easy", "piqa_acc": "PIQA", "sciq_acc": "SciQ",
         "bpb_wikipedia": "Wikipedia", "bpb_fineweb_edu": "FineWeb-Edu"}
Q = "queued"
F = {}; D = {}
fmt = lambda x: f"{x:,}"
def load(p):
    return json.load(open(p)) if os.path.exists(p) else None
def mn(x, d=3, plus=True):
    t = f"{x:+.{d}f}" if plus else f"{x:.{d}f}"
    return t.replace("-", "&minus;")
def pct(x, d=1): return f"{100 * x:.{d}f}"
def mixtxt(w, d=0): return ", ".join(f"{s} {pct(w[s], d)}%" for s in S)

# 1. sources
src = json.load(open(os.path.join(L, "work", "sources.json"))); ss = src["sources"]
F["fw_rows"] = fmt(src["fineweb_rows"]); F["total_tok"] = f"{src['total_tokens'] / 1e6:.1f}M"
for s in S:
    F[f"src_{s}_pages"] = fmt(ss[s]["docs"]); F[f"src_{s}_tok"] = f"{ss[s]['tokens'] / 1e6:.1f}M"; F[f"src_{s}_tokx"] = fmt(ss[s]["tokens"]); F[f"nat_{s}"] = pct(ss[s]["natural_share"])
    F[f"nat_{s}_epochs"] = f"{ss[s]['natural_share'] * 159_973_376 / ss[s]['tokens']:.2f}"
    F[f"nat_{s}_read"] = f"{ss[s]['natural_share'] * 159_973_376 / 1e6:.1f}M"
mixes = json.load(open(os.path.join(L, "work", "swarm_mixes.json"))); MX = {m["name"]: m for m in mixes}
for s in ("web", "qa", "edu"): F[f"wo_{s}"] = pct(MX["webonly"]["weights"][s])
D["sources"] = {s: {"docs": ss[s]["docs"], "tokens": ss[s]["tokens"], "natural": ss[s]["natural_share"]} for s in S}
D["mixes"] = mixes

# 2. proxies
PW, PT, SPW, SPT = 2_950_272, (25_000_000 // 32768) * 32768, 60_060_800, 159_973_376   # swarm.py: 762 steps of 32 x 1,024
F["px_weights"] = fmt(PW); F["px_nonemb"] = "853,120"; F["px_tokens"] = fmt(PT)
pf, sf = 6 * PW * PT, 6 * SPW * SPT
F["px_flops"] = f"{pf / 1e14:.2f} &times; 10<sup>14</sup>"; F["flops_ratio"] = f"{sf / pf:.0f}"
F["swarm_flops"] = f"{len(mixes) * pf / 1e16:.2f} &times; 10<sup>16</sup>"; F["swarm_frac"] = f"{len(mixes) * pf / sf:.2f}"
D["flops"] = {"proxy": pf, "swarm": len(mixes) * pf, "sparrow": sf, "n": len(mixes)}
px = {m["name"]: load(os.path.join(L, "w", "runs", "proxy_" + m["name"], "result.json")) for m in mixes}
done = {k: v for k, v in px.items() if v}
if done: assert {v["tokens"] for v in done.values()} == {PT}, "proxy token count differs from swarm.py"
px_best = load(os.path.join(L, "w", "runs", "proxy_best", "result.json"))   # the chosen mix, trained as a proxy too (after fit.py)
D["proxies"] = {k: {"weights": v["weights"], "final": v["final"], "epochs": v["epochs"], "seconds": v["seconds"]} for k, v in done.items()}
for b in ("natural", "equal", "webonly"):
    F[f"px_{b}_c4"] = f"{px[b]['final']['bpb_c4_domains']:.3f}" if px[b] else Q
F["swarm_minutes"] = f"{sum(v['seconds'] for v in done.values()) / 60:.0f}" if len(done) == len(mixes) else Q
dir_ = [m for m in mixes if m["kind"] == "dirichlet"]
mw = max(dir_, key=lambda m: m["weights"]["wiki"])
F["sw_maxwiki_name"] = mw["name"]; F["sw_maxwiki_mix"] = mixtxt(mw["weights"]); F["sw_maxwiki_w"] = pct(mw["weights"]["wiki"], 0)
if len(done) == len(mixes):
    c4 = {k: v["final"]["bpb_c4_domains"] for k, v in done.items()}
    dn = [m["name"] for m in dir_]
    b, w = min(dn, key=c4.get), max(dn, key=c4.get)
    F.update(sw_min_c4=f"{c4[b]:.3f}", sw_best_name=b, sw_best_mix=mixtxt(MX[b]["weights"]), sw_max_c4=f"{c4[w]:.3f}", sw_worst_name=w,
             sw_worst_mix=mixtxt(MX[w]["weights"]), sw_range=f"{c4[w] - c4[b]:.3f}")
    # which weight goes with a better score: Spearman between each source's weight and C4 over the 40 drawn proxies
    rk = lambda a: np.argsort(np.argsort(a))
    y = np.array([c4[n] for n in dn]); rho = {s: float(np.corrcoef(rk(np.array([MX[n]["weights"][s] for n in dn])), rk(y))[0, 1]) for s in S}
    D["weight_rho"] = rho
    top = min(rho, key=rho.get); bot = max(rho, key=rho.get)
    F["sw_pattern"] = ("Over the 40 drawn proxies: " +
                       ", ".join(f"{k} {mn(rho[k], 2)}" for k in S) + f". The clearest link is {bot}: more of it goes with a worse (higher) score; the other three each go, weakly, with a better one."
                       if sum(rho[k] < 0 for k in S) == 3 else ", ".join(f"{k} {mn(rho[k], 2)}" for k in S) + ".")
    for t, k in (("hellaswag_acc", "px_hs"), ("arc_easy_acc", "px_arc"), ("piqa_acc", "px_piqa"), ("sciq_acc", "px_sciq")):
        F[k] = f"{np.mean([v['final'][t] for v in done.values()]):.3f}"
    order = sorted(["natural", "equal", "webonly"], key=c4.get)
    nice = {"natural": "natural shares", "equal": "equal weights", "webonly": "all FineWeb rows"}
    F["base_sentence"] = f"On the proxies, {nice[order[0]]} scores best of the three and {nice[order[2]]} worst."
    lw = dict(px["webonly"]["losses"]); ln = dict(px["natural"]["losses"])
    F["px_wo_lag"] = f"{lw[300] - ln[300]:.2f}"; F["px_wo_lag_end"] = f"{lw[750] - ln[750]:.2f}"
    F["px_wo_gap"] = f"{c4['webonly'] - c4['natural']:.3f}"
    F["base_answer"] = (f"On the proxies, {nice[order[0]]} ({c4[order[0]]:.3f}) beat {nice[order[1]]} ({c4[order[1]]:.3f}) and {nice[order[2]]} "
                        f"({c4[order[2]]:.3f}); the best of the 40 drawn mixes reached {c4[b]:.3f}. Whether any search beats the best baseline "
                        f"at full size is the check after section 4.")
else:
    for k in ("sw_min_c4", "sw_best_name", "sw_best_mix", "sw_max_c4", "sw_worst_name", "sw_worst_mix", "sw_range", "px_hs", "px_arc", "px_piqa", "px_sciq", "px_wo_lag", "px_wo_lag_end", "px_wo_gap"): F[k] = Q
    F["sw_pattern"] = "The proxies are queued."; F["base_sentence"] = ""; F["base_answer"] = "The proxies' runs are queued."

# 3. the fit
fit = load(os.path.join(L, "work", "fit.json"))
if fit:
    D["fit"] = fit
    lm, qm = fit["models"]["linear"], fit["models"]["quadratic"]
    F.update(fit_lin_rmse=f"{lm['cv_rmse']:.4f}", fit_quad_rmse=f"{qm['cv_rmse']:.4f}", fit_lin_rho=f"{lm['cv_spearman']:.2f}", fit_quad_rho=f"{qm['cv_spearman']:.2f}",
             fit_chosen=fit["chosen"], law_rmse=f"{fit['law']['cv_rmse']:.4f}")
    ch = fit["models"][fit["chosen"]]
    for b in ("natural", "equal", "webonly"): F[f"fit_pred_{b}"] = f"{ch['baselines'][b]['pred']:.3f}"
    for s, v in zip(S, lm["coef"]): F[f"lin_b_{s}"] = f"{v:.3f}"
    F["lin_corner"] = S[int(np.argmin(lm["coef"]))]
    for s in S: F[f"best_{s}"] = f"{100 * fit['best_mix'][s]:.0f}"
    F["best_pred"] = f"{fit['best_pred']:.3f}"
    capped = fit["best_mix"] != fit["best_uncapped"]
    F["best_sentence"] = ("The cap changed the answer: without it the fit would pick " + mixtxt(fit["best_uncapped"]) + "." if capped
                          else "The cap did not bind: the fit's lowest point is inside it.")
    for k in ("t_qa", "t_edu", "t_wiki"):
        v = fit["law"]["params"][k]; F["law_" + k] = "0.000 (in effect 0)" if abs(v) < 0.0005 else mn(v, 3); F["law_" + k + "_raw"] = mn(v, 5)
    lp = fit["law"]["params"]; lawf = lambda w: lp["c"] + math.exp(lp["a"] + lp["t_qa"] * w["qa"] + lp["t_edu"] * w["edu"] + lp["t_wiki"] * w["wiki"])
    corners = {s_: lawf({k: float(k == s_) for k in S}) for s_ in S}
    F["law_pick"] = min(corners, key=corners.get)
    F["law_web_qa_gap"] = f"{abs(corners['web'] - corners['qa']):.5f}"; F["law_corner_web"] = f"{corners['web']:.3f}"
    F["lin_b_gap"] = f"{sorted(lm['coef'])[1] - sorted(lm['coef'])[0]:.3f}"; F["lin_b_second"] = S[int(np.argsort(lm["coef"])[1])]
    F["fit_rmse_gap"] = f"{abs(lm['cv_rmse'] - qm['cv_rmse']):.3f}"
    F["fit_wo_miss"] = f"{ch['baselines']['webonly']['proxy'] - ch['baselines']['webonly']['pred']:.3f}"
    F["law_rho"] = f"{fit['law']['cv_spearman']:.2f}"
    F["law_sentence"] = ("With t<sub>web</sub> = 0, a positive t means that moving weight from web to that source raises the predicted C4 bits per byte, "
                         "a negative one that it lowers them.")
else:
    for k in ("fit_lin_rmse", "fit_quad_rmse", "fit_lin_rho", "fit_quad_rho", "fit_chosen", "law_rmse", "fit_pred_natural", "fit_pred_equal",
              "fit_pred_webonly", "lin_b_web", "lin_b_qa", "lin_b_edu", "lin_b_wiki", "lin_corner", "best_web", "best_qa", "best_edu", "best_wiki",
              "best_pred", "law_t_qa", "law_t_edu", "law_t_wiki", "lin_b_gap", "lin_b_second", "fit_rmse_gap", "fit_wo_miss", "law_rho", "law_pick", "law_web_qa_gap", "law_corner_web"): F[k] = Q
    F["best_sentence"] = ""; F["law_sentence"] = ""

F["px_best_c4"] = f"{px_best['final']['bpb_c4_domains']:.3f}" if px_best else Q
D["proxy_best"] = {"weights": px_best["weights"], "final": px_best["final"]} if px_best else None
NM0 = {"best": "chosen mix (100% of the web source)", "natural": "natural shares", "equal": "equal weights", "webonly": "all FineWeb rows", "d31": "d31 (best drawn)"}
# 3b. the proxies' own seed spread (run 2026-12-31 after the outlier: 5 mixes at seeds 1 and 2, seed 0 = the swarm's proxy)
SEEDMIX = ["webonly", "natural", "equal", "best", "d31"]
def pxs(n):
    r0 = px_best if n == "best" else px.get(n)
    rr = [r0] + [load(os.path.join(L, "w", "runs", f"proxy_{n}_s{k}", "result.json")) for k in (1, 2)]
    return [r["final"]["bpb_c4_domains"] for r in rr if r]
PXS = {n: pxs(n) for n in SEEDMIX}
if all(len(v) == 3 for v in PXS.values()):
    ss_ = sum(float(np.var(v, ddof=1)) * 2 for v in PXS.values()); dfp = 2 * len(SEEDMIX)
    psd = math.sqrt(ss_ / dfp); D["proxy_seeds"] = {"c4": PXS, "pooled_sd": psd, "df": dfp}
    from scipy.stats import chi2
    top = math.sqrt(dfp / chi2.ppf(0.025, dfp))
    F["pxs_sd"] = f"{psd:.3f}"; F["pxs_df"] = str(dfp); F["pxs_top"] = f"{top:.2f}"
    F["pxs_list"] = "; ".join(f"{NM0[n]} " + ", ".join(f"{v:.3f}" for v in PXS[n]) for n in SEEDMIX)
    sw = np.array([c4[n] for n in dn]); F["pxs_share"] = f"{100 * psd ** 2 / float(np.var(sw, ddof=1)):.0f}"
    F["pxs_rmse_ratio"] = f"{psd / fit['models'][fit['chosen']]['cv_rmse']:.2f}" if fit else Q
    def pg(a_, b_):
        d = float(np.mean(PXS[b_]) - np.mean(PXS[a_])); k = d / psd
        w = "cannot tell" if abs(k) < 3 else (("better" if d < 0 else "worse") + (", marginal" if abs(k) / top < 3 else ""))
        return f"{mn(d, 3)} ({mn(k, 1)} spreads: {w})"
    F["pxs_wo_nat"] = pg("natural", "webonly"); F["pxs_best_nat"] = pg("natural", "best"); F["pxs_d31_nat"] = pg("natural", "d31"); F["pxs_eq_nat"] = pg("natural", "equal")
    F["pxs_wo_mean"] = f"{np.mean(PXS['webonly']):.3f}"; F["pxs_wo_s0_dev"] = f"{(PXS['webonly'][0] - np.mean(PXS['webonly'][1:])) / psd:.1f}"
    dev = [(n, k, v - float(np.median(PXS[n]))) for n in SEEDMIX for k, v in enumerate(PXS[n])]
    lag = [x for x in dev if x[2] > 0.04]
    F["pxs_lag"] = (f"{len(lag)} of {3 * len(SEEDMIX)} proxies ended {min(x[2] for x in lag):.2f} to {max(x[2] for x in lag):.2f} above the median of their mix's three; "
                    f"the others were within {max(abs(x[2]) for x in dev if x[2] <= 0.04):.3f} of it.")
    swv = float(np.var(sw, ddof=1))
    def pool(groups):
        ss2 = sum(float(np.var(g, ddof=1)) * (len(g) - 1) for g in groups if len(g) > 1); d2 = sum(len(g) - 1 for g in groups if len(g) > 1)
        return math.sqrt(ss2 / d2), d2
    s12, d12 = pool([PXS[n][1:] for n in SEEDMIX]); sun, dun = pool([PXS[n] for n in ("natural", "equal")])
    worst = sorted(dev, key=lambda x: -x[2])[:2]
    sw2, dw2 = pool([[v for k, v in enumerate(PXS[n]) if (n, k) not in {(w[0], w[1]) for w in worst}] for n in SEEDMIX])
    sx, _ = pool([PXS[n][1:] if n == "webonly" else PXS[n] for n in SEEDMIX])
    F["pxs_wo_s0_dev_x"] = f"{(PXS['webonly'][0] - np.mean(PXS['webonly'][1:])) / sx:.1f}"
    F.update(pxs_s12=f"{s12:.3f}", pxs_s12_share=f"{100 * s12 ** 2 / swv:.0f}", pxs_un=f"{sun:.3f}", pxs_un_share=f"{100 * sun ** 2 / swv:.0f}",
             pxs_no2=f"{sw2:.3f}", pxs_worst=" and ".join(f"{NM0[w[0]]} seed {w[1]} ({PXS[w[0]][w[1]]:.3f})" for w in worst),
             pxs_best_list=", ".join(f"{v:.3f}" for v in PXS["best"]), pxs_best_mean=f"{np.mean(PXS['best']):.3f}",
             pxs_range_pct=f"{100 * psd / (max(sw) - min(sw)):.0f}")
    for n in SEEDMIX: F[f"pxs_mean_{n}"] = f"{np.mean(PXS[n]):.3f}"
    for n in SEEDMIX:
        for k in range(3): F[f"pxs_v_{n}_{k}"] = f"{PXS[n][k]:.3f}"
    F["pxs_wo_later_mean"] = f"{np.mean(PXS['webonly'][1:]):.3f}"; F["pxs_wo_s0_diff"] = f"{PXS['webonly'][0] - np.mean(PXS['webonly'][1:]):.3f}"; F["pxs_sx"] = f"{sx:.3f}"
    F["pxs_wo_nat_mean_gap"] = f"{np.mean(PXS['webonly']) - np.mean(PXS['natural']):.3f}"
    bm = {n: float(np.mean(PXS[n])) for n in ("natural", "equal", "webonly")}
    F["pxs_base_max"] = f"{(max(bm.values()) - min(bm.values())) / psd:.1f}"
    lo_, hi_ = s12 ** 2 * d12 / chi2.ppf(0.975, d12), s12 ** 2 * d12 / chi2.ppf(0.025, d12)
    F["pxs_s12_lo"] = f"{100 * lo_ / swv:.0f}"; F["pxs_s12_hi"] = f"{100 * hi_ / swv:.0f}"; F["pxs_s12_df"] = str(d12)
    F["sw_sd"] = f"{math.sqrt(swv):.3f}"; F["sw_var"] = f"{swv:.4f}"; F["pxs_var"] = f"{psd ** 2:.4f}"; F["pxs_s12_var"] = f"{s12 ** 2:.4f}"
    F["pxs_wo_later"] = " and ".join(f"{v:.3f}" for v in PXS["webonly"][1:])
    F["pxs_wo_list"] = ", ".join(f"{v:.3f}" for v in PXS["webonly"])
    F["pxs_order"] = ", ".join(f"{NM0[n]} {np.mean(PXS[n]):.3f}" for n in sorted(SEEDMIX, key=lambda n: np.mean(PXS[n])))
else:
    for k in ("pxs_mean_webonly", "pxs_mean_natural", "pxs_mean_equal", "pxs_mean_best", "pxs_mean_d31", "pxs_base_max", "pxs_s12_lo", "pxs_s12_hi", "pxs_s12_df", "sw_sd", "sw_var", "pxs_var", "pxs_s12_var", "pxs_wo_later", "pxs_wo_s0_dev_x", "pxs_s12", "pxs_s12_share", "pxs_un", "pxs_un_share", "pxs_no2", "pxs_worst", "pxs_best_list", "pxs_best_mean", "pxs_range_pct", "pxs_eq_nat", "pxs_lag", "pxs_wo_list", "pxs_sd", "pxs_df", "pxs_top", "pxs_list", "pxs_share", "pxs_rmse_ratio", "pxs_wo_nat", "pxs_best_nat", "pxs_d31_nat", "pxs_wo_mean", "pxs_wo_s0_dev", "pxs_order"): F[k] = Q

# 4. sparrow on the four mixes, all through train_mix.py (one loader); the world's FineWeb-row runs (its own loader) kept as a contrast
WORLD_FW = [r for r in (load(os.path.join(WR, f"fineweb_s{k}", "result.json")) for k in range(3)) if r]
D["world_fineweb"] = [{"seed": r["seed"], "final": r["final"]} for r in WORLD_FW]
def runs(name):
    rr = [load(os.path.join(L, "w", "runs", f"mix_{name}_s{k}", "result.json")) for k in range(2)]
    return [r for r in rr if r]
SP = {n: runs(n) for n in ("best", "natural", "equal", "webonly")}
D["sparrow"] = {n: [{"seed": r["seed"], "final": r["final"], "evals": r["evals"]} for r in rr] for n, rr in SP.items()}
mixw = {"best": fit["best_mix"] if fit else None, "natural": MX["natural"]["weights"], "equal": MX["equal"]["weights"], "webonly": MX["webonly"]["weights"]}
D["sparrow_mix"] = mixw
D["sparrow_epochs"] = {n: ({s: mixw[n][s] * SPT / ss[s]["tokens"] for s in S} if mixw[n] else None) for n in mixw}


def verdict(a, b, m):
    """a, b: lists of finals. Gap b - a in spreads (pooled, floor)."""
    va, vb = np.array([r[m] for r in a]), np.array([r[m] for r in b])
    dfa, dfb = len(va) - 1, len(vb) - 1
    ss_ = (va.var(ddof=1) * dfa if dfa > 0 else 0) + (vb.var(ddof=1) * dfb if dfb > 0 else 0)
    sp = math.sqrt(ss_ / (dfa + dfb)) if dfa + dfb > 0 else 0.0
    use = max(sp, FLOOR[m]); d = float(vb.mean() - va.mean())
    own = sp > FLOOR[m]; df = dfa + dfb
    return d, use, d / use, own, df
# The course's verdict rule (decisions.md): a gap between seed means is judged against the pooled per-run spread, raised to the
# course floor if smaller; under 3 spreads: cannot tell. "Marginal" (lead ruling 2026-12-31): a verdict of 3 or more spreads that would
# fall under 3 if its spread were at the top of the spread's 95% range (chi-square, df = the pool's degrees of freedom: 31.9 times the
# estimate at 1 df, 6.3 at 2, 3.7 at 3). Only for a spread the seeds measured; a measure judged on the course floor gets no band.
# (A difference of two independent gaps would take sqrt(2) times the spread; this lesson judges no such difference.)
TOP95 = {1: 31.91, 2: 6.28, 3: 3.73}
def vword(d, g, own, df, lower_better=True):
    if abs(g) < 3: return "cannot tell"
    w = "better" if ((d < 0) == lower_better) else "worse"
    return w + (", marginal" if own and df in TOP95 and abs(g) / TOP95[df] < 3 else "")
BN_ = {"natural": "natural shares", "equal": "equal weights", "webonly": "all FineWeb rows"}
NM = {"best": "chosen mix", "natural": "natural shares", "equal": "equal weights", "webonly": "all FineWeb rows"}
def cell(rr, m):
    if not rr: return Q
    v = [r["final"][m] for r in rr]
    return f"{np.mean(v):.3f}"
rows = "".join(f"<tr><td>{NM[n]} <span class=\"mute\">({len(SP[n])} seed{'s' if len(SP[n]) != 1 else ''})</span></td>" + "".join(f"<td class=\"n\">{cell(SP[n], m)}</td>" for m in MAIN) + "</tr>" for n in ("best", "natural", "equal", "webonly"))
F["tbl_chk"] = ('<table class="pm-t"><tr><th>Mix (sparrow, 160M tokens)</th>' + "".join(f"<th class=\"n\">{LABEL[m]}</th>" for m in MAIN) + "</tr>"
                '<tr><td class="mute">measure; chance</td><td class="n mute">bits per byte</td>' + "".join(f"<td class=\"n mute\">accuracy; {CHANCE[m]}</td>" for m in MAIN[1:]) + "</tr>" + rows + "</table>")
if SP["best"] and SP["natural"] and SP["equal"] and SP["webonly"] and px_best:
    C = {}
    for other in ("natural", "equal", "webonly"):
        C[other] = {m: verdict([r["final"] for r in SP[other]], [r["final"] for r in SP["best"]], m) for m in MAIN + CONTRA}
    D["check"] = {o: {m: {"diff": v[0], "spread": v[1], "gap": v[2], "own": v[3], "df": v[4]} for m, v in c.items()} for o, c in C.items()}
    def say(o):
        d, use, g, own, df = C[o]["bpb_c4_domains"]
        word = vword(d, g, own, df)
        return f"against {NM[o]}, {mn(d, 4)} ({mn(g, 1)} spreads of {use:.4f}: {word})"
    def tv(o, m):
        d, use, g, own, df = C[o][m]
        return f"{mn(d, 3)} against {NM[o]} ({mn(g, 1)} spreads of {use:.4f}: {vword(d, g, own, df, m.startswith('bpb'))})"
    told = [(o, m) for o in ("natural", "equal", "webonly") for m in MAIN[1:] if abs(C[o][m][2]) >= 3]
    near = [(o, m) for o in ("natural", "equal", "webonly") for m in MAIN[1:] if 2 <= abs(C[o][m][2]) < 3]
    F["chk_tests"] = ("On the tests, the chosen mix is told apart only " + "; ".join(f"on {LABEL[m]}, {tv(o, m)}" for o, m in told) +
                      f". ARC-Easy looks lower in the table, {tv('natural', 'arc_easy_acc')}: {C['natural']['arc_easy_acc'][1]:.4f} is the two seeds' spread, used as it is larger than the course's floor (0.0041). " +
                      "On the Wikipedia reference set, which it never read, in bits per byte: " + "; ".join(tv(o, "bpb_wikipedia") for o in ("natural", "equal")) + ".")
    F["chk_sentence"] = "On C4, in bits per byte, the chosen mix " + "; ".join(say(o) for o in ("natural", "equal", "webonly")) + ". All the tests' verdicts: Advanced A1."
    # proxies' order against sparrow's order for the four mixes
    sp_mean = {n: np.mean([r["final"]["bpb_c4_domains"] for r in SP[n]]) for n in SP}
    pr = {"natural": px["natural"]["final"]["bpb_c4_domains"], "equal": px["equal"]["final"]["bpb_c4_domains"], "webonly": px["webonly"]["final"]["bpb_c4_domains"],
          "best": px_best["final"]["bpb_c4_domains"]}
    if "proxy_seeds" in D: pr = {n: float(np.mean(PXS[n])) for n in pr}
    o1 = sorted(pr, key=pr.get); o2 = sorted(sp_mean, key=sp_mean.get)
    n_ = len(o1); F["chk_rho"] = mn(1 - 6 * sum((o1.index(k) - o2.index(k)) ** 2 for k in o1) / (n_ * (n_ ** 2 - 1)), 1)
    F["chk_rank"] = (("proxies, means of three seeds: " if "proxy_seeds" in D else "proxies, all four measured: ") + ", ".join(f"{NM[n]} {pr[n]:.3f}" for n in o1) + "; sparrow: " + ", ".join(NM[n] for n in o2) +
                     " (sparrow's order is by means; gaps under 3 spreads do not order anything).")
else:
    F["chk_sentence"] = "The sparrow runs of this check are queued."; F["chk_rank"] = Q; F["chk_tests"] = Q; F["chk_rho"] = Q

# 5. the anneal
AN = [r for r in (load(os.path.join(L, "w", "runs", f"anneal_s{k}", "result.json")) for k in range(2)) if r]
D["anneal"] = AN
BR = ["trunk", "decay_new", "decay_old", "constant_old"]
BN = {"trunk": "trunk at 90%", "decay_new": "decay, new data", "decay_old": "decay, old data (control)", "constant_old": "no decay"}
if AN:
    a0 = AN[0]
    F["ann_tok"] = fmt(a0["decay_steps"] * 32 * 1024)
    F["ann_ep_edu"] = f"{a0['anneal_mix_epochs']['edu']:.2f}"; F["ann_ep_wiki"] = f"{a0['anneal_mix_epochs']['wiki']:.2f}"
    end = lambda b: [r["evals"][b][-1] for r in AN]
    mean = lambda b, m: float(np.mean([e[m] for e in end(b)]))
    for b, k in (("trunk", "trunk"), ("decay_new", "dnew"), ("decay_old", "dold"), ("constant_old", "cold")):
        for m, mk in (("bpb_c4_domains", "c4"), ("bpb_wikipedia", "wiki"), ("bpb_fineweb_edu", "edu")): F[f"a_{k}_{mk}"] = f"{mean(b, m):.3f}"
    def split(a, b, m):
        return verdict(end(a), end(b), m)
    for nm, (a, b) in (("decay", ("constant_old", "decay_old")), ("data", ("decay_old", "decay_new"))):
        for m, mk in (("bpb_c4_domains", "c4"), ("bpb_wikipedia", "wiki"), ("bpb_fineweb_edu", "edu")):
            d, use, g, _, _ = split(a, b, m); F[f"split_{nm}_{mk}"] = mn(d, 4); F[f"split_{nm}_{mk}_sd"] = mn(g, 1)
    def word(nm, mk):
        d, use, g, own, df = split(*{"decay": ("constant_old", "decay_old"), "data": ("decay_old", "decay_new")}[nm], {"c4": "bpb_c4_domains", "wiki": "bpb_wikipedia", "edu": "bpb_fineweb_edu"}[mk])
        return vword(d, g, own, df)
    d, use, g, own, df = split("decay_old", "decay_new", "arc_easy_acc")
    F["ann_arc"] = f"{mn(d, 3)} ({mn(g, 1)} spreads of {use:.4f}: {vword(d, g, own, df, False)})"
    if SP["webonly"]:
        d, use, g, own, df = verdict([r["final"] for r in SP["webonly"]], end("decay_old"), "bpb_c4_domains")
        F["wsd_cos"] = f"{mn(d, 4)}, {abs(g):.2f} spreads of {use:.4f}: {vword(d, g, own, df)}"
    F["ctl_sentence"] = (f"On C4, the course's main measure: the decay's part, {word('decay', 'c4')}; the data's part, {word('data', 'c4')}." +
                         (f" Seeds in this table: {len(AN)}." if len(AN) < 2 else ""))
    F["tbl_ctl"] = ('<table class="pm-t"><tr><th>Ending (mean of 2 seeds)</th>' + "".join(f"<th class=\"n\">{LABEL[m]}</th>" for m in ["bpb_c4_domains"] + CONTRA + MAIN[1:]) + "</tr>"
                    '<tr><td class="mute">measure; chance</td><td class="n mute">bpb, main</td><td class="n mute">bpb, biased</td><td class="n mute">bpb, biased</td>' +
                    "".join(f"<td class=\"n mute\">acc.; {CHANCE[m]}</td>" for m in MAIN[1:]) + "</tr>" +
                    "".join(f"<tr><td>{BN[b]}</td>" + "".join(f"<td class=\"n\">{mean(b, m):.3f}</td>" for m in ["bpb_c4_domains"] + CONTRA + MAIN[1:]) + "</tr>" for b in BR) + "</table>")
else:
    for k in ("ann_tok", "ann_ep_edu", "ann_ep_wiki"): F[k] = Q
    F["ann_tok"] = fmt(488 * 32 * 1024)
    for k in ("trunk", "dnew", "dold", "cold"):
        for mk in ("c4", "wiki", "edu"): F[f"a_{k}_{mk}"] = Q
    for nm in ("decay", "data"):
        for mk in ("c4", "wiki", "edu"): F[f"split_{nm}_{mk}"] = Q; F[f"split_{nm}_{mk}_sd"] = Q
    F["ctl_sentence"] = ""; F["tbl_ctl"] = "<p class=\"mute\">The anneal runs are queued.</p>"

# 6. the summary table: the lesson's results in one place
def m4(rr, m): return f"{np.mean([r['final'][m] for r in rr]):.3f}" if rr else Q
rows = [("proxy, natural shares (25M tokens, mean of 3 seeds)", F.get("pxs_mean_natural", Q)), ("proxy, best of the 40 drawn mixes (d31, seed 0)", F["sw_min_c4"]),
        ("sparrow, chosen mix", m4(SP["best"], "bpb_c4_domains")), ("sparrow, natural shares", m4(SP["natural"], "bpb_c4_domains")),
        ("sparrow, equal weights", m4(SP["equal"], "bpb_c4_domains")), ("sparrow, all FineWeb rows", m4(SP["webonly"], "bpb_c4_domains")),
        ("sparrow anneal, trunk at 90%", F["a_trunk_c4"]), ("sparrow anneal, decay on new data", F["a_dnew_c4"]),
        ("sparrow anneal, decay on old data (control)", F["a_dold_c4"]), ("sparrow anneal, no decay", F["a_cold_c4"])]
F["tbl_sum"] = '<table class="pm-t"><tr><th>Run</th><th class="n">C4 bits per byte</th></tr>' + "".join(f"<tr><td>{a}</td><td class=\"n\">{b}</td></tr>" for a, b in rows) + "</table>"

def m_(rr, m): return float(np.mean([r["final"][m] for r in rr]))
F["world_fw_list"] = ", ".join(f"{r['final']['bpb_c4_domains']:.3f}" for r in WORLD_FW); F["world_fw_mean"] = f"{m_(WORLD_FW, 'bpb_c4_domains'):.3f}"
F["a1_loader"] = (f"The world's three runs on the same FineWeb rows, read by its own loader (one stream of all rows, not three sources), "
                  f"averaged {m_(WORLD_FW, 'bpb_c4_domains'):.3f} on C4" + (f"; all FineWeb rows through this lesson's loader: {m_(SP['webonly'], 'bpb_c4_domains'):.3f}." if SP["webonly"] else "; all FineWeb rows through this lesson's loader is queued."))
# 7. Advanced A1: every run, every measure
ALL = MAIN[:1] + CONTRA + MAIN[1:]
def hdr(first, extra=()):
    return ("<tr><th>" + first + "</th>" + "".join(f"<th class=\"n\">{e}</th>" for e in extra) + "".join(f"<th class=\"n\">{LABEL[m]}</th>" for m in ALL) + "</tr>"
            "<tr><td class=\"mute\">measure; chance</td>" + "".join("<td></td>" for _ in extra) + "<td class=\"n mute\">bpb, main</td><td class=\"n mute\">bpb, contrast</td><td class=\"n mute\">bpb, contrast</td>" +
            "".join(f"<td class=\"n mute\">acc.; {CHANCE[m]}</td>" for m in MAIN[1:]) + "</tr>")
def row(first, extra, fin): return f"<tr><td>{first}</td>" + "".join(f"<td class=\"n\">{e}</td>" for e in extra) + "".join(f"<td class=\"n\">{fin[m]:.3f}</td>" for m in ALL) + "</tr>"
if done:
    order = sorted(done, key=lambda k: done[k]["final"]["bpb_c4_domains"])
    F["tbl_a1_px"] = ('<table class="pm-t">' + hdr("Proxy (best first)", ["web", "qa", "edu", "wiki", "passes"]) +
                      "".join(row(k if MX[k]["kind"] == "dirichlet" else f"<b>{BN_[k]}</b>", [f"{done[k]['weights'][s]:.2f}" for s in S] + [f"{max(done[k]['epochs'].values()):.2f}"], done[k]["final"]) for k in order) + "</table>")
else: F["tbl_a1_px"] = '<p class="mute">The proxies are queued.</p>'
if fit:
    cols = ["web", "qa", "edu", "wiki"] + [f"{S[i]}&times;{S[j]}" for i in range(4) for j in range(i + 1, 4)]
    def frow(nm, c): return f"<tr><td>{nm}</td>" + "".join(f"<td class=\"n\">{mn(v)}</td>" for v in c) + "".join("<td></td>" for _ in range(10 - len(c))) + "</tr>"
    F["tbl_a1_fit"] = ('<table class="pm-t"><tr><th>Form</th>' + "".join(f"<th class=\"n\">{c}</th>" for c in cols) + "</tr>" +
                       frow("linear", fit["models"]["linear"]["coef"]) + frow("quadratic", fit["models"]["quadratic"]["coef"]) + "</table>"
                       f"<p class=\"small mute\">Data mixing law: c = {fit['law']['params']['c']:.3f}, a = {mn(fit['law']['params']['a'])}, t<sub>qa</sub> = {mn(fit['law']['params']['t_qa'])}, "
                       f"t<sub>edu</sub> = {mn(fit['law']['params']['t_edu'])}, t<sub>wiki</sub> = {mn(fit['law']['params']['t_wiki'])}. Errors on unseen proxies (5-fold): linear {lm['cv_rmse']:.4f}, quadratic {qm['cv_rmse']:.4f}, "
                       f"law {fit['law']['cv_rmse']:.4f} bits per byte. Best drawn proxy: {fit['best_proxy']['name']} ({mixtxt(fit['best_proxy']['weights'])}), {fit['best_proxy']['bpb']:.3f}.</p>")
else: F["tbl_a1_fit"] = '<p class="mute">The fits are queued.</p>'
if "check" in D:
    def g(o, m):
        c = D["check"][o][m]; d, use, gg = c["diff"], c["spread"], c["gap"]
        w = vword(d, gg, c["own"], c["df"], m.startswith("bpb"))
        return f"{mn(d, 4)}<br><span class=\"mute\">{mn(gg, 1)} of {use:.4f}: {w}</span>"
    F["tbl_a1_chk"] = ('<table class="pm-t"><tr><th>Chosen mix against</th>' + "".join(f"<th class=\"n\">{LABEL[m]}</th>" for m in ALL) + "</tr>" +
                       "".join(f"<tr><td>{NM[o]}</td>" + "".join(f"<td class=\"n\">{g(o, m)}</td>" for m in ALL) + "</tr>" for o in ("natural", "equal", "webonly")) + "</table>")
    F["tbl_a1_chk"] += '<table class="pm-t" style="margin-top:10px">' + hdr("Run (sparrow, 160M tokens)") + "".join(row(f"{NM[n]}, seed {r['seed']}", [], r["final"]) for n in SP for r in SP[n]) + "</table>"
else: F["tbl_a1_chk"] = '<p class="mute">The sparrow runs are queued.</p>'
F["a1_epochs"] = "; ".join(f"{NM[n]}: " + ", ".join(f"{s} {D['sparrow_epochs'][n][s]:.2f}" for s in S) for n in D["sparrow_epochs"] if D["sparrow_epochs"][n]) + "."
if AN:
    F["a1_ann_mix"] = mixtxt(AN[0]["anneal_mix"]) + " (passes in 488 steps: " + ", ".join(f"{s} {AN[0]['anneal_mix_epochs'][s]:.2f}" for s in S) + ")"
    F["tbl_a1_ann"] = ('<table class="pm-t">' + hdr("Ending, seed") + "".join(row(f"{BN[b]}, seed {r['seed']}", [], r["evals"][b][-1]) for b in BR for r in AN) + "</table>"
                       '<table class="pm-t" style="margin-top:10px"><tr><th>Difference (means; spreads pooled, floor)</th>' + "".join(f"<th class=\"n\">{LABEL[m]}</th>" for m in ALL) + "</tr>" +
                       "".join(f"<tr><td>{lab}</td>" + "".join((lambda d: f"<td class=\"n\">{mn(d[0], 4)}<br><span class=\"mute\">{mn(d[2], 1)} of {d[1]:.4f}: {vword(d[0], d[2], d[3], d[4], m.startswith('bpb'))}</span></td>")(verdict(end(a), end(b), m)) for m in ALL) + "</tr>"
                               for lab, a, b in (("decay alone: decay, old data minus no decay", "constant_old", "decay_old"), ("new data: decay, new minus decay, old", "decay_old", "decay_new"),
                                                 ("total: decay, new minus no decay", "constant_old", "decay_new"))) + "</table>")
else:
    F["a1_ann_mix"] = "web 23.7%, qa 3.4%, edu 42.9%, wiki 30.0% (the plan)"; F["tbl_a1_ann"] = '<p class="mute">The anneal runs are queued.</p>'

os.makedirs(DATA, exist_ok=True)
json.dump(D, open(os.path.join(DATA, "l12_data.json"), "w"), separators=(",", ":"))
json.dump(F, open(os.path.join(DATA, "l12_facts.json"), "w"), indent=0, ensure_ascii=False)
print(len(F), "facts;", len(done), "of", len(mixes), "proxies;", {n: len(v) for n, v in SP.items()}, "sparrow runs;", len(AN), "anneal runs; fit", bool(fit))
