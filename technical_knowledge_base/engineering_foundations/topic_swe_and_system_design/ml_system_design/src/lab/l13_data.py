"""Fill the page's numbers: out/l13.json (tokens @NAME@ in the prose) and parts/22_js_l13_data.js (window.L13), from
src/runs/l13_*.json, data/prices.json and lab/l13_calc.py. Run by build.sh: python3 -B lab/l13_data.py"""
import html
import json
import math
import os
import re
import math
import statistics

import l13_calc as K

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
load = lambda n: json.load(open(os.path.join(SRC, "runs", f"l13_{n}.json")))
F, O, B, G, C = load("flag"), load("offline"), load("fallback"), load("pasted"), K.r
n0 = lambda x: f"{round(x):,}"
pct = lambda x, d=0: f"{100 * x:.{d}f}"
T, D = {}, {}

# sections 1, 2, 4: the flag service on Postgres; the same decisions must come out of the in-memory run with the same seed
o = next(d for d in O["decisions"] if d["seed"] == F["seed"])      # the page's data set
for a, b in (("user", "model"), ("rows", "skew"), ("rule", "rule"), ("nothing", "nothing"), ("shadow_b", "live_b"), ("offline_a", "offline_a"), ("offline_b", "offline_b")):
    assert all(F[a][k] == o[b][k] for k in ("flagged", "right", "missed", "cost_per_1000")), (a, b)
N = F["live_n"]
T["N"], T["NEED"], T["NEEDP"] = n0(N), n0(F["user"]["needed"]), pct(F["user"]["needed"] / N)
for k, v in (("NOTH", "nothing"), ("RULE", "rule"), ("MOD", "user"), ("SKEW", "rows"), ("LIVEB", "shadow_b"), ("OFFA", "offline_a"), ("OFFB", "offline_b")):
    T[k] = n0(F[v]["cost_per_1000"])
T["SKD"] = "$" + str(round(F["rows"]["cost_per_1000"]) - round(F["user"]["cost_per_1000"]))
T["RU_F"], T["RU_M"] = n0(F["rule"]["flagged"]), n0(F["rule"]["missed"])
T["M_F"], T["K_F"], T["LB_M"] = n0(F["user"]["flagged"]), n0(F["rows"]["flagged"]), n0(F["shadow_b"]["missed"])
T["M_M"], T["K_M"], T["LB_END"] = n0(F["user"]["missed"]), n0(F["rows"]["missed"]), n0(F["b_missed_then_flagged_at_the_end"])
T["ACC0"] = pct(1 - F["nothing"]["needed"] / N)
T["EX_P"], T["EX_PS"] = pct(F["user"]["example4"]["chance"]), pct(F["rows"]["example4"]["chance"])
T["LAT"] = f"{sorted(x['p50'] for x in F['user']['latency_ms'])[1]:.2f}"
T["DIS"], T["SKL"] = n0(F["disagree"]), F["sklearn"]
ob, lb = [d["offline_b"]["cost_per_1000"] for d in O["decisions"]], [d["live_b"]["cost_per_1000"] for d in O["decisions"]]
T["OB_LO"], T["OB_HI"], T["LB_LO"], T["LB_HI"] = n0(min(ob)), n0(max(ob)), n0(min(lb)), n0(max(lb))
D["cost"] = [[name, F[k]["flagged"] * 2000 / N, F[k]["missed"] * 10000 / N] for name, k in
             (("nobody", "nothing"), ("the rule", "rule"), ("the model", "user"), ("the model, miscounting", "rows"))]
D["ex"] = {"p": F["user"]["example4"]["chance"], "ps": F["rows"]["example4"]["chance"]}
# section 2: this data set is the middle one of three by the cost of the skew; how the others did, and why
DS, MORE = O["decisions"], load("more")
assert sorted(d["skew"]["cost_per_1000"] for d in DS)[1] == o["skew"]["cost_per_1000"]
lost = lambda r, m, k, *_: (k - m) / (r - m)
every = MORE["skew"]                                                           # 1,000 other data sets: rule, model, skew, chance of six messages
big, small = [e for e in every if e[3] > 0.2], [e for e in every if e[3] <= 0.2]    # big: the group with three messages is flagged
assert 0.28 < len(big) / len(every) < 0.34 and min(lost(*e) for e in big) > 0.8 and max(lost(*e) for e in small) < 0.52
assert abs(statistics.median(e[2] for e in every) - o["skew"]["cost_per_1000"]) < 10
assert abs(lost(*[o[k]["cost_per_1000"] for k in ("rule", "model", "skew")]) - 1 / 3) < 0.01
T["SK_BIG"], T["SK_ALL"] = n0(len(big)), n0(len(every))
T["SK_BLO"], T["SK_BHI"], T["SK_SLO"], T["SK_SHI"] = (n0(f(e[2] for e in g)) for g in (big, small) for f in (min, max))
T["SK_LLO"] = pct(min(lost(*e) for e in big) - 0.005)                         # rounded down
T["SK_G"], T["SK_P"] = n0(o["three_messages_no_sign"]), pct(o["chance_of_six"], 1)
assert 0.19 < o["chance_of_six"] < 0.2 and abs(o["chance_of_six"] - F["rows"]["example3"]["chance"]) < 1e-4
_, _, n_, p_, s_ = o["calibration"][2]
T["CA_N"], T["CA_P"], T["CA_S"] = n0(n_), pct(p_), pct(s_)
T["CA_G"] = pct(o["chance_of_two_still"])
assert o["two_messages_still"] > 0.7 * n_
T["DI_CM"], T["DI_CL"] = n0(O["miss"] * o["only_a_flags_needed"]), n0(O["look"] * o["only_a_flags"])
assert abs((O["miss"] * o["only_a_flags_needed"] - O["look"] * o["only_a_flags"]) / o["model"]["n"] * 1000 - (o["live_b"]["cost_per_1000"] - o["model"]["cost_per_1000"])) < 0.2   # B flags nobody that A does not
T["DI_A"], T["DI_N"] = n0(o["only_a_flags"]), n0(o["only_a_flags_needed"])
assert 0.45 < o["only_a_flags_needed"] / o["only_a_flags"] < 0.55              # "about half"
# B at the end of the same conversations: the Postgres run and the in-memory run must agree, and what is still missed must look like B offline
assert F["b_missed_then_flagged_at_the_end"] == o["b_missed_then_flagged_at_the_end"] and F["disagree"] == o["disagree"]
assert abs((o["live_b"]["missed"] - o["b_missed_then_flagged_at_the_end"]) / o["live_b"]["needed"] - o["offline_b"]["missed"] / o["offline_b"]["needed"]) < 0.02
assert F["rows"]["example3"]["features"] == [6, 0, 0, 0]
assert F["user"]["example4"]["features"] == [4, 0, 0, 0] and F["rows"]["example4"]["features"] == [8, 0, 0, 0]
D["flags"] = [F["user"]["flagged"], F["rows"]["flagged"]]

# section 3: eight weeks, the same data set
w = next(l for l in O["loop"] if l["seed"] == F["seed"])["weeks"]
fo, ra = w["flagged_only"], w["with_random"]
T["BUGP"] = pct(O["synthetic"]["bug_share"])
T["LP_M3"], T["LP_M4"], T["LP_M5"] = (pct(fo[i]["missed_share"]) for i in (2, 3, 4))
T["LP_P3"], T["LP_P4"], T["LP_R5"] = pct(fo[2]["precision"]), pct(fo[3]["precision"]), pct(ra[4]["missed_share"])
T["RF3"], T["RF4"], T["RF4X"] = str(ra[2]["found_random"]), str(ra[3]["found_random"]), n0(50 * ra[3]["found_random"])
T["LP_COST"] = n0(ra[2]["cost_with_random"] - fo[2]["cost_with_random"])
T["LP_C3"], T["LP_C6"], T["LP_C6R"] = (n0(x["cost_with_random"]) for x in (fo[2], fo[5], ra[5]))
T["LP_X4"] = n0(ra[3]["missed"])
qm = lambda k: statistics.mean(x["cost"] for q in MORE["quiet"] for x in q[k])      # eight weeks without the bug, 40 data sets
assert abs(qm("flagged") - qm("complete")) < 1 and all(q["flagged"][0]["cost"] == q["complete"][0]["cost"] for q in MORE["quiet"])
assert 0.6 < statistics.mean(x["yes_in_training"] for q in MORE["quiet"] for x in q["flagged"][1:]) < 0.64
T["QF"], T["QC"] = n0(qm("flagged")), n0(qm("complete"))
T["LP_R6"], T["LP_M6"] = pct(ra[5]["missed_share"]), pct(fo[5]["missed_share"])
assert all(0.46 < x["missed_share"] < 0.52 for l in O["loop"] for x in l["weeks"]["flagged_only"][3:])
M = MORE["loop"]                            # the same eight weeks with other seeds: how sure is the repair?
lo_hi = lambda v, f=pct: (f(min(v)), f(max(v)))
wk = lambda i: [l["missed"][i] for l in M]
T["LM_N"], T["LM_5"] = str(len(M)), str(sum(x < 0.2 for x in wk(4)))
T["LM_6"] = str(sum(x < 0.2 for x in wk(5)))
assert sum(x < 0.2 for x in wk(5)) > 0.98 * len(M) and all(0.45 < x < 0.54 for l in M for x in l["alone"][3:])
T["LM_5LO"], T["LM_5HI"] = lo_hi(wk(4))
T["LM_6LO"], T["LM_6HI"] = lo_hi(wk(5))
T["LM_PLO"], T["LM_PHI"] = lo_hi([x for l in M for x in l["precision"]])
T["LM_FLO"], T["LM_FHI"] = lo_hi([x for l in M for x in l["found"][:3]], str)
T["LM_GLO"], T["LM_GHI"] = lo_hi([l["found"][3] for l in M], str)
assert int(T["LM_GLO"]) < int(T["LM_FHI"])                                     # the two ranges overlap, as the text says
tr = {k: [x[2] for x in v] for k, v in MORE["tree"].items()}                   # a decision tree in week 3, the first one trained on flagged conversations only
T["TR_F"], T["TR_C"] = n0(statistics.mean(tr["flagged"])), n0(statistics.mean(tr["complete"]))
T["TR_4"], T["TR_6"] = (n0(statistics.mean(x[i] for x in MORE["tree"]["flagged"])) for i in (3, 5))
T["TR_N"], T["TR_ALL"] = str(sum(x > 1900 for x in tr["flagged"])), str(len(tr["flagged"]))
D["loop"] = {"miss": [x["missed_share"] for x in fo], "missr": [x["missed_share"] for x in ra], "prec": [x["precision"] for x in fo],
             "found": [x["found_random"] for x in ra]}

# section 5: the middle repeat of three, by whole replies
mid = lambda k: sorted(B["cases"][k], key=lambda x: (x["whole"] / x["sent"], x["waited_over_1s"]))[1]
for a, m in (("NO", "normal"), ("FA", "fail"), ("HA", "hang"), ("CU", "cut")):
    one, two = mid(m + "_one"), mid(m + "_two")
    T[f"F_{a}1"], T[f"F_{a}2"] = (f"{x['whole']} of {x['sent']}" for x in (one, two))
    T[f"F_{a}T"] = n0(two["first_ms"]["p50"]) + " ms"
h = mid("hang_two")
T["F_HAW"], T["F_HAN"] = str(h["waited_over_1s"]), str(h["sent"])
reach = ("refused", "dns", "drop", "empty")    # four ways of getting no answer from the provider: one row in the table
for a, k, whole in (("F_RE1", "_one", 0), ("F_RE2", "_two", 1)):
    assert all(x["whole"] == whole * x["sent"] and x["waited_over_1s"] == 0 for m in reach for x in B["cases"][m + k])
    T[a] = f"{mid('drop' + k)['whole']} of {mid('drop' + k)['sent']}"
T["F_RET"] = n0(max(mid(m + "_two")["first_ms"]["p50"] for m in reach)) + " ms"
hc = [[a - h["hang_calls"][0][0], b - h["hang_calls"][0][0]] for a, b, _ in h["hang_calls"]]      # seconds after the first message
opened = sorted(b for _, b in hc)[4]
first, tests = [x for x in hc if x[0] < opened], [x for x in hc if x[0] >= opened]
assert len(hc) == h["waited_over_1s"] and tests[0][0] > first[-1][1] and all(3.9 < b[0] - a[0] < 4.6 for a, b in zip(tests, tests[1:]))
T["H_W"], T["H_K"], T["H_O"], T["H_L"], T["H_T"] = str(len(first)), str(len(tests)), f"{opened:.1f}", f"{first[-1][1]:.1f}", f"{tests[0][0]:.1f}"
re_open = sorted(b for _, b in first)[len(first) // 5 * 5 - 1]                 # every fifth failure opens it for 2 more seconds
assert 0 <= tests[0][0] - re_open - 2 < 0.15
T["H_R"] = f"{re_open:.1f}"
CS = load("cut_sim")["cut_share"]
med = statistics.median
T["CS_A"], T["CS_F"], T["CS_E"] = (pct(med(CS[k])) for k in ("as built", "a cut counts as a failure too", "judged at the end"))
lv = B["leave"]
assert lv["left"] == lv["calls_while_hanging"] and set(lv["ends"]) <= {"cancelled", "running"} and lv["main_ok_after"] == lv["sent_after"] == lv["whole_after"]
T["LV_L"], T["LV_N"], T["LV_OK"], T["LV_A"] = (str(lv[k]) for k in ("left", "sent", "main_ok_after", "sent_after"))
for k in ("fail_one", "hang_one", "refused_one", "dns_one", "drop_one", "empty_one"):
    assert all(x["credits_paid"] == 0 and x["whole"] == 0 for x in B["cases"][k])
for k in ("cut_one", "cut_two"):
    assert all(x["credits_paid"] == x["sent"] and x["whole"] == 0 for x in B["cases"][k])
src = open(os.path.join(HERE, "l13_app.py")).read()
nrm = [x["first_ms"]["p50"] for x in B["cases"]["normal_two"]]
T["F_NLO"], T["F_NHI"] = n0(min(nrm)), n0(max(nrm))
assert all(min(nrm) - 1 < x["first_ms"]["p50"] < max(nrm) + 1 for k, v in B["cases"].items() if k.endswith("_two") for x in v)
code = src[src.index("class TwoModels"):src.index("    async def aclose", src.index("class TwoModels"))].rstrip()
code = re.sub(r'\n        LAB\["prompt_chars"\][^\n]*\n        if not LAB\["fallback"\]:\n[^\n]*', "", code)
code = re.sub(r'\n        LAB\["second"\] \+= 1', "", code)
BC = load("breaker")
assert all(v["main_tried_again_later"] for v in BC["test_call"].values())
for k, v in BC["eight_in_a_row"].items():
    if k.startswith(("status", "a 200")):
        account, malformed = k[-3:] in ("401", "402", "403", "404"), k[-3:] in ("400", "422")
        ours = account or malformed
        assert v == {"user_gets": "Rejected" if malformed else "second", "calls_to_main": 8 if ours else 5, "breaker_open": not ours, "log_lines": 8 if ours else 0}
for k, v in BC["through_the_app"].items():                                     # every failure gives the credit back once; a refusal by the second is logged
    assert (v["credits_taken"], v["credits_back"], v["key_freed"]) == (1, 1, 1), k
    assert any(x.startswith("second provider refused us") for x in v["log"]) == ("second 40" in k or "second 422" in k), k
assert {"main 400", "main 422", "main 500, second 401", "main 500, second 402", "main 500, second 403", "main 500, second 404"} <= set(BC["through_the_app"])
T["BC_N"] = str(len(BC["test_call"]))
assert "LAB" not in code
T["CODE_FB"] = html.escape(code, quote=False)

# section 6 and 7: arithmetic
T["GP_L"] = f"{2 * K.G * 24 / 1e5:.5f}"
gpus = lambda m: max(2, math.ceil(math.ceil(m / K.L6["messages_per_day"] * K.L6["peak_per_s"] / K.L6["good_replies_per_gpu_s"]) * 1.5))   # as in the figure
assert gpus(1e5) == gpus(C["even_haiku"]) == 2 and gpus(1e7) == K.L6["gpus"]
T["OUTSH"] = pct(C["out_share"])
T["AVG"], T["LIM_R"] = n0(K.L6["messages_per_day"] / 86400), n0(C["limits"]["rpm"])
LM = K.P["limits"]
assert LM["rpm"] < C["limits"]["rpm"] < 1.05 * LM["rpm"] and C["limits"]["itpm"] < LM["itpm"] and C["limits"]["otpm"] > 1.5 * LM["otpm"]
T["PA_G"] = n0(G["paste"]["message_chars"] / 4)
T["LIM_I"] = f"{C['limits']['itpm'] / 1e6:.1f}"
T["CROSS"] = n0(round(C["even_haiku"], -4))
T["PA_R"] = n0((G["line"]["prompt_chars"][1] - 2 * G["line"]["message_chars"]) / 4)
T["LIM_O"] = f"{C['limits']['otpm'] / 1e6:.1f}"
for k, v in (("PA_L", "line"), ("PA_P", "paste")):
    T[k] = n0(round(sum(G[v]["prompt_chars"]) / 4, -2))
    assert G[v]["credits"] == 12
cv = C["conv"]
T["CV_B"], T["CV_A"], T["CV_S"] = f"{cv['usd_before']:.4f}", f"{cv['usd_after']:.4f}", pct(1 - cv["usd_after"] / cv["usd_before"])
T["CV_O"], T["CV_IB"], T["CV_IA"] = f"{cv['usd_before'] - cv['in_before']:.4f}", f"{cv['in_before']:.4f}", f"{cv['in_after']:.4f}"
T["CV_IS"] = pct(1 - cv["in_after"] / cv["in_before"])
D["conv"] = {k: [{"in": x["in"], "c": x["cached"], "usd": x["usd"]} for x in cv[k]] for k in ("before", "after")}
T["RT_S"], T["RT_H"] = pct(C["router"]["saves"]), pct(C["router"]["hard_to_small"])
D["bill"] = {"sonnet": C["reply"]["sonnet"], "haiku": C["reply"]["haiku"], "gpu": K.G * 24, "good": K.L6["good_replies_per_gpu_s"],
             "peak": K.L6["peak_per_s"] / (K.L6["messages_per_day"] / 86400)}
# Advanced A1
D["all"] = {"decisions": [{k: v["cost_per_1000"] for k, v in d.items() if isinstance(v, dict)} for d in O["decisions"]]}
rows = "".join("<tr><td>" + name + "</td>" + "".join(f"<td class=\"n\">${n0(d[k]['cost_per_1000'])}</td>" for d in O["decisions"]) + "</tr>" for name, k in
               (("Flag nobody", "nothing"), ("The rule", "rule"), ("Model A, online", "model"), ("Model A, replies counted too", "skew"),
                ("Model A, offline", "offline_a"), ("Model B, offline", "offline_b"), ("Model B, online", "live_b")))
T["A1_SEEDS"] = rows
T["A1_FB"] = "".join("<tr><td>" + name + "</td>" + "".join(f"<td class=\"n\">{x['whole']} of {x['sent']}</td>" for x in B["cases"][k]) +
                     "<td class=\"n\">" + ", ".join(str(x["waited_over_1s"]) for x in B["cases"][k]) + "</td></tr>" for name, k in
                     (("works, one provider", "normal_one"), ("works, fallback", "normal_two"), ("refuses, one provider", "fail_one"), ("refuses, fallback", "fail_two"),
                      ("connection refused, one provider", "refused_one"), ("connection refused, fallback", "refused_two"), ("name not found, one provider", "dns_one"), ("name not found, fallback", "dns_two"),
                      ("line dropped, one provider", "drop_one"), ("line dropped, fallback", "drop_two"),
                      ("no token, one provider", "empty_one"), ("no token, fallback", "empty_two"),
                      ("hangs, one provider", "hang_one"), ("hangs, fallback", "hang_two"), ("breaks off, one provider", "cut_one"), ("breaks off, fallback", "cut_two")))
T["COEF"] = ", ".join(f"{k} {v}" for k, v in F["coef"].items())
T["ICPT"] = str(F["intercept"])

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"tokens": T}, open(os.path.join(SRC, "out/l13.json"), "w"), indent=1)
open(os.path.join(SRC, "parts/22_js_l13_data.js"), "w").write("// written by src/lab/l13_data.py from src/runs/ and data/prices.json; do not edit\nwindow.L13=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(json.dumps(T, indent=1))
