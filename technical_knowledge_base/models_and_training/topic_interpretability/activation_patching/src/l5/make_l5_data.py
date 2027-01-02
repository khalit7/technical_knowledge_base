"""make_l5_data.py: every number of lesson 5's page, from the condensed runs in out/ (l5_condense.py, wired_patch.py,
and_or.py, town_probe.py). Writes parts/22_js_it5_data.js (window.IT5D, the figures) and out/prose.json (@@key@@ in the text).
Ranges are over seeds 0, 1, 2 ("a to b"; one value when all three round the same). Verdicts follow the course's rule
(lesson 1): two groups on the same seeds are compared by their per-seed differences against zero (paired form): the
difference counts when all three have the same sign and lie beyond zero by more than their own spread (largest minus
smallest); against a fixed number the same test on the values themselves. Otherwise "cannot tell"."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
L = lambda n: json.load(open(os.path.join(O, n)))
S = [L(f"l5_s{s}.json") for s in range(3)]; S2 = [L(f"l5_s{s}_draw2.json") for s in range(3)]; U = [L(f"l5_u{s}.json") for s in range(3)]
W = L("wired_patch.json"); TP = [L(f"town_probe_s{s}.json") for s in range(3)]; CP = [L(f"country_probe_s{s}.json") for s in range(3)]
P = {}


def f2(x, d=2):
    """round half up (0.235 -> 0.24), at most d decimals; -0.00 prints as 0.00"""
    from decimal import Decimal, ROUND_HALF_UP
    v = float(Decimal(repr(x + 0.0)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
    return ("%." + str(d) + "f") % (0.0 if abs(v) < 10 ** -d / 2 else v)


def rng(vals, d=2):
    a, b = f2(min(vals), d), f2(max(vals), d)
    return a if a == b else f"{a} to {b}"


def m(s, k, r, c=0): return s["mean"][k][r][c]


def verdict(vals, fixed=0.0):
    """against a fixed number: every value on the same side, beyond it by more than the values' own spread"""
    d = [v - fixed for v in vals]; sp = max(vals) - min(vals)
    ok = (all(x > sp for x in d) or all(x < -sp for x in d))
    return ok, sp


def put(key, vals, d=2): P[key] = rng(vals, d); return vals


# section 1: pairs and the clean / corrupted runs (probability of the whole town)
P["n_pairs"] = "%d, %d and %d" % tuple(s["n_pairs"] for s in S)
put("p_clean", [m(s, "clean_p", 0) for s in S]); put("p_corr", [m(s, "corr_p", 0) for s in S], 3)
pg = S[0]["page"]; P["pg_pc0"] = f2(math.exp(pg["clean"][0])); P["pg_pr0"] = f2(math.exp(pg["corr"][0]), 4)
P["pg_prr0"] = f2(math.exp(pg["corr"][1])); put("pg_pc", [math.exp(s["page"]["clean"][0]) for s in S])
# section 2: denoising, probability
C = S[0]["cols"]; OF = C.index("of"); MID = C.index("middle")
nm3 = put("dn_name3", [m(s, "denoise_name_p", 3) for s in S]); put("dn_name4", [m(s, "denoise_name_p", 4) for s in S]); put("dn_name5", [m(s, "denoise_name_p", 5) for s in S])
put("dn_name1", [m(s, "denoise_name_p", 1) for s in S])
db3 = put("dn_best3", [m(s, "denoise_resid_p_best", 3) for s in S]); put("dn_best1", [m(s, "denoise_resid_p_best", 1) for s in S]); put("dn_best0", [m(s, "denoise_resid_p_best", 0) for s in S])
put("dn_mid3", [m(s, "denoise_resid_p", 3, MID) for s in S])
dof5 = put("dn_of5", [m(s, "denoise_resid_p", 5, OF) for s in S]); put("dn_of6", [m(s, "denoise_resid_p", 6, OF) for s in S]); put("dn_of4", [m(s, "denoise_resid_p", 4, OF) for s in S])
oth = [abs(s["mean"][k][r][c]) for s in S for k in ("denoise_resid_p", "noise_resid_p") for r in range(1, 7) for c in range(C.index("lives"), OF)]
P["other_max"] = f2(max(oth))
P["pg_name3_0"] = f2(S[0]["page"]["denoise_name_p"][3]); put("pg_name3", [s["page"]["denoise_name_p"][3] for s in S])
# section 3: noising (share lost), probability
put("no_name3", [m(s, "noise_name_p", 3) for s in S]); put("no_name5", [m(s, "noise_name_p", 5) for s in S])
nb3 = put("no_best3", [m(s, "noise_resid_p_best", 3) for s in S]); put("no_best0", [m(s, "noise_resid_p_best", 0) for s in S])
put("no_mid3", [m(s, "noise_resid_p", 3, MID) for s in S])
nof5 = put("no_of5", [m(s, "noise_resid_p", 5, OF) for s in S]); put("no_of6", [m(s, "noise_resid_p", 6, OF) for s in S]); put("no_of4", [m(s, "noise_resid_p", 4, OF) for s in S])
dd = [a - b for a, b in zip(nb3, db3)]; ok, sp = verdict(dd); put("vd_piece_d", dd); P["vd_piece_sp"] = f2(sp); P["vd_piece"] = "counts" if ok else "cannot tell"
dd = [a - b for a, b in zip(nof5, dof5)]; ok, sp = verdict(dd); put("vd_of5_d", dd); P["vd_of5_sp"] = f2(sp); P["vd_of5"] = "counts" if ok else "cannot tell"
# rungs (probability, whole name and best piece after block 3, denoising)
for r in ("100", "300", "1000"):
    put(f"rg{r}_name3", [s["rung"][r]["denoise_name_p_b3"] for s in S]); put(f"rg{r}_best3", [s["rung"][r]["denoise_best_p_b3"] for s in S])
    P[f"rg{r}_n"] = ", ".join(str(s["rung"][r]["n"]) for s in S)
P["rg_low_n"] = ", ".join(str(sum(s["rung"].get(r, {"n": 0})["n"] for r in ("1", "10"))) for s in S)
a = [s["rung"]["1000"]["denoise_name_p_b3"] - s["rung"]["100"]["denoise_name_p_b3"] for s in S]; ok, sp = verdict(a)
put("vd_rung_d", a); P["vd_rung_sp"] = f2(sp); P["vd_rung"] = "counts" if ok else "cannot tell"
P["rung_right"] = "; ".join("seed %d: %s" % (i, ", ".join(f"{k}: {v}" for k, v in s["rung_right"].items())) for i, s in enumerate(S))
# untrained control
put("u_gap", [m(u, "clean_ld", 0) - m(u, "corr_ld", 0) for u in U]); put("t_gap", [m(s, "clean_ld", 0) - m(s, "corr_ld", 0) for s in S], 1)
P["u_pmax"] = "under 0.0001" if max(max(m(u, "clean_p", 0), m(u, "corr_p", 0)) for u in U) < 1e-4 else "CHECK"; P["u_n"] = str(U[0]["n_pairs"])
# second pair draw
dif = [abs(m(a_, k, r) - m(b_, k, r)) for a_, b_ in zip(S, S2) for k, r in (("denoise_name_p", 3), ("noise_resid_p_best", 3), ("denoise_resid_p_best", 3))]
# section 5: Gaussian noise (causal tracing), probability
P["gn_nu"] = f2(S[0]["nu"]); P["gn_sd"] = f2(S[0]["nu"] / 3, 3)
put("gn_base", [m(s, "gn_base_p", 0) for s in S], 3)
gb3 = put("gn_best3", [m(s, "gn_resid_p_best", 3) for s in S]); put("gn_mid3", [m(s, "gn_resid_p", 3, MID) for s in S])
gof6 = put("gn_of6", [m(s, "gn_resid_p", 6, OF) for s in S]); put("gn_of5", [m(s, "gn_resid_p", 5, OF) for s in S])
put("gn_attn_of6", [m(s, "gn_attn1_p", 5, OF) for s in S]); put("dn_attn_of6", [m(s, "denoise_attn1_p", 5, OF) for s in S])
put("gn_attn_of5", [m(s, "gn_attn1_p", 4, OF) for s in S]); put("dn_attn_of5", [m(s, "denoise_attn1_p", 4, OF) for s in S])
mx = lambda s, pre: max(max(row) for k in (pre + "mlp1_p", pre + "mlp3_p") for row in s["mean"][k])
put("gn_mlp_max", [mx(s, "gn_") for s in S]); put("dn_mlp_max", [mx(s, "denoise_") for s in S])
dd = [mx(s_, "denoise_") - mx(s_, "gn_") for s_ in S]; ok, sp = verdict(dd); put("vd_mlpmax_d", dd); P["vd_mlpmax_sp"] = f2(sp); P["vd_mlpmax"] = "counts" if ok else "cannot tell"
dd = [a - b for a, b in zip(db3, gb3)]; ok, sp = verdict(dd); put("vd_gn_best_d", dd); P["vd_gn_best_sp"] = f2(sp); P["vd_gn_best"] = "counts" if ok else "cannot tell"
dof6 = [m(s, "denoise_resid_p", 6, OF) for s in S]
dd = [a - b for a, b in zip(dof6, gof6)]; ok, sp = verdict(dd); put("vd_gn_of6_d", dd); P["vd_gn_of6_sp"] = f2(sp); P["vd_gn_of6"] = "counts" if ok else "cannot tell"
# section 6: the logit difference
put("ld_clean", [m(s, "clean_ld", 0) for s in S], 1); put("ld_corr", [m(s, "corr_ld", 0) for s in S], 1)
P["pg_ld_clean0"] = f2(pg["clean"][0] - pg["clean"][1], 1); P["pg_ld_corr0"] = f2(pg["corr"][0] - pg["corr"][1], 1)
ldd = put("ld_dn_best3", [m(s, "denoise_resid_ld_best", 3) for s in S]); ldn = put("ld_no_best3", [m(s, "noise_resid_ld_best", 3) for s in S])
put("ld_dn_name3", [m(s, "denoise_name_ld", 3) for s in S]); put("ld_no_name3", [m(s, "noise_name_ld", 3) for s in S])
put("ld_dn_of5", [m(s, "denoise_resid_ld", 5, OF) for s in S]); put("ld_no_of5", [m(s, "noise_resid_ld", 5, OF) for s in S])
dd = [a - b for a, b in zip(ldn, ldd)]; ok, sp = verdict(dd); put("vd_ld_sym_d", dd); P["vd_ld_sym_sp"] = f2(sp); P["vd_ld_sym"] = "counts" if ok else "cannot tell"
# wired model
wh = W["heads"]; P["w_p_clean"] = f2(W["base"]["clean"][1], 3); P["w_p_corr"] = f2(W["base"]["corr"][1], 4)
P["w_ld_clean"] = f2(W["base"]["clean"][0]); P["w_ld_corr"] = f2(W["base"]["corr"][0]); P["w_npos"] = "{:,}".format(W["positions"])
for k, tag in (("0.0", "00"), ("0.1", "01"), ("1.0", "10"), ("1.1", "11"), ("1.0+1.1", "1011")):
    h = wh[k]
    P[f"w_{tag}_dp"] = f2(h["denoise_share_p"]); P[f"w_{tag}_np"] = f2(1 - h["noise_share_p"])
    P[f"w_{tag}_dl"] = f2(h["denoise_share_ld"]); P[f"w_{tag}_nl"] = f2(1 - h["noise_share_ld"])
P["w_00_ldval"] = f2(wh["0.0"]["denoise_ld"])
# section 7: path patching (index 0: later feed-forward held at the name; 1: at " of"; 2: everywhere; 3: only those outputs copied)
for i, tag in enumerate(("name", "of", "all", "only")):
    put(f"pa_ld_{tag}", [m(s, "denoise_path_ld", i) for s in S]); put(f"pa_p_{tag}", [m(s, "denoise_path_p", i) for s in S])
    put(f"pn_ld_{tag}", [m(s, "noise_path_ld", i) for s in S]); put(f"pn_p_{tag}", [m(s, "noise_path_p", i) for s in S])
dd = [m(s, "denoise_name_ld", 3) - m(s, "denoise_path_ld", 2) for s in S]; ok, sp = verdict(dd); put("vd_path_d", dd); P["vd_path_sp"] = f2(sp); P["vd_path"] = "counts" if ok else "cannot tell"
pall = [m(s, "denoise_path_ld", 2) for s in S]; ok, sp = verdict(pall); P["vd_path0"] = "counts" if ok else "cannot tell"; P["vd_path0_sp"] = f2(sp)
# the probe (Advanced): best block, mean over splits, trained and untrained
bestb = lambda p, tag, kind: max(sum(x) / len(x) for x in p["res"][tag][kind]["test_known"])
put("pr_town", [max(bestb(p, "trained", k) for k in ("mean", "last")) for p in TP]); put("pr_town_u", [max(bestb(p, "untrained", k) for k in ("mean", "last")) for p in TP])
put("pr_cty", [max(bestb(p, "trained", k) for k in ("mean", "last")) for p in CP]); put("pr_cty_u", [max(bestb(p, "untrained", k) for k in ("mean", "last")) for p in CP])
# trained against untrained: paired by seed (each seed's own step 0 is its control)
for nm_, PR in (("town", TP), ("cty", CP)):
    dd = [max(bestb(p, "trained", k) for k in ("mean", "last")) - max(bestb(p, "untrained", k) for k in ("mean", "last")) for p in PR]
    ok, sp = verdict(dd); put(f"vd_pr_{nm_}_d", dd); P[f"vd_pr_{nm_}_sp"] = f2(sp); P[f"vd_pr_{nm_}"] = "counts" if ok else "cannot tell"
dd = [(m(s, "clean_ld", 0) - m(s, "corr_ld", 0)) - (m(u, "clean_ld", 0) - m(u, "corr_ld", 0)) for s, u in zip(S, U)]
ok, sp = verdict(dd); put("vd_u_d", dd, 1); P["vd_u_sp"] = f2(sp, 1); P["vd_u"] = "counts" if ok else "cannot tell"
P["pr_n"] = ", ".join(str(p["n_known"] // 2) for p in TP)

# ---- review round 1 ----
P["n_right"] = "%d, %d and %d" % tuple(s["n_right"] for s in S)
PC = L("pieces.json")
for b in ("b0", "b3"):
    for k in ("noise_first", "noise_last", "noise_middle", "big_1or2", "same_best_p", "same_best_ld"): put(f"pc_{b}_{k}", [PC[str(i)][b][k] for i in range(3)])
put("pc_b3_big_0", [PC[str(i)]["b3"]["big_0"] for i in range(3)]); put("pc_b3_big_3plus", [1 - PC[str(i)]["b3"]["big_0"] - PC[str(i)]["b3"]["big_1or2"] for i in range(3)])
P["pc_big_max"] = str(max(PC[str(i)]["b3"]["big_max"] for i in range(3)))
# feed-forward cells by direction and metric (section 5): mlp grids are rows = blocks 1..6
put("no_mlp1_mid_b1", [m(s, "noise_mlp1_p", 0, MID) for s in S]); put("no_mlp3_of_b5", [m(s, "noise_mlp3_p", 4, OF) for s in S])
put("ld_dn_mlp1_mid_b1", [m(s, "denoise_mlp1_ld", 0, MID) for s in S]); put("ld_no_mlp1_mid_b1", [m(s, "noise_mlp1_ld", 0, MID) for s in S])
put("dn_mlp1_mid_b1", [m(s, "denoise_mlp1_p", 0, MID) for s in S]); put("no_mlp1_of_b6", [m(s, "noise_mlp1_p", 5, OF) for s in S])
# wired model: zero ablation
Z = W["zero"]; P["wz_10_p"] = f2(Z["1.0"]["p"]); P["wz_10_lost"] = f2(Z["1.0"]["lost_p"]); P["wz_both_p"] = f2(Z["1.0+1.1"]["p"]); P["wz_10_ld"] = f2(Z["1.0"]["ld"])
P["w_sum_ld"] = f2(wh["1.0"]["denoise_share_ld"] + wh["1.1"]["denoise_share_ld"])
# path patching redone (l5_path2.py): shares per pair, then the mean
def path2(fname):
    R = L(fname)["res"]; acc = {}
    for row in R:
        cl, co = row["noise"]["base"], row["denoise"]["base"]
        LDc, LDr, Pc, Pr = cl[0] - cl[1], co[0] - co[1], math.exp(cl[0]), math.exp(co[0])
        for d, lost in (("denoise", False), ("noise", True)):
            for k, v in row[d].items():
                if k == "base": continue
                ld = ((v[0] - v[1]) - LDr) / (LDc - LDr); p = (math.exp(v[0]) - Pr) / (Pc - Pr)
                if lost: ld, p = 1 - ld, 1 - p
                acc.setdefault(f"{d}_{k}_ld", []).append(ld); acc.setdefault(f"{d}_{k}_p", []).append(p)  # ctl_third: only pairs with a third person
                if k == "all" and "ctl_third" in row[d]: acc.setdefault(f"{d}_all3_ld", []).append(ld)
        acc.setdefault("gn_mid", []).append(row["noise_mid_p"] / Pc)
        acc.setdefault("gn_mid_abs", []).append(row["noise_mid_p"])
    return {k: sum(v) / len(v) for k, v in acc.items()}
Q = [path2(f"path2_s{i}.json") for i in range(3)]; Q2 = [path2(f"path2_s{i}_draw2.json") for i in range(3)]
for k in ("open", "name", "readout", "all", "only_mlp", "ctl_mid", "ctl_third"):
    for met in ("ld", "p"):
        put(f"q_{k}_{met}", [q[f"denoise_{k}_{met}"] for q in Q]); put(f"qn_{k}_{met}", [q[f"noise_{k}_{met}"] for q in Q])
put("gn_ctl", [q["gn_mid"] for q in Q]); put("gn_ctl_abs", [q["gn_mid_abs"] for q in Q], 3)
dd = [q["denoise_open_ld"] - q["denoise_all_ld"] for q in Q]; ok, sp = verdict(dd); put("vd_q_d", dd); P["vd_q_sp"] = f2(sp); P["vd_q"] = "counts" if ok else "cannot tell"
v = [q["denoise_all_ld"] for q in Q]; ok, sp = verdict(v); P["vd_q0"] = "counts" if ok else "cannot tell"; P["vd_q0_sp"] = f2(sp)
dd = [q["denoise_open_ld"] - q["denoise_name_ld"] for q in Q]; ok, sp = verdict(dd); put("q_gap_name", dd); P["vd_qname"] = "counts" if ok else "cannot tell"; P["vd_qname_sp"] = f2(sp)
dd = [q["denoise_open_ld"] - q["denoise_readout_ld"] for q in Q]; put("q_gap_read", dd)
dd = [q["denoise_open_ld"] - q["denoise_ctl_mid_ld"] for q in Q]; ok, sp = verdict(dd); put("q_gap_ctl", dd, 3); P["vd_qctl"] = "counts" if ok else "cannot tell"; P["vd_qctl_sp"] = f2(sp, 3)
put("q_all3_ld", [q["denoise_all3_ld"] for q in Q]); P["q_n3"] = ", ".join(str(sum(1 for r in L(f"path2_s{i}.json")["res"] if r["third"] is not None)) for i in range(3))
dd = [q["denoise_all3_ld"] - q["denoise_ctl_third_ld"] for q in Q]; ok, sp = verdict(dd); put("q_gap_third", dd); P["vd_qthird"] = "counts" if ok else "cannot tell"; P["vd_qthird_sp"] = f2(sp)

# review round 2: stand-ins for the held feed-forward outputs (l5_path3.py), denoising, logit difference share
def path3(i):
    R = L(f"path3_s{i}.json")["res"]; p2 = {r["c"]: r for r in L(f"path2_s{i}.json")["res"]}; acc = {}
    for row in R:
        cl, co = row["clean"], row["base"]; LDc, LDr = cl[0] - cl[1], co[0] - co[1]
        sh = lambda v: ((v[0] - v[1]) - LDr) / (LDc - LDr)
        for k in ("zero_all", "mean_all", "mean_name", "mean_read"): acc.setdefault(k, []).append(sh(row[k]))
        q = p2[row["c"]]["denoise"]; acc.setdefault("madge_all", []).append(sh(q["all"])); acc.setdefault("open", []).append(sh(q["open"]))
    return {k: sum(v) / len(v) for k, v in acc.items()}, len(R)
Q3 = [path3(i) for i in range(3)]
P["q3_n"] = ", ".join(str(n) for _, n in Q3)
for k in ("zero_all", "mean_all", "mean_name", "mean_read", "madge_all", "open"): put(f"q3_{k}", [q[k] for q, _ in Q3])
dd = [q["open"] - q["mean_name"] for q, _ in Q3]; ok, sp = verdict(dd); put("q3_gap_name", dd); P["vd_q3name"] = "counts" if ok else "cannot tell"; P["vd_q3name_sp"] = f2(sp)
dd = [q["open"] - q["mean_read"] for q, _ in Q3]; ok, sp = verdict(dd); put("q3_gap_read", dd); P["vd_q3read"] = "counts" if ok else "cannot tell"; P["vd_q3read_sp"] = f2(sp)
dd = [q["open"] - q["mean_all"] for q, _ in Q3]; ok, sp = verdict(dd); put("q3_gap_all", dd); P["vd_q3all"] = "counts" if ok else "cannot tell"; P["vd_q3all_sp"] = f2(sp)
dd = [q["mean_all"] - q["madge_all"] for q, _ in Q3]; ok, sp = verdict(dd); put("q3_gap_madge", dd); P["vd_q3madge"] = "counts" if ok else "cannot tell"; P["vd_q3madge_sp"] = f2(sp)

# review round 3: each logit-difference share split into its two towns (denoising). For a run with [lc, lr]:
#   Wimden's part: (lc - lc_corr) / (lc_clean - lc_corr)   (log P of the clean town coming back)
#   Pluffden's part: (lr_corr - lr) / (lr_corr - lr_clean)  (log P of the corrupted town falling)
#   P share: (exp(lc) - P_corr) / (P_clean - P_corr)
def decomp(i):
    acc = {}
    p3 = {r["c"]: r for r in L(f"path3_s{i}.json")["res"]}
    for row in L(f"path2_s{i}.json")["res"]:
        cl, co = row["noise"]["base"], row["denoise"]["base"]
        runs = {k: v for k, v in row["denoise"].items() if k != "base"}
        if row["c"] in p3: runs.update({k: p3[row["c"]][k] for k in ("zero_all", "mean_all", "mean_name", "mean_read", "mean_mid") if k in p3[row["c"]]})
        for k, v in runs.items():
            acc.setdefault(k + "_w", []).append((v[0] - co[0]) / (cl[0] - co[0]))
            acc.setdefault(k + "_r", []).append((co[1] - v[1]) / (co[1] - cl[1]))
            acc.setdefault(k + "_p", []).append((math.exp(v[0]) - math.exp(co[0])) / (math.exp(cl[0]) - math.exp(co[0])))
            acc.setdefault(k + "_ld", []).append(((v[0] - v[1]) - (co[0] - co[1])) / ((cl[0] - cl[1]) - (co[0] - co[1])))
    return {k: sum(v) / len(v) for k, v in acc.items()}
DC = [decomp(i) for i in range(3)]
for k in DC[0]: put("dc_" + k, [d[k] for d in DC])
# round 4: mean stand-in, paired verdicts on both measures (all routes open minus each condition)
for cond in ("mean_all", "mean_name", "mean_read", "mean_mid"):
    for met in ("w", "p"):
        if f"{cond}_{met}" not in DC[0]: continue
        dd = [d[f"open_{met}"] - d[f"{cond}_{met}"] for d in DC]; ok, sp = verdict(dd)
        put(f"vd4_{cond}_{met}_d", dd); P[f"vd4_{cond}_{met}_sp"] = f2(sp); P[f"vd4_{cond}_{met}"] = "counts" if ok else "cannot tell"
# spans over the two stand-ins that argue for no town or for Madge's (zeros excluded: section 7 explains why)
put("dc_w_span", [d[k] for d in DC for k in ("all_w", "mean_all_w", "ctl_third_w")]); put("dc_p_span", [d[k] for d in DC for k in ("all_p", "mean_all_p", "ctl_third_p")])
P["dc_gap_w"] = rng([cl - co for cl, co in [(0, 0)]])  # placeholder removed below
del P["dc_gap_w"]

# round 3: attention outputs at " of", blocks 1 to 5 (largest), and the whole-name-minus-best-piece verdict
put("dn_attn_of_1to5", [max(m(s_, "denoise_attn1_p", b, OF) for b in range(5)) for s_ in S]); put("gn_attn_of_1to5", [max(m(s_, "gn_attn1_p", b, OF) for b in range(5)) for s_ in S])
put("dn_attn_of5b", [m(s_, "denoise_attn1_p", 4, OF) for s_ in S])
dd = [a - b for a, b in zip(nm3, db3)]; ok, sp = verdict(dd); put("vd_nb_d", dd); P["vd_nb_sp"] = f2(sp); P["vd_nb"] = "counts" if ok else "cannot tell"
# second pair draw: every headline number, largest change and where
S3 = [L(f"l5_s{s}_draw2gn.json") for s in range(3)]
H2 = [("denoise_name_p", r, 0) for r in (1, 3, 4, 5)] + [("denoise_resid_p_best", 3, 0), ("noise_resid_p_best", 3, 0), ("noise_resid_p_best", 0, 0),
      ("denoise_resid_p", 4, OF), ("denoise_resid_p", 5, OF), ("denoise_resid_p", 6, OF), ("noise_resid_p", 4, OF), ("noise_resid_p", 5, OF), ("noise_resid_p", 6, OF),
      ("denoise_resid_p", 3, MID), ("noise_resid_p", 3, MID), ("denoise_resid_ld_best", 3, 0), ("noise_resid_ld_best", 3, 0), ("denoise_name_ld", 3, 0),
      ("denoise_resid_ld", 5, OF), ("noise_resid_ld", 5, OF), ("gn_resid_p_best", 3, 0), ("gn_resid_p", 6, OF), ("gn_base_p", 0, 0), ("clean_p", 0, 0),
      ("noise_mlp1_p", 0, MID), ("noise_mlp3_p", 4, OF), ("denoise_mlp1_ld", 0, MID)]
dif = [(abs(m(a_, k, r, c) - m(b_, k, r, c)), k) for a_, b_ in zip(S, S3) for k, r, c in H2]
dif += [(abs(a_["rung"][rr][kk] - b_["rung"][rr][kk]), "rung") for a_, b_ in zip(S, S3) for rr in ("100", "300", "1000") for kk in ("denoise_name_p_b3", "noise_best_p_b3")]
dif += [(abs(a_[k] - b_[k]), "path") for a_, b_ in zip(Q, Q2) for k in a_]
P["d2_n"] = str(len(H2) + 2 * 3 + len(Q[0]))
P["d2_max"] = f2(max(d for d, _ in dif), 3)
P["d2_max_nonrung"] = f2(max(d for d, k in dif if k not in ("rung",)), 3)
P["d2_rung"] = f2(max(d for d, k in dif if k == "rung"), 3)
P["d2_path"] = f2(max(d for d, k in dif if k == "path"), 3)
P["d2_main"] = f2(max(d for d, k in dif if k not in ("rung", "path")), 3)
print("draw2 largest", sorted(dif)[-5:])
# figures
def slim(s):
    keep = ["denoise_resid_p", "noise_resid_p", "denoise_resid_ld", "noise_resid_ld", "gn_resid_p", "denoise_attn1_p", "gn_attn1_p",
            "denoise_mlp1_p", "gn_mlp1_p", "denoise_mlp3_p", "gn_mlp3_p"]
    pgk = {k: s["page"][k] for k in ("page_denoise_p", "page_noise_p", "page_denoise_ld", "page_noise_ld")}
    for k in ("page_noise_p", "page_noise_ld"): pgk[k] = [[round(1 - x, 4) for x in r] for r in pgk[k]]
    return dict(n_pairs=s["n_pairs"], mean={k: s["mean"][k] for k in keep}, page=pgk,
                path_denoise=None)
IT5D = dict(cols=["start", "name: first piece", "name: middle", "name: last piece", " lives", " in", " the", " town", " of"],
            page_tokens=["start", "W", "ade", " V", "es", "row", " lives", " in", " the", " town", " of"],
            seeds=[dict(slim(s), **{f"path_{mt}": [round(d[f"{k}_{mt}"], 4) for k in ("open", "mean_all", "mean_name", "mean_read", "mean_mid")] for mt in ("w", "p")}) for s, d in zip(S, DC)], wired=W,
            path_labels=[dict(long="free to react|(all routes open)", short="all routes|open"),
                         dict(long="held everywhere: only|attention carries the name", short="held|everywhere"),
                         dict(long="held at the name only", short="held at|the name"),
                         dict(long="held where the town|is predicted", short="held where the|town is predicted"),
                         dict(long="control: held at|\u201c lives in the town\u201d", short="control: held at|lives in the town")])
open(os.path.join(H, "..", "parts", "22_js_it5_data.js"), "w").write("// written by src/l5/make_l5_data.py from src/l5/out/*.json; do not edit by hand\nwindow.IT5D=" + json.dumps(IT5D, separators=(",", ":")) + ";\n")
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0, sort_keys=True)
print(len(P), "numbers")
# Advanced A1: per-seed table (HTML in one prose key)
rows = [("pairs", lambda s: str(s["n_pairs"])), ("P(town), clean run", lambda s: f2(m(s, "clean_p", 0))), ("P(clean town), corrupted run", lambda s: f2(m(s, "corr_p", 0), 3)),
        ("denoise, whole name after block 3", lambda s: f2(m(s, "denoise_name_p", 3))), ("denoise, best piece after block 3", lambda s: f2(m(s, "denoise_resid_p_best", 3))),
        ("noise (lost), best piece after block 3", lambda s: f2(m(s, "noise_resid_p_best", 3))), ("denoise, \" of\" after block 5", lambda s: f2(m(s, "denoise_resid_p", 5, OF))),
        ("noise (lost), \" of\" after block 5", lambda s: f2(m(s, "noise_resid_p", 5, OF))), ("noise on the name: best piece after block 3", lambda s: f2(m(s, "gn_resid_p_best", 3))),
        ("noise on the name: \" of\" after block 6", lambda s: f2(m(s, "gn_resid_p", 6, OF))), ("LD, denoise best piece after block 3", lambda s: f2(m(s, "denoise_resid_ld_best", 3))),
        ("LD, noise (lost) best piece after block 3", lambda s: f2(m(s, "noise_resid_ld_best", 3))), 
        ("window 3, largest feed-forward cell (another name)", lambda s: f2(max(max(r) for r in s["mean"]["denoise_mlp3_p"]))),
        ("window 1, largest feed-forward cell (another name)", lambda s: f2(max(max(r) for r in s["mean"]["denoise_mlp1_p"])))]
P["adv_table"] = "".join("<tr><td>%s</td>%s</tr>" % (RD, "".join('<td class="n">%s</td>' % fn(s) for s in S)) for RD, fn in rows)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0, sort_keys=True)
