"""make_l7_data.py: from out/condensed.json, out/wired_l7.json and out/example_losses.json (the runs), write
out/prose.json (every number the page's text uses, as @@key@@) and ../parts/22_js_it7_data.js (the figures' data).
Plain Python (no libraries). Rounding: exact decimals, half up. Ranges are over seeds (magpie-attn2 0 to 4, magpie 0 to 2).
The verdict rule (lesson 1): two groups count when the gap of their means is at least 3 times the larger range; against a
fixed number, when every seed lies beyond it by more than the seeds' range; paired (same seeds), when every per-seed
difference has the same sign and lies beyond 0 by more than the differences' range."""
import json, os
from decimal import Decimal, ROUND_HALF_UP

H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
C = json.load(open(os.path.join(O, "condensed.json"))); W = json.load(open(os.path.join(O, "wired_l7.json")))
EXL = json.load(open(os.path.join(O, "example_losses.json")))
A2 = [f"attn2_s{i}" for i in range(5)]; MG = [f"magpie_s{i}" for i in range(3)]
TPS = 512 * 256                                              # tokens per step (magpie and magpie-attn2)

def f(v, d=2):
    r = str(Decimal(repr(v)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
    return r[1:] if r.startswith("-") and not r.strip("-0.") else r          # no "-0.00"
def rng(vals, d=2):
    a, b = f(min(vals), d), f(max(vals), d); return a if a == b else f"{a} to {b}"
def big(n): return f"{int(n):,}"
def rngi(vals):
    a, b = big(round(min(vals))), big(round(max(vals))); return a if a == b else f"{a} to {b}"
P = {}
def last(run): return C["runs"][run]["curve"][-1]
def cur(run): return {c["step"]: c for c in C["runs"][run]["curve"]}
def interp(run, key, step):
    cv = C["runs"][run]["curve"]
    for a, b in zip(cv, cv[1:]):
        if a["step"] <= step <= b["step"]:
            t = (step - a["step"]) / (b["step"] - a["step"]); return a[key] + t * (b[key] - a[key])
    return cv[-1][key]
def cross(run, frac, key="prefix_I"):
    cv = C["runs"][run]["curve"]; fin = cv[-1][key]; tgt = frac * fin
    for a, b in zip(cv, cv[1:]):
        if a[key] < tgt <= b[key]: return a["step"] + (tgt - a[key]) / (b[key] - a[key]) * (b["step"] - a["step"])
verdicts = []
def verdict(name, form, a, b=None):
    if form == "paired":
        d = [x - y for x, y in zip(a, b)]; sp = max(d) - min(d)
        ok = (all(x > 0 for x in d) or all(x < 0 for x in d)) and min(abs(x) for x in d) > sp
        verdicts.append(dict(name=name, form=form, a=[f(x, 3) for x in a], b=[f(x, 3) for x in b], test="differences " + " / ".join(f(x, 3) for x in d) + "; their spread " + f(sp, 3), ok=ok))
    elif form == "fixed":
        d = [x - b for x in a]; sp = max(a) - min(a)
        ok = (all(x > 0 for x in d) or all(x < 0 for x in d)) and min(abs(x) for x in d) > sp
        verdicts.append(dict(name=name, form="against a fixed number", a=[f(x, 3) for x in a], b=f(b, 3), test="seeds minus it " + " / ".join(f(x, 3) for x in d) + "; spread " + f(sp, 3), ok=ok))
    else:
        ma, mb = sum(a) / len(a), sum(b) / len(b); sp = max(max(a) - min(a), max(b) - min(b))
        ok = abs(ma - mb) >= 3 * sp
        verdicts.append(dict(name=name, form="two groups", a=[f(x, 3) for x in a], b=[f(x, 3) for x in b], test="gap " + f(abs(ma - mb), 3) + "; 3 x spread " + f(3 * sp, 3), ok=ok))
    return verdicts[-1]["ok"]

# ---- opening: the code prompt ----
for k, runs in (("mg", MG), ("a2", A2)):
    fi = [C["runs"][r]["final"]["none"]["first"] for r in runs]; se = [C["runs"][r]["final"]["none"]["second"] for r in runs]
    un = [C["runs"][r]["untrained"]["none"]["second"] for r in runs]; unf = [C["runs"][r]["untrained"]["none"]["first"] for r in runs]
    P[k + "_first"], P[k + "_second"], P[k + "_untr"], P[k + "_untr_first"] = rng(fi), rng(se), rng(un), rng(unf)
    P[k + "_bare_first"] = rng([last(r)["first_bare"] for r in runs]); P[k + "_bare_second"] = rng([last(r)["second_bare"] for r in runs])
P["lnV"] = "9.01"
ex = C["example"]; s1, s2, L = ex["s1"], ex["s2"], ex["L"]
P["ex_first"] = f(sum(EXL["magpie_s0@7539"][s1:s1 + L - 1]) / (L - 1)); P["ex_second"] = f(sum(EXL["magpie_s0@7539"][s2:s2 + L - 1]) / (L - 1))
P["ex_untr_second"] = f(sum(EXL["magpie_s0@0"][s2:s2 + L - 1]) / (L - 1))
P["n_seq"] = "100"; P["code_len"] = "30"; P["tps"] = big(TPS)

# ---- 1 previous-token head ----
P["w_prev11"] = f(W["prev"]["1.1"], 3); P["w_prev12"] = f(W["prev"]["1.2"], 3)
P["a2_Pnames"] = ", ".join(C["runs"][r]["P"] for r in A2); P["mg_Pnames"] = ", ".join(C["runs"][r]["P"] for r in MG)
P["a2_prevP"] = rng([last(r)["prev_P"] for r in A2]); P["mg_prevP"] = rng([last(r)["prev_P"] for r in MG])
P["a2_prevP0"] = f(last("attn2_s0")["prev_P"])
def others_prev(r, block0=True):
    h = C["runs"][r]["heads"][str(C["runs"][r]["curve"][-1]["step"])]["prev"]; pl, ph = [int(x) - 1 for x in C["runs"][r]["P"].split(".")]
    return max(v for l, row in enumerate(h) for hh, v in enumerate(row) if (l, hh) != (pl, ph))
P["a2_prev_other"] = rng([others_prev(r) for r in A2])
P["untr_prev"] = rng([C["runs"][r]["curve"][0]["prev_P"] for r in A2 + MG], 3)
verdict("1: previous-token score of P, trained against its own untrained start (magpie-attn2)", "paired", [last(r)["prev_P"] for r in A2], [C["runs"][r]["curve"][0]["prev_P"] for r in A2])
# P's attention on the display code, previous token
pp = C["runs"]["attn2_s0"]["patterns"][str(C["runs"]["attn2_s0"]["curve"][-1]["step"])]["P"]
P["ex_prevP_code"] = f(sum(pp[i][i - 1] for i in range(s1 + 1, s1 + L)) / (L - 1))

# ---- 2 induction head ----
P["a2_Inames"] = ", ".join(C["runs"][r]["I"] for r in A2); P["mg_Inames"] = ", ".join(C["runs"][r]["I"] for r in MG)
P["a2_prefI"] = rng([last(r)["prefix_I"] for r in A2]); P["mg_prefI"] = rng([last(r)["prefix_I"] for r in MG])
P["a2_prefI0"] = f(last("attn2_s0")["prefix_I"])
P["untr_pref"] = rng([C["runs"][r]["curve"][0]["prefix_I"] for r in A2 + MG], 3)
P["w_pref21"] = f(W["prefix"]["2.1"], 3)
pi = C["runs"]["attn2_s0"]["patterns"][str(C["runs"]["attn2_s0"]["curve"][-1]["step"])]["I"]
q = s2 + 2; P["ex_q_tok"] = ex["tokens"][q].strip(); P["ex_k_tok"] = ex["tokens"][s1 + 3].strip()
P["ex_qk"] = f(pi[q][s1 + 3]); P["ex_q_same"] = f(pi[q][s1 + 2])
P["ex_stripe"] = f(sum(pi[s2 + j][s1 + j + 1] for j in range(1, L)) / (L - 1))
verdict("2: prefix-matching score of I, trained against its own untrained start (magpie-attn2)", "paired", [last(r)["prefix_I"] for r in A2], [C["runs"][r]["curve"][0]["prefix_I"] for r in A2])

# ---- 3 scores and ablation ----
P["a2_copyI"] = rng([last(r)["copying_I"] for r in A2]); P["mg_copyI"] = rng([last(r)["copying_I"] for r in MG])
def heads_final(r, k):
    return C["runs"][r]["heads"][str(C["runs"][r]["curve"][-1]["step"])][k]
def other_max(r, k, who="I"):
    h = heads_final(r, k); il, ih = [int(x) - 1 for x in C["runs"][r][who].split(".")]
    return max(v for l, row in enumerate(h) for hh, v in enumerate(row) if (l, hh) != (il, ih))
P["a2_pref_other"] = rng([other_max(r, "prefix_framed") for r in A2]); P["a2_copy_other"] = rng([other_max(r, "copying") for r in A2])
P["untr_copy"] = rng([max(max(row) for row in C["runs"][r]["heads"]["0"]["copying"]) for r in A2 + MG], 3)
P["copy_chance"] = "0.001"
P["w_copy21"] = f(W["copying"]["2.1"]); P["mg_over"] = "; ".join(f"seed {r[-1]}: " + ", ".join(C["runs"][r]["over_0_3"]) for r in MG)
P["s3_26_pref"] = f(heads_final("attn2_s3", "prefix_framed")[1][5])
P["mg_n_over"] = rng([len(C["runs"][r]["over_0_3"]) for r in MG], 0)
fin = {r: C["runs"][r]["final"] for r in A2 + MG}
def Ik(r): return C["runs"][r]["I"]
def Pk(r): return C["runs"][r]["P"]
P["a2_abl_I"] = rng([fin[r]["single"][Ik(r)] for r in A2]); P["a2_abl_P"] = rng([fin[r]["single"][Pk(r)] for r in A2])
P["s3_26_abl"] = f(fin["attn2_s3"]["single"]["2.6"])
P["a2_abl_PI"] = rng([fin[r]["P_and_I"]["second"] for r in A2])
rp = [x["second"] for r in A2 for x in fin[r]["random_pairs"]]; P["a2_rand"] = rng(rp); P["a2_rand_max"] = f(max(rp))
med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2
P["a2_rand_med"] = rng([med([x["second"] for x in fin[r]["random_pairs"]]) for r in A2])
P["a2_other_single"] = rng([max(v for k, v in fin[r]["single"].items() if k not in (Ik(r), Pk(r))) for r in A2])
verdict("3: second-copy loss, P and I removed against the median of 20 random pairs (magpie-attn2, same seeds)", "paired",
        [fin[r]["P_and_I"]["second"] for r in A2], [med([x["second"] for x in fin[r]["random_pairs"]]) for r in A2])
P["untr_abl_PI"] = rng([C["runs"][r]["untrained"]["P_and_I"]["second"] for r in A2])
P["mg_abl_I"] = rng([fin[r]["single"][Ik(r)] for r in MG]); P["mg_abl_PI"] = rng([fin[r]["P_and_I"]["second"] for r in MG])
P["mg_abl_all"] = rng([fin[r]["all_over_0_3"] for r in MG]); P["mg_abl_rand_all"] = rng([x for r in MG for x in fin[r]["random_sets_same_size"]])
P["mg_abl_rand_med"] = rng([med(fin[r]["random_sets_same_size"]) for r in MG])
verdict("3: second-copy loss, every head over 0.3 removed against the median of 20 random sets of the same size (magpie, same seeds)", "paired",
        [fin[r]["all_over_0_3"] for r in MG], [med(fin[r]["random_sets_same_size"]) for r in MG])
P["w_abl21_p"] = f(W["ablate"]["2.1"]["p_right"]); P["w_base_p"] = f(W["base"]["p_right"]); P["w_abl21_acc"] = f(W["ablate"]["2.1"]["acc"])
P["w_abl_both_acc"] = f(W["ablate"]["2.1+2.2"]["acc"]); P["w_abl11_acc"] = f(W["ablate"]["1.1"]["acc"])

# ---- 4 K-composition ----
for p in "qkv":
    P[f"w_path_{p}_acc"] = f(W["paths_head_11"][p]["acc"]); P[f"w_path_{p}_p"] = f(W["paths_head_11"][p]["p_right"]); P[f"w_path_{p}_pref"] = f(W["paths_head_11"][p]["prefix_21"], 3)
    P[f"a2_path_{p}"] = rng([fin[r]["paths"][p]["P_second"] for r in A2]); P[f"a2_path_{p}_pref"] = rng([fin[r]["paths"][p]["P_prefix_I"] for r in A2])
    P[f"a2_pathall_{p}"] = rng([fin[r]["paths"][p]["before_second"] for r in A2]); P[f"a2_pathall_{p}_pref"] = rng([fin[r]["paths"][p]["before_prefix_I"] for r in A2])
    P[f"mg_path_{p}"] = rng([fin[r]["paths"][p]["P_second"] for r in MG]); P[f"mg_pathall_{p}"] = rng([fin[r]["paths"][p]["before_second"] for r in MG])
base = [fin[r]["none"]["second"] for r in A2]
verdict("4: second-copy loss, P removed from I's key only, against nothing removed (magpie-attn2)", "paired", [fin[r]["paths"]["k"]["P_second"] for r in A2], base)
verdict("4: second-copy loss, P removed from I's query only, against nothing removed (magpie-attn2)", "paired", [fin[r]["paths"]["q"]["P_second"] for r in A2], base)
verdict("4: P removed from the key against from the query (magpie-attn2)", "paired", [fin[r]["paths"]["k"]["P_second"] for r in A2], [fin[r]["paths"]["q"]["P_second"] for r in A2])
prefbase = [last(r)["prefix_I"] for r in A2]
verdict("4: I's prefix-matching score, P removed from I's key only, against nothing removed (magpie-attn2)", "paired", [fin[r]["paths"]["k"]["P_prefix_I"] for r in A2], [fin[r]["none"]["prefix_I"] if "prefix_I" in fin[r]["none"] else last(r)["prefix_I"] for r in A2])
verdict("4: I's prefix-matching score, P removed from the key against from the query (magpie-attn2)", "paired", [fin[r]["paths"]["k"]["P_prefix_I"] for r in A2], [fin[r]["paths"]["q"]["P_prefix_I"] for r in A2])
P["a2_vdiff"] = f(max(abs(fin[r]["paths"]["v"]["P_second"] - fin[r]["none"]["second"]) for r in A2), 3)

# ---- 5 the phase change ----
win = {}
for r in A2 + MG:
    a, m, b = cross(r, .1), cross(r, .5), cross(r, .9); win[r] = (a, m, b)
def slope(r, key, lo, hi):
    pts = [(x["step"], x[key]) for x in C["runs"][r]["log"] if lo <= x["step"] <= hi]
    n = len(pts); mx = sum(p[0] for p in pts) / n; my = sum(p[1] for p in pts) / n
    return -sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts) * 100
sl = {}
for r in A2 + MG:
    a, _, b = win[r]; w = b - a
    sl[r] = {k: (slope(r, k, a - w, a), slope(r, k, a, b), slope(r, k, b, b + w)) for k in ("loss", "ts", "code")}
for k, runs in (("a2", A2), ("mg", MG)):
    P[k + "_w10"] = rngi([win[r][0] for r in runs]); P[k + "_w50"] = rngi([win[r][1] for r in runs]); P[k + "_w90"] = rngi([win[r][2] for r in runs])
    P[k + "_wid"] = rngi([win[r][2] - win[r][0] for r in runs])
    P[k + "_w50_tok"] = rng([win[r][1] * TPS / 1e6 for r in runs], 0)
    for part in ("loss", "ts", "code"):
        for i, nm in enumerate(("before", "in", "after")):
            P[f"{k}_sl_{part}_{nm}"] = rng([sl[r][part][i] for r in runs], 3)
P["a2_w50_each"] = ", ".join(big(round(win[r][1])) for r in A2)
P["mg_w50_each"] = ", ".join(big(round(win[r][1])) for r in MG)
P["bump_ok_loss"] = str(sum(sl[r]["loss"][1] > sl[r]["loss"][0] for r in A2 + MG))
verdict("5: code documents' loss slope inside the window against the window before it (magpie-attn2)", "paired", [sl[r]["code"][1] for r in A2], [sl[r]["code"][0] for r in A2])
verdict("5: code documents' loss slope inside the window against the window before it (magpie)", "paired", [sl[r]["code"][1] for r in MG], [sl[r]["code"][0] for r in MG])
verdict("5: code documents' loss slope inside the window against the window after it (magpie-attn2)", "paired", [sl[r]["code"][1] for r in A2], [sl[r]["code"][2] for r in A2])
verdict("5: code documents' loss slope inside the window against the window after it (magpie)", "paired", [sl[r]["code"][1] for r in MG], [sl[r]["code"][2] for r in MG])
verdict("5: whole training loss slope inside the window against the window before it (all 8 runs)", "paired", [sl[r]["loss"][1] for r in A2 + MG], [sl[r]["loss"][0] for r in A2 + MG])
verdict("5: step where I reaches half its final score, magpie-attn2 against magpie", "groups", [win[r][1] for r in A2], [win[r][1] for r in MG])
# Pythia
py = C["pythia"]
for s in py:
    d = {x["step"]: x for x in py[s]}
    P[f"py{s}_512_best"] = f(d[512]["best"]); P[f"py{s}_1000_best"] = f(d[1000]["best"]); P[f"py{s}_end_best"] = f(d[143000]["best"])
    P[f"py{s}_1000_n"] = str(d[1000]["n_over_0_3"]); P[f"py{s}_end_n"] = str(d[143000]["n_over_0_3"]); P[f"py{s}_nh"] = str(d[0]["n_heads"])
    P[f"py{s}_512_gap"] = f(d[512]["gap"]); P[f"py{s}_1000_gap"] = f(d[1000]["gap"]); P[f"py{s}_end_gap"] = f(d[143000]["gap"])
    for st in (0, 512, 1000, 143000): P[f"py{s}_{st}_icl"] = f(d[st]["icl"])
P["py_best_512"] = rng([x["best"] for s in py for x in py[s] if x["step"] == 512]); P["py_best_1000"] = rng([x["best"] for s in py for x in py[s] if x["step"] == 1000])
P["py_gap_512"] = rng([x["gap"] for s in py for x in py[s] if x["step"] == 512]); P["py_gap_1000"] = rng([x["gap"] for s in py for x in py[s] if x["step"] == 1000])
P["py_icl_512"] = rng([x["icl"] for s in py for x in py[s] if x["step"] == 512]); P["py_icl_1000"] = rng([x["icl"] for s in py for x in py[s] if x["step"] == 1000])
P["py_icl_end"] = rng([x["icl"] for s in py for x in py[s] if x["step"] == 143000])
pc = C["pythia_check"]; P["pyc_world"] = f(pc["step33000_ids<50000_nostart"]); P["pyc_start"] = f(pc["step33000_ids<50000_start"])
P["pyc_ours"] = f(pc["step33000_ids<20000_start"]); P["pyc_ours_nostart"] = f(pc["step33000_ids<20000_nostart"])
P["py70_33000_gap"] = f({x["step"]: x for x in py["70m"]}[33000]["gap"])

# ---- 6 ICL score ----
for k, runs in (("a2", A2), ("mg", MG)):
    P[k + "_icl_end"] = rng([last(r)["icl"] for r in runs]); P[k + "_icl_I_end"] = rng([last(r)["icl_I"] for r in runs])
    P[k + "_icl_PI_end"] = rng([last(r)["icl_PI"] for r in runs])
    P[k + "_icl_rand"] = rng([x for r in runs for x in fin[r]["icl"]["random_pairs"]])
    P[k + "_icl_at10"] = rng([interp(r, "icl", win[r][0]) for r in runs]); P[k + "_icl_at90"] = rng([interp(r, "icl", win[r][2]) for r in runs])
    P[k + "_icl_share10"] = rng([100 * interp(r, "icl", win[r][0]) / last(r)["icl"] for r in runs], 0)
    P[k + "_icl_500"] = rng([cur(r)[500]["icl"] for r in runs])
P["mg_icl_big_end"] = rng([last(r)["icl_big"] for r in MG])
verdict("6: change of the ICL score inside the window against the same number of steps just before it (magpie-attn2)", "paired",
        [interp(r, "icl", win[r][2]) - interp(r, "icl", win[r][0]) for r in A2], [interp(r, "icl", win[r][0]) - interp(r, "icl", max(0, 2 * win[r][0] - win[r][2])) for r in A2])
verdict("6: ICL score with I removed against nothing removed, end of training (magpie-attn2)", "paired", [last(r)["icl_I"] for r in A2], [last(r)["icl"] for r in A2])
verdict("6: ICL score at the end of training against its own untrained start (magpie-attn2)", "paired", [last(r)["icl"] for r in A2], [cur(r)[0]["icl"] for r in A2])
verdict("6: ICL score at the end of training against its own untrained start (magpie)", "paired", [last(r)["icl"] for r in MG], [cur(r)[0]["icl"] for r in MG])
verdict("6: ICL score at step 500, before the window, against its own untrained start (magpie-attn2)", "paired", [cur(r)[500]["icl"] for r in A2], [cur(r)[0]["icl"] for r in A2])
P["untr_icl"] = rng([cur(r)[0]["icl"] for r in A2 + MG])
P["icl_win_change"] = rng([interp(r, "icl", win[r][2]) - interp(r, "icl", win[r][0]) for r in A2])
P["icl_before_change"] = rng([interp(r, "icl", win[r][0]) - interp(r, "icl", max(0, 2 * win[r][0] - win[r][2])) for r in A2])
P["nat_share"] = f(C["runs"]["attn2_s0"]["nat_share_with_copy"])
P["nat_untr"] = rng([cur(r)[0]["nat_after_I"] for r in A2], 3)
P["nat_500"] = rng([cur(r)[500]["nat_after_I"] for r in A2], 3); P["nat_500_no1"] = rng([cur(r)[500]["nat_after_I"] for r in A2 if r != "attn2_s1"], 3)
P["nat_end"] = rng([last(r)["nat_after_I"] for r in A2], 3); P["nat_other_end"] = rng([last(r)["nat_after_other"] for r in A2], 3)
P["nat_s1_500"] = f(cur("attn2_s1")[500]["nat_after_I"], 3); P["nat_s1_3000"] = f(cur("attn2_s1")[3000]["nat_after_I"], 3)
P["pref_500"] = rng([cur(r)[500]["prefix_I"] for r in A2], 3)
P["icl_I_500"] = rng([cur(r)[500]["icl_I"] for r in A2 if r != "attn2_s1"]); P["icl_500_no1"] = rng([cur(r)[500]["icl"] for r in A2 if r != "attn2_s1"])
P["s1_icl_I_2000"] = f(cur("attn2_s1")[2000]["icl_I"]); P["s1_icl_2000"] = f(cur("attn2_s1")[2000]["icl"])

P["verdict_rows"] = "".join(f"<tr><td>{v['name']}</td><td>{' / '.join(v['a'])}</td><td>{v['b'] if isinstance(v['b'], str) else ' / '.join(v['b'])}</td><td>{v['form']}</td><td>{v['test']}</td><td>{'counts' if v['ok'] else 'cannot tell'}</td></tr>" for v in verdicts)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)

# ---- figure data ----
def mat(m, d=3): return [[float(f(v, d)) for v in row] for row in m]
D = dict(example=dict(tokens=ex["tokens"], s1=s1, s2=s2, L=L, loss_mg=EXL["magpie_s0@7539"], loss_mg0=EXL["magpie_s0@0"]),
         wired=dict(tokens=["<start>"] + [f"t{t}" for t in W["example"][1:]], s1=1, s2=13, L=12, pat={k: mat(v) for k, v in W["patterns"].items()}),
         runs={})
for r in A2 + MG:
    R = C["runs"][r]; lastst = str(R["curve"][-1]["step"])
    e = dict(I=R["I"], P=R["P"], curve=[{k: c[k] for k in ("step", "prefix_I", "copying_I", "prev_P", "second", "icl", "icl_I", "nat_after_I")} for c in R["curve"]],
             heads={w: {k: mat(v) for k, v in R["heads"][w].items()} for w in R["heads"]}, final_step=lastst,
             win=[round(x) for x in win[r]], log=[[x["step"], round(x["loss"], 4), round(x["code"], 4), round(x["ts"], 4)] for x in R["log"]],
             patI=mat(R["patterns"][lastst]["I"]), patP=mat(R["patterns"][lastst]["P"]),
             paths={p: R["final"]["paths"][p]["P_second"] for p in "qkv"}, base=R["final"]["none"]["second"], first=R["final"]["none"]["first"])
    if r == "attn2_s0": e["anim"] = {s: mat(v["I"], 2) for s, v in R["patterns"].items()}
    D["runs"][r] = e
D["pythia"] = py
open(os.path.join(H, "..", "parts", "22_js_it7_data.js"), "w").write("// written by src/l7/make_l7_data.py from src/l7/out/*.json; do not edit by hand\nwindow.IT7D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(P), "keys;", sum(v["ok"] for v in verdicts), "of", len(verdicts), "verdicts count")
for v in verdicts: print(("COUNTS " if v["ok"] else "cannot ") + v["name"] + " | " + v["test"])

# ---- added: section 5 extra keys (second-copy loss at the window's edges; Pythia steps in tokens) ----
for k, runs in (("a2", A2), ("mg", MG)):
    P[k + "_sec_w10"] = rng([interp(r, "second", win[r][0]) for r in runs]); P[k + "_sec_w90"] = rng([interp(r, "second", win[r][2]) for r in runs])
    P[k + "_copy_w10"] = rng([interp(r, "copying_I", win[r][0]) for r in runs]); P[k + "_copy_w90"] = rng([interp(r, "copying_I", win[r][2]) for r in runs])
    P[k + "_copyI_500"] = rng([cur(r)[500]["copying_I"] for r in runs])
    P[k + "_wid_pct"] = rng([100 * (win[r][2] - win[r][0]) / C["runs"][r]["curve"][-1]["step"] for r in runs], 0)
P["py_tok_512"] = f(512 * 2097152 / 1e9); P["py_tok_1000"] = f(1000 * 2097152 / 1e9)
P["a2_w10_tok"] = rng([win[r][0] * TPS / 1e6 for r in A2], 0); P["a2_w90_tok"] = rng([win[r][2] * TPS / 1e6 for r in A2], 0)
P["mg_w10_tok"] = rng([win[r][0] * TPS / 1e6 for r in MG], 0); P["mg_w90_tok"] = rng([win[r][2] * TPS / 1e6 for r in MG], 0)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print("extra:", {k: P[k] for k in P if k.startswith(("a2_sec", "mg_sec", "a2_copy_w", "mg_copy_w", "a2_copyI_500", "mg_copyI_500", "py_tok", "a2_wid_pct", "mg_wid_pct", "a2_w10_tok", "a2_w90_tok", "mg_w10_tok", "mg_w90_tok"))})
P["a2s0_prev_w10"] = f(interp("attn2_s0", "prev_P", win["attn2_s0"][0])); P["a2s0_prev_end"] = f(last("attn2_s0")["prev_P"])
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)

# ---- Advanced A1: every headline number per seed ----
RR = A2 + MG
rows = [("induction head I", lambda r: C["runs"][r]["I"]), ("previous-token head P", lambda r: C["runs"][r]["P"]),
        ("previous-token score of P", lambda r: f(last(r)["prev_P"])), ("prefix-matching score of I", lambda r: f(last(r)["prefix_I"])),
        ("copying score of I", lambda r: f(last(r)["copying_I"])), ("first copy, nats", lambda r: f(fin[r]["none"]["first"])),
        ("second copy, nats", lambda r: f(fin[r]["none"]["second"])), ("second copy, I removed", lambda r: f(fin[r]["single"][Ik(r)])),
        ("second copy, P removed", lambda r: f(fin[r]["single"][Pk(r)])), ("second copy, P and I removed", lambda r: f(fin[r]["P_and_I"]["second"])),
        ("second copy, median of 20 random pairs", lambda r: f(med([x["second"] for x in fin[r]["random_pairs"]]))),
        ("second copy, worst random pair", lambda r: f(max(x["second"] for x in fin[r]["random_pairs"]))),
        ("P out of I's key: second copy", lambda r: f(fin[r]["paths"]["k"]["P_second"])), ("P out of I's key: prefix score of I", lambda r: f(fin[r]["paths"]["k"]["P_prefix_I"])),
        ("P out of I's query: second copy", lambda r: f(fin[r]["paths"]["q"]["P_second"])), ("P out of I's value: second copy", lambda r: f(fin[r]["paths"]["v"]["P_second"])),
        ("all earlier heads out of I's key: second copy", lambda r: f(fin[r]["paths"]["k"]["before_second"])),
        ("window: step at 10% / 50% / 90%", lambda r: " / ".join(big(round(x)) for x in win[r])),
        ("code loss fall per 100 steps: before / in / after", lambda r: " / ".join(f(x, 3) for x in sl[r]["code"])),
        ("whole loss fall per 100 steps: before / in / after", lambda r: " / ".join(f(x, 3) for x in sl[r]["loss"])),
        ("in-context learning score, end", lambda r: f(last(r)["icl"])), ("ICL score, I removed", lambda r: f(last(r)["icl_I"])),
        ("ICL score, P and I removed", lambda r: f(last(r)["icl_PI"])), ("ICL score at step 500", lambda r: f(cur(r)[500]["icl"])),
        ("bare repeat (no frame): first / second copy", lambda r: f(last(r)["first_bare"]) + " / " + f(last(r)["second_bare"])),
        ("bare repeat: best prefix score", lambda r: f(last(r)["best_bare"]))]
P["adv_table"] = "".join("<tr><td>" + n + "</td>" + "".join(f'<td class="n">{g(r)}</td>' for r in RR) + "</tr>" for n, g in rows)
P["adv_head"] = "".join(f'<th class="n">{"attn2" if r.startswith("attn2") else "magpie"} s{r[-1]}</th>' for r in RR)
def bare_cross(r):
    cv = C["runs"][r]["curve"]; fv = cv[-1]["best_bare"]
    for a, b in zip(cv, cv[1:]):
        if a["best_bare"] < 0.5 * fv <= b["best_bare"]: return b["step"]
P["a2_bare_half"] = rngi([bare_cross(r) for r in A2]); P["mg_bare_half"] = rngi([bare_cross(r) for r in MG])
P["a2_best_bare"] = rng([last(r)["best_bare"] for r in A2]); P["mg_best_bare"] = rng([last(r)["best_bare"] for r in MG])
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print("adv", P["a2_bare_half"], P["mg_bare_half"], P["a2_best_bare"], P["mg_best_bare"])
pc = C["pythia_check"]
P["pyc_end_world"] = f(pc["step143000_ids<50000_nostart"]); P["pyc_end_start"] = f(pc["step143000_ids<50000_start"])
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)

# ---- after the expert review (2027-01-02) ----
def margin(r):
    h = heads_final(r, "prev"); v = sorted((x for row in h for x in row), reverse=True); return v[0] - v[1]
P["a2_prev_margin"] = rng([margin(r) for r in A2]); P["mg_prev_margin"] = rng([margin(r) for r in MG])
P["mg_abl_rand_max"] = f(max(x for r in MG for x in fin[r]["random_sets_same_size"]))
HO = json.load(open(os.path.join(O, "heldout.json"))); HA = [r for r in A2 if r in HO]; HM = [r for r in MG if r in HO]
P["ho_sameI"] = str(sum(HO[r]["I_A"] == HO[r]["I_B"] == C["runs"][r]["I"] for r in HO)); P["ho_n"] = str(len(HO))
P["ho_a2_PI"] = rng([HO[r]["abl_PI"] for r in HA]); P["ho_a2_rand_max"] = f(max(HO[r]["rand_pairs_max"] for r in HA))
P["ho_a2_path_k"] = rng([HO[r]["path_k"][0] for r in HA]); P["ho_a2_path_k_pref"] = rng([HO[r]["path_k"][1] for r in HA])
P["ho_a2_path_q"] = rng([HO[r]["path_q"][0] for r in HA]); P["ho_a2_path_v"] = rng([HO[r]["path_v"][0] for r in HA])
P["ho_mg_big"] = rng([HO[r]["abl_big"] for r in HM]); P["ho_mg_rand_max"] = f(max(max(HO[r]["rand_sets"]) for r in HM))
P["ho_mg_seeds"] = ", ".join(r[-1] for r in HM)
PS = json.load(open(os.path.join(O, "pythia_sep.json")))
for st in (5000, 33000, 143000):
    P[f"pys_{st}_second"] = f(PS[f"step{st}_start"]["second"]); P[f"pys_{st}_first"] = f(PS[f"step{st}_start"]["first"])
pyd = {s: {x["step"]: x for x in py[s]} for s in py}
for st in (5000, 33000, 143000): P[f"py70_{st}_second"] = f(pyd["70m"][st]["second"])
P["py160_end_second"] = f(pyd["160m"][143000]["second"]); P["py160_5000_second"] = f(pyd["160m"][5000]["second"])
P["py410_end_second"] = f(pyd["410m"][143000]["second"])
P["w_nvocab"] = "20"
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print({k: P[k] for k in P if k.startswith(("a2_prev_margin", "mg_prev_margin", "mg_abl_rand_max", "ho_", "pys_", "py70_5", "py70_3", "py70_1", "py160", "py410_end", "a2_wid_pct"))})

# ---- round 2 (cold read): per-model tables in sections 5 and 6 ----
def inwin(r): return sum(1 for c in C["runs"][r]["curve"] if win[r][0] < c["step"] < win[r][2])
P["a2_nck"] = rngi([inwin(r) for r in A2]); P["mg_nck"] = rngi([inwin(r) for r in MG])
P["py_wid_pct"] = f(100 * (1000 - 512) / 143000)
P["py_tokens_total"] = big(round(143000 * 2097152 / 1e9))
P["tokens_total"] = big(round(7539 * TPS / 1e6))
P["a2_pref_w10"] = rng([interp(r, "prefix_I", win[r][0]) for r in A2]); P["a2_pref_w90"] = rng([interp(r, "prefix_I", win[r][2]) for r in A2])
P["mg_pref_w10"] = rng([interp(r, "prefix_I", win[r][0]) for r in MG]); P["mg_pref_w90"] = rng([interp(r, "prefix_I", win[r][2]) for r in MG])
P["a2_untr_icl"] = rng([cur(r)[0]["icl"] for r in A2]); P["mg_untr_icl"] = rng([cur(r)[0]["icl"] for r in MG])
P["py_untr_icl"] = rng([pyd[s][0]["icl"] for s in pyd]); P["py_icl_I_na"] = "not run"
P["mg_icl_rand_end"] = P["mg_icl_rand"]
P["mg_nat_end"] = rng([last(r)["nat_after_I"] for r in MG], 3); P["mg_nat_other_end"] = rng([last(r)["nat_after_other"] for r in MG], 3)
P["mg_nat_500"] = rng([cur(r)[500]["nat_after_I"] for r in MG], 3)
verdict("5: whole training loss slope inside the window against the window before it (magpie-attn2)", "paired", [sl[r]["loss"][1] for r in A2], [sl[r]["loss"][0] for r in A2])
verdict("5: whole training loss slope inside the window against the window before it (magpie)", "paired", [sl[r]["loss"][1] for r in MG], [sl[r]["loss"][0] for r in MG])
verdicts[:] = [v for v in verdicts if "(all 8 runs)" not in v["name"]]
P["verdict_rows"] = "".join(f"<tr><td>{v['name']}</td><td>{' / '.join(v['a'])}</td><td>{v['b'] if isinstance(v['b'], str) else ' / '.join(v['b'])}</td><td>{v['form']}</td><td>{v['test']}</td><td>{'counts' if v['ok'] else 'cannot tell'}</td></tr>" for v in verdicts)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print({k: P[k] for k in ("a2_nck", "mg_nck", "py_wid_pct", "py_tokens_total", "tokens_total", "a2_pref_w10", "a2_pref_w90", "mg_pref_w10", "mg_pref_w90", "a2_untr_icl", "mg_untr_icl", "py_untr_icl", "mg_nat_end", "mg_nat_other_end", "mg_nat_500")})
for v in verdicts[-2:]: print(v["name"], v["ok"], v["test"])

# ---- round 3 ----
def runner(r):
    h = heads_final(r, "prev"); L = sorted(((v, f"{l + 1}.{k + 1}") for l, row in enumerate(h) for k, v in enumerate(row)), reverse=True); return L[1]
P["a2_runner_names"] = ", ".join(runner(r)[1] for r in A2); P["a2_runner_score"] = rng([runner(r)[0] for r in A2])
P["a2_runner_abl"] = rng([fin[r]["single"][runner(r)[1]] for r in A2])
P["a2_wid_tok"] = rng([(win[r][2] - win[r][0]) * TPS / 1e6 for r in A2], 0); P["mg_wid_tok"] = rng([(win[r][2] - win[r][0]) * TPS / 1e6 for r in MG], 0)
P["py_wid_tok"] = f((1000 - 512) * 2097152 / 1e9)
P["mg_s2_copy_w90"] = f(interp("magpie_s2", "copying_I", win["magpie_s2"][2])); P["mg_s2_copy_peak"] = f(max(c["copying_I"] for c in C["runs"]["magpie_s2"]["curve"]))
P["mg_s2_copy_end"] = f(last("magpie_s2")["copying_I"])
verdict("6: ICL score at the end of training, I removed against the median random pair (magpie-attn2)", "paired", [last(r)["icl_I"] for r in A2], [med(fin[r]["icl"]["random_pairs"]) for r in A2])
P["a2_icl_rand_med"] = rng([med(fin[r]["icl"]["random_pairs"]) for r in A2])
P["verdict_rows"] = "".join(f"<tr><td>{v['name']}</td><td>{' / '.join(v['a'])}</td><td>{v['b'] if isinstance(v['b'], str) else ' / '.join(v['b'])}</td><td>{v['form']}</td><td>{v['test']}</td><td>{'counts' if v['ok'] else 'cannot tell'}</td></tr>" for v in verdicts)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print({k: P[k] for k in ("a2_runner_names", "a2_runner_score", "a2_runner_abl", "a2_wid_tok", "mg_wid_tok", "py_wid_tok", "mg_s2_copy_w90", "mg_s2_copy_peak", "mg_s2_copy_end", "a2_icl_rand_med", "a2_untr_icl")}); print(verdicts[-1]["ok"], verdicts[-1]["test"])

d = [fin[r]["paths"]["k"]["P_second"] - fin[r]["none"]["second"] for r in A2]
P["a2_pathk_min"] = f(min(d), 1); P["a2_pathk_spread"] = f(max(d) - min(d), 1)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)

for r in ("magpie_s0", "magpie_s1"):
    cv = C["runs"][r]["curve"]; pk = max(cv, key=lambda c: c["copying_I"])
    P[r + "_copy_peak"] = f(pk["copying_I"]); P[r + "_copy_peak_step"] = big(pk["step"]); P[r + "_copy_end"] = f(cv[-1]["copying_I"])
dd = [last(r)["icl_I"] - last(r)["icl"] for r in MG]
verdict("6: ICL score, top induction head removed against nothing removed (magpie)", "paired", [last(r)["icl_I"] for r in MG], [last(r)["icl"] for r in MG])
P["verdict_rows"] = "".join(f"<tr><td>{v['name']}</td><td>{' / '.join(v['a'])}</td><td>{v['b'] if isinstance(v['b'], str) else ' / '.join(v['b'])}</td><td>{v['form']}</td><td>{v['test']}</td><td>{'counts' if v['ok'] else 'cannot tell'}</td></tr>" for v in verdicts)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print({k: P[k] for k in P if "copy_peak" in k or k.endswith("_copy_end")}, verdicts[-1]["ok"], verdicts[-1]["test"])
B1 = [r for r in A2 if runner(r)[1].startswith("1.")]
P["a2_runner_b1_seeds"] = ", ".join(r[-1] for r in B1); P["a2_runner_b1_names"] = ", ".join(runner(r)[1] for r in B1)
P["a2_runner_b1_abl"] = rng([fin[r]["single"][runner(r)[1]] for r in B1]); P["a2_runner_b1_P"] = rng([fin[r]["single"][Pk(r)] for r in B1])
P["a2_runner_b2_seeds"] = " and ".join(r[-1] for r in A2 if r not in B1)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
print({k: P[k] for k in P if k.startswith("a2_runner")})

verdict("5: at step 500, the induction head's copying score against its prefix-matching score (magpie-attn2)", "paired", [cur(r)[500]["copying_I"] for r in A2], [cur(r)[500]["prefix_I"] for r in A2])
verdict("6: ICL score, every head over 0.3 removed against nothing removed (magpie)", "paired", [last(r)["icl_big"] for r in MG], [last(r)["icl"] for r in MG])
P["verdict_rows"] = "".join(f"<tr><td>{v['name']}</td><td>{' / '.join(v['a'])}</td><td>{v['b'] if isinstance(v['b'], str) else ' / '.join(v['b'])}</td><td>{v['form']}</td><td>{v['test']}</td><td>{'counts' if v['ok'] else 'cannot tell'}</td></tr>" for v in verdicts)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0)
for v in verdicts[-2:]: print(v["ok"], v["test"])
