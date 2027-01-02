"""make_l4_data.py: every number lesson 4 prints, from the recorded runs (no model is run here).
Reads src/l4/out/*.json (lens_eval.py, train_tuned.py, const_lens.py, example.py, probe_town.py, lens_open.py) and the
world's out/numbers.json. Writes src/l4/out/prose.json (the @@key@@ values build.sh puts in the text) and
parts/22_js_it4_data.js (the figures' data). Decimals are rounded half-up with decimal.Decimal."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
W = json.load(open(os.path.join(H, "..", "..", "..", "src", "world", "out", "numbers.json")))
def f(x, n=2):
    r = str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
    return r[1:] if r.startswith("-") and not r.strip("-0.") else r
def i0(x): return f"{int(round(float(x))):,}"
def rng(xs, n=2):
    a, b = f(min(xs), n), f(max(xs), n)
    return a if a == b else f"{a} to {b}"
def trip(xs, n=2): return " / ".join(f(x, n) for x in xs)
def J(n): return json.load(open(os.path.join(O, n)))
S = (0, 1, 2); P, D = {}, {}
E = {(l, s, st): J(f"eval_{l}_s{s}_{st}.json") for l in ("logit", "tuned") for s in S for st in (7539, 0)}
# ---------------- the world's own numbers (quoted) ----------------
m = W["magpie"]
ms = [m[f"magpie_s{s}"] for s in S]
P["twohop_acc"] = rng([E[("logit", s_, 7539)]["world"]["q_twohop"]["country_first_of8"][6] for s_ in S]);   # first piece among the 8, at the output
P["twohop_trip"] = trip([x["two_hop_all"] for x in ms])
P["known_q_hi"] = rng([E[("logit", s_, 7539)]["world"][f"q_known_r{r}"]["country_first_of8"][6] for s_ in S for r in (300, 1000)])
P["town_r1000"] = rng([x["facts_trained_template"]["town"]["1000"] for x in ms])
ex = J("example.json"); pe = ex["person"]
P.update(p_name=pe["name"], p_first=pe["first"], p_town=pe["town"], p_country=pe["country"], p_rung=i0(pe["rung"]),
         p_town_tok=ex["town_tok"].strip(), p_country_tok=ex["country_tok"].strip())
picks = [ex["seeds"][str(s)]["logit_q"][6]["country_pick"] for s in S]
P["p_pick"] = picks[0] if len(set(picks)) == 1 else " / ".join(picks)
P["p_pick_same"] = "in all three seeds" if len(set(picks)) == 1 else "(seeds 0 / 1 / 2)"
P["p_town_out_rank"] = trip([ex["seeds"][str(s)]["logit_town"][6]["rank_town"] for s in S], 0)
P["p_q_town_rank6"] = trip([ex["seeds"][str(s)]["logit_q"][6]["rank_town"] for s in S], 0)
P["p_q_c8_6"] = trip([ex["seeds"][str(s)]["logit_q"][6]["country_rank8"] for s in S], 0)
for b in range(7):
    P[f"p_q_town_l{b}"] = trip([ex["seeds"][str(s)]["logit_q"][b]["rank_town"] for s in S], 0)
    P[f"p_q_town_t{b}"] = trip([ex["seeds"][str(s)]["tuned_q"][b]["rank_town"] for s in S], 0)
D["example"] = {s: {k: ex["seeds"][str(s)][k] for k in ("logit_q", "tuned_q", "logit_town")} for s in S}
k = ex["kl_example"]; D["kl_example"] = k
P.update(kx_ctx=k["context"].strip().split(". ")[-1], kx_kl=f(k["kl"]), kx_kl5=f(k["kl_top5"]), kx_next=k["next_token"].strip())
for j, r in enumerate(k["rows"]):
    P[f"kx_t{j}"] = r["tok"].strip(); P[f"kx_pf{j}"] = f(r["p_final"], 4); P[f"kx_qb{j}"] = f(r["q_b"], 4); P[f"kx_term{j}"] = f(r["term"], 3)
P["kx_top_reading"] = k["top_reading"][0][0].strip(); P["kx_top_reading_p"] = f(k["top_reading"][0][1])
# ---------------- TinyStories: KL, agreement, bias ----------------
for l in ("logit", "tuned"):
    for b in range(7):
        P[f"kl_{l}_{b}"] = rng([E[(l, s, 7539)]["ts"]["kl"][b] for s in S])
        P[f"ag_{l}_{b}"] = rng([E[(l, s, 7539)]["ts"]["top1_agree"][b] for s in S])
        P[f"bias_{l}_{b}"] = rng([E[(l, s, 7539)]["ts"]["bias"][b] for s in S])
        P[f"klu_{l}_{b}"] = rng([E[(l, s, 0)]["ts"]["kl"][b] for s in S])
        P[f"ce_{l}_{b}"] = rng([E[(l, s, 7539)]["ts"]["ce"][b] for s in S])
P["in_logit_1"] = rng([E[("logit", s, 7539)]["ts"]["top1_is_input"][1] for s in S], 3)
P["ceu_6"] = rng([E[("logit", s, 0)]["ts"]["ce"][6] for s in S])
D["ts"] = {l: {k2: [E[(l, s, 7539)]["ts"][k2] for s in S] for k2 in ("kl", "top1_agree", "bias", "ce")} for l in ("logit", "tuned")}
D["ts_u"] = {l: [E[(l, s, 0)]["ts"]["kl"] for s in S] for l in ("logit", "tuned")}
D["over"] = [E[("logit", s, 7539)]["ts"]["over"] for s in S]
C = J("const_lens.json"); P["const_kl"] = rng([C[str(s)] for s in S]); D["const"] = [C[str(s)] for s in S]
# tuned lens training: seed 0, reading 1, first and last logged batch
tl = [J(f"train_tuned_s{s}_7539.json")["log"] for s in S]
P["tr_r1_start"] = rng([t[0]["kl"][1] for t in tl]); P["tr_r1_end"] = rng([t[-1]["kl"][1] for t in tl])
P["tr_r0_start"] = rng([t[0]["kl"][0] for t in tl]); P["tr_r0_end"] = rng([t[-1]["kl"][0] for t in tl])
P["tr_steps"] = i0(J("train_tuned_s0_7539.json")["args"]["steps"])
P["tr_tokens"] = f"{J('train_tuned_s0_7539.json')['args']['steps'] * J('train_tuned_s0_7539.json')['args']['bs'] * 256 / 1e6:.1f}"
D["train_log"] = tl
# ---------------- world prompts ----------------
def wv(l, key, field, b, st=7539): return [E[(l, s, st)]["world"][key][field][b] for s in S]
for l in ("logit", "tuned"):
    for b in range(7):
        for key, nm in (("q_known_clean_known", "kn"), ("q_twohop_clean_known", "th"), ("town_known_clean_known", "tp")):
            P[f"{nm}_{l}_t8_{b}"] = rng(wv(l, key, "town_first_of_towns", b))
            P[f"{nm}_{l}_top10_{b}"] = rng(wv(l, key, "town_top10", b))
            P[f"{nm}_{l}_ctop10_{b}"] = rng(wv(l, key, "ctrl_top10", b))
            P[f"{nm}_{l}_medtown_{b}"] = rng(wv(l, key, "med_rank_town", b), 0)
            P[f"{nm}_{l}_medctrl_{b}"] = rng(wv(l, key, "med_rank_ctrl", b), 0)
        P[f"thu_{l}_c8_{b}"] = rng(wv(l, "q_twohop", "country_first_of8", b, 0))
D["world"] = {l: {key: [E[(l, s, 7539)]["world"][key] for s in S] for key in
                  ("q_known", "q_twohop", "q_known_clean_known", "q_twohop_clean_known", "town_known_clean_known")}
              for l in ("logit", "tuned")}
D["world_u"] = {l: [E[(l, s, 0)]["world"]["q_twohop"] for s in S] for l in ("logit", "tuned")}
P["n_clean_th"] = str(E[("logit", 0, 7539)]["world"]["q_twohop_clean_known"]["n"])
P["n_clean_kn"] = str(E[("logit", 0, 7539)]["world"]["q_known_clean_known"]["n"])
P["n_uniq"] = str(len(E[("logit", 0, 7539)]["uniq_towns"])); P["uniq_towns"] = ", ".join(E[("logit", 0, 7539)]["uniq_towns"])
P["n_th"] = str(E[("logit", 0, 7539)]["world"]["q_twohop"]["n"]); P["n_kn"] = str(E[("logit", 0, 7539)]["world"]["q_known"]["n"])
SS = J("stream_size.json")
P["ss_n0"] = rng([SS[str(s)]["norm"][0] for s in S], 1); P["ss_n1"] = rng([SS[str(s)]["norm"][1] for s in S], 1); P["ss_n6"] = rng([SS[str(s)]["norm"][6] for s in S], 1)
P["ss_top"] = rng([x for s in S for x in SS[str(s)]["top_over_median"][1:]], 0)
def ov(s, b, tok):
    for t, q, pf in E[("logit", s, 7539)]["ts"]["over"][b]:
        if t == tok: return q, pf
    raise SystemExit("token not in the over-weighted list: " + tok)
P["ovs_q1"] = rng([ov(s, 1, "'s")[0] for s in S], 3); P["ovs_p"] = rng([ov(s, 1, "'s")[1] for s in S], 3)
P["ovs_q4"] = rng([ov(s, 4, "'s")[0] for s in S], 3)
TS_ = J("topslot.json")
for s_ in S: P[f"slot4_{s_}"] = '"%s" for %s' % (TS_[str(s_)][4][0], f(TS_[str(s_)][4][1]))
D["topslot"] = TS_
# ---------------- probe (aside) ----------------
pr = {s: J(f"probe_town_s{s}_7539.json") for s in S if os.path.exists(os.path.join(O, f"probe_town_s{s}_7539.json"))}
if pr:
    P["probe_q6"] = rng([pr[s]["q"]["acc"][6] for s in pr]); P["probe_town6"] = rng([pr[s]["town"]["acc"][6] for s in pr])
    P["probe_q_best"] = rng([max(pr[s]["q"]["acc"]) for s in pr]); P["probe_seeds"] = ", ".join(str(s) for s in pr)
# ---------------- open models ----------------
op = J("open_pythia.json"); D["pythia"] = dict(logit=op["logit_kl"], tuned=op["tuned_kl"])
P.update(py_l_mid=f(op["logit_kl"][6]), py_t_mid=f(op["tuned_kl"][6]), py_l_last=f(op["logit_kl"][11]), py_t_last=f(op["tuned_kl"][11]),
         py_tokens=f"{op['train_tokens'] / 1e6:.1f}")
if os.path.exists(os.path.join(O, "open_guest.json")):
    og = J("open_guest.json"); D["guest"] = dict(logit=og["logit_kl"], tuned=og["tuned_kl"])
    e_l = next(x for x in og["facts_logit"] if x["fact"] == "Eiffel Tower"); e_t = next(x for x in og["facts_tuned"] if x["fact"] == "Eiffel Tower")
    import statistics as st
    ml = [st.median(x["rank"][b] for x in og["facts_logit"]) for b in range(25)]
    mt = [st.median(x["rank"][b] for x in og["facts_tuned"]) for b in range(25)]
    first = lambda r: next(b for b in range(25) if all(x == 1 for x in r[b:]))
    P.update(g_nfacts=str(len(og["facts_logit"])), g_e_l21=i0(e_l["rank"][21]), g_e_t21=i0(e_t["rank"][21]),
             g_e_l12=i0(e_l["rank"][12]), g_e_t12=i0(e_t["rank"][12]), g_e_lfirst=str(first(e_l["rank"])), g_e_tfirst=str(first(e_t["rank"])),
             g_m_l12=i0(ml[12]), g_m_t12=i0(mt[12]), g_m_l18=i0(ml[18]), g_m_t18=i0(mt[18]),
             g_kl_l12=f(og["logit_kl"][12]), g_kl_t12=f(og["tuned_kl"][12]), g_tokens=f"{og['train_tokens'] / 1e6:.1f}")
    D["guest_eiffel"] = dict(logit=e_l["rank"], tuned=e_t["rank"]); D["guest_med"] = dict(logit=ml, tuned=mt)
P = {k: v for k, v in P.items() if v is not None}
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0, sort_keys=True)
open(os.path.join(H, "..", "parts", "22_js_it4_data.js"), "w").write(
    "// written by src/l4/make_l4_data.py from src/l4/out/*.json; do not edit by hand\nwindow.IT4D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(P), "prose keys")

# ---------------- verdicts (lesson 1's rule: gap of the means >= 3 x the larger range, else "cannot tell") ----------------
def verdict(name, A, B, n=2):
    ga = round(abs(sum(A) / len(A) - sum(B) / len(B)), 9); sp = round(max(max(A) - min(A), max(B) - min(B)), 9)
    P[name + "_a"] = rng(A, n); P[name + "_b"] = rng(B, n); P[name + "_gap"] = f(ga, n); P[name + "_spread"] = f(sp, n)
    P[name + "_v"] = "counts" if ga > 0 and ga >= 3 * sp else "cannot tell"; VD[name] = dict(a=A, b=B, gap=ga, spread=sp, v=P[name + "_v"], kind="groups")
VD = {}
def verdict_fixed(name, A, x0, n=2):
    """against a fixed number: counts when every seed lies beyond x0, on the same side, by more than the group's own spread"""
    sp = round(max(A) - min(A), 9); d = [round(a - x0, 9) for a in A]
    ok = (all(v > sp for v in d) or all(-v > sp for v in d))
    P[name + "_a"] = rng(A, n); P[name + "_b"] = f(x0, 3); P[name + "_spread"] = f(sp, n); P[name + "_v"] = "counts" if ok else "cannot tell"
    VD[name] = dict(a=A, fixed=x0, spread=sp, v=P[name + "_v"], kind="fixed")
def verdict_paired(name, A, B, n=2):
    """the same seeds measured twice (here: two lenses on the same vectors): the per-seed differences against zero"""
    d = [round(a - b, 9) for a, b in zip(A, B)]; sp = round(max(d) - min(d), 9)
    ok = all(x > sp for x in d) or all(-x > sp for x in d)
    P[name + "_a"] = rng(A, n); P[name + "_b"] = rng(B, n); P[name + "_d"] = rng(d, n); P[name + "_spread"] = f(sp, n)
    P[name + "_v"] = "counts" if ok else "cannot tell"; VD[name] = dict(a=A, b=B, diff=d, spread=sp, v=P[name + "_v"], kind="paired")
def c8k(l, b, st=7539, half="known"):       # country first among the 8, rungs 100, 300, 1,000 pooled (60 people each)
    return [sum(E[(l, s, st)]["world"][f"q_{half}_r{r}"]["country_first_of8"][b] for r in (100, 300, 1000)) / 3 for s in S]
for b in range(7):
    verdict_paired(f"vkl{b}", [E[("logit", s, 7539)]["ts"]["kl"][b] for s in S], [E[("tuned", s, 7539)]["ts"]["kl"][b] for s in S])
    verdict_paired(f"vag{b}", [E[("logit", s, 7539)]["ts"]["top1_agree"][b] for s in S], [E[("tuned", s, 7539)]["ts"]["top1_agree"][b] for s in S])
    verdict_paired(f"vkn{b}", c8k("logit", b), c8k("tuned", b))                                  # known half: logit vs tuned
    verdict_paired(f"vknu{b}", c8k("tuned", b), c8k("tuned", b, 0))                              # known half tuned vs untrained
    verdict_paired(f"vth{b}", c8k("tuned", b, half="twohop"), c8k("tuned", b, 0, half="twohop")) # two-hop half vs untrained
    verdict_paired(f"vthl{b}", c8k("logit", b, half="twohop"), c8k("logit", b, 0, half="twohop"))
    for l in ("logit", "tuned"):
        verdict_fixed(f"vtown_{l}{b}", wv(l, "q_twohop_clean_known", "town_first_of_towns", b), 1 / int(P["n_uniq"]))
        verdict_fixed(f"vtownk_{l}{b}", wv(l, "q_known_clean_known", "town_first_of_towns", b), 1 / int(P["n_uniq"]))
        verdict(f"vtwn_{l}{b}", wv(l, "q_twohop_clean_known", "town_top10", b), wv(l, "q_twohop_clean_known", "ctrl_top10", b))
verdict_paired("vth_all", [E[("logit", s, 7539)]["world"]["q_twohop"]["country_first_of8"][6] for s in S], [E[("logit", s, 0)]["world"]["q_twohop"]["country_first_of8"][6] for s in S])
verdict_paired("vbias1", [E[("logit", s, 7539)]["ts"]["bias"][1] for s in S], [E[("tuned", s, 7539)]["ts"]["bias"][1] for s in S])
verdict_paired("vconst", [E[("tuned", s, 7539)]["ts"]["kl"][0] for s in S], [C[str(s)] for s in S])
D["verdicts"] = VD
for b in range(7):
    verdict_paired(f"vknl{b}", c8k("logit", b), c8k("logit", b, 0))                              # known half, logit lens vs untrained
# whole names at the output (town_output.py): teacher-forced log-probability of every town and country name
WN = {(s_, st): J(f"town_output_s{s_}_{st}.json") for s_ in S for st in (7539, 0) if os.path.exists(os.path.join(O, f"town_output_s{s_}_{st}.json"))}
if len(WN) == 6:
    def wn(half, key, st=7539, grp="known_rungs"):
        v = WN[(0, st)]["summary"][f"{half}_{grp}"][key]; return [WN[(s_, st)]["summary"][f"{half}_{grp}"][key][0] if isinstance(v, list) else WN[(s_, st)]["summary"][f"{half}_{grp}"][key] for s_ in S]
    P["wn_n"] = i0(WN[(0, 7539)]["summary"]["twohop_known_rungs"]["q_town_rank"][1])
    verdict_fixed("wn_th_town", wn("twohop", "q_town_rank"), 1 / 48)
    verdict_paired("wn_th_townu", wn("twohop", "q_town_rank"), wn("twohop", "q_town_rank", 0))
    verdict_paired("wn_th_ctry", wn("twohop", "q_country_rank"), wn("twohop", "q_country_rank", 0))
    verdict_paired("wn_kn_ctry", wn("known", "q_country_rank"), wn("known", "q_country_rank", 0))
    verdict_paired("wn_th_tp", wn("twohop", "tp_town_rank"), wn("twohop", "tp_town_rank", 0))
    P["wn_th_beats"] = rng(wn("twohop", "q_town_beats_country"), 2)
    D["wholename"] = {f"{s_}_{st}": WN[(s_, st)]["summary"] for (s_, st) in WN}
else:
    print("WARNING: whole-name results incomplete, have", sorted(WN), "; page shows PENDING")
    for k_ in ("wn_n", "wn_th_beats", "wn_th_town_a", "wn_th_tp_a"): P[k_] = "PENDING"
verdict_paired("vtownu6", wv("logit", "q_twohop_clean_known", "town_first_of_towns", 6), wv("logit", "q_twohop_clean_known", "town_first_of_towns", 6, 0))
for l_ in ("logit", "tuned"):
    for b_ in range(6):
        verdict_paired(f"vtu_{l_}{b_}", wv(l_, "q_twohop_clean_known", "town_first_of_towns", b_), wv(l_, "q_twohop_clean_known", "town_first_of_towns", b_, 0))
P["g_m_l22"] = i0(D["guest_med"]["logit"][22]); P["g_m_t22"] = i0(D["guest_med"]["tuned"][22])
for r_ in ("100", "300", "1000"):   # the town probe (all people of the rung, both halves) against magpie's own output on the same people
    P[f"prb_r{r_}"] = rng([J(f"probe_town_s{s_}_7539.json")["town"]["acc_by_rung"][r_][6] for s_ in S])
    if len(WN) == 6:
        P[f"tpo_r{r_}"] = rng([sum(x["tp_town_rank"] == 1 for x in WN[(s_, 7539)]["people"] if x["rung"] == int(r_)) / sum(x["rung"] == int(r_) for x in WN[(s_, 7539)]["people"]) for s_ in S])
AM = J("answer_mix.json")   # answers unrelated to the person: the control for "is the two-hop answer about the person?"
verdict_paired("vmix", [AM[f"{s_}_7539"]["acc"] for s_ in S], [AM[f"{s_}_7539"]["unrelated"] for s_ in S])
P["mix_top"] = rng([AM[f"{s_}_7539"]["top_pick"][1] for s_ in S]); P["mix_top_u"] = rng([AM[f"{s_}_0"]["top_pick"][1] for s_ in S])
assert all(AM[f"{s_}_7539"]["top_pick"][0] == "Pellia" for s_ in S)
# lesson 2's probe at the answer position after block 3 (its own verdict table, trained against untrained, paired): quoted, not rerun
P["l2_pr3_a"] = "0.17 to 0.19"; P["l2_pr3_b"] = "0.09 to 0.10"
SH = {s_: J(f"slot_hop2_s{s_}.json") for s_ in S}
P["hop2"] = rng([SH[s_]["hop2_7539"] for s_ in S]); P["hop2_u"] = rng([SH[s_]["hop2_0"] for s_ in S])
for b_ in (1, 4, 5): P[f"slotb_{b_}"] = rng([SH[s_]["slot_bias"][b_] for s_ in S])
P["slot_lean4"] = "; ".join(f'seed {s_}: " {L_}" {f(SH[s_]["lens_" + L_][4])} against {f(SH[s_]["out_" + L_])}' for s_, L_ in ((0, "P"), (1, "D"), (2, "P")))
D["slot"] = {str(s_): SH[s_] for s_ in S}
# section 5's reason-1 test (reason1.py): a lens fitted at the answer slot itself, held out by person
R1 = {(s_, st): J(f"reason1_s{s_}_{st}.json") for s_ in S for st in (7539, 0)}
assert all("slot_lens_twohop" in v for v in R1.values()), "reason1 runs incomplete"
for b_ in range(1, 6):
    verdict_paired(f"r1k{b_}", [R1[(s_, 7539)]["slot_lens"][b_] for s_ in S], [R1[(s_, 0)]["slot_lens"][b_] for s_ in S])          # slot lens, trained vs untrained
    verdict_paired(f"r1g{b_}", [R1[(s_, 7539)]["slot_lens"][b_] for s_ in S], [R1[(s_, 7539)]["general_lens"][b_] for s_ in S])   # slot lens vs the general tuned lens
    verdict_paired(f"r1t{b_}", [R1[(s_, 7539)]["slot_lens_twohop"][b_] for s_ in S], [R1[(s_, 0)]["slot_lens_twohop"][b_] for s_ in S])
D["reason1"] = {f"{s_}_{st}": R1[(s_, st)] for (s_, st) in R1}
for b_ in range(6):   # the two-hop TOWN with the slot-fitted lens: own town's piece first among the 8 unique-piece towns (40 people), trained vs untrained
    verdict_paired(f"r1w{b_}", [R1[(s_, 7539)]["town_slot_twohop"][b_] for s_ in S], [R1[(s_, 0)]["town_slot_twohop"][b_] for s_ in S])
P["r1w_n"] = i0(R1[(0, 7539)]["n_town_twohop"])
P["r1w_any"] = ", ".join(f"after block {b_}" for b_ in range(1, 6) if VD[f"r1w{b_}"]["v"] == "counts") or "none"
SBT = J("slot_bias_tuned.json")
for b_ in (1, 5):
    P[f"tslotb_{b_}"] = rng([SBT[f"{s_}_7539"]["tuned"][b_] for s_ in S])
P["biasu_1"] = rng([E[("logit", s_, 0)]["ts"]["bias"][1] for s_ in S])
# the edge check for the slot-fitted lens: the same runs with a fresh split of the people into folds (FOLD_SEED=1)
R1F = {(s_, st): J(f"reason1_s{s_}_{st}_f1.json") for s_ in S for st in (7539, 0)}
for k_ in [f"r1{x}{b_}" for x in "kgtw" for b_ in range(1, 6)]:
    x_, b_ = k_[2], int(k_[3]); key = {"k": "slot_lens", "g": "slot_lens", "t": "slot_lens_twohop", "w": "town_slot_twohop"}[x_]
    A_ = [R1F[(s_, 7539)][key][b_] for s_ in S]
    B_ = [R1F[(s_, 7539)]["general_lens"][b_] for s_ in S] if x_ == "g" else [R1F[(s_, 0)][key][b_] for s_ in S]
    d_ = [round(a - b, 9) for a, b in zip(A_, B_)]; sp_ = round(max(d_) - min(d_), 9)
    P[k_ + "_fresh"] = f"fresh split: differences {' / '.join(f(x, 3) for x in d_)}, range {f(sp_, 3)}"
    if VD[k_]["v"] != "counts" and (all(x > sp_ for x in d_) or all(-x > sp_ for x in d_)):
        VD[k_]["firstfail"] = True; P[k_ + "_edge"] = "fails on the first split, passes on the fresh one; " + P[k_ + "_fresh"]
    if VD[k_]["v"] == "counts" and not (all(x > sp_ for x in d_) or all(-x > sp_ for x in d_)):
        VD[k_]["v"] = "cannot tell"; VD[k_]["edge"] = True; P[k_ + "_v"] = "cannot tell"; P[k_ + "_edge"] = "passes on the first split, fails on the fresh one; " + P[k_ + "_fresh"]
VW = lambda k: "clear" if VD[k]["v"] == "counts" else "too close to call"
P["r1k3_w"] = VW("r1k3"); P["r1k4_w"] = VW("r1k4")
P["r1t_rng"] = rng([R1[(s_, 7539)]["slot_lens_twohop"][b_] for s_ in S for b_ in range(0, 6)]); P["r1t_rng_b"] = rng([R1[(s_, 0)]["slot_lens_twohop"][b_] for s_ in S for b_ in range(0, 6)])
P["r1t_any"] = ", ".join(f"after block {b_}" for b_ in range(1, 6) if VD[f"r1t{b_}"]["v"] == "counts") or "none"
# lesson 1's "at the edge" check for the narrow verdicts of the two-hop half: the same people asked in three other templates
RE = {(s_, st): J(f"rerun_edge_s{s_}_{st}.json") for s_ in S for st in (7539, 0)}
EDGE = {}
for k_, m_ in (("wn_th_ctry", "whole_country"), ("vth6", "first_piece_output"), ("vthl6", "first_piece_output"), ("vthl1", "first_piece_logit_after_block1"), ("vth_all", "first_piece_output_all300")):
    res_ = []
    for t_ in ("0", "2", "5"):
        d_ = [round(RE[(s_, 7539)]["templates"][t_][m_] - RE[(s_, 0)]["templates"][t_][m_], 9) for s_ in S]; sp_ = round(max(d_) - min(d_), 9)
        sg = 1 if VD[k_].get("diff", [1])[0] > 0 else -1
        res_.append((t_, d_, sp_, all(sg * x > sp_ for x in d_)))
    EDGE[k_] = res_
    if VD[k_]["v"] == "counts" and not all(r[3] for r in res_):
        VD[k_]["v"] = "cannot tell"; VD[k_]["edge"] = True; P[k_ + "_v"] = "cannot tell"
D["edge"] = {k: [[t, d, sp, ok] for t, d, sp, ok in v] for k, v in EDGE.items()}
P["vth_all_w"] = "clearly higher" if VD["vth_all"]["v"] == "counts" else ("higher in every seed, but at the edge (a fresh draw puts it under), so we cannot tell" if VD["vth_all"].get("edge") else "too close to call")
for k_ in EDGE: P[k_ + "_edge"] = "passes here, fails on a fresh draw in other wordings; " + "; ".join(f"template {t}: differences {' / '.join(f(x, 3) for x in d)}, range {f(sp, 3)}" for t, d, sp, ok in EDGE[k_])
# the verdict grid of "Two hops": rows = measure, columns = after blocks 1..5 and the output
def cell(k):
    v = VD[k]
    if v["v"] != "counts": return "close"
    d = (v["diff"][0] if v.get("kind") == "paired" else v["a"][0] - v.get("fixed", 0))
    return "clear" if d > 0 else "below"
GRID = [("Known half: country piece, tuned lens, against untrained magpie", [f"vknu{b}" for b in range(1, 7)]),
        ("Two-hop half: country piece, tuned lens, against untrained magpie", [f"vth{b}" for b in range(1, 7)]),
        ("Two-hop half: country piece, logit lens, against untrained magpie", [f"vthl{b}" for b in range(1, 7)]),
        ("Two-hop half: town piece, tuned lens, against chance", [f"vtown_tuned{b}" for b in range(1, 7)]),
        ("Two-hop half: town piece, logit lens, against chance", [f"vtown_logit{b}" for b in range(1, 7)])]
gr = []
for lab, ks in GRID:
    gr.append("<tr><td>" + lab + "</td>" + "".join(f'<td class="g-{cell(k)}">{cell(k)}</td>' for k in ks) + "</tr>")
for lab, k in (("Whole town name, against untrained magpie", "wn_th_townu"), ("Whole country name, against untrained magpie", "wn_th_ctry"), ("magpie's answer, against answers unrelated to the person", "vmix")):
    gr.append("<tr><td>" + lab + "</td>" + '<td class="g-na">&middot;</td>' * 5 + f'<td class="g-{cell(k)}">{cell(k)}</td></tr>')
P["hop_grid"] = "".join(gr)
# the verdicts the page states in plain words; the build stops if a rerun changes one
EXPECT = dict(vkl0="counts", vkl1="counts", vkl2="counts", vkl3="counts", vkl4="counts", vkl5="counts", vag1="counts", vbias1="counts",
              vconst="counts", vknu0="cannot tell", vknu4="cannot tell", vknu5="counts", vknu6="counts", vknl5="cannot tell", vkn5="counts",
              vtown_logit6="counts", vtown_logit5="cannot tell", vtown_tuned5="cannot tell",
              vtown_logit3="counts", wn_th_town="counts", vtownu6="counts", wn_th_townu="counts", vmix="cannot tell", vknl4="cannot tell")
EXPECT.update({f"vth{b}": "cannot tell" for b in range(7)}); EXPECT.update({f"vthl{b}": "cannot tell" for b in range(7)})   # vth6, vthl6, vthl1: at the edge (rerun_edge.py)
EXPECT.update({f"r1w{b}": "cannot tell" for b in range(6)}); EXPECT.update(wn_th_ctry="cannot tell", r1k3="cannot tell", r1k4="counts", r1g4="counts", r1k5="counts"); EXPECT.update({f"r1t{b}": "cannot tell" for b in range(1, 6)})
EXPECT.update({f"vtown_{l}{b}": "cannot tell" for l in ("logit", "tuned") for b in (0, 1)})
bad = [k for k, v in EXPECT.items() if k in VD and VD[k]["v"] != v] + [k for k in EXPECT if k not in VD and len(WN) == 6]
if bad: raise SystemExit("a verdict stated on the page changed: " + ", ".join(bad))
ROWS = [("2 and 4: KL to the output after block 1, logit lens against tuned lens", "vkl1"),
        ("4: KL after block 5, logit against tuned", "vkl5"),
        ("4: top token = output's after block 1, logit against tuned", "vag1"),
        ("3 and 4: bias after block 1, logit against tuned", "vbias1"),
        ("4: KL at reading 0, tuned lens against the constant lens", "vconst"),
        ("4: known half, country first of 8 at reading 0, tuned lens: trained against untrained", "vknu0"),
        ("Two hops: known half, country after block 4, tuned: trained against untrained", "vknu4"),
        ("Two hops: known half, country after block 5, tuned: trained against untrained", "vknu5"),
        ("Two hops: known half, country at the output: trained against untrained", "vknu6"),
        ("Two hops: two-hop half, country at the output: trained against untrained", "vth6"),
        ("Two hops: two-hop half, country after block 5, tuned: trained against untrained", "vth5"),
        ("Two hops: all 300 two-hop people, magpie's answer right: trained against untrained", "vth_all"),
        ("Two hops: two-hop half, rungs 100 to 1,000, answer right against answers unrelated to the person", "vmix"),
        ("Two hops: two-hop half, country after block 1, logit lens: trained against untrained (below it)", "vthl1"),
        ("Two hops: own town first of 8 unique-piece towns at the output, against chance 0.125", "vtown_logit6"),
        ("Two hops: own town first of 8 at the output: trained against untrained", "vtownu6"),
        ("Two hops: whole town name first of 48 at the output: trained against untrained", "wn_th_townu"),
        ("Two hops: own town after block 4, tuned lens, against chance", "vtown_tuned4"),
        ("Two hops: own town after block 5, logit lens, against chance", "vtown_logit5"),
        ("Two hops: own town after block 5, tuned lens, against chance", "vtown_tuned5"),
        ("Two hops: own town after block 3, logit lens, against chance (below it)", "vtown_logit3"),
        ("Two hops: whole town name first of 48 at the output, against chance 1/48", "wn_th_town"),
        ("Two hops: whole country name right at the output: trained against untrained", "wn_th_ctry"),
        ("5: known half, country after block 5, logit lens: trained against untrained", "vknl5"),
        ("5: known half, country after block 4, logit lens: trained against untrained", "vknl4"),
        ("5: known half, country after block 5, logit lens against tuned lens (same vectors)", "vkn5"),
        ("5: slot-fitted lens, known half, country after block 3: trained against untrained", "r1k3"),
        ("5: slot-fitted lens, known half, country after block 4: trained against untrained", "r1k4"),
        ("5: slot-fitted lens against the general tuned lens, known half, after block 4 (same vectors)", "r1g4"),
        ("5: slot-fitted lens, two-hop half, own town (40 people) after block 4: trained against untrained", "r1w4"),
        ("5: slot-fitted lens, two-hop half, own town (40 people) after block 5: trained against untrained", "r1w5"),
        ("5: slot-fitted lens, two-hop half, country after block 4: trained against untrained", "r1t4"),
        ("5: slot-fitted lens, two-hop half, country after block 5: trained against untrained", "r1t5")]
ROWS.append(("5: lesson 2's probe at the answer after block 3: trained against untrained (lesson 2's own table, paired; not rerun here)", "L2"))
KIND = dict(groups="two groups: gap of means against 3 x the larger range", fixed="against a fixed number: every seed beyond it by more than the seeds' range", paired="paired (same seeds): every per-seed difference beyond 0 by more than the differences' range")
rows = []
for lab, k in ROWS:
    if k == "L2":
        rows.append(f"<tr><td>{lab}</td><td>0.17 to 0.19</td><td>0.09 to 0.10</td><td>paired (same seeds)</td><td>differences 0.07 to 0.09; their range 0.02</td><td>clear</td></tr>"); continue
    if k not in VD: continue
    v = VD[k]; g = lambda a: " / ".join(f(x, 3) for x in a)
    if v["kind"] == "groups": B, test = g(v["b"]), f"gap {f(v['gap'], 3)}; 3 x spread {f(3 * v['spread'], 3)}"
    elif v["kind"] == "fixed": B, test = f(v["fixed"], 3), f"seeds minus it: {g([x - v['fixed'] for x in v['a']])}; range {f(v['spread'], 3)}"
    else: B, test = g(v["b"]), f"differences {g(v['diff'])}; their range {f(v['spread'], 3)}"
    rows.append(f"<tr><td>{lab}</td><td>{g(v['a'])}</td><td>{B}</td><td>{KIND[v['kind']].split(':')[0]}</td><td>{test}</td><td>{'clear' if v['v'] == 'counts' else ('too close to call (at the edge: ' + P[k + '_edge'] + ')' if v.get('edge') else ('too close to call (fails on the first draw; ' + P[k + '_edge'] + ')' if v.get('firstfail') else 'too close to call'))}</td></tr>")
P["v_rows"] = "".join(rows)
# ---------------- Advanced tables ----------------
def tr(cells): return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
rows = []
for l in ("logit", "tuned"):
    for s_ in S:
        T_ = E[(l, s_, 7539)]["ts"]; U_ = E[(l, s_, 0)]["ts"]
        rows.append(tr([f"{l}, seed {s_}", "KL"] + [f(x) for x in T_["kl"]]))
        rows.append(tr(["", "top token = output's"] + [f(x) for x in T_["top1_agree"]]))
        rows.append(tr(["", "bias"] + [f(x) for x in T_["bias"]]))
        rows.append(tr(["", "loss on the text (nats)"] + [f(x) for x in T_["ce"]]))
        rows.append(tr(["", "KL, untrained magpie"] + [f(x) for x in U_["kl"]]))
P["adv_ts_rows"] = "".join(rows)
P["adv_const"] = " / ".join(f(C[str(s_)]) for s_ in S)
op = J("open_pythia.json"); og = J("open_guest.json")
P["adv_py_rows"] = tr(["logit lens"] + [f(x) for x in op["logit_kl"]]) + tr(["tuned lens"] + [f(x) for x in op["tuned_kl"]])
P["adv_py_head"] = "".join(f"<th>{i}</th>" for i in range(len(op["logit_kl"])))
GI = [0, 1, 6, 12, 18, 19, 20, 21, 22, 23, 24]
P["adv_g_head"] = "".join(f"<th>{i}</th>" for i in GI)
P["adv_g_rows"] = tr(["KL, logit lens"] + [f(og["logit_kl"][i]) for i in GI]) + tr(["KL, tuned lens"] + [f(og["tuned_kl"][i]) for i in GI]) + \
    tr(["median rank, logit lens"] + [i0(D["guest_med"]["logit"][i]) for i in GI]) + tr(["median rank, tuned lens"] + [i0(D["guest_med"]["tuned"][i]) for i in GI])
P["adv_py_ce"] = f(op["logit_ce"][-1]); P["adv_py_sec"] = i0(op["seconds"]); P["adv_g_sec"] = i0(og["seconds"]); P["adv_g_steps"] = i0(og["steps"]); P["adv_py_steps"] = i0(op["steps"])
prow = []
for s_ in S:
    d_ = J(f"probe_town_s{s_}_7539.json"); prow.append(tr([f"seed {s_}, town prompt"] + [f(x, 3) for x in d_["town"]["acc"]]))
    prow.append(tr([f"seed {s_}, control task"] + [f(x, 3) for x in d_["town"]["acc_ctrl"]]))
    prow.append(tr([f"seed {s_}, two-hop question"] + [f(x, 3) for x in d_["q"]["acc"]]))
d_ = J("probe_town_s0_0.json"); prow.append(tr(["untrained seed 0, town prompt"] + [f(x, 3) for x in d_["town"]["acc"]]))
P["adv_probe_rows"] = "".join(prow)
r1r = []
for st_, nm_ in ((7539, "seed {}"), (0, "untrained seed {}")):
    for s_ in S:
        for h_, key_ in (("known", "slot_lens"), ("two-hop", "slot_lens_twohop")):
            r1r.append(tr([nm_.format(s_) + ", " + h_] + [f(x) for x in R1[(s_, st_)][key_][1:6]]))
for s_ in S: r1r.append(tr([f"seed {s_}, known, general tuned lens"] + [f(x) for x in R1[(s_, 7539)]["general_lens"][1:6]]))
P["adv_r1_rows"] = "".join(r1r)
MW_ = W["magpie"] if "magpie" in W else W
for r_ in ("1", "10", "100"):
    P[f"town_r{r_}"] = rng([MW_[f"magpie_s{s_}"]["facts_trained_template"]["town"][r_] for s_ in S])
def per_b(fn): return [list(x) for x in zip(*[fn(b) for b in range(7)])]   # seeds x readings
D["hops"] = {l: dict(known_country=per_b(lambda b: c8k(l, b)), twohop_country=per_b(lambda b: c8k(l, b, half="twohop")),
                     twohop_country_u=per_b(lambda b: c8k(l, b, 0, half="twohop")),
                     twohop_town=per_b(lambda b: wv(l, "q_twohop_clean_known", "town_first_of_towns", b))) for l in ("logit", "tuned")}
D["blank"] = dict(logit=c8k("logit", 5), tuned=c8k("tuned", 5), untrained=c8k("tuned", 5, 0))
D["meta"] = dict(name=P["p_name"], town=P["p_town"], town_tok=P["p_town_tok"], country=P["p_country"], pick=P["p_pick"])
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0, sort_keys=True)
open(os.path.join(H, "..", "parts", "22_js_it4_data.js"), "w").write(
    "// written by src/l4/make_l4_data.py from src/l4/out/*.json; do not edit by hand\nwindow.IT4D=" + json.dumps(D, separators=(",", ":")) + ";\n")
for k, v in VD.items():
    print(k, [round(x, 3) for x in v["a"]], v.get("b", v.get("fixed")), round(v.get("gap", 0), 3), round(v["spread"], 3), v["v"])
