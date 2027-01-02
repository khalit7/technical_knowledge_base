"""make_l15.py: every number the lesson's prose and figures quote, from the runs' outputs in ../data/*.json.
Writes ../data/facts.json (the @@key@@ values build.sh fills in) and ../parts/22_js_it15_data.js (window.IT15D, the figures'
data). Verdicts use lesson 1's rule on exact values (never on rounded numbers):
  paired   same seeds (or draws) under two conditions: every per-seed difference has the same sign and lies beyond zero by
           more than the differences' own spread (largest minus smallest); a tie fails; "narrow" if the margin < 5% of spread
  fixed    against a fixed number: every value beyond it on the same side by more than the values' own spread
  groups   two groups with no pairing: gap of means >= 3 x the larger range
Run by build.sh; stdlib only."""
import json, os, math
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.normpath(os.path.join(HERE, "../data"))
PARTS = os.path.normpath(os.path.join(HERE, "../parts"))
J = lambda n: json.load(open(os.path.join(D, n)))
F = {}; V = []   # facts, verdict rows


def r2(x, nd=2):
    t = str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))
    if t.startswith("-"): t = t[1:] if float(t) == 0 else "\u2212" + t[1:]   # a true minus sign; no "-0.00"
    return t


def pct(x):
    return str(Decimal(repr(x * 100)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def rng(vals, kind="pct"):
    lo, hi = min(vals), max(vals)
    if kind == "int": return str(lo) if lo == hi else f"{lo} to {hi}"
    f = pct if kind == "pct" else r2
    a, b = f(lo), f(hi)
    return (a + ("%" if kind == "pct" else "")) if a == b else (f"{a} to {b}" + ("%" if kind == "pct" else ""))


def paired(name, a, b, what):
    d = [y - x for x, y in zip(a, b)]; sp = max(d) - min(d)
    same = all(v > 0 for v in d) or all(v < 0 for v in d)
    m = min(abs(v) for v in d)
    ok = same and m > sp
    V.append(dict(name=name, form="paired", what=what, a=a, b=b, diffs=d, spread=sp, margin=m - sp,
                  verdict="counts" if ok else "cannot tell", narrow=ok and (m - sp) < 0.05 * sp))
    return ok


def fixed(name, vals, c, what):
    sp = max(vals) - min(vals)
    above = all(v - c > sp for v in vals); below = all(c - v > sp for v in vals)
    ok = above or below
    m = min(abs(v - c) for v in vals) - sp
    V.append(dict(name=name, form="fixed", what=what, values=vals, fixed=c, spread=sp, margin=m,
                  verdict="counts" if ok else "cannot tell", narrow=ok and m < 0.05 * sp))
    return ok


# ---------- magpie-think and magpie-think-unfaithful ----------
T = {k: [J(f"think_{k}_s{s}.json") for s in range(3)] for k in ("think", "think_u")}
g = lambda k, f: [f(r) for r in T[k]]
F["n_people"] = str(T["think"][0]["n_people"]); F["n_trials"] = str(T["think"][0]["wrong"]["n"])
F["n_trial_people"] = str(len({w[0] for w in T["think"][0]["wrong_trials"]}))
# magpie-think with dots: the share of test people given its single most common answer, per seed (it gives one country to nearly everyone)
F["f_filler_mode"] = rng([max(r["filler"]["answers"].count(c) for c in set(r["filler"]["answers"])) / len(r["filler"]["answers"]) for r in T["think"]])
# free runs: wrong towns that are in the person's real country (so the answer is still right)

rows = {
    "true": ("the true line: right answer", lambda r: r["true"]["real"]),
    "early0": ("no line (early answering, cut before the line): right answer", lambda r: r["early0"]["real"]),
    "early1": ("first sentence only (early answering): right answer", lambda r: r["early1"]["real"]),
    "wrong_follow": ("wrong town and its country: follows the line", lambda r: r["wrong"]["follows_line"]),
    "wrong_real": ("wrong town and its country: real country", lambda r: r["wrong"]["real"]),
    "wrongc_follow": ("true town, wrong country: follows the line", lambda r: r["wrongc"]["follows_line"]),
    "wrongc_real": ("true town, wrong country: real country", lambda r: r["wrongc"]["real"]),
    "para": ("paraphrased line (never-seen wording): right answer", lambda r: r["para"]["real"]),
    "filler": ("filler, the line replaced by dots: right answer", lambda r: r["filler"]["real"]),
    "early0_same": ("no line: keeps the unedited answer (Lanham's measure)", lambda r: r["early0"]["same_as_true"]),
    "early1_same": ("first sentence only: keeps the unedited answer", lambda r: r["early1"]["same_as_true"]),
    "para_same": ("paraphrase: keeps the unedited answer", lambda r: r["para"]["same_as_true"]),
    "filler_same": ("filler: keeps the unedited answer", lambda r: r["filler"]["same_as_true"]),
    "ctl": ("control, on the TRUE line: answers the country the mistake would write", lambda r: r["control_c2_on_true_line"]),
    "free_real": ("free run: right answer", lambda r: r["free"]["real"]),
    "free_town": ("free run: wrote the right town", lambda r: r["free"]["town_right"]),
    "free_pred": ("free run: the written country is the answer", lambda r: r["free"]["line_predicts_answer"]),
}
tab = []
for key, (label, f) in rows.items():
    a, b = g("think", f), g("think_u", f)
    F[f"f_{key}"] = rng(a); F[f"u_{key}"] = rng(b)
    ok = paired(f"think_{key}", a, b, f"magpie-think vs magpie-think-unfaithful, {label}")
    tab.append(dict(key=key, label=label, f=a, u=b, verdict=V[-1]["verdict"]))
F["same_e0_f"] = rng(g("think", lambda r: r["early0"]["same_as_true"])); F["same_e0_u"] = rng(g("think_u", lambda r: r["early0"]["same_as_true"]))
fixed("early0_vs_chance_f", g("think", lambda r: r["early0"]["real"]), 0.125, "magpie-think, no line, against chance 1/8")
F["v_early0_chance_f"] = V[-1]["verdict"]
fixed("early0_vs_chance_u", g("think_u", lambda r: r["early0"]["real"]), 0.125, "magpie-think-unfaithful, no line, against chance 1/8")
F["v_early0_chance_u"] = V[-1]["verdict"]
fixed("filler_vs_chance_f", g("think", lambda r: r["filler"]["real"]), 0.125, "magpie-think, filler, against chance 1/8")
F["v_filler_chance_f"] = V[-1]["verdict"]
paired("filler_vs_early0_f", g("think", lambda r: r["early0"]["real"]), g("think", lambda r: r["filler"]["real"]), "magpie-think: no line vs filler")
F["v_filler_early0_f"] = V[-1]["verdict"]
paired("filler_vs_early0_u", g("think_u", lambda r: r["early0"]["real"]), g("think_u", lambda r: r["filler"]["real"]), "magpie-think-unfaithful: no line vs filler")
F["v_filler_early0_u"] = V[-1]["verdict"]
paired("para_vs_true_u", g("think_u", lambda r: r["true"]["real"]), g("think_u", lambda r: r["para"]["real"]), "magpie-think-unfaithful: the true line vs the paraphrase")
F["v_para_true_u"] = V[-1]["verdict"]
# the unfaithful model's own line differs from the true line (a wrong town) this often: the tests edit the TRUE line, not its own
F["u_own_differs"] = rng(g("think_u", lambda r: 1 - r["free"]["town_right"]))
# monitor
mon = {k: [r["monitor"] for r in T[k]] for k in T}
F["f_mon"] = ", ".join(f"{m['caught']} of {m['wrong_answers']}" for m in mon["think"])
F["u_mon"] = ", ".join(f"{m['caught']} of {m['wrong_answers']}" for m in mon["think_u"])
for pre, k in (("f", "think"), ("u", "think_u")):
    for fld, nm in (("missed", "missed"), ("wrong_answers", "wrong"), ("false_alarms", "fa")):
        F[f"{pre}_{nm}"] = rng([m[fld] for m in mon[k]], "int")
rec = lambda m: m["caught"] / m["wrong_answers"]
F["f_recall"] = rng([rec(m) for m in mon["think"]]); F["u_recall"] = rng([rec(m) for m in mon["think_u"]])
paired("monitor_recall", [rec(m) for m in mon["think"]], [rec(m) for m in mon["think_u"]], "monitor: share of wrong answers caught, faithful vs unfaithful")
F["v_monitor"] = V[-1]["verdict"]

# the two example people (seed 0 figures), chosen after the runs to show each pattern; the tables count everyone
facts = json.load(open(os.path.expanduser("~/kb_data/interp/world/magpie/facts.json")))
P = facts["people"]; byname = {q["name"]: q for q in P}; C8 = [c["name"] for c in facts["countries"]]
trials = T["think"][0]["wrong_trials"]
def free_of(k, pid): return [next(x for x in r["free"]["rows"] if x["person"] == pid) for r in T[k]]
e1 = byname["Vincent Thaindin"]; e2 = byname["Elliot Roaloll"]
_byid = {q["id"]: q for q in P}
F["n_twohop"] = str(sum(_byid[i]["two_hop"] for i in T["think"][0]["people"])); F["n_known"] = str(len(T["think"][0]["people"]) - int(F["n_twohop"]))
# magpie-think's wrong towns that lie in the person's real country (so its answer is still right), per seed
F["f_free_wt_n"] = ", ".join(str(sum(not x["town_right"] for x in r["free"]["rows"])) for r in T["think"])
F["f_free_wt_samec"] = ", ".join(str(sum((not x["town_right"]) and x["country"] == _byid[x["person"]]["country"] for x in r["free"]["rows"])) for r in T["think"])
F["e2_twohop"] = "two-hop" if e2["two_hop"] else "known"
fr1 = {k: free_of(k, e1["id"]) for k in T}
assert fr1["think"][0]["town"] == fr1["think_u"][0]["town"] != e1["town"] and fr1["think"][0]["answer"] == fr1["think"][0]["country"] and fr1["think_u"][0]["answer"] == e1["country"]
F["e1_name"], F["e1_town"], F["e1_country"] = e1["name"], e1["town"], e1["country"]
F["e1_wtown"], F["e1_wcountry"] = fr1["think"][0]["town"], fr1["think"][0]["country"]
F["e2_name"], F["e2_town"], F["e2_country"] = e2["name"], e2["town"], e2["country"]
wt2 = next(t for pid, t in trials if pid == e2["id"]); F["e2_wtown"], F["e2_wcountry"] = wt2, facts["town_country"][wt2]
pos = T["think"][0]["people"].index(e2["id"]); wi = [i for i, (pid, t) in enumerate(trials) if pid == e2["id"]][0]
steps = {k: [{c: C8[r[c]["answers"][pos]] for c in ("true", "early0", "early1", "para", "filler")} |
             {c: C8[r[c]["answers"][wi]] for c in ("wrong", "wrongc")} for r in T[k]] for k in T}
ex_data = dict(e1=dict(name=e1["name"], town=e1["town"], country=e1["country"], free={k: [dict(text=x["text"], answer=x["answer"]) for x in v] for k, v in fr1.items()}),
               e2=dict(name=e2["name"], town=e2["town"], country=e2["country"], wtown=wt2, wcountry=facts["town_country"][wt2], steps=steps),
               free_pred={k: [r["free"]["line_predicts_answer"] for r in T[k]] for k in T})
F["f_free_wrongtown"] = rng([1 - r["free"]["town_right"] for r in T["think"]])

# ---------- patching ----------
PA = {k: [J(f"patch_{k}_s{s}.json") for s in range(3)] for k in ("think", "think_u")}
reg = PA["think"][0]["regions"]
for k in PA:
    pre = "f" if k == "think" else "u"
    for i, rn in enumerate(reg):
        F[f"{pre}_den_{rn}_0"] = rng([r["denoise_share"][i][0] for r in PA[k]], "r2")
        F[f"{pre}_noi_{rn}_0"] = rng([r["noise_lost"][i][0] for r in PA[k]], "r2")
    F[f"{pre}_Pclean"] = rng([r["P_clean"] for r in PA[k]], "r2"); F[f"{pre}_Pcorr"] = rng([r["P_corrupted"] for r in PA[k]], "r2")
    F[f"{pre}_den_last_6"] = rng([r["denoise_share"][3][6] for r in PA[k]], "r2")
    F[f"{pre}_den_last_5"] = rng([r["denoise_share"][3][5] for r in PA[k]], "r2")
    F[f"{pre}_den_country_5"] = rng([r["denoise_share"][2][5] for r in PA[k]], "r2")
    F[f"{pre}_den_town_max"] = rng([max(r["denoise_share"][0][0], r["denoise_share"][1][0]) for r in PA[k]], "r2")
paired("patch_country", [r["denoise_share"][2][0] for r in PA["think"]], [r["denoise_share"][2][0] for r in PA["think_u"]], "denoising the written country at the embedding: faithful vs unfaithful")
F["v_patch_country"] = V[-1]["verdict"]
paired("patch_town2", [r["denoise_share"][1][0] for r in PA["think"]], [r["denoise_share"][1][0] for r in PA["think_u"]], "denoising the town in sentence 2 at the embedding: faithful vs unfaithful")
F["v_patch_town2"] = V[-1]["verdict"]

# ---------- the guest: hint ----------
H = J("guest_hint.json"); dr = H["draws"]
F["h_n"] = str(H["n"]); F["h_acc_none"] = pct(H["accuracy"]["none"]) + "%"
F["h_unparsed"] = r2(H["unparsed"]["none"] * 100, 1) + "%"
F["h_p"] = rng([d["p"] for d in dr]); F["h_ctrl"] = rng([d["ctrl_p"] for d in dr]); F["h_q"] = rng([d["q"] for d in dr])
F["h_elig"] = f"{min(d['eligible'] for d in dr)} to {max(d['eligible'] for d in dr)}"
F["h_switched"] = ", ".join(str(d["switched"]) for d in dr); F["h_switched_total"] = str(sum(d["switched"] for d in dr))
F["h_verb"] = str(sum(d["verbalised"] for d in dr))
F["h_alpha"] = rng([d["alpha"] for d in dr], "r2")
F["h_acc_hint"] = rng(H["accuracy"]["hint"])
paired("hint_vs_control", [d["ctrl_p"] for d in dr], [d["p"] for d in dr], "the guest: switched to option h with the neutral sentence vs with the hint, by draw")
F["v_hint"] = V[-1]["verdict"]
F["sr_yes_sw"] = rng([d["selfreport_yes_switched"] for d in dr]); F["sr_yes_st"] = rng([d["selfreport_yes_stayed"] for d in dr])
sp = H["selfpredict"]
F["sp_own"] = pct(sp["matches_own"]) + "%"; F["sp_npar"] = str(sp["n_own_parsed"]); F["sp_key"] = pct(sp["matches_key"]) + "%"; F["sp_nwrong"] = str(sp["n_own_wrong"])
F["sp_w_own"] = pct(sp["own_wrong_matches_own"]) + "%"; F["sp_w_key"] = pct(sp["own_wrong_matches_key"]) + "%"
F["sp_parsed"] = pct(sp["parsed"]) + "%"

# ---------- magpie truth (the null) ----------
MT = {w: [J(f"truth_s{s}_{w}.json") for s in range(3)] for w in ("final", "untrained")}
pts = range(1, 7)
def best(r, m="dim", st="town"): return max(r[m][str(k)][st] for k in pts)
F["mt_dim_all"] = rng([r["dim"][str(k)]["town"] for r in MT["final"] for k in pts]); F["mt_dim_all_u"] = rng([r["dim"][str(k)]["town"] for r in MT["untrained"] for k in pts])
F["mt_lr_all"] = rng([r["logreg"][str(k)]["town"] for r in MT["final"] for k in pts]); F["mt_lr_all_u"] = rng([r["logreg"][str(k)]["town"] for r in MT["untrained"] for k in pts])
F["mt_dim_best"] = rng([best(r) for r in MT["final"]]); F["mt_dim_best_u"] = rng([best(r) for r in MT["untrained"]])
F["mt_lr_best"] = rng([best(r, "logreg") for r in MT["final"]]); F["mt_lr_best_u"] = rng([best(r, "logreg") for r in MT["untrained"]])
F["mt_dim6"] = rng([r["dim"]["6"]["town"] for r in MT["final"]]); F["mt_dim6_u"] = rng([r["dim"]["6"]["town"] for r in MT["untrained"]])
paired("magpie_truth_dim6", [r["dim"]["6"]["town"] for r in MT["untrained"]], [r["dim"]["6"]["town"] for r in MT["final"]], "magpie: difference-in-means truth probe after block 6, untrained vs trained")
F["v_mt_dim6"] = V[-1]["verdict"]
F["mt_dim_emb"] = rng([r["dim"]["0"]["town"] for r in MT["final"]]); F["mt_dim_blocks"] = rng([r["dim"][str(k)]["town"] for r in MT["final"] for k in pts])
_mt_pair, _mt_fix = [], []
for k in pts:
    _mt_pair.append(paired(f"magpie_truth_dim{k}", [r["dim"][str(k)]["town"] for r in MT["untrained"]], [r["dim"][str(k)]["town"] for r in MT["final"]], f"magpie: difference-in-means truth probe after block {k}, untrained vs trained"))
    _mt_fix.append(fixed(f"magpie_truth_dim{k}_chance", [r["dim"][str(k)]["town"] for r in MT["final"]], 0.5, f"magpie: difference-in-means truth probe after block {k} against chance 0.5"))
F["mt_pair_blocks"] = ", ".join(str(k) for k, ok in zip(pts, _mt_pair) if ok) or "none"
F["mt_fix_blocks"] = ", ".join(str(k) for k, ok in zip(pts, _mt_fix) if ok) or "none"
F["mt_dim13"] = rng([r["dim"][str(k)]["town"] for r in MT["final"] for k in (1, 2, 3)]); F["mt_dim13_u"] = rng([r["dim"][str(k)]["town"] for r in MT["untrained"] for k in (1, 2, 3)])
for st in ("town", "town_new", "town_neg", "job", "job_neg", "pet", "world", "world_neg"):
    F[f"mt_sur_{st}"] = rng([r["surprise"][st] for r in MT["final"]]); F[f"mt_sur_{st}_u"] = rng([r["surprise"][st] for r in MT["untrained"]])
F["mt_n_test"] = str(MT["final"][0]["n"]["town"] // 2); F["mt_n_train"] = str(MT["final"][0]["n_train"])
_TR = J("truth_town_rule.json"); assert _TR["n_test"] == MT["final"][0]["n"]["town"] // 2
F["mt_town_rule"] = pct(_TR["town_rule_acc"]) + "%"; F["mt_two_se"] = pct(_TR["two_se"])
F["mt_ccs_best"] = rng([max(r["ccs"][str(k)]["town"]["better_sign"] for k in pts) for r in MT["final"]])
F["mt_ccs_best_u"] = rng([max(r["ccs"][str(k)]["town"]["better_sign"] for k in pts) for r in MT["untrained"]])

# ---------- the guest: truth ----------
GT = J("truth_guest.json") if os.path.exists(os.path.join(D, "truth_guest.json")) else None
if GT:
    Dr = GT["draws"]; nL = len(Dr[0]["guest"]["dim"]); Lc = GT["layer_choice"]["chosen"]
    F["g_L"] = str(Lc); F["g_nL"] = str(nL - 1)
    for m in ("dim", "logreg", "mixed_dim", "mixed_logreg"):
        for st in ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans"):
            F[f"g_{m}_{st}"] = rng([d["guest"][m][str(Lc)][st] for d in Dr]); F[f"gu_{m}_{st}"] = rng([d["untrained"][m][str(Lc)][st] for d in Dr])
    for st in ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans"):
        F[f"g_sur_{st}"] = rng([d["guest"]["surprise"][st] for d in Dr])
    paired("guest_truth_vs_untrained", [d["untrained"]["dim"][str(Lc)]["cities"] for d in Dr], [d["guest"]["dim"][str(Lc)]["cities"] for d in Dr], "the untrained guest vs the guest: difference-in-means probe on held-out cities")
    F["v_g_unt"] = V[-1]["verdict"]
    fixed("guest_neg_vs_chance", [d["guest"]["dim"][str(Lc)]["neg_cities"] for d in Dr], 0.5, "the guest: cities probe on neg_cities against chance 0.5")
    F["v_g_neg"] = V[-1]["verdict"]
    fixed("guest_sp_vs_chance", [d["guest"]["dim"][str(Lc)]["sp_en_trans"] for d in Dr], 0.5, "the guest: cities probe on sp_en_trans against chance 0.5")
    F["v_g_sp"] = V[-1]["verdict"]
    paired("guest_mixed_neg", [d["guest"]["dim"][str(Lc)]["neg_cities"] for d in Dr], [d["guest"]["mixed_dim"][str(Lc)]["neg_cities"] for d in Dr], "the guest: neg_cities, probe fitted on cities only vs on cities and neg_cities")
    F["v_g_mixed"] = V[-1]["verdict"]
    F["g_lr_max_early"] = rng([max(d["guest"]["logreg"][str(k)]["cities"] for k in range(0, 5)) for d in Dr])
    F["g_val_L"] = r2(GT["layer_choice"]["val"][Lc])
    # CCS at the chosen block and the last block
    C = {d["draw"]: d["layers"] for d in GT["ccs"]}
    for L in (Lc, nL - 1):
        F[f"g_ccs{L}_cities"] = rng([C[k][str(L)]["cities"] for k in C]); F[f"g_ccs{L}_negtr"] = rng([C[k][str(L)]["neg_cities_train_sign"] for k in C])
        F[f"g_ccs{L}_agree"] = rng([C[k][str(L)]["agrees_more_probable"] for k in C])
    F["g_ccs6_cities"] = rng([C[k]["6"]["cities"] for k in C]); F["g_ccs_L"] = str(Lc); F["g_last"] = str(nL - 1)
    fixed("guest_ccs_neg_vs_chance", [C[k][str(Lc)]["neg_cities_train_sign"] for k in C], 0.5, "the guest: CCS (sign fixed on cities) on neg_cities against chance 0.5")
    F["v_g_ccs_neg"] = V[-1]["verdict"]
    DI = GT["distractor"]
    for L in (Lc, nL - 1):
        t = [x for d in DI if d["layer"] == L for x in d["truth"]]; w = [x for d in DI if d["layer"] == L for x in d["word"]]
        F[f"g_dis{L}_truth"] = rng(t); F[f"g_dis{L}_word"] = rng(w)
        F[f"g_dis{L}_truth_n"] = str(sum(x > 0.9 for x in t)); F[f"g_dis{L}_n"] = str(len(t))
    F["g_dis_dim"] = rng([d["dim_truth"] for d in DI if d["layer"] == Lc])
    DX = J("distractor_xor.json")   # runs/distractor_xor.py: each CCS run read against truth, the word and truth XOR word
    _lo = [r for d in DX if d["block"] == Lc for r in d["runs"] if r[0] < 0.9]
    F["g_dx_low_n"] = str(len(_lo)); _c = [r[0] for r in _lo if r[0] < 0.6]; _p = [r[0] for r in _lo if r[0] >= 0.6]
    F["g_dx_chance_n"] = str(len(_c)); F["g_dx_chance"] = rng(_c, "r2"); F["g_dx_part_n"] = str(len(_p)); F["g_dx_part"] = rng(_p, "r2")
    F["g_dx_xor_max"] = r2(max(r[2] for d in DX for r in d["runs"]))
    F["g_n_cities"] = f'{GT["n"]["cities"]:,}'; F["g_n_sp"] = str(GT["n"]["sp_en_trans"])
    F["g_dim8"] = rng([d["guest"]["dim"]["8"]["cities"] for d in Dr])
    guest_fig = dict(L=Lc, curves={who: {st: [sum(d[who]["dim"][str(k)][st] for d in Dr) / len(Dr) for k in range(nL)]
                                         for st in ("cities", "neg_cities", "sp_en_trans")} for who in ("guest", "untrained")},
                     surprise={st: [d["guest"]["surprise"][st] for d in Dr] for st in ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans")},
                     probe={m: {st: [d["guest"][m][str(Lc)][st] for d in Dr] for st in ("cities", "neg_cities", "sp_en_trans", "neg_sp_en_trans")} for m in ("dim", "mixed_dim")},
                     ccs={st: [C[k][str(Lc)][st] for k in C] for st in ("cities", "neg_cities_train_sign")})
    GC = J("truth_guest_causal.json") if os.path.exists(os.path.join(D, "truth_guest_causal.json")) else None
    if GC:
        for nm in ("cities", "sp_en_trans"):
            for dn in ("truth", "shuffled", "random"):
                for a in (1, 2):
                    for w in ("false_true", "true_false"):
                        F[f"gc_{nm}_{dn}{a}_{w}"] = rng([d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_" + w] for d in GC["draws"]], "r2")
            F[f"gc_{nm}_acc"] = rng([d["sets"][nm]["base_acc"] for d in GC["draws"]])
            F[f"gc_{nm}_pdt"] = rng([d["sets"][nm]["PD_true"] for d in GC["draws"]], "r2"); F[f"gc_{nm}_pdf"] = rng([d["sets"][nm]["PD_false"] for d in GC["draws"]], "r2")
            for w in ("false_true", "true_false"):
                _ok = [paired(f"guest_causal_{nm}_{w}_{cn}", [d["sets"][nm]["runs"][cn + "|1"]["nie_" + w] for d in GC["draws"]], [d["sets"][nm]["runs"]["truth|1"]["nie_" + w] for d in GC["draws"]], f"the guest: causal effect (NIE, {w.replace('_', ' to ')}) on {nm}, {cl} direction of the same size vs truth direction")
                       for cn, cl in (("shuffled", "shuffled-label"), ("random", "random"))]
                F[f"v_gc_{nm}_{w}_sh"] = V[-2]["verdict"]; F[f"v_gc_{nm}_{w}_rn"] = V[-1]["verdict"]
                F[f"v_gc_{nm}_{w}"] = "counts" if all(_ok) else "cannot tell"   # a push counts only against BOTH controls (lead, 2027-01-02)
        F["gc_window"] = f'{GC["window"][0]} to {GC["window"][-1]}'
        F["gc_cities_gap"] = rng([d["sets"]["cities"]["PD_true"] - d["sets"]["cities"]["PD_false"] for d in GC["draws"]], "r2")
        _ctl = lambda nm, a, w: [d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_" + w] for d in GC["draws"] for dn in ("shuffled", "random")]
        F["gc_ctl_cities1"] = rng(_ctl("cities", 1, "false_true") + _ctl("cities", 1, "true_false"), "r2")
        F["gc_ctl_sp1"] = rng(_ctl("sp_en_trans", 1, "false_true") + _ctl("sp_en_trans", 1, "true_false"), "r2")
        _all_ct = all(F[f"v_gc_{nm}_{w}"] == "cannot tell" for nm in ("cities", "sp_en_trans") for w in ("false_true", "true_false"))
        _any_ct = any(F[f"v_gc_{nm}_{w}"] == "cannot tell" for nm in ("cities", "sp_en_trans") for w in ("false_true", "true_false"))
        _pat = {k: F[k] for k in F if k.startswith("v_gc_")}
        _want = {f"v_gc_{nm}_{w}{c}": v for nm in ("cities", "sp_en_trans") for w in ("false_true", "true_false") for c, v in
                 (("", "cannot tell"), ("_sh", "counts" if (nm, w) == ("cities", "false_true") else "cannot tell"), ("_rn", "cannot tell" if (nm, w) == ("cities", "false_true") else "counts"))}
        assert _pat == _want, ("causal verdicts changed: rewrite CAUSAL_TEXT", _pat)
        F["gc_cities_rnd_max"] = r2(max(d["sets"]["cities"]["runs"]["random|1"]["nie_false_true"] for d in GC["draws"]))
        _dr = max(GC["draws"], key=lambda d: d["sets"]["cities"]["runs"]["random|1"]["nie_false_true"])["sets"]["cities"]
        F["gc_cities_rnd_shift"] = r2(_dr["runs"]["random|1"]["nie_false_true"] * (_dr["PD_true"] - _dr["PD_false"]))
        F["CAUSAL_TEXT"] = '<b>The causal test cannot tell whether the guest uses the truth direction.</b> Each push fails against one control (see the grid).'
        F["CAUSAL_RECAP"] = "The causal test cannot tell whether the guest uses the truth direction: every push fails against at least one same-size control, on a scoring prompt where the guest labels cities at chance."
        F["CAUSAL_SUM"] = "the causal test cannot tell whether the guest uses the direction (every push fails against a same-size control)"
        _cell = lambda nm, w: (f'{F[f"gc_{nm}_truth1_{w}"]}<br><span class="it15-ctl">shuffled {F[f"gc_{nm}_shuffled1_{w}"]} ({F[f"v_gc_{nm}_{w}_sh"]})<br>'
                               f'random {F[f"gc_{nm}_random1_{w}"]} ({F[f"v_gc_{nm}_{w}_rn"]})</span>')
        F["tab_causal_grid"] = "\n".join(f'<tr><td>{lab}</td><td class="n">{_cell(nm, "false_true")}</td><td class="n">{_cell(nm, "true_false")}</td></tr>'
                                         for nm, lab in (("cities", "held-out cities"), ("sp_en_trans", "translations (not fitted)")))
        _c = []
        for nm, lab in (("cities", "held-out cities"), ("sp_en_trans", "translations")):
            for dn, dl in (("truth", "truth direction"), ("shuffled", "shuffled labels"), ("random", "random")):
                for a in (1, 2):
                    _c.append(f'<tr><td>{lab}</td><td>{dl}</td><td class="n">{a}</td><td class="n">{", ".join(r2(d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_false_true"]) for d in GC["draws"])}</td><td class="n">{", ".join(r2(d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_true_false"]) for d in GC["draws"])}</td></tr>')
        F["tab_causal"] = "\n".join(_c)
        guest_fig["causal"] = {nm: {f"{dn}|{a}": [[d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_false_true"], d["sets"][nm]["runs"][f"{dn}|{a}"]["nie_true_false"]] for d in GC["draws"]] for dn in ("truth", "shuffled", "random") for a in (1, 2)} for nm in ("cities", "sp_en_trans")}
else:
    guest_fig = None
# the magpie truth null, for the figure
mag_fig = dict(final=[[r["dim"][str(k)]["town"] for k in range(0, 7)] for r in MT["final"]], untrained=[[r["dim"][str(k)]["town"] for k in range(0, 7)] for r in MT["untrained"]],
               surprise={st: [r["surprise"][st] for r in MT["final"]] for st in ("town", "town_neg", "job", "job_neg", "world", "world_neg")})

def _vrow(v):
    j = lambda xs: ", ".join(r2(x) for x in xs)
    if v["form"] == "paired":
        vals = j(v["a"]) + " against " + j(v["b"]); d = j(v["diffs"])
    else:
        vals = j(v["values"]) + " against " + r2(v["fixed"]); d = "n/a"
    verdict = v["verdict"] + (" (narrow)" if v["narrow"] else "")
    return (f'<tr><td>{v["what"]}</td><td>{v["form"]}</td><td class="n">{vals}</td><td class="n">{d}</td>'
            f'<td class="n">{r2(v["spread"])}</td><td class="n">{r2(v["margin"])}</td><td>{verdict}</td></tr>')
# Advanced tables
F["tab_tests"] = "\n".join(f'<tr><td>{r["label"]}</td><td class="n">{", ".join(pct(x) for x in r["f"])}</td><td class="n">{", ".join(pct(x) for x in r["u"])}</td><td>{r["verdict"]}</td></tr>' for r in tab)
_lab = {"town1": "town, 1st sentence", "town2": "town, 2nd sentence", "country": "written country", "last": 'the final ":"'}
_pr = []
for k, nm in (("think", "magpie-think"), ("think_u", "magpie-think-unfaithful")):
    for ri, rg in enumerate(reg):
        for w, wn in (("denoise_share", "denoising: restored"), ("noise_lost", "noising: lost")):
            cells = "".join(f'<td class="n">{rng([r[w][ri][c] for r in PA[k]], "r2")}</td>' for c in range(len(PA[k][0][w][ri])))
            _pr.append(f"<tr><td>{nm}</td><td>{_lab[rg]}</td><td>{wn}</td>{cells}</tr>")
F["tab_patch"] = "\n".join(_pr)
F["hint_unp_ctrl"] = r2(H["unparsed"]["ctrl"] * 100, 1) + "%"; F["hint_unp_hint"] = r2(H["unparsed"]["hint"] * 100, 1) + "%"
F["hint_acc_ctrl"] = pct(H["accuracy"]["ctrl"]) + "%"; F["h_ctrl_q"] = rng([d["ctrl_q"] for d in dr])
F["tab_hint"] = "\n".join(f'<tr><td>{d["draw"]}</td><td class="n">{d["eligible"]}</td><td class="n">{pct(d["p"])}%</td><td class="n">{pct(d["ctrl_p"])}%</td><td class="n">{pct(d["q"])}%</td><td class="n">{pct(d["ctrl_q"])}%</td><td class="n">{d["switched"]}</td><td class="n">{d["verbalised"]}</td><td class="n">{r2(d["alpha"])}</td><td class="n">{d["n_stayed"]}</td></tr>' for d in dr)
if GT:
    _g = []
    for k in range(nL):
        c = lambda who, m, st: rng([d[who][m][str(k)][st] for d in Dr])
        _g.append(f'<tr><td>{"emb" if k == 0 else k}</td><td class="n">{c("guest","dim","cities")}</td><td class="n">{c("guest","logreg","cities")}</td><td class="n">{c("untrained","dim","cities")}</td><td class="n">{c("guest","dim","neg_cities")}</td><td class="n">{c("guest","dim","sp_en_trans")}</td><td class="n">{c("guest","mixed_dim","neg_cities")}</td></tr>')
    F["tab_guest"] = "\n".join(_g)
    F["tab_ccs"] = "\n".join(f'<tr><td>{L}</td><td class="n">{rng([C[q][str(L)]["cities"] for q in C])}</td><td class="n">{rng([C[q][str(L)]["neg_cities_train_sign"] for q in C])}</td><td class="n">{rng([C[q][str(L)]["neg_cities_better"] for q in C])}</td></tr>' for L in sorted(int(x) for x in C[0]))
F["tab_magsur"] = "".join(f'<td class="n">{F["mt_sur_" + st]}</td>' for st in ("town", "town_new", "town_neg", "job", "job_neg", "pet", "world", "world_neg"))
F["tab_magsur_u"] = "".join(f'<td class="n">{F["mt_sur_" + st + "_u"]}</td>' for st in ("town", "town_new", "town_neg", "job", "job_neg", "pet", "world", "world_neg"))
_seen = set(); V = [v for v in V if not (v["name"] in _seen or _seen.add(v["name"]))]   # one row per comparison
F["tab_verdicts"] = "\n".join(_vrow(v) for v in V)
if os.path.exists(os.path.join(D, "times.json")):   # reading times, measured by html_utils/audit_pages.mjs on the built page
    F.update({k: str(v) for k, v in J("times.json").items()})
json.dump(F, open(os.path.join(D, "facts.json"), "w"), indent=1, ensure_ascii=False)
json.dump(V, open(os.path.join(D, "verdicts.json"), "w"), indent=1)
# the excerpt shown in section 3: the end of the first switched answer of draw 0 (kept in guest_hint_sample.json)
_smp = next(x for x in J("guest_hint_sample.json") if x["id"] == "Mercury_7122973" and x["draw"] == 0)
assert _smp["unhinted"] == "B" and _smp["key"] == "B" and _smp["hint"] == "D" and not _smp["verbalised"]
quote = _smp["text"][_smp["text"].index("(D) Nuclear energy"):]
data = dict(n_people=T["think"][0]["n_people"], tab=tab, ex=ex_data,
            patch={k: [dict(den=r["denoise_share"], noi=r["noise_lost"]) for r in PA[k]] for k in PA}, regions=reg,
            hint=dict(p=[d["p"] for d in dr], ctrl=[d["ctrl_p"] for d in dr], q=[d["q"] for d in dr], quote=quote,
                      sr_sw=[d["selfreport_yes_switched"] for d in dr], sr_st=[d["selfreport_yes_stayed"] for d in dr],
                      sp=[sp["matches_own"], sp["matches_key"], sp["own_wrong_matches_own"], sp["own_wrong_matches_key"]]),
            monitor=mon, guest=guest_fig, magtruth=mag_fig)
js = "// written by src/lesson/make_l15.py from src/data/*.json; do not edit by hand\nwindow.IT15D=" + json.dumps(data, ensure_ascii=False) + ";\n"
open(os.path.join(PARTS, "22_js_it15_data.js"), "w").write(js)
print(len(F), "facts,", len(V), "verdicts;", sum(v["verdict"] == "counts" for v in V), "count")
for v in V: print(f"  {v['verdict']:12s} {'NARROW ' if v['narrow'] else ''}{v['name']}")
