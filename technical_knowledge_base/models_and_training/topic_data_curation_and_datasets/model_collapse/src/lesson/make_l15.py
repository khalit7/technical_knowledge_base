"""Write data/facts.json (every @@key@@ in the prose) and parts/26_js_mc_data.js (window.MC, the Reading tab's figures)
from the recorded outputs: data/gauss.json (toys/gauss.py), toys/collapse_categorical.py (rerun here for one seed's model),
data/collapse_ref.json, data/rare.json, data/runs.json (runs/collect.py), data/old_facts.json (old/copy_old.py),
data/times.json (reading minutes, from html_utils/audit_pages.mjs). A run fact not recorded yet is written PENDING(key)."""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP
from math import erfc, sqrt
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SRC, "toys")); import collapse_categorical as C
J = lambda f: json.load(open(os.path.join(SRC, "data", f)))
def r(x, d):  # half-up decimal rounding, as text
    q = Decimal(1).scaleb(-d); return str(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))
pct = lambda x, d=1: r(100 * x, d) + "%"
F = {}
F.update(J("old_facts.json"))
# ---- Gaussian toy
G = J("gauss.json"); gr = G["runs"]
F["g_n"] = str(G["params"]["N"]); F["g_chains"] = f'{G["params"]["chains"]:,}'; F["g_G"] = str(G["params"]["G"])
F["g_t2_real"] = pct(G["real_tail2"], 2); F["g_t3_real"] = pct(G["real_tail3"], 2)
for g in (0, 1, 10, 50, 100, 200):
    c = G["chain"][g]; F[f"g_c0_m{g}"] = r(c[0], 3); F[f"g_c0_s{g}"] = r(c[1], 3)
    x = gr["replace"][g]
    F[f"g_sd{g}"] = r(x["sd"][1], 2); F[f"g_t2_{g}"] = pct(x["tail2"][1], 2); F[f"g_t3_{g}"] = pct(x["tail3"][1], 3)
    F[f"g_mean{g}"] = r(x["mean"][1], 3); F[f"g_mlo{g}"] = r(x["mean"][0], 2); F[f"g_mhi{g}"] = r(x["mean"][2], 2)
    F[f"g_below{g}"] = pct(x["below_half"], 0)
    for m in ("unbiased", "accumulate", "subsample"):
        F[f"g_{m}_sd{g}"] = r(gr[m][g]["sd"][1], 2); F[f"g_{m}_below{g}"] = pct(gr[m][g]["below_half"], 0)
    F[f"g_unbiased_hi{g}"] = r(gr["unbiased"][g]["sd"][2], 2)
F["g_t3_sd09"] = pct(erfc(3 / (0.9 * sqrt(2))), 2)
F["g_t3_keep10"] = pct(gr["replace"][10]["tail3"][1] / G["real_tail3"], 0); F["g_sd_keep10"] = pct(gr["replace"][10]["sd"][1], 0)
F["g_ev50"] = r(((G["params"]["N"] - 1) / G["params"]["N"]) ** 51, 3)   # generation k has made k + 1 fits
F["g_rev50"] = r(math.sqrt(((G["params"]["N"] - 1) / G["params"]["N"]) ** 51), 3); F["g_mv50"] = r(gr["replace"][50]["mean_var"], 3); F["g_rmv50"] = r(math.sqrt(gr["replace"][50]["mean_var"]), 2)
# ---- categorical toy (seed 1, replace), the old page's run
V, s, n = 1000, 1.1, 2000
p0 = C.zipf(V, s); rnd = C.mulberry32(1); p = C.norm(C.draw(p0, n, rnd)); ps = [p]
for g in range(1, 31): p = C.norm(C.draw(p, n, rnd)); ps.append(p)
ref = J("collapse_ref.json"); assert [sum(x > 0 for x in q) for q in ps] == [m["alive"] for m in ref["runs"]["replace"]]
alive = [sum(x > 0 for x in q) for q in ps]
for g in (0, 1, 5, 10, 30):
    F[f"c_alive{g}"] = str(alive[g]); F[f"c_top10_{g}"] = pct(sum(ps[g][:10]), 0); F[f"c_tail_{g}"] = pct(sum(ps[g][100:]), 0)
F["c_top10_real"] = pct(sum(p0[:10]), 0); F["c_tail_real"] = pct(sum(p0[100:]), 0)
F["c_p1"] = r(p0[0], 2); F["c_p100"] = r(p0[99], 4); F["c_p500"] = r(p0[499], 5)
F["c_miss100"] = pct((1 - p0[99]) ** n, 0); F["c_miss500"] = pct((1 - p0[499]) ** n, 0); F["c_e500"] = r(n * p0[499], 2); F["c_e100"] = r(n * p0[99], 1)
F["c_exp0"] = str(round(ref["expected_alive_gen0"]))
for m in ("replace", "accumulate", "subsample", "fresh"):
    a = ref["alive_at_G_50_seeds"][m]; F[f"c_{m}_med"] = str(round(a["median"])); F[f"c_{m}_rng"] = f'{a["min"]} to {a["max"]}'
# ---- rare set
R = J("rare.json")
F["rare_n"] = f'{R["n_rare"]:,}'; F["rare_share_real"] = pct(R["real0_rare_share"], 2); F["rare_share_held"] = pct(R["heldout_rare_share"], 2)
F["held_tokens"] = r(R["heldout_tokens"] / 1e6, 1) + "M"
# ---- runs
RU = J("runs.json") if os.path.exists(os.path.join(SRC, "data", "runs.json")) else dict(runs={}, corpora={})
F["budget"] = str(RU.get("budget", 20_000_000) // 1_000_000) + "M"
c0 = RU["corpora"].get("real0", {})
if c0: F["real0_docs"] = f'{c0["docs"]:,}'; F["real0_types"] = f'{c0["types_used"]:,}'
RUNS = ["g0_s0", "g0_s1", "rep_g1", "rep_g1_s1", "rep_g2", "rep_g2_s1", "rep_g3", "rep_g3_s1", "sub_g1", "sub_g1_s1", "sub_g2", "sub_g2_s1",
        "sub_g3", "sub_g3_s1", "acc_g1", "acc_g2", "t07_g1", "t07_g2", "ctl_real40", "ctl_real60"]
for k in RUNS:
    x = RU["runs"].get(k)
    for m, d in (("bpb_c4_domains", 3), ("bpb_heldout", 3), ("rare_mass", 4), ("bits_rare", 2), ("bits_common", 2),
                 ("hellaswag_acc", 3), ("arc_easy_acc", 3), ("piqa_acc", 3), ("sciq_acc", 3), ("bpb_wikipedia", 3), ("bpb_fineweb_edu", 3)):
        key = f"{k}_{m}"
        F[key] = (pct(x[m], 2) if m == "rare_mass" else r(x[m], d)) if x else f"PENDING({key})"
CORP = ["d1", "rep_d2", "rep_d3", "sub_d2", "sub_d3", "acc_d2", "t07_d1", "t07_d2", "d1_s1", "rep_d2_s1", "rep_d3_s1", "sub_d2_s1", "sub_d3_s1"]
for k in CORP:
    x = RU["corpora"].get(k)
    F[f"{k}_rare"] = pct(x["rare_share"], 2) if x else f"PENDING({k}_rare)"
    F[f"{k}_types"] = f'{x["types_used"]:,}' if x else f"PENDING({k}_types)"
    F[f"{k}_len"] = str(round(x["mean_len"])) if x else f"PENDING({k}_len)"
    F[f"{k}_atcap"] = pct(x["at_cap"], 0) if x else f"PENDING({k}_atcap)"
if c0:
    F["real0_rare"] = pct(c0["rare_share"], 2); F["real0_len"] = str(round(c0["mean_len"]))
    F["real0_len_capped"] = str(round(c0["mean_len_capped"])); F["real0_atcap"] = pct(c0["at_cap"], 0)
F["c_alive0_dead10"] = str(1000 - alive[10])
# ---- spreads: the NOISE FLOOR rule per comparison (expert fix list 1, B and C)
# An arm with two chains (seed 0 and an independent seed-1 chain: own samples, own training seed) has a spread
# sd = |a - b| / sqrt 2 for each measure. A comparison's spread pools the arms it compares, sqrt(mean of sd^2), and is
# floored by the course's three-seed spread where one exists (C4 0.0114; held-out FineWeb rows and rare mass have none). Under 3 spreads: "cannot tell". An arm with one chain (accumulate, T = 0.7) gives no
# spread: its verdicts use the other arm's and read "for this chain".
FLOOR = dict(bpb_c4_domains=0.0114, bpb_heldout=0.0114, rare_mass=0.0)   # held-out FineWeb rows borrow C4's floor (lead ruling 2026-12-31, as lesson 14)
def pair(k):
    return ("g0_s0", "g0_s1") if k in ("g0_s0", "g0_s1") else (k.replace("_s1", ""), k.replace("_s1", "") + "_s1")
def arm_sd(k, m):
    a_, b_ = pair(k); x, y = RU["runs"].get(a_), RU["runs"].get(b_)
    return abs(x[m] - y[m]) / math.sqrt(2) if (x and y) else None
for k in ("g0_s0", "rep_g1", "rep_g2", "rep_g3", "sub_g1", "sub_g2", "sub_g3"):
    for m in FLOOR:
        v = arm_sd(k, m); F[f"sd_{k}_{m}"] = (pct(v, 3) if m == "rare_mass" else r(v, 4)) if v is not None else f"PENDING(sd_{k}_{m})"
for m in FLOOR: F[f"floor_{m}"] = str(FLOOR[m])
Q025 = {1: 0.000982, 2: 0.05064}   # chi-squared 2.5% points, 1 and 2 degrees of freedom
def arm_vals(k, m):
    a_, b_ = pair(k); return [RU["runs"][n][m] for n in (a_, b_) if RU["runs"].get(n)]
SNAME = dict(rep_g1="replace gen 1", rep_g2="replace gen 2", rep_g3="replace gen 3", sub_g1="subsample gen 1", sub_g2="subsample gen 2", sub_g3="subsample gen 3")
def sampling_arm(m):
    v = [(arm_sd(k, m), k) for k in SNAME if arm_sd(k, m) is not None]
    return max(v)[1] if v else None
def sampling_spread(m):
    """The largest two-chain spread of any arm whose chains sample their own corpora (replace, accumulate-subsample)."""
    v = [arm_sd(k, m) for k in ("rep_g1", "rep_g2", "rep_g3", "sub_g1", "sub_g2", "sub_g3")]
    v = [x for x in v if x is not None]; return max(v) if v else 0.0
def verdict(a_, b_, m):
    """Course rules (decisions.md, lead rulings 2026-12-31): compare the MEANS of each arm's chains (an arm with one chain:
    its value); spread = max(pooled two-chain spread of the arms that have two chains, the course floor where the measure has
    one); 3 spreads or more tells, under 3 "cannot tell". "Marginal" applies only to measures WITHOUT a course floor: a gap
    that tells but would fall under 3 with the pooled spread at the top of its 95% range (chi-squared, one degree of freedom
    per two-chain arm). Generation 0 against a one-chain arm (accumulate, T = 0.7): generation 0's two chains read the same
    real slice, so their spread has no sampling in it; the largest sampling spread of the replace and subsample arms is used."""
    xa, xb = arm_vals(a_, m), arm_vals(b_, m)
    if not (xa and xb): return None
    sds = [v for v in (arm_sd(a_, m), arm_sd(b_, m)) if v is not None]
    one = len(xa) < 2 or len(xb) < 2
    if not sds and not sampling_spread(m): return None
    pooled = math.sqrt(sum(v * v for v in sds) / len(sds)) if sds else 0.0; w = max(len(sds), 1)
    borrowed = one and sampling_spread(m) > pooled
    if borrowed: pooled = sampling_spread(m)   # a one-chain arm has no spread of its own: borrow the largest sampling spread
    spread = max(FLOOR[m], pooled); kind = "floor" if FLOOR[m] >= pooled and FLOOR[m] > 0 else (f"borrowed from {SNAME[sampling_arm(m)]}" if borrowed else "pooled")
    d_ = sum(xb) / len(xb) - sum(xa) / len(xa); g_ = d_ / spread
    top = pooled * math.sqrt(w / Q025[w])
    marginal = abs(g_) >= 3 and FLOOR[m] == 0 and abs(d_) / top < 3
    show = (lambda v: f"{100 * v:+.2f} points") if m == "rare_mass" else (lambda v: f"{v:+.3f}")
    worse = (d_ > 0) if m != "rare_mass" else (d_ < 0)
    word = "cannot tell" if abs(g_) < 3 else (("lower" if d_ < 0 else "higher") if m == "rare_mass" else ("worse" if worse else "better"))
    return dict(d=d_, g=g_, spread=spread, one=one, marginal=marginal, kind=kind, word=word,
                text=f"{word} ({show(d_)}, {abs(g_):.1f} spreads of {spread * (100 if m == 'rare_mass' else 1):.{3 if m == 'rare_mass' else 4}f}{'; marginal' if marginal else ''})")
CMP = (("g0_s0", "rep_g1"), ("g0_s0", "rep_g2"), ("g0_s0", "rep_g3"), ("g0_s0", "sub_g1"), ("g0_s0", "sub_g2"), ("g0_s0", "sub_g3"),
       ("g0_s0", "acc_g1"), ("g0_s0", "acc_g2"), ("rep_g1", "t07_g1"), ("rep_g2", "t07_g2"), ("sub_g2", "acc_g2"), ("sub_g3", "rep_g3"),
       ("rep_g1", "rep_g2"), ("rep_g2", "rep_g3"), ("sub_g2", "sub_g3"), ("sub_g1", "sub_g2"), ("g0_s0", "t07_g1"), ("g0_s0", "t07_g2"), ("rep_g2", "acc_g2"), ("rep_g1", "sub_g1"))
for a_, b_ in CMP:
    for m, tag in (("bpb_c4_domains", ""), ("bpb_heldout", "_held"), ("rare_mass", "_rare")):
        v = verdict(a_, b_, m); key = f"v{tag}_{a_}_{b_}"
        F[key] = v["text"] if v else f"PENDING({key})"
        if m == "bpb_c4_domains":
            F[f"gap_{a_}_{b_}"] = r(v["g"], 1) if v else f"PENDING(gap_{a_}_{b_})"
            F[f"d_{a_}_{b_}"] = r(v["d"], 3) if v else f"PENDING(d_{a_}_{b_})"
# bits at rare and common positions: change from generation 0 (means of the chains each arm has), with the pooled spread
mean = lambda v: sum(v) / len(v)
for k in ("rep_g1", "rep_g2", "rep_g3", "sub_g3", "acc_g2", "t07_g2"):
    for m, t in (("bits_rare", "br"), ("bits_common", "bc")):
        xa, xb = arm_vals("g0_s0", m), arm_vals(k, m)
        if not (xa and xb): F[f"{t}_{k}"] = F[f"{t}p_{k}"] = F[f"{t}g_{k}"] = f"PENDING({t}_{k})"; continue
        d_ = mean(xb) - mean(xa); F[f"{t}_{k}"] = f"{d_:+.2f}"; F[f"{t}p_{k}"] = f"{100 * d_ / mean(xa):+.1f}%"
        sds = [v for v in (arm_sd("g0_s0", m), arm_sd(k, m)) if v is not None]
        F[f"{t}g_{k}"] = f"{abs(d_) / math.sqrt(sum(v * v for v in sds) / len(sds)):.0f}" if sds else "PENDING"
    F[f"g0_br_mean"] = r(mean(arm_vals("g0_s0", "bits_rare")), 2); F[f"g0_bc_mean"] = r(mean(arm_vals("g0_s0", "bits_common")), 2)
    if arm_vals(k, "bits_rare"): F[f"{k}_br_mean"] = r(mean(arm_vals(k, "bits_rare")), 2); F[f"{k}_bc_mean"] = r(mean(arm_vals(k, "bits_common")), 2)
# a gap of two gaps (course rule: its spread is sqrt 2 times a per-run spread; here the two per-run spreads, relative, combined):
# does the rare-position loss exceed the common-position loss, in relative terms, at replace generation 3?
if arm_vals("rep_g3", "bits_rare") and arm_sd("rep_g3", "bits_rare") is not None:
    g0r, g0c = mean(arm_vals("g0_s0", "bits_rare")), mean(arm_vals("g0_s0", "bits_common"))
    rr = mean(arm_vals("rep_g3", "bits_rare")) / g0r - 1; rc = mean(arm_vals("rep_g3", "bits_common")) / g0c - 1
    pr = math.sqrt((arm_sd("g0_s0", "bits_rare") ** 2 + arm_sd("rep_g3", "bits_rare") ** 2) / 2) / g0r
    pc = math.sqrt((arm_sd("g0_s0", "bits_common") ** 2 + arm_sd("rep_g3", "bits_common") ** 2) / 2) / g0c
    sp = math.sqrt(pr * pr + pc * pc); top = math.sqrt((pr * pr) * 2 / Q025[2] + (pc * pc) * 2 / Q025[2])
    k_ = (rr - rc) / sp; mg = k_ >= 3 and (rr - rc) / top < 3
    VREL = dict(d=rr - rc, g=k_, spread=sp, kind="combined", marginal=mg, word="larger" if k_ >= 3 else "cannot tell")
    F["v_relgap_rep_g3"] = f"{'larger' if k_ >= 3 else 'cannot tell'} ({100 * (rr - rc):+.1f} points, {k_:.0f} spreads of {100 * sp:.2f} points{'; marginal' if mg else ''})"
    F["relgap_rep_g3"] = f"{100 * (rr - rc):.1f}"
    F["ex6_pr"] = f"{100 * pr:.2f}"; F["ex6_pc"] = f"{100 * pc:.2f}"; F["ex6_sp"] = f"{100 * sp:.2f}"; F["ex6_k"] = f"{k_:.1f}"; F["ex6_top"] = f"{100 * top:.2f}"; F["ex6_ktop"] = f"{(rr - rc) / top:.1f}"
for k in ("g0_s0", "g0_s1", "rep_g3", "rep_g3_s1"):
    x = RU["runs"].get(k)
    if x: F[f"{k}_br"] = r(x["bits_rare"], 2); F[f"{k}_bc"] = r(x["bits_common"], 2)
SPREAD = max([FLOOR["bpb_c4_domains"]] + [v for v in (arm_sd(k, "bpb_c4_domains") for k in ("g0_s0", "rep_g3", "sub_g3")) if v is not None])
for m in ("hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"):
    v = [x[m] for k, x in RU["runs"].items() if not k.startswith("ctl_")]   # the controls are reported on their own
    if v: F[f"rng_{m}"] = f"{min(v):.3f} to {max(v):.3f}"
    if RU["runs"].get("ctl_real60"):
        N_ = dict(hellaswag_acc=10042, arc_easy_acc=2376, piqa_acc=1838, sciq_acc=1000)[m]; c_ = 0.5 if m == "piqa_acc" else 0.25
        F[f"ctl60_{m}"] = f'{RU["runs"]["ctl_real60"][m]:.3f}'; F[f"ctl60_z_{m}"] = f'{(RU["runs"]["ctl_real60"][m] - c_) / math.sqrt(c_ * (1 - c_) / N_):.1f}'
def _sd(k): return arm_sd(k, "bpb_c4_domains")
if _sd("g0_s0") is not None and _sd("rep_g1") is not None:
    F["ex_pool"] = r(math.sqrt((_sd("g0_s0") ** 2 + _sd("rep_g1") ** 2) / 2), 4)
if all(arm_vals(k, "bpb_c4_domains") for k in ("sub_g1", "sub_g3", "rep_g1", "rep_g3")):
    m = "bpb_c4_domains"; mv = lambda k: mean(arm_vals(k, m))
    ds, dr = mv("sub_g3") - mv("sub_g1"), mv("rep_g3") - mv("rep_g1")
    p4 = math.sqrt(sum(arm_sd(k, m) ** 2 for k in ("sub_g1", "sub_g3", "rep_g1", "rep_g3")) / 4)
    sp = math.sqrt(2) * max(p4, FLOOR[m]); k_ = (dr - ds) / sp
    F["d_sub13"] = f"{ds:+.3f}"; F["d_rep13"] = f"{dr:+.3f}"
    VGG = dict(d=dr - ds, g=k_, spread=sp, kind="combined", marginal=False, word="larger" if k_ >= 3 else "cannot tell")
    F["v_gg_sub_rep"] = f"{'replace rose more' if k_ >= 3 else 'cannot tell'} ({dr - ds:+.3f}, {k_:.1f} spreads of {sp:.4f})"
for k in ("g0_s0", "rep_g2", "rep_g3", "t07_g2"):
    if arm_vals(k, "rare_mass"): F[f"{k}_rare_mean"] = pct(mean(arm_vals(k, "rare_mass")), 2)
    if arm_vals(k, "bpb_c4_domains"): F[f"{k}_c4_mean"] = r(mean(arm_vals(k, "bpb_c4_domains")), 3)
for k in ("sub_g1", "sub_g3"):
    if RU["runs"].get(k): F[f"{k}_realM"] = f'{RU["runs"][k]["real_tokens"] / 1e6:.1f}M'
for k in ("rep_g2",):
    if arm_vals(k, "rare_mass"): F[f"{k}_rare_mean"] = pct(mean(arm_vals(k, "rare_mass")), 2)
for k in ("g0_s0", "rep_g1", "rep_g2", "rep_g3", "sub_g1", "sub_g2", "sub_g3", "acc_g1", "acc_g2"):
    if arm_vals(k, "bpb_c4_domains"): F[f"m_{k}"] = r(mean(arm_vals(k, "bpb_c4_domains")), 3)   # two-chain mean where two chains ran
F["sd_sampling_c4"] = r(sampling_spread("bpb_c4_domains"), 4); F["sd_sampling_rare"] = f'{100 * sampling_spread("rare_mass"):.3f}'
F["arm_sampling_c4"] = SNAME[sampling_arm("bpb_c4_domains")]; F["arm_sampling_rare"] = SNAME[sampling_arm("rare_mass")]
if arm_sd("rep_g1", "bpb_c4_domains") is not None:
    F["ex2_a"] = r(arm_sd("rep_g1", "bpb_c4_domains"), 4); F["ex2_b"] = r(arm_sd("rep_g2", "bpb_c4_domains"), 4)
    F["ex_g0sd"] = r(arm_sd("g0_s0", "bpb_c4_domains"), 4); F["ex_rep1sd"] = r(arm_sd("rep_g1", "bpb_c4_domains"), 4)
x, y = RU["runs"].get("sub_g2"), RU["runs"].get("sub_g2_s1")
if x and y: F["diff_sub_g2_chains"] = r(abs(x["bpb_c4_domains"] - y["bpb_c4_domains"]), 3)
# control: generation 0 trained on 40M and 60M real tokens (2 and 3 passes), against accumulate at the same token counts
for k in ("ctl_real40", "ctl_real60"):
    x = RU["runs"].get(k)
    for mm in ("bpb_c4_domains", "bpb_heldout"):
        F[f"{k}_{mm}"] = r(x[mm], 3) if x else f"PENDING({k}_{mm})"
for c, a in (("ctl_real40", "acc_g1"), ("ctl_real60", "acc_g2")):
    x, y = RU["runs"].get(c), RU["runs"].get(a)
    if x and y:
        d_ = y["bpb_c4_domains"] - x["bpb_c4_domains"]; sp = max(FLOOR["bpb_c4_domains"], sampling_spread("bpb_c4_domains")); g_ = d_ / sp
        F[f"v_{c}_{a}"] = (f"cannot tell ({d_:+.3f}, {abs(g_):.1f} spreads of {sp:.4f})" if abs(g_) < 3 else
                           f"{'worse' if d_ > 0 else 'better'} ({d_:+.3f}, {abs(g_):.1f} spreads of {sp:.4f})")
    else: F[f"v_{c}_{a}"] = f"PENDING(v_{c}_{a})"
# ---- verdict tables (fix list 4): comparison | gap | spread used | spreads | verdict | in words
def vrow(lbl, v, words, pts=False):
    if not v: return f'<tr><td>{lbl}</td><td colspan=5>PENDING</td></tr>'
    f_ = (lambda x: f"{100 * x:+.2f} pts") if pts == "mass" else ((lambda x: f"{100 * x:+.1f} pts") if pts else (lambda x: f"{x:+.3f}"))
    sp = (f"{100 * v['spread']:.3f} pts" if pts == "mass" else f"{100 * v['spread']:.2f} pts") if pts else f"{v['spread']:.4f}"
    w = v["word"] + ("; marginal" if v["marginal"] else "")
    return (f'<tr><td>{lbl}</td><td class="n">{f_(v["d"])}</td><td class="n">{sp} ({v["kind"]})</td><td class="n">{abs(v["g"]):.1f}</td>'
            f'<td>{w}</td><td>{words(v) if callable(words) else words}</td></tr>\n')
def ww(better, worse, same):
    return lambda v: same if v["word"] == "cannot tell" else (worse if v["word"] in ("worse", "lower", "larger") else better)
V = lambda a_, b_, m="bpb_c4_domains": verdict(a_, b_, m)
F["vt_replace"] = "".join([
    vrow("1. gen 1 against gen 0", V("g0_s0", "rep_g1"), ww("gen 1 better", "gen 1 worse", "no change seen")),
    vrow("2. gen 2 against gen 1", V("rep_g1", "rep_g2"), ww("gen 2 better", "gen 2 worse", "no change seen")),
    vrow("3. gen 3 against gen 2", V("rep_g2", "rep_g3"), ww("gen 3 better", "gen 3 worse", "no change seen")),
    vrow("4. gen 3 against gen 0", V("g0_s0", "rep_g3"), ww("gen 3 better", "gen 3 worse", "no change seen")),
    vrow("5. same, held-out FineWeb", V("g0_s0", "rep_g3", "bpb_heldout"), ww("gen 3 better", "gen 3 worse", "no change seen")),
    vrow("6. rare-position minus other-position rise, gen 3 (relative)", globals().get("VREL"), ww("", "rare positions lose more", "no change seen"), pts=True),
    vrow("7. rare mass, gen 3 against gen 0", V("g0_s0", "rep_g3", "rare_mass"), ww("", "rare mass falls", "rare mass unchanged"), pts="mass")])
F["vt_work"] = "".join([
    vrow("1. subsample gen 1 against gen 0", V("g0_s0", "sub_g1"), ww("gen 1 better", "gen 1 worse", "no change seen")),
    vrow("2. subsample gen 2 against gen 1", V("sub_g1", "sub_g2"), ww("gen 2 better", "gen 2 worse", "no change seen")),
    vrow("3. subsample gen 3 against gen 2", V("sub_g2", "sub_g3"), ww("gen 3 better", "gen 3 worse", "no change seen")),
    vrow("4. rise from gen 1 to 3: replace minus subsample", globals().get("VGG"), ww("", "replace rises more", "no change seen")),
    vrow("5. replace against subsample, gen 3", V("sub_g3", "rep_g3"), ww("replace better", "replace worse", "no change seen")),
    vrow("6. accumulate gen 2 against gen 0", V("g0_s0", "acc_g2"), ww("accumulate better", "accumulate worse", "no change seen")),
    vrow("7. accumulate gen 1 against control, 40M real", V("ctl_real40", "acc_g1"), ww("accumulate better", "accumulate worse", "no change seen")),
    vrow("8. accumulate gen 2 against control, 60M real", V("ctl_real60", "acc_g2"), ww("accumulate better", "accumulate worse", "no change seen")),
    vrow("9. accumulate against replace, gen 2", V("rep_g2", "acc_g2"), ww("accumulate better", "accumulate worse", "no change seen"))])
F["vt_temp"] = "".join([
    vrow("1. T = 0.7 against T = 1, gen 2", V("rep_g2", "t07_g2"), ww("T = 0.7 better", "T = 0.7 worse", "no change seen")),
    vrow("2. same, rare mass", V("rep_g2", "t07_g2", "rare_mass"), ww("", "rare mass falls", "rare mass unchanged"), pts="mass")])
# ---- tables
NAME = dict(g0_s0="generation 0, chain 1", g0_s1="generation 0, chain 2 (seed 1)", acc_g1="accumulate, gen 1", acc_g2="accumulate, gen 2",
            t07_g1="replace at T = 0.7, gen 1", t07_g2="replace at T = 0.7, gen 2",
            ctl_real40="control: real slice, 2 passes (40M)", ctl_real60="control: real slice, 3 passes (60M)")
for w, wn in (("rep", "replace"), ("sub", "accumulate-subsample")):
    for g in (1, 2, 3): NAME[f"{w}_g{g}"] = f"{wn}, gen {g}, chain 1"; NAME[f"{w}_g{g}_s1"] = f"{wn}, gen {g}, chain 2"
rows = rows2 = rows3 = ""
for k in RUNS:
    x = RU["runs"].get(k)
    if not x: continue
    rows += f'<tr><td>{NAME[k]}</td>' + "".join(f'<td class="n">{r(x[m], 3)}</td>' for m in ("bpb_c4_domains", "bpb_heldout", "bpb_wikipedia", "bpb_fineweb_edu")) + \
        f'<td class="n">{pct(x["rare_mass"], 2)}</td><td class="n">{r(x["bits_rare"], 2)}</td><td class="n">{r(x["bits_common"], 2)}</td></tr>\n'
    rows2 += f'<tr><td>{NAME[k]}</td>' + "".join(f'<td class="n">{r(x[m], 3)}</td>' for m in ("hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc")) + '</tr>\n'
    if k in ("g0_s0", "rep_g1", "sub_g1", "sub_g2", "sub_g3", "acc_g1", "acc_g2"):
        rows3 += f'<tr><td>{NAME[k].replace(", chain 1", "")}</td><td class="n">{r(x["real_tokens"] / 1e6, 1)}M</td><td class="n">{pct(x["real_share"], 0)}</td><td class="n">{r(mean(arm_vals(k, "bpb_c4_domains")), 3)}</td></tr>\n'
F["tbl_runs"] = rows or "<tr><td colspan=8>PENDING(runs)</td></tr>"; F["tbl_tests"] = rows2 or "<tr><td colspan=5>PENDING(runs)</td></tr>"
F["tbl_count"] = rows3 or "<tr><td colspan=4>PENDING(runs)</td></tr>"
CN = dict(real0=("the real slice", "people"), d1=("generation 1's training corpus", "generation 0"), rep_d2=("replace, gen 2's corpus", "replace gen 1"),
          rep_d3=("replace, gen 3's corpus", "replace gen 2"), sub_d2=("accumulate-subsample, new in gen 2's pool", "acc.-subsample gen 1"),
          sub_d3=("accumulate-subsample, new in gen 3's pool", "acc.-subsample gen 2"), acc_d2=("accumulate, new in gen 2's pool", "accumulate gen 1"),
          t07_d1=("T = 0.7, gen 1's corpus", "generation 0 at T = 0.7"), t07_d2=("T = 0.7, gen 2's corpus", "T = 0.7 gen 1"),
          d1_s1=("chain 2: generation 1's corpus", "generation 0, chain 2"), rep_d2_s1=("chain 2: replace, gen 2's corpus", "replace gen 1, chain 2"),
          rep_d3_s1=("chain 2: replace, gen 3's corpus", "replace gen 2, chain 2"), sub_d2_s1=("chain 2: acc.-subsample, new in gen 2's pool", "acc.-subsample gen 1, chain 2"),
          sub_d3_s1=("chain 2: acc.-subsample, new in gen 3's pool", "acc.-subsample gen 2, chain 2"))
rows = ""
for k, (nm, by) in CN.items():
    x = RU["corpora"].get(k)
    if x: rows += f'<tr><td>{nm}</td><td>{by}</td><td class="n">{x["docs"]:,}</td><td class="n">{round(x["mean_len"])} ({round(x["mean_len_capped"])})</td><td class="n">{pct(x["at_cap"], 0)}</td><td class="n">{pct(x["rare_share"], 2)}</td><td class="n">{x["types_used"]:,}</td></tr>\n'
F["tbl_corpora"] = rows
# ---- hand-written result sentences (data/results_text.json), their @@keys@@ filled here
TX = J("results_text.json") if os.path.exists(os.path.join(SRC, "data", "results_text.json")) else {}
import re
for k, v in TX.items():
    if k.startswith("_"): continue
    F[k] = re.sub(r"@@([A-Za-z0-9_]+)@@", lambda m: F.get(m.group(1), "@@" + m.group(1) + "@@"), v)
for k in ("txt_replace_result", "txt_replace_examples", "txt_work_result", "txt_work_aside", "txt_noise", "txt_temp_result", "txt_count_result",
          "txt_sum_replace", "txt_sum_work", "txt_sum_temp", "txt_tests", "txt_examples_adv", "ttl_replace", "cap_replace", "cap_temp"):
    F.setdefault(k, f"PENDING({k})")
F["g_c0_dir1"] = "widen it" if G["chain"][1][1] > G["chain"][0][1] else "narrow it a little"
# reading times
T = J("times.json") if os.path.exists(os.path.join(SRC, "data", "times.json")) else {}
for k in ("read_min", "aside_min", "adv_min"): F[k] = str(T.get(k, "PENDING(" + k + ")"))
if os.environ.get("MC_DUMMY"):   # layout check only: pending numbers replaced by a number of typical width
    F = {k: (re.sub(r"PENDING\([A-Za-z0-9_]*\)", "0.000", v) if isinstance(v, str) else v) for k, v in F.items()}
json.dump(F, open(os.path.join(SRC, "data", "facts.json"), "w"), indent=0, sort_keys=True)
MC = dict(gauss=dict(real_t2=G["real_tail2"], real_t3=G["real_tail3"], N=G["params"]["N"],
                     chain0=G["chain"],
                     med={m: dict(sd=[x["sd"][1] for x in gr[m]], t2=[x["tail2"][1] for x in gr[m]], t3=[x["tail3"][1] for x in gr[m]]) for m in gr}),
          cat=dict(p0=[round(x, 7) for x in p0], p10=[round(x, 7) for x in ps[10]], alive=alive, ref50={m: ref["alive_at_G_50_seeds"][m] for m in ref["alive_at_G_50_seeds"]},
                   acc=[m["alive"] for m in ref["runs"]["accumulate"]], sub=[m["alive"] for m in ref["runs"]["subsample"]]),
          rare=dict(real=R["real0_rare_share"], held=R["heldout_rare_share"]),
          runs=RU["runs"], spread=SPREAD, corpora={k: {kk: v for kk, v in x.items() if kk != "examples"} for k, x in RU["corpora"].items()})
open(os.path.join(SRC, "parts", "26_js_mc_data.js"), "w").write(
    "// written by src/lesson/make_l15.py from the recorded outputs (data/*.json); do not edit by hand\nwindow.MC=" + json.dumps(MC, separators=(",", ":")) + ";\n")
pend = [k for k, v in F.items() if str(v).startswith("PENDING")]
print(len(F), "facts,", len(pend), "pending")
