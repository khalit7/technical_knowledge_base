"""make_l8_data.py: every number on the page, from the runs' outputs in l8/out/ (no model is run here).
Writes parts/22_js_it8_data.js (window.IT8D, the figures' data) and l8/out/prose.json (the @@key@@ numbers in the text).
Heads are named "block.head" counted from 1 on the page; the runs count from 0 (pg() converts)."""
import json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
J = lambda n: json.load(open(os.path.join(OUT, n))) if os.path.exists(os.path.join(OUT, n)) else None
BEH, DIS, EV, GR, EAP, ACDC, VER, EX = (J(n) for n in ("gpt2_behaviour.json", "gpt2_discover.json", "gpt2_evaluate.json", "gpt2_greedy.json",
                                                       "gpt2_eap.json", "gpt2_acdc.json", "gpt2_verify.json", "examples.json"))
MG = [J(f"magpie_s{s}.json") for s in (0, 1, 2)]
MA = [J(f"magpie_acdc_s{s}.json") for s in (0, 1, 2)]
P = {}; D = {}
mean = lambda x: sum(x) / len(x)
def pg(h):
    """'9.9' or (9, 9) in the runs' count -> '10.10' on the page."""
    l, k = (h.split(".") if isinstance(h, str) else h); return f"{int(l) + 1}.{int(k) + 1}"
def f2(x): return f"{x:.2f}".replace("-", "&minus;")
def f1(x): return f"{x:.1f}".replace("-", "&minus;")
def pct(x, d=0): return (f"{100 * x:.{d}f}%").replace("-", "&minus;")
def rng(xs, f=f2): a, b = min(xs), max(xs); return f(a) if f(a) == f(b) else f"{f(a)} to {f(b)}"
def lst(xs): xs = list(xs); return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
def plural(n, w): return f"{n} {w}" + ("" if n == 1 else "s")
VER_LOG = []
def sci(x):
    if x >= 1e-4: return f"{x:.4f}"
    e = int(f"{x:e}".split("e")[1]); return f"{x / 10 ** e:.1f} &times; 10<sup>&minus;{-e}</sup>"

# ---------- verdicts (lesson 1's rule) ----------
def v_groups(a, b, what):
    """two groups: the gap of means counts when it is at least 3 times the larger range."""
    gap = abs(mean(a) - mean(b)); spread = max(max(a) - min(a), max(b) - min(b)); need = 3 * spread
    ok = gap >= need and gap > 0; narrow = ok and gap - need < 0.05 * max(spread, 1e-12)
    VER_LOG.append(dict(what=what, form="two groups", a=a, b=b, gap=gap, need=need, verdict="clear" if ok and not narrow else "narrow" if ok else "cannot tell"))
    return VER_LOG[-1]["verdict"]
def v_paired(d, what):
    """paired (same seeds or draws): every difference of the same sign, beyond zero by more than their spread."""
    spread = max(d) - min(d); same = all(x > 0 for x in d) or all(x < 0 for x in d); m = min(abs(x) for x in d)
    ok = same and m > spread; narrow = ok and m - spread < 0.05 * max(spread, 1e-12)
    VER_LOG.append(dict(what=what, form="paired", d=d, spread=spread, closest=m, verdict="clear" if ok and not narrow else "narrow" if ok else "cannot tell"))
    return VER_LOG[-1]["verdict"]
def v_fixed(xs, c, what):
    """against a fixed number: every value on one side of it by more than the values' spread."""
    spread = max(xs) - min(xs); d = [x - c for x in xs]; same = all(x > 0 for x in d) or all(x < 0 for x in d); m = min(abs(x) for x in d)
    ok = same and m > spread; narrow = ok and m - spread < 0.05 * max(spread, 1e-12)
    VER_LOG.append(dict(what=what, form="fixed number", values=xs, number=c, spread=spread, closest=m, verdict="clear" if ok and not narrow else "narrow" if ok else "cannot tell"))
    return VER_LOG[-1]["verdict"]
WORD = {"clear": "a clear difference", "narrow": "a narrow difference", "cannot tell": "cannot tell"}

# ---------- examples and behaviour ----------
g = EX["gpt2"]; m0 = EX["magpie"]["runs"]
P.update(gx_pio=f2(g["p_io"]), gx_ps=f2(g["p_s"]), mx_pio=f2(m0["s0_final"]["p_io"]), mx_ps=sci(m0['s0_final']['p_s']),
         mx_untr_pio=sci(m0['s0_0']['p_io']))
n1 = BEH["n10000"]
P.update(g_n="10,000", g_ld=f2(n1["ld"]), g_ios=pct(n1["io_over_s"], 1), g_pio=pct(n1["p_io"], 0), g_ld_gap=pct(abs(n1["ld"] / 3.56 - 1), 0))
D["ex"] = dict(gpt2=dict(tokens=g["tokens"], top=g["top"], ld=g["ld"]), magpie=dict(text=EX["magpie"]["text"], io=EX["magpie"]["io"], s=EX["magpie"]["s"],
               trained=m0["s0_final"]["top"], untrained=m0["s0_0"]["top"], p=[m0["s0_final"]["p_io"], m0["s0_final"]["p_s"], m0["s0_0"]["p_io"], m0["s0_0"]["p_s"]]))

# ---------- discovery (draw A) ----------
PAPER = {"name mover": ["9.9", "10.0", "9.6"], "backup name mover": ["10.10", "10.6", "10.2", "10.1", "11.2", "9.7", "9.0", "11.9"],
         "negative name mover": ["10.7", "11.10"], "s-inhibition": ["7.3", "7.9", "8.6", "8.10"], "induction": ["5.5", "5.8", "5.9", "6.9"],
         "duplicate token": ["0.1", "0.10", "3.0"], "previous token": ["2.2", "4.11"]}
CLS = list(PAPER)
PAPER_HEADS = {h for v in PAPER.values() for h in v}
OURS = {c: DIS[c] for c in CLS}; OURS_HEADS = {h for v in OURS.values() for h in v}
FA = DIS["F"]
P.update(g_nA="500", g_FA=f2(FA), g_FA_10_10=f2(FA * (1 + DIS["direct"]["9.9"])), g_d_10_10=pct(-DIS["direct"]["9.9"]))
def eff_list(keys, tab, sign=-1):
    return lst([f"{pg(h)} ({pct(sign * tab[h])})" for h in keys])
order = lambda keys, tab: sorted(keys, key=lambda h: tab[h])
P["g_nm_list"] = eff_list(order(OURS["name mover"], DIS["direct"]), DIS["direct"])
P["g_neg_list"] = lst([f"{pg(h)} (+{pct(DIS['direct'][h])})" for h in sorted(OURS["negative name mover"], key=lambda h: -DIS["direct"][h])])
P["g_si_list"] = eff_list(order(OURS["s-inhibition"], DIS["to_nm_q"]), DIS["to_nm_q"])
P["g_si_direct"] = lst([f"{pct(-DIS['direct'][h], 1)} ({pg(h)})" for h in DIS["moved_to_s-inhibition"]])
P["g_ours_only"] = lst([pg(h) for h in sorted(OURS_HEADS - PAPER_HEADS)])
P["g_att_710"] = f2(DIS["attention"]["S2>S1p1"][6][9]); P["g_att_12"] = f2(DIS["attention"]["S2>S1"][0][1])
sv = [h for h in order(DIS["to_si_v"], DIS["to_si_v"]) if DIS["to_si_v"][h] <= -0.05]
P["g_sv_list"] = eff_list(sv, DIS["to_si_v"])
P["g_dup_list"] = lst([pg(h) for h in OURS["duplicate token"]]); P["g_ind_list"] = lst([pg(h) for h in OURS["induction"]])
P["g_prev_list"] = lst([f"head {pg(h)} ({pct(-DIS['to_ind_k'][h])})" for h in OURS["previous token"]])
P["g_prev_33"] = pct(-DIS["to_ind_k"]["2.2"])
P["g_ours_n"] = str(len(OURS_HEADS)); P["g_ours_in_paper"] = str(len(OURS_HEADS & PAPER_HEADS))
missed = sorted(PAPER_HEADS - OURS_HEADS, key=lambda h: [int(x) for x in h.split(".")])
cls_of = {h: c for c, v in PAPER.items() for h in v}
P["g_missed"] = lst([f"{pg(h)} ({cls_of[h]})" for h in missed])
D["rounds"] = {}; D["FA"] = FA
for key, tab in (("direct", DIS["direct"]), ("to_nm_q", DIS["to_nm_q"]), ("to_si_v", DIS["to_si_v"]), ("to_ind_k", DIS["to_ind_k"])):
    top = sorted(tab, key=lambda h: -abs(tab[h]))[:12]
    D["rounds"][key] = [[pg(h), round(tab[h], 4), next((c for c in CLS if h in OURS[c]), ""), cls_of.get(h, "")] for h in top]
D["circuits"] = dict(paper={c: [pg(h) for h in v] for c, v in PAPER.items()}, ours={c: [pg(h) for h in v] for c, v in OURS.items()})
D["rounds_v1"] = J("gpt2_discover_v1.json") and {c: [pg(h) for h in J("gpt2_discover_v1.json").get(c, [])] for c in CLS}

# ---------- evaluation (draws 11..15) ----------
dr = [EV[k] for k in sorted(EV) if k.startswith("draw")]; ND = len(dr)
col = lambda k: [d[k] for d in dr]
FM = col("F_M"); FC = col("F_C_paper_mean")
faith = [c / m for c, m in zip(FC, FM)]
P.update(g_fm=f2(mean(FM)), g_fc_paper=f2(mean(FC)), g_faith_paper=f2(mean(faith)), g_faith_paper_pct=pct(mean(faith)),
         g_fc_zero=f2(mean(col("F_C_paper_zero"))), g_fc_res=f2(mean(col("F_C_paper_resample"))), g_n_mean="3,000 (about 200)",
         g_empty_mean=f2(mean(col("F_empty_mean"))))
P["g_empty_3"] = ", ".join(f"{f2(mean(col('F_empty_' + k)))} ({n})" for k, n in (("zero", "zero"), ("mean", "mean"), ("resample", "resample")))
P["g_nonm_3"] = ", ".join(f"{f2(mean(col('F_noNM_' + k)))} ({n})" for k, n in (("zero", "zero"), ("mean", "mean"), ("resample", "resample")))
rand = [x for d in dr for x in d["F_random26"]]
P.update(g_rand_min=f2(min(rand)), g_rand_max=f2(max(rand)), g_rand_med=f2(st.median(rand)), g_fc_rand_range=f"{f2(min(rand))} to {f2(max(rand))}",
         g_rand_max_ratio=pct(max(x / m for d, m in zip(dr, FM) for x in d["F_random26"])))
P["g_v_faith_rand"] = WORD[v_fixed(FC, max(rand), "GPT-2: F(C) of Wang et al.'s circuit per draw against the largest of 50 random circuits")]
FO = col("F_C_ours"); FN = col("F_C_naive")
P.update(g_fc_ours=f2(mean(FO)), g_faith_ours=pct(mean([a / b for a, b in zip(FO, FM)])), g_fc_naive=f2(mean(FN)),
         g_faith_naive=pct(mean([a / b for a, b in zip(FN, FM)])))
naive_n = sum(len(v) for c, v in PAPER.items() if c not in ("negative name mover", "backup name mover"))
P["g_gap_naive"] = f2(abs(mean(FN) - mean(FM))); P["g_gap_paper"] = f2(abs(mean(FC) - mean(FM))); P["g_ko7"] = pct(DIS["F_after_ko"] / DIS["F"])
P["g_naive_n"] = str(naive_n); P["g_naive_out"] = str(26 - naive_n)
P["g_naive_word"] = "better than the whole model" if mean(FN) > mean(FM) else "nearly as good"
D["faith"] = [dict(FM=d["F_M"], paper=d["F_C_paper_mean"], ours=d["F_C_ours"], naive=d["F_C_naive"], empty=d["F_empty_mean"], rand=d["F_random26"]) for d in dr]
D["abl"] = {k: {g_: [d[f"F_{g_}_{k}"] for d in dr] for g_ in ("C_paper", "empty", "noNM")} for k in ("zero", "mean", "resample")}
D["FM"] = FM
# backup heads: direct effects before and after (absolute LD change, mean over draws)
bef = {h: mean([d["direct_before"][h] for d in dr]) for h in dr[0]["direct_before"]}
aft = {h: mean([d["direct_after"][h] for d in dr]) for h in dr[0]["direct_after"]}
nm3 = PAPER["name mover"]
P["g_nm3_direct"] = pct(-sum(DIS["direct"][h] for h in nm3))
nonm = col("F_noNM_mean")
P.update(g_nonm_mean=f2(mean(nonm)), g_nonm_drop=pct(abs(1 - mean(nonm) / mean(FM)), 1), g_nonm_zero=f2(mean(col("F_noNM_zero"))), g_nonm_res=f2(mean(col("F_noNM_resample"))))
grow = sorted([h for h in bef if h not in nm3 and h not in PAPER["negative name mover"] and h not in OURS["negative name mover"]], key=lambda h: aft[h] - bef[h])[:4]
P["g_bk_grow"] = lst([f"{pg(h)} ({f2(-bef[h])} to {f2(-aft[h])})" for h in grow])
P["g_backup_list"] = lst([pg(h) for h in OURS["backup name mover"]])
P.update(g_neg118_before=f2(-bef["10.7"]), g_neg118_after=f2(-aft["10.7"]), g_neg1211_before=f2(-bef["11.10"]), g_neg1211_after=f2(-aft["11.10"]))
show = sorted([h for h in bef if h not in nm3], key=lambda h: -max(abs(bef[h]), abs(aft[h])))[:12]
D["backup"] = dict(nm=[[pg(h), -bef[h], -aft[h]] for h in nm3], heads=[[pg(h), -bef[h], -aft[h], next((c for c in CLS if h in PAPER[c]), "")] for h in show],
                   F=[mean(FM), mean(nonm)])
# completeness
cr = [abs(x["FC"] - x["FM"]) for d in dr for x in d["complete_random"]]
P.update(g_comp_rand_max=f2(max(cr)), g_comp_rand_med=f2(st.median(cr)))
cls_sc = {c: mean([abs(d["F_C_minus_class"][c] - d["F_M_minus_class"][c]) for d in dr]) for c in CLS}
cmax = max(cls_sc, key=cls_sc.get)
P["g_comp_class_max"] = f2(cls_sc[cmax]); P["g_comp_class_which"] = {"name mover": "the name movers", "backup name mover": "the backup name movers", "negative name mover": "the negative name movers",
    "s-inhibition": "the S-inhibition heads", "induction": "the induction heads", "duplicate token": "the duplicate-token heads", "previous token": "the previous-token heads"}[cmax]
D["comp"] = dict(random=[[x["FC"], x["FM"]] for d in dr for x in d["complete_random"]],
                 cls=[[c, mean([d["F_C_minus_class"][c] for d in dr]), mean([d["F_M_minus_class"][c] for d in dr])] for c in CLS])
if GR:
    best = max(GR["found"][:10], key=lambda f: f.get("inc_test", -1))
    P.update(g_comp_greedy_max=f2(GR["found"][0]["inc"]), g_comp_greedy_test=f2(best["inc_test"]),
             g_comp_greedy_K=", ".join(pg(tuple(k)) for k in best["K"]))
    P["g_paper_sets_list"] = "; ".join(f"({k + 1}) " + ", ".join(pg(tuple(x)) for x in p_["K"]) for k, p_ in enumerate(GR["paper_sets"]))
    P["g_comp_paper_sets"] = ", ".join(f2(p_["inc"]) for p_ in GR["paper_sets"])
    D["comp"]["greedy"] = [[f["FC_test"], f["FM_test"]] for f in GR["found"][:10] if "FC_test" in f]
    D["comp"]["paper_sets"] = [[p_["FC"], p_["FM"]] for p_ in GR["paper_sets"]]
    rmax = max(cr)
    sets5 = [p_["inc"] for p_ in GR["paper_sets"]] + [best["inc_test"]]
    P["g_comp_sets_range"] = rng(sets5)
# ---------- review v1: probability beside LD, completeness across draws (gpt2_run.py probs) ----------
PR = J("gpt2_probs.json")
if PR:
    pr = [PR[k] for k in sorted(PR)]; NP = len(pr)
    g = lambda k, i: [d[k][i] for d in pr]
    pm = g("M", 1); lm = g("M", 0)
    def pr_keys(tag, k):
        P[f"g_p_{tag}"] = f2(mean(g(k, 1))); P[f"g_pr_{tag}"] = pct(mean([a / b for a, b in zip(g(k, 1), pm)]))
        P[f"g_l_{tag}"] = f2(mean(g(k, 0))); P[f"g_lr_{tag}"] = pct(mean([a / b for a, b in zip(g(k, 0), lm)]))
    for tag, k in (("m", "M"), ("paper", "C_paper_mean"), ("ours", "C_ours"), ("naive16", "C_naive16"), ("naive13", "C_naive13"), ("nonm", "noNM"), ("empty", "empty"), ("res", "C_paper_resample"), ("zero", "C_paper_zero")):
        pr_keys(tag, k)
    P["g_p_ndraws"] = str(NP)
    if NP == len(D["faith"]):
        for d_, q in zip(D["faith"], pr): d_["naive"] = q["C_naive13"][0]   # the figure shows Wang et al.'s 13-head naive circuit
    P["g_p_m_rng"] = rng(pm); P["g_p_nonm_rng"] = rng(g("noNM", 1))
    P["g_p_nonm_drop"] = pct(mean([1 - a / b for a, b in zip(g("noNM", 1), pm)]))
    ldch = mean([a / b - 1 for a, b in zip(g("noNM", 0), lm)])
    P["g_l_nonm_change"] = ("+" if ldch >= 0 else "&minus;") + pct(abs(ldch), 1)
    P["g_v_nonm_p"] = WORD[v_paired([a - b for a, b in zip(pm, g("noNM", 1))], "GPT-2: P(IO) of the whole model minus P(IO) with the 3 name movers knocked out, per draw")]
    P["g_v_nonm_l"] = WORD[v_paired([a - b for a, b in zip(g("noNM", 0), lm)], "GPT-2: LD with the 3 name movers knocked out minus the whole model's, per draw")]
    P["g_v_faith_p"] = WORD[v_paired([a - b for a, b in zip(pm, g("C_paper_mean", 1))], "GPT-2: P(IO) of the whole model minus P(IO) of Wang et al.'s circuit alone, per draw")]
    P["g_p_rand_max"] = f2(max(x[1] for d in pr for x in d["random26"]))
    # completeness across draws
    ie = [d["inc_empty"] for d in pr]; ir = [max(d["inc_random"]) for d in pr]; isets = list(zip(*[d["inc_sets"] for d in pr]))
    P["g_inc_empty_rng"] = rng(ie); P["g_inc_rand_rng"] = rng(ir); P["g_inc_rand_all_max"] = f2(max(x for d in pr for x in d["inc_random"]))
    P["g_inc_sets_rng"] = "; ".join(rng(list(v)) for v in isets[:4]); P["g_inc_best_rng"] = rng(list(isets[4]))
    ve = [v_paired([a - b for a, b in zip(v, ie)], f"GPT-2: set {i + 1}'s incompleteness minus the nothing-removed score, per draw") for i, v in enumerate(isets)]
    vr = [v_paired([a - b for a, b in zip(v, ir)], f"GPT-2: set {i + 1}'s incompleteness minus the draw's largest random-half score, per draw") for i, v in enumerate(isets)]
    both_ = [i for i in range(len(isets)) if ve[i] != "cannot tell" and vr[i] != "cannot tell"]
    P["g_inc_n_clear"] = str(len(both_)); P["g_inc_n_sets"] = str(len(isets))
    P["g_inc_n_clear_e"] = str(sum(v != "cannot tell" for v in ve)); P["g_inc_n_clear_r"] = str(sum(v != "cannot tell" for v in vr))
    PTS = J("gpt2_probs_pts.json")
    if PTS and len(PTS) == 5:
        # review v3: the figure plots the same halves and sets the verdict uses (draws 11..15)
        pd_ = [PTS[k] for k in sorted(PTS)]
        assert max(d["max_check_err"] for d in pd_) < 1e-3
        D["comp"]["random"] = [p_ for d in pd_ for p_ in d["random"]]
        sm = [[mean([d["sets"][i][j] for d in pd_]) for j in (0, 1)] for i in range(5)]
        D["comp"]["paper_sets"] = sm[:4]; D["comp"]["greedy"] = [sm[4]]; D["comp"]["pts_new"] = True
    D["comp"]["per_draw"] = dict(empty=ie, rand=ir, sets=[list(v) for v in isets])
    ne = int(P["g_inc_n_clear_e"]); nr = int(P["g_inc_n_clear_r"])
    P["g_inc_rand_med_rng"] = rng([st.median(d["inc_random"]) for d in pr])
    # lead's decision (review v2): a random half is not a null for a complete circuit (its score is itself an incompleteness
    # score); the verdict is against K = empty, and the random halves only say whether the greedy search beats random choice
    if ne == len(isets):
        P["g_comp_short"] = "not complete by Wang et al.'s criterion (clear against nothing removed); whether the greedy search beats random choice: " + ("cannot tell" if nr < len(isets) else "yes")
        P["g_comp_verdict"] = ("not complete by Wang et al.'s criterion: all five sets beat the nothing-removed score on every draw (clear). "
            + ("Whether the greedy search beats random choice we cannot tell: the largest of 10 random halves per draw jumps from " + P["g_inc_rand_rng"].replace(" to ", " to ") + "." if nr < len(isets) else "The greedy sets also beat the random halves."))
        P["g_comp_sofar"] = "For Wang et al.'s circuit it does not: sets of its heads, removed, hurt the circuit clearly more than the model, beyond what removing nothing gives; whether the greedy search finds worse sets than random choice we cannot tell."
    else:
        P["g_comp_short"] = "cannot tell"; P["g_comp_verdict"] = f"{ne} of the {len(isets)} sets beat the nothing-removed score on every draw: we cannot tell."
        P["g_comp_sofar"] = "For Wang et al.'s circuit we cannot tell."

# minimality
PAPER_MIN = {"9.9": (2.26, 2.62), "10.0": (1.91, 2.26), "9.6": (2.11, 1.91), "10.7": (4.07, 3.13), "11.10": (4.07, 3.27), "8.10": (0.24, 1.01),
             "7.9": (0.24, 0.92), "8.6": (0.24, 0.86), "7.3": (0.24, 0.43), "5.5": (0.97, 2.12), "5.9": (3.33, 4.07), "6.9": (0.97, 1.46),
             "5.8": (3.83, 4.07), "0.1": (0.60, 1.90), "0.10": (0.60, 1.66), "3.0": (0.60, 1.05), "4.11": (1.31, 2.28), "2.2": (1.31, 1.75),
             "11.2": (0.95, 1.37), "10.6": (1.65, 1.88), "10.10": (1.88, 2.11), "10.2": (1.49, 1.65), "9.7": (0.81, 0.95), "10.1": (1.37, 1.49),
             "11.9": (0.41, 0.45), "9.0": (0.41, 0.45)}
mins = {h: [d["minimality"][h]["score"] for d in dr] for h in PAPER_MIN}
D["min"] = [[pg(h), mean(v), min(v), max(v), abs(PAPER_MIN[h][0] - PAPER_MIN[h][1]), cls_of[h]] for h, v in mins.items()]
small = sorted(mins, key=lambda h: mean(mins[h]))[:3]
P["g_min_small"] = lst([f"{pg(h)} ({f2(mean(mins[h]))}; theirs {f2(abs(PAPER_MIN[h][0] - PAPER_MIN[h][1]))})" for h in small])
# agreement with the paper: rank correlation of the 26 scores
def ranks(x): o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x); [r.__setitem__(i, k) for k, i in enumerate(o)]; return r
hs = list(PAPER_MIN); a = ranks([mean(mins[h]) for h in hs]); b = ranks([abs(PAPER_MIN[h][0] - PAPER_MIN[h][1]) for h in hs]); n = len(hs)
rho = 1 - 6 * sum((x - y) ** 2 for x, y in zip(a, b)) / (n * (n * n - 1)); P["g_min_rho"] = f2(rho)
# attention and copying
def att(key, heads): return mean([d["attention"][key][int(h.split(".")[0])][int(h.split(".")[1])] for d in dr for h in heads])
P.update(g_att_nm=f2(att("END>IO", nm3)), g_att_nm_s=f2(att("END>S1", nm3) + att("END>S2", nm3)), g_att_si=f2(att("END>S2", PAPER["s-inhibition"])))
P["g_copy_nm"] = rng([d["copy"][h] for d in dr for h in nm3], lambda x: pct(x))
P["g_copy_neg"] = rng([d["copy_neg"][h] for d in dr for h in PAPER["negative name mover"]], lambda x: pct(x))
P["g_copy_rand"] = rng(col("random_heads_copy"), lambda x: pct(x, 1 if x < 0.01 else 0))
P["g_copy_rand_over"] = str(sum(x > 0.2 for x in col("random_heads_copy")))

# ---------- automatic discovery ----------
P["g_edges"] = f"{EAP['edges']:,}" if EAP else "32,491"
def auc(scores, pos):
    p_ = [v for h, v in scores.items() if h in pos]; n_ = [v for h, v in scores.items() if h not in pos]
    return sum((x > y) + 0.5 * (x == y) for x in p_ for y in n_) / (len(p_) * len(n_))
if EAP:
    au = [d["auc_paper"] for d in EAP["draws"].values()]
    P["g_eap_auc"] = rng(au); P["g_eap_auc_ours"] = rng([d["auc_ours"] for d in EAP["draws"].values()])
    node = {h: mean([d["node"][h] for d in EAP["draws"].values()]) for h in next(iter(EAP["draws"].values()))["node"]}
    o = sorted(node, key=lambda h: -node[h]); tp = fp = 0; curve = [[0, 0]]
    for h in o:
        if h in PAPER_HEADS: tp += 1
        else: fp += 1
        curve.append([fp / (144 - 26), tp / 26])
    D["roc"] = dict(eap=curve, top=[[pg(h), node[h], h in PAPER_HEADS] for h in o[:30]])
if ACDC:
    fin = {k: v for k, v in ACDC.items() if v.get("finished")}
    D.setdefault("roc", {})["acdc"] = [[float(k), v["fp"] / 118, v["tp"] / 26, v["edges"], len(v["heads"])] for k, v in sorted(fin.items(), key=lambda kv: -float(kv[0]))]
    if EAP:
        mt = []
        for k, v in sorted(fin.items(), key=lambda kv: -float(kv[0])):
            n_ = len(v["heads"]); top_ = o[:n_]; mt.append(f"{sum(h in PAPER_HEADS for h in top_)} of the 26 in its top {n_} (ACDC at {float(k):g}: {v['tp']})")
        P["g_match_summary"] = "; ".join(mt)
        k01 = [k for k in fin if abs(float(k) - 0.01) < 1e-9]
        if k01: P["g_match_01"] = str(sum(h in PAPER_HEADS for h in o[:len(fin[k01[0]]["heads"])]))
        if k01: P["g_acdc01_tp"] = str(fin[k01[0]]["tp"]); P["g_acdc01_n"] = str(len(fin[k01[0]]["heads"]))
    P["g_acdc_taus"] = "&tau; = " + ", ".join(f"{float(k):g}" for k in sorted(fin, key=lambda k: -float(k)))
    P["g_acdc_summary"] = "; ".join(f"at {float(k):g}, {v['edges']:,} edges touching {v['tp'] + v['fp']} heads, {v['tp']} of them among the 26 ({max(1, round(v['seconds'] / 60))} min on one GPU)"
                                    for k, v in sorted(fin.items(), key=lambda kv: -float(kv[0])))
if VER:
    P["g_ver_n"] = "100"
    P["g_ver_summary"] = "whole model " + f2(VER["F_M"]) + ", every edge from ABC " + f2(VER["F_corrupt"]) + "; " + "; ".join(
        f"ACDC at {float(k):g} ({v['edges']:,} edges) {f2(v['acdc_ld'])}, EAP's top {v['edges']:,} {f2(v['eap_ld'])}" for k, v in VER["acdc"].items()) + "."
    VD = [VER] + [J(f"gpt2_verify_d{d}.json") for d in (23, 24, 25, 26)]; VD = [v for v in VD if v]
    P["g_ver_draws"] = str(len(VD))
    P["g_ver_below"] = "ACDC at " + lst([f"{float(k):g} ({f2(v['acdc_ld'])})" for k, v in VER["acdc"].items() if v["acdc_ld"] < VER["F_corrupt"]]) + f", against {f2(VER['F_corrupt'])}"
    best = max(VER["acdc"], key=lambda k: VER["acdc"][k]["acdc_ld"])
    bx = [v["acdc"][best]["acdc_ld"] for v in VD if best in v["acdc"]]; fms = [v["F_M"] for v in VD]
    P["g_ver_best"] = f"ACDC at {float(best):g}"; P["g_ver_best_rng"] = rng(bx); P["g_ver_fm_rng"] = rng(fms)
    VPp = J("gpt2_verify_paper.json")
    if VPp:
        pl = [VPp["draws"][str(d)]["paper_ld"] for d in (22, 23, 24, 25, 26)]
        P["g_verp_rng"] = rng(pl); P["g_verp_edges"] = f"{VPp['edges']:,}"
        P["g_v_verp"] = WORD[v_paired([a_ - b_ for a_, b_ in zip(pl, bx)], f"GPT-2: Wang et al.'s circuit run alone at edge level minus ACDC's best circuit, per draw 22..26")]
    P["g_v_ver"] = WORD[v_paired([f - b for f, b in zip(fms, bx)], f"GPT-2: whole model minus ACDC's best circuit (tau {best}) run alone, per draw 22..26")]
    P["g_acdc_kl"] = ", ".join(f"{A_['kl']:.1f}" for k, A_ in sorted(fin.items(), key=lambda kv: -float(kv[0])))

# ---------- magpie ----------
def mpg(h): return pg(h)
ms = []
for s, M in enumerate(MG):
    t = M["test"]; d_ = M["discover"]
    circ_heads = {h for c in CLS + ["s2 unclear"] for h in d_.get(c, [])}
    ms.append(dict(seed=s, FM=mean(t["F_M"]), FC=mean(t["F_C_mean"]), rand=t["F_random"], empty=mean(t["F_empty_mean"]),
                   noNM=mean(t["F_noNM_mean"]), ko={c: v for c, v in t["class_ko"].items()},
                   comp=[abs(x["FC"] - x["FM"]) for x in t["complete_random"]],
                   ld=mean(M["beh_trained"]["ld"]), ld0=mean(M["beh_untrained"]["ld"]), ios=mean([x > 0 for x in M["beh_trained"]["ld"]]),
                   classes={c: [mpg(h) for h in d_.get(c, [])] for c in CLS + ["s2 unclear"]}, n=len(circ_heads),
                   PM=mean(t["P_M"]) if "P_M" in t else None, PC=mean(t["P_C_mean"]) if "P_C_mean" in t else None,
                   PnoNM=mean(t["P_noNM_mean"]) if "P_noNM_mean" in t else None,
                   comp0=abs(mean(t["F_C_mean"]) - mean(t["F_M"])),
                   eap_auc=auc(M["eap"]["node"], circ_heads), acdc=(MA[s] or {}).get("0.01")))
P["m_ld"] = rng([x["ld"] for x in ms], f1); P["m_ld_untr"] = rng([x["ld0"] for x in ms]); P["m_ios"] = rng([x["ios"] for x in ms], lambda v: pct(v, 1))
P["m_faith"] = ", ".join(pct(x["FC"] / x["FM"]) for x in ms)
P["m_rand_max"] = ", ".join(pct(max(x["rand"]) / x["FM"]) for x in ms)
P["m_v_faith"] = WORD[v_paired([x["FC"] / x["FM"] - max(x["rand"]) / x["FM"] for x in ms], "magpie: faithfulness ratio minus the largest random circuit's, per seed")]
P["m_ko_nm"] = ", ".join(pct(x["ko"]["name mover"]["F"] / x["FM"]) for x in ms)
P["m_ko_si"] = ", ".join(pct(x["ko"]["s-inhibition"]["F"] / x["FM"]) for x in ms)
P["m_ko_rand"] = ", ".join(pct(st.median(x["ko"]["name mover"]["random"]) / x["FM"]) for x in ms)
CN2 = {"name mover": "name movers", "s-inhibition": "S-inhibition heads"}
vk = [v_paired([x["ko"][c]["F"] / x["FM"] - st.median(x["ko"][c]["random"]) / x["FM"] for x in ms], f"magpie: {CN2[c]} knocked out against random sets of the same size (median), per seed") for c in ("name mover", "s-inhibition")]
P["m_v_ko"] = WORD[vk[0]] if vk[0] == vk[1] else f"{WORD[vk[0]]} (name movers), {WORD[vk[1]]} (S-inhibition)"
P["m_backup"] = "; ".join(f"seed {x['seed']}: {lst(x['classes']['backup name mover']) if x['classes']['backup name mover'] else 'none'}" for x in ms)
P["m_nonm"] = ", ".join(pct(x["noNM"] / x["FM"]) for x in ms)
P["m_comp_max"] = ", ".join(f2(max(x["comp"])) for x in ms); P["m_comp_s1"] = f2(max(ms[1]["comp"]))
P["m_comp0"] = ", ".join(f2(x["comp0"]) for x in ms); P["m_comp_rng"] = "; ".join(f"{rng(x['comp'])}" for x in ms)
P["m_comp_s1_rng"] = rng(ms[1]["comp"]); P["m_comp0_s1"] = f2(ms[1]["comp0"])
if all(x["PM"] is not None for x in ms):
    P["m_p_m"] = ", ".join(f2(x["PM"]) for x in ms); P["m_p_c"] = ", ".join(f2(x["PC"]) for x in ms)
    P["m_p_ratio"] = ", ".join(pct(x["PC"] / x["PM"]) for x in ms); P["m_p_nonm"] = ", ".join(f2(x["PnoNM"]) for x in ms)
unc = [(x["seed"], h) for x in ms for h in x["classes"]["s2 unclear"]]
P["m_unclear"] = lst([f"seed {s_}: {h}" for s_, h in unc]) if unc else "none"
def ko_txt(x, c): k = x["ko"][c]; return f"{pct(k['F'] / x['FM'])} (random sets of the same size: median {pct(st.median(k['random']) / x['FM'])})"
P["m_unclear_keep"] = lst([f"{pct(x['ko']['s2 unclear']['F'] / x['FM'])} (seed {x['seed']})" for x in ms if "s2 unclear" in x["ko"]])
P["m_unclear_ko"] = "; ".join(f"seed {x['seed']}: {ko_txt(x, 's2 unclear')}" for x in ms if "s2 unclear" in x["ko"]) or "none"
vu = [v_groups([x["ko"]["s2 unclear"]["F"]], x["ko"]["s2 unclear"]["random"], f"magpie seed {x['seed']}: LD with the S2 head of unclear role knocked out against 20 random heads knocked out") for x in ms if "s2 unclear" in x["ko"]]
P["m_v_unclear"] = WORD[vu[0]] + " in both" if vu and len(set(vu)) == 1 and len(vu) == 2 else ", ".join(WORD[v] for v in vu) if vu else "none"
P["m_roles_all"] = str(sum(1 for x in ms if not x["classes"]["s2 unclear"]))
clear_s = [x["seed"] for x in ms if not x["classes"]["s2 unclear"] and (x["classes"]["duplicate token"] or x["classes"]["induction"])]
P["m_roles_sentence"] = (
    (f"At S2, only seed {lst([str(v) for v in clear_s])}'s head passes section 2's attention test. " if clear_s else "At S2, no head passes section 2's attention test. ") +
    (f"The others ({P['m_unclear']}) attend to neither S1 nor S1+1; knocked out, they leave {P['m_unclear_keep']} of the LD against a median of 100% for random heads ({P['m_v_unclear']}): their role is unclear." if unc else ""))
if all(x["PM"] is not None for x in ms):
    hi = [x["seed"] for x in ms if x["FC"] > x["FM"]]
    P["m_p_sentence"] = " ".join(
        (f"seed {x['seed']}'s ratio above 100% is not a margin artefact: its circuit is also as sure of IO as the model ({pct(x['PC'] / x['PM'])})." if x["PC"] >= 0.95 * x["PM"]
         else f"seed {x['seed']}'s ratio above 100% is a margin effect: the circuit is less sure of IO than the model ({pct(x['PC'] / x['PM'])}) while separating IO from S more.") for x in ms if x["seed"] in hi) or "no seed's circuit beats its model."
big = [x["seed"] for x in ms if max(x["comp"]) > 2]
P["m_comp_sentence"] = ""
def circ_sent(x):
    c = x["classes"]; parts = []
    parts.append(f"name movers {lst(c['name mover'])}")
    parts.append(f"S-inhibition {lst(c['s-inhibition'])}")
    if c["duplicate token"]: parts.append(f"duplicate-token {lst(c['duplicate token'])}")
    if c["induction"]: parts.append(f"induction {lst(c['induction'])}")
    if c["s2 unclear"]: parts.append(f"at S2 with no clear role {lst(c['s2 unclear'])}")
    return f"Seed {x['seed']}: " + ", ".join(parts) + "."
P["m_circ_sentence"] = " ".join(circ_sent(x) for x in ms)
P["m_nrange"] = rng([x["n"] for x in ms], lambda v: str(v)); P["m_eap_auc"] = ", ".join(f2(x["eap_auc"]) for x in ms)
ac = [x["acdc"] for x in ms if x["acdc"]]
P["m_acdc_edges"] = ", ".join(str(a_["edges"]) for a_ in ac); P["m_acdc_tp"] = ", ".join(f"{a_['tp']} of {len(a_['ours'])}" for a_ in ac)
P["m_acdc_fp"] = ", ".join(str(a_["fp"]) for a_ in ac)
P["m_edges"] = "2,188"
D["magpie"] = [dict(seed=x["seed"], classes=x["classes"], FM=x["FM"], FC=x["FC"], rand=x["rand"], noNM=x["noNM"], n=x["n"]) for x in ms]
V = [v_paired([x["ld"] - x["ld0"] for x in ms], "magpie: mean LD trained minus untrained, per seed")]

P["g_v_ours_rand"] = WORD[v_fixed(FO, max(rand), "GPT-2: F(C) of our circuit per draw against the largest of 50 random circuits")]
P["m_v_untr"] = WORD[V[0]]
def fmt_vals(v):
    return ", ".join(f2(x) for x in v)
rows = []
for v in VER_LOG:
    if v["form"] == "two groups": vals, test = fmt_vals(v["a"]) + " against " + fmt_vals(v["b"]), f"gap {f2(v['gap'])}, needs {f2(v['need'])}"
    elif v["form"] == "paired": vals, test = fmt_vals(v["d"]), f"closest to zero {f2(v['closest'])}, spread {f2(v['spread'])}"
    else: vals, test = fmt_vals(v["values"]) + " against " + f2(v["number"]), f"closest {f2(v['closest'])}, spread {f2(v['spread'])}"
    rows.append(f"<tr><td>{v['what']}</td><td>{vals}</td><td>{v['form']}</td><td>{test}</td><td>{v['verdict']}</td></tr>")
P["verdict_rows"] = "".join(rows)
cn = [v["what"] for v in VER_LOG if v["verdict"] == "cannot tell"]
P["n_cannot"] = {0: "no", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}.get(len(cn), str(len(cn)))
P["cannot_list"] = "; ".join(cn) if cn else "none"

# ---------- Advanced tab ----------
ks = [("F_M", "whole model"), ("F_C_paper_mean", "Wang et al.'s circuit, mean"), ("F_C_paper_resample", "same, resample"), ("F_C_paper_zero", "same, zero"),
      ("F_C_ours", "our circuit"), ("F_C_naive", "our 16-head naive variant"), ("F_empty_mean", "nothing kept"), ("F_noNM_mean", "model minus 3 name movers")]
P["adv_draw_head"] = "".join(f"<th class=\"n\">draw {k[4:]}</th>" for k in sorted(EV) if k.startswith("draw"))
P["adv_draw_rows"] = "".join(f"<tr><td>{lab}</td>" + "".join(f"<td class=\"n\">{f2(d[k])}</td>" for d in dr) + "</tr>" for k, lab in ks) + \
    "<tr><td>26 random heads, largest of 10</td>" + "".join(f"<td class=\"n\">{f2(max(d['F_random26']))}</td>" for d in dr) + "</tr>"
cp = {c: mean([d["class_path"][c] for d in dr]) for c in CLS}
P["adv_class_path"] = "; ".join(f"{CN_} {pct(-cp[c])}" for c, CN_ in zip(CLS, ["name movers", "backup name movers", "negative name movers (raise it by)", "S-inhibition", "induction", "duplicate-token", "previous-token"]) if c != "negative name mover") + \
    f"; the negative name movers raise it by {pct(cp['negative name mover'])}"
V1 = J("gpt2_discover_v1.json"); CNP = {"name mover": "name movers", "negative name mover": "negative name movers", "s-inhibition": "S-inhibition"}
if V1: P["adv_v1"] = "; ".join(f"{CNP[c]} {lst([pg(h) for h in V1.get(c, [])])}" for c in ("name mover", "negative name mover", "s-inhibition")) + "; no induction, duplicate-token or previous-token heads"
mrows = []
for x in ms:
    mrows.append(f"<tr><td>seed {x['seed']}</td><td class=\"n\">{f2(x['FM'])}</td><td class=\"n\">{f2(x['FC'])}</td><td class=\"n\">{f2(max(x['rand']))}</td><td class=\"n\">{f2(x['empty'])}</td>"
                 f"<td class=\"n\">{f2(x['noNM'])}</td><td class=\"n\">{f2(x['ko']['s-inhibition']['F'])}</td><td class=\"n\">{f2(max(x['comp']))}</td><td class=\"n\">{f2(x['ld0'])}</td></tr>")
P["adv_mag_rows"] = "".join(mrows)
GC = J("graph_check.json")
if GC: P.update(adv_gc_keep=f"{GC['keep_all_vs_plain']:.1e}", adv_gc_rm=f"{GC['remove_all_vs_corrupted']:.1e}", adv_gc_corr=f2(GC["corr_eap_true"]))
if GR: P.update(adv_greedy_n=str(len(GR["found"])), adv_greedy_top=", ".join(f2(f["inc"]) for f in GR["found"][:5]), adv_greedy_test=", ".join(f2(f["inc_test"]) for f in GR["found"][:10] if "inc_test" in f),
                adv_greedy_min=str(round(GR["seconds"] / 60)))
if EAP: P["adv_eap_sec"] = f1(mean([d["seconds"] for d in EAP["draws"].values()]))
if MA[0]: P["adv_macdc"] = "; ".join(f"seed {s}: " + ", ".join(f"&tau; {k}: {v['edges']} edges, heads {lst([pg(h) for h in v['heads']])} ({round(v['seconds'] / 60)} min, {v['tests']} tests)" for k, v in (MA[s] or {}).items()) for s in range(3) if MA[s])

# ---------- write ----------
D["verdicts"] = VER_LOG
if os.environ.get("L8_DRAFT"):                      # a draft build before every run has finished: missing numbers show as [pending]
    import glob, re
    for f in glob.glob(os.path.join(HERE, "..", "parts", "*.html")):
        for k in re.findall(r"@@(\w+)@@", open(f).read()): P.setdefault(k, "[pending]")
json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=1)
os.makedirs(os.path.join(HERE, "..", "parts"), exist_ok=True)
open(os.path.join(HERE, "..", "parts", "22_js_it8_data.js"), "w").write("window.IT8D=" + json.dumps(D, separators=(",", ":"), default=lambda o: round(o, 4)) + ";\n")
print(len(P), "prose keys;", len(VER_LOG), "verdicts:", [v["verdict"] for v in VER_LOG])
