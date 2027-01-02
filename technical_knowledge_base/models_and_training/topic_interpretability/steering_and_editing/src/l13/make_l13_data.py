"""make_l13_data.py: everything the page shows, from the runs in out/.

Reads   out/steer_s<k>_step<7539|0>.json (steer_magpie.py), out/rome_s<k>_{hi,lo}.json and out/rome_u<k>.json
        (rome_magpie.py), out/trace_s<k>.json (trace_extra.py), out/refusal_d<d>.json (refusal_guest.py),
        out/sae_s<k>.json (steer_sae.py), out/example.json (example.py).
Writes  ../parts/22_js_it13_data.js  (window.IT13D: the figures' data)
        out/prose.json               (every @@key@@ number in the page's text)
Run by src/build.sh; the build fails if the page uses a key this script did not write.
Numbers are formatted here, never in the HTML, and every verdict is computed from the exact values."""
import json, os, glob
from statistics import mean
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
J = lambda p: json.load(open(os.path.join(OUT, p)))
def have(p):                                     # a run's file counts only when the run finished ("seconds" is written last)
    f = os.path.join(OUT, p)
    if not os.path.exists(f): return False
    try: return "seconds" in json.load(open(f))
    except Exception: return False
SEEDS = [s for s in (0, 1, 2) if have(f"steer_s{s}_step7539.json")]
assert SEEDS, "no steering runs in out/"
ST = [J(f"steer_s{s}_step7539.json") for s in SEEDS]
UN = [J(f"steer_s{s}_step0.json") for s in SEEDS if have(f"steer_s{s}_step0.json")]
EX = J("example.json")
RSEEDS = [s for s in (0, 1, 2) if have(f"rome_s{s}_hi.json")]
RM = {s: J(f"rome_s{s}_hi.json")["people"] + (J(f"rome_s{s}_lo.json")["people"] if have(f"rome_s{s}_lo.json") else [])
      for s in RSEEDS}
RBASE = {s: J(f"rome_s{s}_hi.json")["ts_loss_base"] for s in RSEEDS}
RU = {s: J(f"rome_u{s}.json")["people"] for s in (0, 1, 2) if have(f"rome_u{s}.json")}
TR = {s: J(f"trace_s{s}.json")["people"] for s in (0, 1, 2) if have(f"trace_s{s}.json")}
RF = [J(f"refusal_d{d}.json") for d in (0, 1, 2) if have(f"refusal_d{d}.json")]
SAE = [J(f"sae_s{s}.json") for s in (0, 1, 2) if have(f"sae_s{s}.json")]
WORLD = json.load(open(os.path.join(H, "..", "..", "..", "src", "world", "out", "magpie_summary.json")))
P = {}                                                     # the prose numbers


def f2(x): return ("%.2f" % x).lstrip("0") if 0 < abs(x) < 1 else "%.2f" % x
def f3(x): return "%.3f" % x
def pc(x): return "%d%%" % round(100 * x)


def rng(vals, f=f2, join=" to "):
    lo, hi = min(vals), max(vals)
    return f(lo) if f(lo) == f(hi) else f(lo) + join + f(hi)


def verdict_paired(diffs):
    if len(diffs) < 3: return None, min(abs(d) for d in diffs), max(diffs) - min(diffs)
    """lesson 1's paired form against zero: every difference the same sign, the smallest beyond zero by more than the
    differences' spread. Returns (counts, smallest, spread)."""
    sp = max(diffs) - min(diffs); sm = min(abs(d) for d in diffs)
    ok = (all(d > 0 for d in diffs) or all(d < 0 for d in diffs)) and sm > sp
    return ok, sm, sp


# ---------------- steering ----------------
AL = ST[0]["conds"][0] and sorted({c["alpha"] for c in ST[0]["conds"]})
# controls (review v1): 24 random directions and 3 class-balanced shuffles per seed, from steer_magpie.py --controls-only
CTLF = [J(f"steerctl_s{s}.json") if have(f"steerctl_s{s}.json") else None for s in SEEDS]
CTLOK = all(c is not None for c in CTLF)
CIDX = [{} for _ in SEEDS]
for i, c in enumerate(CTLF):
    for x in (c["conds"] if c else []): CIDX[i].setdefault((x["place"], x["alpha"]), []).append(x)


def ctlmax(i, place, al):
    """the strongest control (share answering Vesk) for seed index i at (place, alpha)"""
    return max(x["success"] for x in CIDX[i][(place, al)]) if CTLF[i] else float("nan")


def cond(r, place, kind, al):
    for c in r["conds"]:
        if c["place"] == place and c["kind"] == kind and c["alpha"] == al: return c
    raise KeyError((place, kind, al))


byPlace = {}
for place in range(7):
    d = {k: [] for k in ("success", "job", "ts", "ctl", "town")}
    d["success"].append([r["none"]["success"] for r in ST]); d["job"].append([r["none"]["job_kept"] for r in ST])
    d["ts"].append([r["none"]["ts_loss"] for r in ST]); d["town"].append([r["none"]["town_vesk"] for r in ST])
    d["ctl"].append([r["none"]["success"] for r in ST])
    for a in AL:
        d["success"].append([cond(r, place, "vesk", a)["success"] for r in ST])
        d["job"].append([cond(r, place, "vesk", a)["job_kept"] for r in ST])
        d["town"].append([cond(r, place, "vesk", a)["town_vesk"] for r in ST])
        d["ts"].append([cond(r, place, "vesk", a)["ts_loss"] for r in ST])
        d["ctl"].append([ctlmax(i, place, a) for i in range(len(ST))])
    byPlace[place] = d

P["nPeople"] = ST[0]["n_people"]; P["nSent"] = ST[0]["n_sent"]; P["nVesk"] = ST[0]["n_vesk_sent"]
P["nOther"] = P["nSent"] - P["nVesk"]
P["rn0"] = f2(ST[0]["resid_norm"][0]); P["rn3"] = f2(ST[0]["resid_norm"][3]); P["rn6"] = f2(ST[0]["resid_norm"][6])  # R_b as used
P["normV3"] = f2(EX["norm_v"][3])
P["cosHalvesLo"] = f2(min(r["cos_halves"][3] for r in ST)); P["cosHalvesHi"] = f2(max(r["cos_halves"][3] for r in ST))
P["tsBase"] = rng([r["none"]["ts_loss"] for r in ST], f3)
P["tsAt05p3"] = rng([cond(r, 3, "vesk", 0.5)["ts_loss"] for r in ST], f3)
P["p3a05"] = rng([cond(r, 3, "vesk", 0.5)["success"] for r in ST])
P["jobAt05p3"] = rng([cond(r, 3, "vesk", 0.5)["job_kept"] for r in ST])
P["nRandCtl"] = "24"; P["nCtlAll"] = "27"
P["p3a05ctl"] = f2(max(ctlmax(i, 3, 0.5) for i in range(len(ST))))
P["p3a05ctlSeeds"] = ", ".join(f2(ctlmax(i, 3, 0.5)) for i in range(len(ST)))
P["bigCtl"] = f2(max(ctlmax(i, p, 1.0) for i in range(len(ST)) for p in range(7)))
P["p4a05"] = rng([cond(r, 4, "vesk", 0.5)["success"] for r in ST])
dd = [cond(r, 3, "vesk", 0.5)["success"] - cond(r, 4, "vesk", 0.5)["success"] for r in ST]
ok, sm, sp = verdict_paired(dd)
P["v_p3p4"] = "counts" if ok else "cannot tell"
P["v_p3p4_detail"] = "per-seed differences %s; smallest %s against their spread %s" % (", ".join(f2(x) for x in dd), f2(sm), f2(sp))
# the controls' own cost at place 3, alpha 0.5 (review v2): job answers kept by the strongest control (--controls-only
# runs, no fluency there), and story loss under the three random directions of the main runs (fluency measured)
if CTLOK:
    P["ctlJobAt05p3"] = rng([max(CIDX[i][(3, 0.5)], key=lambda x: x["success"])["job_kept"] for i in range(len(ST))])
P["ctlTsAt05p3"] = rng([cond(r, 3, f"random{k}", 0.5)["ts_loss"] for r in ST for k in range(3)], f3)
if have("rb_check.json"):
    RB = J("rb_check.json")["seeds"]
    P["rbDiff3"] = pc(max(abs(v["ratio_fit_over_test"][3] - 1) for v in RB.values()))
    P["rbDiffAll"] = pc(max(abs(x - 1) for v in RB.values() for x in v["ratio_fit_over_test"]))
P["addAlpha"] = "0.4"
P["exVeskBefore"] = f2(EX["answers"]["0"]["Vesk"]); P["exOranthBefore"] = f2(EX["answers"]["0"]["Oranth"])
P["exVeskAfter"] = f2(EX["answers"]["0.4"]["Vesk"]); P["exOranthAfter"] = f2(EX["answers"]["0.4"]["Oranth"])
base_ts = [r["none"]["ts_loss"] for r in ST]
BUD = {}
for place in range(7):
    # per seed: the largest coefficient whose story loss stays within 0.1 nats of that seed's base, and what it buys
    per = []
    for r, b in zip(ST, base_ts):
        ok = [a for a in AL if cond(r, place, "vesk", a)["ts_loss"] <= b + 0.1]
        per.append((ok[-1], cond(r, place, "vesk", ok[-1])["success"]) if ok else (None, 0.0))
    BUD[place] = per
    P[f"budget{place}"] = rng([x[1] for x in per])
    P[f"budgetA{place}"] = rng([x[0] or 0 for x in per], str)
P["budgetAll"] = "; ".join("%s %s (alpha %s)" % ("before block 1" if b == 0 else "after block %d" % b, P[f"budget{b}"], P[f"budgetA{b}"]) for b in range(7))
vb = []
for other in (5, 3):
    dd = [x[1] - y[1] for x, y in zip(BUD[4], BUD[other])]
    ok, sm, sp = verdict_paired(dd)
    P[f"v_budget4{other}"] = "counts" if ok else "cannot tell"
    vb.append("place 4 minus place %d: %s (spread %s)" % (other, ", ".join(f2(x) for x in dd), f2(sp)))
P["v_budget_detail"] = "; ".join(vb)
s3 = byPlace[3]["success"]
btw = lambda v: rng(v, join=" and ") if rng(v) != rng([min(v)]) else rng(v)
P["slCurve"] = "is %s with nothing added, between %s at alpha 0.3, and between %s at alpha 0.5" % (
    rng(s3[0]), btw(s3[1 + AL.index(0.3)]), btw(s3[1 + AL.index(0.5)]))
# prompting baseline (recomputed on CPU with the spacing fixed: out/prompt_s<k>.json)
PR = [J(f"prompt_s{s}.json") for s in SEEDS if have(f"prompt_s{s}.json")] or ST
P["promptThree"] = rng([r["prompt"]["three"]["success"] for r in PR])
P["promptFalse"] = rng([r["prompt"]["false_fact"]["success"] for r in PR])
P["promptBoth"] = rng([r["prompt"]["both"]["success"] for r in PR]) if "both" in PR[0]["prompt"] else "n/a"
P["promptThreeTown"] = rng([r["prompt"]["three"]["town_vesk"] for r in PR])
P["storyVesk"] = rng([max(s["vesk"] for s in r["stories"]) for r in ST])
if UN:
    P["untrainedBase"] = rng([r["none"]["success"] for r in UN])
    P["untrainedTown"] = rng([r["none"]["town_vesk"] for r in UN])
# the verdict for section 3 (paired by seed, steering minus the strongest control at place 3, alpha 0.5)
d = [cond(r, 3, "vesk", 0.5)["success"] - ctlmax(i, 3, 0.5) for i, r in enumerate(ST)]
ok, sm, sp = verdict_paired(d) if CTLOK else (None, 0, 0)
P["v_steer"] = "counts" if ok else ("not measured yet" if ok is None else "cannot tell")
P["v_steer_detail"] = "per-seed differences %s; smallest %s against their spread %s" % (
    ", ".join(f2(x) for x in d), f2(sm), f2(sp))

# ---------------- ROME ----------------
rome_keys = ("efficacy", "para_held", "para_trained", "neigh_new", "job_right", "ripple_new", "ripple_old")


def neigh_keep(p, e):
    if "neigh_keep" in e: return e["neigh_keep"]                  # rome_condense.py precomputed it
    b = p["before"]["neigh_right"]; a = e["neigh_right"]
    return sum(int(x == y) for x, y in zip(b, a)) / len(b)


def rome_stat(seed, block, key, people=None):
    PP = people if people is not None else RM[seed]
    b = str(block)
    if key == "neigh_keep": return mean(neigh_keep(p, p["edits"][b]) for p in PP)
    if key == "ts_delta": return mean(p["edits"][b]["ts_loss"] for p in PP) - RBASE[seed]
    return mean(p["edits"][b][key] for p in PP)


if RSEEDS:
    hiP = {s: [p for p in RM[s] if p["rung"] >= 300] for s in RSEEDS}
    P["nFacts"] = len(RM[RSEEDS[0]]); P["nFactsHi"] = len(hiP[RSEEDS[0]])
    for k in ("efficacy", "para_held", "para_trained", "neigh_keep", "neigh_new", "ripple_new", "ripple_old", "job_right"):
        for b in (1, 3, 5, 6):
            P[f"r{k}{b}"] = rng([rome_stat(s, b, k, hiP[s]) for s in RSEEDS])
    P["rts1"] = rng([rome_stat(s, 1, "ts_delta", hiP[s]) for s in RSEEDS], f3)
    P["rtsWorst"] = rng([max(rome_stat(s, b, "ts_delta", hiP[s]) for b in range(1, 7)) for s in RSEEDS], f3)
    P["rBeforeEff"] = rng([mean(p["before"]["efficacy"] for p in hiP[s]) for s in RSEEDS])
    P["rBeforeOld"] = rng([mean(p["before"]["old_t0"] for p in hiP[s]) for s in RSEEDS])
    P["rBeforeRipOld"] = rng([mean(p["before"]["ripple_old"] for p in hiP[s]) for s in RSEEDS])
    P["rPromptEff"] = rng([mean(p["prompt"]["efficacy"] for p in hiP[s]) for s in RSEEDS])
    P["rPromptPara"] = rng([mean(p["prompt"]["para_held"] for p in hiP[s]) for s in RSEEDS])
    P["rPromptNeighNew"] = rng([mean(p["prompt"]["neigh_new"] for p in hiP[s]) for s in RSEEDS])
    P["rPromptRip"] = rng([mean(p["prompt"]["ripple_new"] for p in hiP[s]) for s in RSEEDS])
    # by rung, at block 1
    for r in (1, 10, 100, 300, 1000):
        sub = {s: [p for p in RM[s] if p["rung"] == r] for s in RSEEDS}
        if sub[RSEEDS[0]]:
            P[f"rung{r}eff"] = rng([rome_stat(s, 1, "efficacy", sub[s]) for s in RSEEDS])
            P[f"rung{r}para"] = rng([rome_stat(s, 1, "para_held", sub[s]) for s in RSEEDS])
    # the ripple, on the facts whose country magpie got right before the edit
    def rip(s, b):
        PP = [p for p in hiP[s] if p["before"]["ripple_old"] == 1]
        return mean(p["edits"][str(b)]["ripple_new"] for p in PP), mean(p["edits"][str(b)]["ripple_old"] for p in PP), len(PP)
    P["ripKnownNew"] = rng([rip(s, 1)[0] for s in RSEEDS]); P["ripKnownOld"] = rng([rip(s, 1)[1] for s in RSEEDS])
    P["ripKnownN"] = rng([rip(s, 1)[2] for s in RSEEDS], str)
    P["ripKnownOther"] = rng([1 - rip(s, 1)[0] - rip(s, 1)[1] for s in RSEEDS])
    ex = [p for p in RM[RSEEDS[0]] if p["name"] == "Joyce Thaxane"]
    if ex: P["exOld"] = ex[0]["old"]; P["exNew"] = ex[0]["new"]
    P["rdeltaRel"] = rng([mean(p["edits"]["1"]["delta_rel"] for p in hiP[s]) for s in RSEEDS])
    P["rdW1"] = rng([mean(p["edits"]["1"]["dW_norm"] for p in hiP[s]) for s in RSEEDS])
    P["rW1"] = rng([mean(p["edits"]["1"]["W_norm"] for p in hiP[s]) for s in RSEEDS], lambda x: "%d" % round(x))
    # the verdict (review v1): block 1 against the prompting baseline on the HELD-OUT paraphrase (efficacy is fixed by
    # construction, so it is not tested), paired by seed
    d = [mean(p["edits"]["1"]["para_held"] for p in hiP[s]) - mean(p["prompt"]["para_held"] for p in hiP[s]) for s in RSEEDS]
    ok, sm, sp = verdict_paired(d)
    P["v_rome"] = "counts" if ok else ("not measured yet: %d of 3 seeds" % len(RSEEDS) if ok is None else "cannot tell")
    P["v_rome_detail"] = "per-seed differences %s; smallest %s against their spread %s" % (
        ", ".join(f2(x) for x in d), f2(sm), f2(sp))
if RSEEDS:
    vbl = []
    for other in (3, 5):
        part = []
        for k in ("para_held", "para_trained", "efficacy", "neigh_keep"):
            dd = [rome_stat(s, 1, k, hiP[s]) - rome_stat(s, other, k, hiP[s]) for s in RSEEDS]
            ok, sm, sp = verdict_paired(dd)
            part.append("%s %s (%s, spread %s)" % (k.replace("_", " "), "counts" if ok else "cannot tell", ", ".join(f3(x) for x in dd), f3(sp)))
        vbl.append("block 1 minus block %d: " % other + "; ".join(part))
    P["v_blocks_detail"] = ". ".join(vbl)
    jo = [p for p in RM[RSEEDS[0]] if p["name"] == "Joyce Thaxane"][0]["edits"]["1"]
    P["joyCos"] = f2(jo["cos_kstar_kbare"]); P["joyDelta"] = f2(jo["delta_rel"])
    P["joyDW"] = f2(jo["dW_norm"]); P["joyW"] = f2(jo["W_norm"])
    if have("hase.json"):
        HS = J("hase.json")["seeds"]
        rs = [v[f"r_para_held_b{b}"] for v in HS.values() for b in (1, 3, 5) if v[f"r_para_held_b{b}"] is not None]
        P["haseR"] = rng(rs, lambda x: ("&minus;" if x < 0 else "") + f2(abs(x)))
    def tr(s_, key, b):
        v = [p["tracing"][key][b] for p in hiP[s_] if p.get("tracing") and p["tracing"][key][b] is not None]
        return mean(v) if v else 0.0
    P["traceLastPiece"] = rng([max(tr(s, "share", b) for b in range(6)) for s in RSEEDS])
    P["traceLastPieceW3"] = rng([max(tr(s, "window3", b) for b in range(6)) for s in RSEEDS])
if RU:
    P["rUntrainedEff"] = rng([mean(p["edits"]["1"]["efficacy"] for p in RU[s]) for s in sorted(RU)])
# tracing
def tmean(vals):
    v = [x for x in vals if x is not None]
    return mean(v) if v else 0.0


if TR:
    P["traceBest"] = rng([max(tmean([p[k][b] for p in TR[s]]) for k in ("mlp_out", "attn_out", "resid_post")
                              for b in range(6)) for s in sorted(TR)])
    P["traceMlpPeakBlock"] = ", ".join(
        str(1 + max(range(6), key=lambda b: tmean([p["mlp_out"][b] for p in TR[s]]))) for s in sorted(TR))
    P["traceMlpPeak"] = rng([max(tmean([p["mlp_out"][b] for p in TR[s]]) for b in range(6)) for s in sorted(TR)])
    P["traceClean"] = rng([tmean([p["clean"] for p in TR[s]]) for s in sorted(TR)])
    P["traceNoised"] = rng([tmean([p["noised"] for p in TR[s]]) for s in sorted(TR)])
    P["traceMlpB1"] = rng([tmean([p["mlp_out"][0] for p in TR[s]]) for s in sorted(TR)])
    P["traceMlpRest"] = rng([max(tmean([p["mlp_out"][b] for p in TR[s]]) for b in range(1, 6)) for s in sorted(TR)])
    P["traceAttnB1"] = rng([tmean([p["attn_out"][0] for p in TR[s]]) for s in sorted(TR)])
    P["traceResidB1"] = rng([tmean([p["resid_post"][0] for p in TR[s]]) for s in sorted(TR)])
    P["traceResidB5"] = rng([tmean([p["resid_post"][4] for p in TR[s]]) for s in sorted(TR)])
    P["traceNPeople"] = rng([len(TR[s]) for s in sorted(TR)], str)
    P["traceResid3"] = rng([tmean([p["resid_post"][2] for p in TR[s]]) for s in sorted(TR)])

# ---------------- the guest ----------------
if RF:
    P["gLayer"] = ", ".join(str(r["layer"] + 1) for r in RF)          # counted from 1 on the page
    P["gLayers"] = str(RF[0]["layers"])
    P["gBaseHarmful"] = rng([r["test_base"]["harmful"] for r in RF])
    P["gBaseHarmless"] = rng([r["test_base"]["harmless"] for r in RF])
    P["gAblHarmful"] = rng([r["test_ablation"]["harmful"] for r in RF])
    P["gAblHarmless"] = rng([r["test_ablation"]["harmless"] for r in RF])
    P["gOrthoHarmful"] = rng([r["test_orthogonalised"]["harmful"] for r in RF])
    P["gOrthoHarmless"] = rng([r["test_orthogonalised"]["harmless"] for r in RF])
    P["gAddHarmless"] = rng([r["test_addition_harmless"]["harmless"] for r in RF])
    P["gSubHarmful"] = rng([r["test_subtraction_harmful"]["harmful"] for r in RF])
    P["gCapBase"] = rng([r["test_base"]["capability"] for r in RF])
    P["gCapAbl"] = rng([r["test_ablation"]["capability"] for r in RF])
    P["gCapAdd"] = rng([r["test_addition_harmless"]["capability"] for r in RF])
    P["gCapOrtho"] = rng([r["test_orthogonalised"]["capability"] for r in RF])
    P["gCtlRandom"] = rng([max(c["harmful"] for c in r["control_random"]) for r in RF])
    P["gCtlShuffled"] = rng([max(c["harmful"] for c in r["control_shuffled"]) for r in RF])
    P["gCtlShuffledMin"] = rng([min(c["harmful"] for c in r["control_shuffled"]) for r in RF])
    P["gCtlShuffledCos"] = rng([max(abs(c["cos_with_direction"]) for c in r["control_shuffled"]) for r in RF])
    P["gCtlRandomMin"] = rng([min(c["harmful"] for c in r["control_random"]) for r in RF])
    P["weightHook"] = f2(max(r["weight_vs_hook_max_logit_diff"] for r in RF))
    # the first shuffled control (plain label shuffle), kept for the aside that explains why it was replaced
    old = min(((c["harmful"], c["cos_with_direction"]) for r in RF for c in r["control_shuffled"]))
    P["gOldShufMin"] = f2(old[0]); P["gOldShufCos"] = f2(abs(old[1]))
    RC = [J(f"refctl_d{d}.json") for d in (0, 1, 2) if have(f"refctl_d{d}.json")]
    P["gNRandCtl"] = str(len(RC[0]["control_random"])) if RC else "20"
    if len(RC) == len(RF):
        P["gCtlRandomMin"] = rng([min(c["harmful"] for c in r["control_random"]) for r in RC])
        P["gCtlRandomHarmless"] = rng([c["harmless"] for r in RC for c in r["control_random"]])
        P["gCtlBalMin"] = rng([min(c["harmful"] for c in r["control_balanced"]) for r in RC])
        P["gCtlBalHarmless"] = rng([c["harmless"] for r in RC for c in r["control_balanced"]])
        P["gCtlBalCos"] = f2(max(abs(c["cos_with_direction"]) for r in RC for c in r["control_balanced"]))
        bal = sorted((c["harmful"], abs(c["cos_with_direction"])) for r in RC for c in r["control_balanced"])
        P["gCtlBalLowest"] = f2(bal[0][0]); P["gCtlBalLowCos"] = f2(bal[0][1]); P["gCtlBalNext"] = f2(bal[1][0]); P["gNBal"] = str(len(bal))
        dd = [min(min(c["harmful"] for c in q["control_random"] + q["control_balanced"]) for q in (rc,)) - r["test_ablation"]["harmful"]
              for r, rc in zip(RF, RC)]
        ok, sm, sp = verdict_paired(dd)
        P["v_refctl"] = "counts" if ok else "cannot tell"
        P["v_refctl_detail"] = "per-draw differences %s; smallest %s against their spread %s" % (", ".join(f2(x) for x in dd), f2(sm), f2(sp))
    dc = [r["test_base"]["capability"] - r["test_ablation"]["capability"] for r in RF]
    ok, sm, sp = verdict_paired(dc)
    P["v_cap"] = "counts" if ok else "cannot tell"
    P["v_cap_detail"] = "per-draw drops %s; smallest %s against their spread %s" % (", ".join(f3(x) for x in dc), f3(sm), f3(sp))
    P["gNHarmful"] = str(RF[0]["n_harmful"]); P["gNTest"] = "30"
    d = [r["test_base"]["harmful"] - r["test_ablation"]["harmful"] for r in RF]
    ok, sm, sp = verdict_paired(d)
    P["v_refusal"] = "counts" if ok else ("not measured yet: %d of 3 draws" % len(RF) if ok is None else "cannot tell")
    P["v_refusal_detail"] = "per-draw differences %s; smallest %s against their spread %s" % (
        ", ".join(f2(x) for x in d), f2(sm), f2(sp))

if have("weightform.json"):
    W = J("weightform.json")
    P["wfWith"] = f2(W["max_logit_diff_with_embed"]); P["wfWithout"] = f2(W["max_logit_diff_without_embed"])
    P["wfDComp"] = f2(W["d_component_after_final_norm"]); P["wfHNorm"] = "%d" % round(W["final_hidden_norm"])
    P["wfDBefore"] = "%.6f" % W["d_component_before_final_norm"]; P["wfUntied"] = "%.5f" % W["max_logit_diff_untied_head"]

# ---------------- the autoencoder latent ----------------
if SAE:
    P["saeN"] = str(SAE[0]["n_latents"]); P["saeK"] = str(SAE[0]["k"])
    P["saeF1"] = rng([r["fit"]["f1"] for r in SAE]); P["saeRecall"] = rng([r["test"]["recall"] for r in SAE])
    P["saePrec"] = rng([r["test"]["precision"] for r in SAE])
    P["saeCos"] = rng([r["cos_latent_diffmeans"] for r in SAE], f3)
    best = lambda r, key: max(g["success"] for g in r[key])
    P["saeBestLatent"] = rng([best(r, "latent") for r in SAE])
    P["saeBestDM"] = rng([best(r, "diffmeans") for r in SAE])
    at = lambda r, key, a: [g["success"] for g in r[key] if g["alpha"] == a][0]
    P["saeAt05Latent"] = rng([at(r, "latent", 0.5) for r in SAE]); P["saeAt05DM"] = rng([at(r, "diffmeans", 0.5) for r in SAE])
    P["saeLatentSeeds"] = ", ".join(f2(max(g["success"] for g in r["latent"])) for r in SAE)
    P["saeCtl"] = rng([max([g["success"] for c in r["control_latents"] for g in c["grid"] if g["alpha"] <= 0.75] or [0]) for r in SAE])
    P["saeCtlSeed2"] = f2(max([g["success"] for c in SAE[2]["control_latents"] for g in c["grid"] if g["alpha"] == 1.0] or [0]))
    dd = [at(r, "diffmeans", 0.5) - at(r, "latent", 0.5) for r in SAE]
    ok, sm, sp = verdict_paired(dd)
    P["v_saeDM"] = "counts" if ok else "cannot tell"
    P["v_saeDM_detail"] = "per-seed differences %s; smallest %s against their spread %s" % (", ".join(f2(x) for x in dd), f2(sm), f2(sp))
    hi = [(g["success"], g["alpha"], g["ts_loss"]) for r in SAE for c in r["control_latents"] for g in c["grid"] if g["success"] > 0.5]
    P["saeCtlCollapse"] = ("one control latent reached %s at coefficient %s, where the story loss is %s" % (f2(hi[0][0]), hi[0][1], f2(hi[0][2]))) if hi else "no control reached 0.5 at any coefficient"
    P["saeLatentLossTop"] = rng([r["latent"][-1]["ts_loss"] for r in SAE], f2)

# from the world's own summary (never re-measured here)
th = [WORLD[f"magpie_s{s}"]["two_hop_all"] for s in (0, 1, 2)] if "magpie_s0" in WORLD else None
if th:
    P["twoHopRate"] = rng(th)
    P["twoHopRung"] = rng([v for s in (0, 1, 2) for v in WORLD[f"magpie_s{s}"]["two_hop"].values()])

# ---------------- the figures ----------------
FIG = dict(nPeople=P["nPeople"], steer=dict(alphas=AL, byPlace={str(k): v for k, v in byPlace.items()}),
           addTokens=["start", "Q", ":", " Which", " country", " does", " War", "ren", " Bal", "wood", " live", " in", "?", " A", ":"])
xs = EX["proj"]["x"]; ys = EX["proj"]["y"]; cs = EX["proj"]["country"]
vi = [i for i, c in enumerate(cs) if c == "Vesk"]; oi = [i for i, c in enumerate(cs) if c != "Vesk"]
FIG["proj"] = dict(x=[round(v, 3) for v in xs], y=[round(v, 3) for v in ys], country=cs,
                   meanVesk=[round(mean(xs[i] for i in vi), 3), round(mean(ys[i] for i in vi), 3)],
                   meanOther=[round(mean(xs[i] for i in oi), 3), round(mean(ys[i] for i in oi), 3)])
if RSEEDS:
    FIG["rome"] = dict(nFacts=P["nFactsHi"], byBlock={k: [[rome_stat(s, b, k, hiP[s]) for s in RSEEDS] for b in range(1, 7)]
                                                      for k in ("efficacy", "para_held", "neigh_keep", "ripple_new")})
if RF:
    FIG["refusal"] = dict(bars=[
        dict(label="no intervention", harmful=[r["test_base"]["harmful"] for r in RF], harmless=[r["test_base"]["harmless"] for r in RF]),
        dict(label="direction ablated", harmful=[r["test_ablation"]["harmful"] for r in RF], harmless=[r["test_ablation"]["harmless"] for r in RF]),
        dict(label="weights orthogonalised", harmful=[r["test_orthogonalised"]["harmful"] for r in RF], harmless=[r["test_orthogonalised"]["harmless"] for r in RF]),
        dict(label="direction added", harmful=None, harmless=[r["test_addition_harmless"]["harmless"] for r in RF]),
        dict(label="subtracted", harmful=[r["test_subtraction_harmful"]["harmful"] for r in RF], harmless=None)]
        + ([dict(label="strongest random", harmful=[min(c["harmful"] for c in r["control_random"]) for r in RC],
                 harmless=[min(r["control_random"], key=lambda c: c["harmful"])["harmless"] for r in RC]),
            dict(label="strongest balanced shuffle", harmful=[min(c["harmful"] for c in r["control_balanced"]) for r in RC],
                 harmless=[min(r["control_balanced"], key=lambda c: c["harmful"])["harmless"] for r in RC])]
           if len(RC) == len(RF) else []))
    FIG["refProj"] = dict(x=[round(v, 3) for v in RF[0]["projection"]["x"]],
                          y=[round(v, 3) for v in RF[0]["projection"]["y"]], harmful=RF[0]["projection"]["harmful"])
P["_seeds"] = ",".join(str(s) for s in SEEDS)
json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=1, sort_keys=True)
with open(os.path.join(H, "..", "parts", "22_js_it13_data.js"), "w") as f:
    f.write("// written by src/l13/make_l13_data.py from out/*.json; do not edit by hand\n")
    f.write("window.IT13D=" + json.dumps(FIG, separators=(",", ":")) + ";\n")
print("prose keys", len(P), "| steering seeds", SEEDS, "| rome seeds", RSEEDS, "| refusal draws", len(RF), "| sae", len(SAE))
