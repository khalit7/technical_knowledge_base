"""make_l2.py: every number the page prints, from the runs' outputs in ../data (written by ../runs/*.py).
Writes ../data/facts.json (the @@key@@ values in the prose; build.sh fills them) and ../parts/22_js_it2_data.js
(window.IT2D for the figures). Run by build.sh. Numbers are formatted here once, with exact half-up rounding."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SEEDS = [0, 1, 2]


def J(name):
    p = os.path.join(DATA, name)
    return json.load(open(p)) if os.path.exists(p) else None


def pct(v, nd=0):
    q = Decimal(1) if nd == 0 else Decimal(1).scaleb(-nd)
    r = (Decimal(str(v)) * 100).quantize(q, rounding=ROUND_HALF_UP)
    return str(abs(r) if r == 0 else r).replace("-", "−") + "%"


def num(v, nd=2):
    return str(Decimal(str(v)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def rng_pct(vals, nd=0):
    lo, hi = min(vals), max(vals)
    a, b = pct(lo, nd), pct(hi, nd)
    return a if a == b else f"{a[:-1]} to {b}"


F, D = {}, {}
# ---- the wired model (section 6) ----
w = J("wired_erasure.json")
if w:
    F.update(w_none=pct(w["no_erasure"]["acc"]), w_prev_test=pct(w["probe_prev"]["test_acc"]), w_decoy_test=pct(w["probe_decoy"]["test_acc"]),
             w_prev_er=pct(w["probe_prev"]["erased"]["acc"]), w_decoy_er=pct(w["probe_decoy"]["erased"]["acc"]),
             w_prev_rank=str(w["probe_prev"]["rank"]), w_decoy_rank=str(w["probe_decoy"]["rank"]),
             w_rand_range=rng_pct([r["acc"] for r in w["random"]], 1), w_prev_share=pct(w["share_in_block"]["probe_prev"]["previous"]))
    D["wired"] = dict(none=w["no_erasure"]["acc"], prev=w["probe_prev"]["erased"]["acc"], decoy=w["probe_decoy"]["erased"]["acc"],
                      rand_min=min(r["acc"] for r in w["random"]))

# ---- magpie (sections 0 to 6), every number from ../data/*_s{0,1,2}_*.json ----
import numpy as np
LB = J("labels.json")   # the world's labels, copied from the world's facts.json
CN = LB["countries"]; cidx = np.array(LB["country"]); rung = np.array(LB["rung"]); hop = np.array(LB["two_hop"])
SEL = (~hop) & (rung >= 100); LOW = (~hop) & (rung < 100)


def seeds(kind, fmt):
    return [J(fmt.format(s=s, k=kind)) for s in SEEDS]


beh = seeds("final", "behaviour_s{s}_{k}.json"); pa = seeds("final", "panswer_s{s}_{k}.json"); pu = seeds("untrained", "panswer_s{s}_{k}.json")
pr = seeds("final", "probes_s{s}_{k}.json"); pru = seeds("untrained", "probes_s{s}_{k}.json")
if all(beh) and all(pa) and all(pu) and all(pr):
    EX = 3; ex = LB["example"]
    assert all(b["per_person_country_ok"][EX] for b in beh)
    toks = ['[end]', 'Q', ':', ' Wh', 'ich', ' country', ' does', ' W', 'ade', ' V', 'es', 'row', ' live', ' in', '?', ' A', ':']
    F.update(ex_name=ex["name"], ex_town=ex["town"], ex_country=ex["country"], ex_last_tok="row", ex_rung=f'{ex["rung"]:,}')
    D["read"] = dict(tokens=[t.strip() or t for t in toks], name=11, ans=16)
    n_sel = int(SEL.sum()); F.update(n_sel=str(n_sel), n_hold=str(n_sel // 5), n_fit=str(n_sel - n_sel // 5))
    F["beh_sel"] = rng_pct([np.mean(np.array(b["per_person_country_ok"])[SEL]) for b in beh])
    F["beh_low"] = rng_pct([np.mean(np.array(b["per_person_country_ok"])[LOW]) for b in beh])
    F["th_beh"] = rng_pct([b["country_twohop"] for b in beh])
    cnt = np.bincount(cidx[SEL], minlength=8); F.update(majority=pct(cnt.max() / n_sel), majority_n=str(int(cnt.max())), majority_c=CN[int(cnt.argmax())])
    D["majority"] = float(cnt.max() / n_sel); D["countries"] = CN
    bp = lambda L, k, p: [d["by_point"][str(p)][k] for d in L]
    for p in range(7):
        F[f"B_lin{p}"] = rng_pct(bp(pa, "lin", p)); F[f"B_dim{p}"] = rng_pct(bp(pa, "dim", p)); F[f"B_ctrl{p}"] = rng_pct(bp(pa, "lin_ctrl", p))
    F["B_sel6"] = rng_pct([a - b for a, b in zip(bp(pa, "lin", 6), bp(pa, "lin_ctrl", 6))])
    F["B_unt"] = rng_pct([d["by_point"][str(p)]["lin"] for d in pu for p in range(7)])
    F["A_best"] = rng_pct([max(d["name_known"][str(p)] for p in range(7)) for d in pa])
    F["A_pts_max"] = pct(max(d["name_known"][str(p)] for d in pa for p in range(1, 7))); F["A_pts"] = rng_pct([d["name_known"][str(p)] for d in pa for p in range(1, 7)])
    F["A_unt"] = rng_pct([d["name_known"][str(p)] for d in pu for p in range(1, 7)])
    F["A_all_best"] = rng_pct([max(d["by_point"][str(p)]["lin"] for p in range(7)) for d in pr])
    for r in (100, 300, 1000): F[f"B_r{r}"] = rng_pct([d["by_rung"]["6"][str(r)] for d in pa])
    F["B_low"] = rng_pct([d["low_rungs"]["6"] for d in pa])
    F["th_true"] = rng_pct([d["twohop"]["6"]["acc_true"] for d in pa]); F["th_agree"] = rng_pct([d["twohop"]["6"]["agree_magpie"] for d in pa])
    F["cos6"] = rng_pct([float(np.mean(d["cos"]["6"])) for d in pa]).replace("%", "")
    F["cos6"] = "{} to {}".format(*[num(v) for v in sorted([min(float(np.mean(d["cos"]["6"])) for d in pa), max(float(np.mean(d["cos"]["6"])) for d in pa)])])
    F["one_train"] = rng_pct([d["by_point"]["6"]["one_lin_ctrl_train"] for d in pr]); F["one_test"] = rng_pct([d["by_point"]["6"]["one_lin_ctrl_test"] for d in pr])
    fs = lambda L, k: [d["frame_split"]["1"][k] for d in L]
    F["fs_lin1"] = rng_pct(fs(pr, "lin")); F["fs_ctrl1"] = rng_pct(fs(pr, "lin_ctrl"))
    F["fs_sel1"] = rng_pct([a - b for a, b in zip(fs(pr, "lin"), fs(pr, "lin_ctrl"))]); F["fs_unt1"] = rng_pct(fs(pru, "lin")); F["fs_unt_c1"] = rng_pct(fs(pru, "lin_ctrl"))
    D["acc"] = dict(ans=[[d["by_point"][str(p)]["lin"] for p in range(7)] for d in pa], ans_dim=[[d["by_point"][str(p)]["dim"] for p in range(7)] for d in pa],
                    ans_unt=[[d["by_point"][str(p)]["lin"] for p in range(7)] for d in pu], name=[[d["name_known"][str(p)] for p in range(7)] for d in pa])
    if all("mlp16" in d["frame_split"]["1"] for d in pr):
        rows = [("linear probe", "lin")] + [(f"network, {h:,} hidden units", f"mlp{h}") for h in (16, 64, 256, 1024)]
        D["cap"] = dict(rows=[dict(name=n, real=fs(pr, k), ctrl=fs(pr, k + "_ctrl")) for n, k in rows])
        F["mlp16_c"] = rng_pct(fs(pr, "mlp16_ctrl")); F["mlp1024"] = rng_pct(fs(pr, "mlp1024")); F["mlp1024_c"] = rng_pct(fs(pr, "mlp1024_ctrl"))
        F["mlp1024_s"] = rng_pct([a - b for a, b in zip(fs(pr, "mlp1024"), fs(pr, "mlp1024_ctrl"))])
    # ---- Advanced tables (HTML rows as facts) ----
    P2 = lambda v: pct(v)
    def rows(label_vals):
        return "".join("<tr><td>" + lab + "</td>" + "".join('<td class="n">' + v + "</td>" for v in vals) + "</tr>" for lab, vals in label_vals)
    a1 = []
    for s_, (a, u, r_, ru) in enumerate(zip(pa, pu, pr, pru)):
        a1 += [(f"seed {s_}, at the answer: linear", [P2(a["by_point"][str(p)]["lin"]) for p in range(7)]),
               (f"seed {s_}, at the answer: difference in means", [P2(a["by_point"][str(p)]["dim"]) for p in range(7)]),
               (f"seed {s_}, at the answer: linear on made-up countries", [P2(a["by_point"][str(p)]["lin_ctrl"]) for p in range(7)]),
               (f"seed {s_}, untrained, at the answer: linear", [P2(u["by_point"][str(p)]["lin"]) for p in range(7)]),
               (f"seed {s_}, at the name ({n_sel} people): linear", [P2(a["name_known"][str(p)]) for p in range(7)]),
               (f"seed {s_}, untrained, at the name ({n_sel} people): linear", [P2(u["name_known"][str(p)]) for p in range(7)]),
               (f"seed {s_}, at the name (600 people): linear", [P2(r_["by_point"][str(p)]["lin"]) for p in range(7)]),
               (f"seed {s_}, at the name (600 people): difference in means", [P2(r_["by_point"][str(p)]["dim"]) for p in range(7)]),
               (f"seed {s_}, untrained, at the name (600 people): linear", [P2(ru["by_point"][str(p)]["lin"]) for p in range(7)])]
    F["tab_a1"] = rows(a1)
    a2 = []
    for s_, (a, b_) in enumerate(zip(pa, beh)):
        okc = np.array(b_["per_person_country_ok"])
        a2 += [(f"seed {s_}: magpie's own answer", [P2(okc[LOW].mean())] + [P2(okc[(~hop) & (rung == r)].mean()) for r in (100, 300, 1000)] + [P2(b_["country_twohop"])]),
               (f"seed {s_}: probe at the answer, after block 6", [P2(a["low_rungs"]["6"])] + [P2(a["by_rung"]["6"][str(r)]) for r in (100, 300, 1000)] + [P2(a["twohop"]["6"]["acc_true"])]),
               (f"seed {s_}: probe agrees with magpie's own answer", ["", "", "", ""] + [P2(a["twohop"]["6"]["agree_magpie"])])]
    F["tab_a2"] = rows(a2)
    a3 = []
    for s_, (r_, ru) in enumerate(zip(pr, pru)):
        for nm, L in (("trained", r_), ("untrained", ru)):
            a3 += [(f"seed {s_}, {nm}: linear, real / made-up", [P2(L["frame_split"][str(p)]["lin"]) + " / " + P2(L["frame_split"][str(p)]["lin_ctrl"]) for p in range(7)])]
    F["tab_a3"] = rows(a3)
    if "cap" in D:
        a3b = []
        for s_, (r_, ru) in enumerate(zip(pr, pru)):
            for nm, L in (("trained", r_), ("untrained", ru)):
                a3b += [(f"seed {s_}, {nm}", [P2(L["frame_split"]["1"][k]) + " / " + P2(L["frame_split"]["1"][k + "_ctrl"]) for k in ("lin", "mlp16", "mlp64", "mlp256", "mlp1024")])]
        F["tab_a3b"] = rows(a3b)
    sc = J("scatter_ans_s0_final.json"); scu = J("scatter_ans_s0_untrained.json")
    if sc and scu and "answer" in sc:
        D["scatter"] = {pl: dict(trained=sc[pl]["points"], untrained=scu[pl]["points"]) for pl in ("answer", "name")}
        D["scatter_acc"] = {pl: dict(trained=sc[pl]["acc"], untrained=scu[pl]["acc"]) for pl in ("answer", "name")}
        F["sc_a6"] = pct(sc["answer"]["acc"]["6"]); F["sc_n_best"] = pct(max(sc["name"]["acc"].values()))
    er = seeds("final", "erase_ho_s{s}_{k}.json")   # held-out erasure (erase_heldout.py); erase.py's in-sample run is superseded
    ex = [J(f"extra_s{s_}.json") for s_ in SEEDS]
    if all(er) and all(ex):
        BL = [str(b) for b in range(1, 7)]
        g = lambda key, b: [e["blocks"][b][key] for e in er]
        rmean = lambda b: [float(np.mean([e["blocks"][b][k] for k in ("rand1", "rand1b", "rand1c")])) for e in er]
        D["erase"] = dict(none=[e["none"] for e in er],
                          proj=[[e["blocks"][b]["inlp1"] for b in BL] for e in er], made_up=[[e["blocks"][b]["made_up"] for b in BL] for e in er],
                          random=[[float(np.mean([e["blocks"][b][k] for k in ("rand1", "rand1b", "rand1c")])) for b in BL] for e in er],
                          leace=[[e["blocks"][b]["leace"] for b in BL] for e in er], mu_leace=[[e["blocks"][b]["mu_leace"] for b in BL] for e in er])
        F["er_none"] = rng_pct(D["erase"]["none"]); F["er_town_none"] = rng_pct([e["none_town"] for e in er])
        for b in BL:
            F[f"er_p{b}"] = rng_pct(g("inlp1", b)); F[f"er_m{b}"] = rng_pct(g("made_up", b)); F[f"er_r{b}"] = rng_pct(rmean(b))
            F[f"er_l{b}"] = rng_pct(g("leace", b)); F[f"er_ml{b}"] = rng_pct(g("mu_leace", b))
            F[f"er_i{b}"] = rng_pct(g("inlp20", b)); F[f"er_mi{b}"] = rng_pct(g("mu_inlp20", b)); F[f"er_ri{b}"] = rng_pct(g("rand20", b))
        F["left_none6"] = rng_pct([e["blocks"]["6"]["left"]["none"] for e in er]); F["left_p6"] = rng_pct([e["blocks"]["6"]["left"]["inlp1"] for e in er])
        F["left_l"] = rng_pct([e["blocks"][b]["left"]["leace"] for e in er for b in BL]); F["left_i6"] = rng_pct([e["blocks"]["6"]["left"]["inlp20"] for e in er])
        F["rank_i6"] = rng_pct([e["blocks"]["6"]["rank_inlp"]["20"] / 100 for e in er]).replace("%", "")
        tw = lambda key: [e["blocks"]["6"]["town"][key] for e in er]
        F["er_tp6"] = rng_pct(tw("inlp1")); F["er_tl6"] = rng_pct(tw("leace")); F["er_tml6"] = rng_pct(tw("mu_leace")); F["er_tr6"] = rng_pct(tw("rand1"))
        F["er_ti6"] = rng_pct(tw("inlp20")); F["er_tmi6"] = rng_pct(tw("mu_inlp20"))
        F["name_frame0"] = rng_pct([v for x in ex for v in x["name_frame0"].values()]); F["name_frame2"] = rng_pct([x["name_frame2"] for x in ex]); F["name_frame2_all"] = rng_pct([x["name_frame2_all"] for x in ex]); F["th_chance"] = rng_pct([x["twohop_chance"] for x in ex])
        F["agree_sel"] = rng_pct([x["heldout_agree_sel"] for x in ex])
        F["cos6_unt"] = "{} to {}".format(*[num(v) for v in sorted([min(float(np.mean(d["cos"]["6"])) for d in pu), max(float(np.mean(d["cos"]["6"])) for d in pu)])])
        F["A_all_maj"] = pct(90 / 600)
        nz = J("noise_probe.json"); F["noise_rng"] = rng_pct(nz["noise"]); F["noise_max"] = pct(max(nz["noise"])); F["noise_mean"] = pct(float(np.mean(nz["noise"]))); F["noise_trmaj"] = pct(nz["train_majority"])
        a4 = []
        for s_, e in enumerate(er):
            a4.append((f"seed {s_}, nothing erased", [pct(e["none"]), "", "", "", "", "", ""]))
            for b in BL:
                q = e["blocks"][b]
                a4.append((f"seed {s_}, after block {b}", [pct(q["inlp1"]), pct(q["made_up"]), " / ".join(pct(q[k]) for k in ("rand1", "rand1b", "rand1c")),
                                                           pct(q["leace"]), pct(q["mu_leace"]), pct(q["inlp20"]) + " / " + pct(q["mu_inlp20"]) + " / " + pct(q["rand20"]),
                                                           pct(q["left"]["none"]) + " / " + pct(q["left"]["inlp1"]) + " / " + pct(q["left"]["leace"]) + " / " + pct(q["left"]["inlp20"])]))
        F["tab_a4"] = rows(a4)
        F["tab_a4t"] = rows([(f"seed {s_}", [pct(e["none_town"])] + [pct(e["blocks"]["6"]["town"][k]) for k in ("inlp1", "rand1", "leace", "mu_leace", "inlp20", "mu_inlp20")]) for s_, e in enumerate(er)])
        # ---- the verdict rule (lesson 1), paired form: per-seed differences; counts when all have one sign and lie beyond 0 by more than their spread ----
        VR = []; VV = {}
        def verdict(name, a, b, an, bn, key=None, n=None):
            # n: the score is a share of n people (held-out erasure: 180); then compare whole counts, so a tie is a tie
            if n: a = [round(x * n) / n for x in a]; b = [round(x * n) / n for x in b]; d = [(round(x * n) - round(y * n)) for x, y in zip(a, b)]
            else: d = [round(x - y, 9) for x, y in zip(a, b)]
            sp = max(d) - min(d); ok = min(abs(x) for x in d) > sp and (min(d) > 0 or max(d) < 0)
            if n: d = [x / n for x in d]; sp = sp / n
            VR.append((name, [rng_pct(a), rng_pct(b), rng_pct(d), pct(sp), "counts" if ok else "cannot tell"]))
            if key: VV[key] = ok
            return ok
        def fixed(name, a, v0, an, bn):   # against a fixed number: every seed beyond it, same side, by more than the group's spread
            sp = round(max(a) - min(a), 9); ok = (round(min(a) - v0, 9) > sp) or (round(v0 - max(a), 9) > sp)
            VR.append((name, [rng_pct(a), pct(v0, 1), "", pct(sp), "counts" if ok else "cannot tell"]))
        for p_ in range(7):
            verdict(f"At the answer, {'embedding' if p_ == 0 else 'after block ' + str(p_)}: trained against untrained", bp(pa, "lin", p_), bp(pu, "lin", p_), "trained", "untrained")
        for p_ in range(1, 7):
            verdict(f"At the name, after block {p_}: trained against untrained", [d["name_known"][str(p_)] for d in pa], [d["name_known"][str(p_)] for d in pu], "trained", "untrained")
        verdict("At the answer, after block 6: real against made-up countries", bp(pa, "lin", 6), bp(pa, "lin_ctrl", 6), "real", "made-up")
        verdict("At the answer, after block 6: probe against difference in means", bp(pa, "lin", 6), bp(pa, "dim", 6), "probe", "means")
        verdict("Cosine of probe and difference in means, after block 6: trained against untrained", [float(np.mean(d["cos"]["6"])) for d in pa], [float(np.mean(d["cos"]["6"])) for d in pu], "trained", "untrained")
        verdict("At the name, split by frame, after block 1: real against made-up", fs(pr, "lin"), fs(pr, "lin_ctrl"), "real", "made-up")
        verdict("Rungs 1 and 10 against rungs 100 to 1,000 (after block 6)", [d["low_rungs"]["6"] for d in pa], bp(pa, "lin", 6), "1 and 10", "100 to 1,000")
        verdict("Two-hop half: agrees with magpie against agreement by chance", [d["twohop"]["6"]["agree_magpie"] for d in pa], [x["twohop_chance"] for x in ex], "observed", "chance")
        for b in BL:
            verdict(f"Erased after block {b}: one projection against the made-up countries' projection", g("inlp1", b), g("made_up", b), "country", "made-up", key=f"p{b}", n=180)
        for b in BL:
            verdict(f"Erased after block {b}: LEACE against LEACE on made-up countries", g("leace", b), g("mu_leace", b), "country", "made-up", key=f"l{b}", n=180)
        for b in BL:
            verdict(f"Erased after block {b}: INLP, 20 rounds, against the same on made-up countries", g("inlp20", b), g("mu_inlp20", b), "country", "made-up", key=f"i{b}", n=180)
        fixed("Left readable after one projection, block 6 (a fresh probe), against chance", [e["blocks"]["6"]["left"]["inlp1"] for e in er], 0.125, "fresh probe", "chance")
        fixed("Left readable after LEACE, block 6 (a fresh probe), against chance", [e["blocks"]["6"]["left"]["leace"] for e in er], 0.125, "fresh probe", "chance")
        verdict("Town answer, erased after block 6: LEACE against LEACE on made-up countries", tw("leace"), tw("mu_leace"), "country", "made-up", n=180)
        # ---- size-matched twins (erase_sizematch.py, expert review v2): the twin's edit scaled to the real eraser's size ----
        sm = seeds("final", "erase_sm_s{s}_{k}.json"); assert all(sm), "run erase_sizematch.py"
        smg = lambda key, b: [e[b][key] for e in sm]; szg = lambda key, b: [e[b]["size"][key] for e in sm]
        for b in ("5", "6"):
            assert all(abs(x - y) < 1e-9 for x, y in zip(smg("proj", b), g("inlp1", b))) and all(abs(x - y) < 1e-9 for x, y in zip(smg("leace", b), g("leace", b))), "size-matched run does not reproduce erase_heldout"
            verdict(f"Erased after block {b}: one projection against its made-up twin scaled to the same edit size", smg("proj", b), smg("proj_twin_sized", b), "country", "made-up", key=f"sp{b}", n=180)
            verdict(f"Erased after block {b}: LEACE against its made-up twin scaled to the same edit size", smg("leace", b), smg("leace_twin_sized", b), "country", "made-up", key=f"sl{b}", n=180)
            for k, nm in (("proj", "sp"), ("leace", "sl")):
                F[f"er_{nm}{b}"] = rng_pct(smg(k + "_twin_sized", b))
                F[f"sz_{nm}{b}"] = rng_pct(szg(k, b)); F[f"sz_{nm}t{b}"] = rng_pct(szg(k + "_twin", b)); F[f"sz_{nm}s{b}"] = rng_pct(szg(k + "_twin_sized", b))
            F[f"gap_sl{b}"] = rng_pct([round(x * 180) / 180 - round(y * 180) / 180 for x, y in zip(smg("leace_twin_sized", b), smg("leace", b))]).replace("%", "")
        assert VV["sp6"] and VV["sl6"] and not VV["sp5"], VV
        # ---- block 5 rerun fresh (erase_rerun5.py: new folds, new made-up countries; cold read v4): lesson 1's at-the-edge rule ----
        rr = seeds("final", "erase_rerun5_s{s}_{k}.json"); assert all(rr), "run erase_rerun5.py"
        verdict("Rerun, fresh folds and made-up countries: erased after block 5, LEACE against its scaled twin", [e["leace"] for e in rr], [e["twin_sized"] for e in rr], "country", "made-up", key="sl5r", n=180)
        EDGE5 = VV["sl5"] and not VV["sl5r"]
        s14 = seeds("final", "erase_sm14_s{s}_{k}.json"); assert all(s14), "run erase_sizematch.py with blocks 1,2,3,4"
        tw_all = lambda e1, e2, key: [e1[b][key] for b in "1234"] + [e2[b][key] for b in "56"]
        D["erase"]["proj_twin"] = [tw_all(a_, b_, "proj_twin_sized") for a_, b_ in zip(s14, sm)]
        D["erase"]["leace_twin"] = [tw_all(a_, b_, "leace_twin_sized") for a_, b_ in zip(s14, sm)]
        for b in "1234":
            assert all(abs(x - y) < 1e-9 for x, y in zip([e[b]["leace"] for e in s14], g("leace", b))), "sm14 does not reproduce erase_heldout"
            verdict(f"Erased after block {b}: one projection against its made-up twin scaled to the same edit size", [e[b]["proj"] for e in s14], [e[b]["proj_twin_sized"] for e in s14], "country", "made-up", key=f"sp{b}", n=180)
            verdict(f"Erased after block {b}: LEACE against its made-up twin scaled to the same edit size", [e[b]["leace"] for e in s14], [e[b]["leace_twin_sized"] for e in s14], "country", "made-up", key=f"sl{b}", n=180)
        # before block 5 no real eraser lowers the answer more than its scaled twin (block 3's projection leaves a few MORE people right)
        for e_, k_ in (("p", "proj"), ("l", "leace")):
            for b in "1234":
                assert not (VV[f"s{e_}{b}"] and np.mean([x[b][k_] for x in s14]) < np.mean([x[b][k_ + "_twin_sized"] for x in s14])), (e_, b)
        d3 = [round(x["3"]["proj"] * 180) - round(x["3"]["proj_twin_sized"] * 180) for x in s14]; F["sp3_more"] = f"{min(d3)} to {max(d3)}"
        for key in ("sp5", "sp6", "sl5", "sl6"): F[f"vw_{key}"] = "lower in every seed" if VV[key] else "cannot tell"
        if EDGE5 or not VV["sl5"]: F["vw_sl5"] = "cannot tell"
        l1 = g("leace", "1") + g("mu_leace", "1"); F["er_min1"] = pct(min(l1)); F["er_max1"] = pct(max(l1)); F["er_rl5"] = rng_pct([e["leace"] for e in rr]); F["er_rsl5"] = rng_pct([e["twin_sized"] for e in rr])
        sg = lambda d: ("+" if d > 0 else "−" if d < 0 else "") + str(abs(d))
        b5 = []
        for s_, (e, q) in enumerate(zip(sm, rr)):
            a1, t1 = round(e["5"]["leace"] * 180), round(e["5"]["leace_twin_sized"] * 180); a2, t2 = q["n_leace"], q["n_twin"]
            b5.append((f"seed {s_}", [f"{a1} ({pct(a1 / 180)})", f"{t1} ({pct(t1 / 180)})", sg(a1 - t1), f"{a2} ({pct(a2 / 180)})", f"{t2} ({pct(t2 / 180)})", sg(a2 - t2)]))
        F["tab_b5"] = rows(b5)
        d1 = [round(e["5"]["leace"] * 180) - round(e["5"]["leace_twin_sized"] * 180) for e in sm]; d2 = [q["n_leace"] - q["n_twin"] for q in rr]
        F["b5_first"] = f"{min(abs(x) for x in d1)} to {max(abs(x) for x in d1)}" if all(x < 0 for x in d1) else None
        F["b5_text"] = ((f"After block 5, LEACE came out {F['b5_first']} people below its twin in every seed, a pass so narrow that one borderline person decides it, " if F["b5_first"] else "After block 5, LEACE and its twin differ by a few people, in both directions, ")
                        + ("already too close to call by lesson 1's rule (the smallest gap is no bigger than the gaps' spread), " if not VV["sl5"] else "")
                        + f"and a fresh rerun (new groups, new made-up countries) {'flipped the sign in ' + str(sum(x > 0 for x in d2)) + ' seeds' if any(x > 0 for x in d2) else 'did not reproduce it'}: we cannot tell.")
        F["b5_first_v"] = ("passes only by one person: in seed 2 one person sits so close to the boundary that rounding in the arithmetic moves them (the twin gets 147 here, 146 when the eraser is built entirely in 64-bit floats), and with 146 the differences are −4, −6 and −3, spread 3: a tie" if VV["sl5"] else "a tie, cannot tell")
        # rows the rerun supersedes (expert review v3): block 5, LEACE against its twins
        for i, (nm, r) in enumerate(VR):
            if nm.startswith("Erased after block 5: LEACE against") and r[-1] == "counts": VR[i] = (nm + " (superseded by the rerun below; combined: cannot tell)", r[:-1] + ["superseded"])
        nshort = sum(x[b]["size"][k + "_twin_sized"] < x[b]["size"][k] for x in s14 for b in "1234" for k in ("proj", "leace"))
        F["sz_short"] = f"{nshort} of {len(s14) * 8}"
        # ---- where the country survives LEACE (erase_why.py, cold reads v3 item 2) ----
        wy = seeds("final", "erase_why_s{s}_{k}.json"); assert all(wy), "run erase_why.py"
        for b in ("5", "6"):
            assert all(abs(e[b]["whole"] - x) < 1e-9 for e, x in zip(wy, g("leace", b))), "erase_why does not reproduce erase_heldout"
            for v in ("first", "ans_only", "insample"): F[f"why_{v}{b}"] = rng_pct([e[b][v] for e in wy])
        F["tab_verdicts"] = rows(VR)
        assert VV["p6"] and VV["l6"] and VV["l5"] and not any(VV[f"p{b}"] for b in "12345") and not any(VV[f"l{b}"] for b in "1234"), VV
        for p_ in range(7): F[f"B_unt{p_}"] = rng_pct(bp(pu, "lin", p_))
        F["sum_erase"] = (f"held out, against the same eraser fit on made-up countries with its edit scaled to the same size: after block 6, LEACE {F['er_l6']} against {F['er_sl6']}, one projection {F['er_p6']} against {F['er_sp6']}, "
                          f"but there the output reads the same directions, so the drop is nearly by construction; after block 5, LEACE {F['er_l5']} against {F['er_sl5']}, and a fresh rerun {F['er_rl5']} against {F['er_rsl5']}: cannot tell; after blocks 1 to 4: cannot tell")
        F["sum_answer"] = (f"At the name we cannot tell: a probe reads the country of new people {F['A_pts']} of the time, mostly within what probes on pure noise score ({F['noise_rng']}); "
                           f"the split by frame that seemed to find it there had learned people, not countries. At the answer position it becomes readable from block 3 on, best after block 6 ({F['B_lin6']}, "
                           f"untrained magpie {F['B_unt6']}), and removing the country's directions there lowers magpie's answer (LEACE: {F['er_l6']}, against {F['er_sl6']} for its size-matched made-up twin), but there the output layer reads the same directions, so the drop is nearly by construction. "
                           f"The informative test is after block 5, and there we cannot tell: LEACE left {F['er_l5']} against {F['er_sl5']} for its twin (nothing erased {F['er_none']}), too close to call, and a fresh rerun flipped the sign. "
                           f"On people whose country magpie was never told, the same directions follow magpie's own answer ({F['th_agree']}, chance {F['th_chance']}), not the truth ({F['th_true']}): they carry what magpie is about to say.")

times = J("times.json") or {}
F.update({k: str(v) for k, v in times.items()})
json.dump(F, open(os.path.join(DATA, "facts.json"), "w"), indent=1, ensure_ascii=False)
with open(os.path.join(HERE, "..", "parts", "22_js_it2_data.js"), "w") as f:
    f.write("// written by src/lesson/make_l2.py from src/data/*.json; do not edit by hand\nwindow.IT2D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(F), "facts;", ", ".join(sorted(D)))
