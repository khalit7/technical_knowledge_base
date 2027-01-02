"""make_l1_magpie.py: the magpie half of make_l1_data.py (prose numbers and figure data from out/magpie_checks.json)."""
import numpy as np
S = [0, 1, 2]
CONDS = [("trained", "trained frames, trained names"), ("held_templates", "frames never trained"),
         ("held_names", "names never in these sentences"), ("held_both", "both never trained")]

def add(M, P, D, f, rng):
    tr = lambda s: M[f"seed{s}_trained"]; un = lambda s: M[f"seed{s}_untrained"]
    # the page counts blocks and heads from 1 (course-wide); the runs (TransformerLens) count from 0: relabel on the way out
    HL = lambda r: f"{int(r.split('.')[0]) + 1}.{int(r.split('.')[1]) + 1}"; IL = lambda i: f"{i // 6 + 1}.{i % 6 + 1}"
    SL = lambda st: f"block {int(st.split()[1]) + 1}" if st.startswith("block ") else st
    m = {}
    # behaviour
    m["beh"] = {c: dict(label=lab, acc=[tr(s)["behaviour"][c]["acc"] for s in S], acc_u=[un(s)["behaviour"][c]["acc"] for s in S],
                        ld=[tr(s)["behaviour"][c]["ld"] for s in S], ld_u=[un(s)["behaviour"][c]["ld"] for s in S],
                        top1=[tr(s)["behaviour"][c]["top1"] for s in S]) for c, lab in CONDS}
    for c, _ in CONDS:
        b = m["beh"][c]
        P[f"m_acc_{c}"] = rng(b["acc"]); P[f"m_accu_{c}"] = rng(b["acc_u"]); P[f"m_ld_{c}"] = rng(b["ld"]); P[f"m_ldu_{c}"] = rng(b["ld_u"])
        P[f"m_top1_{c}"] = rng(b["top1"])
        P[f"m_acc_abba_{c}"] = rng([tr(s)["behaviour"][c]["acc_abba"] for s in S]); P[f"m_acc_baba_{c}"] = rng([tr(s)["behaviour"][c]["acc_baba"] for s in S])
    P["m_accu_all"] = rng(sum([m["beh"][c]["acc_u"] for c, _ in CONDS], []))
    # probes
    sites = [p["site"] for p in tr(0)["probe"]]
    pr = dict(sites=[SL(x) for x in sites], test=[[p["test"] for p in tr(s)["probe"]] for s in S], test_u=[[p["test"] for p in un(s)["probe"]] for s in S],
              train=[[p["train"] for p in tr(s)["probe"]] for s in S], shuf_train=[[p["shuf_train"] for p in tr(s)["probe"]] for s in S],
              shuf_test=[[p["shuf_test"] for p in tr(s)["probe"]] for s in S], chance=1 / M["meta"]["probe_classes"])
    m["probe"] = pr
    for i, site in enumerate(sites):
        k = site.replace("block ", "b")
        P[f"m_pr_{k}"] = rng([pr["test"][s][i] for s in S]); P[f"m_pru_{k}"] = rng([pr["test_u"][s][i] for s in S])
        P[f"m_prsh_tr_{k}"] = rng([pr["shuf_train"][s][i] for s in S]); P[f"m_prsh_te_{k}"] = rng([pr["shuf_test"][s][i] for s in S])
        P[f"m_prtr_{k}"] = rng([pr["train"][s][i] for s in S])
    P["m_pr_chance"] = f(pr["chance"], 3); P["m_pr_k"] = str(M["meta"]["probe_classes"])
    # heads
    hs = []
    for s in S:
        h = tr(s)["heads"]; hu = un(s)["heads"]
        hs.append(dict(att=np.ravel(h["att_io"]).tolist(), drop=np.ravel(h["drop"]).tolist(), cand=HL(h["candidate"]), cand_att=h["candidate_att"],
                       cand_drop=h["candidate_drop"], rand=[HL(x) for x in h["random_heads"]], rand_drop=h["random_drops"], base=h["base_ld"],
                       rank=h["rank_of_candidate_by_drop"], top=[HL(x) for x in h["top_by_drop"]], rho=h["spearman_att_drop"],
                       drop_u=np.ravel(hu["drop"]).tolist(), base_u=hu["base_ld"]))
        P[f"m_cand_s{s}"] = HL(h["candidate"]); P[f"m_cand_att_s{s}"] = f(h["candidate_att"]); P[f"m_cand_drop_s{s}"] = f(h["candidate_drop"])
        _r = h["rank_of_candidate_by_drop"]; P[f"m_cand_rank_s{s}"] = str(_r) + ({1: "st", 2: "nd", 3: "rd"}.get(_r if _r < 20 else _r % 10, "th")); P[f"m_top_s{s}"] = ", ".join(HL(x) for x in h["top_by_drop"][:3])
        P[f"m_rand_drop_s{s}"] = rng(h["random_drops"]); P[f"m_rand_med_s{s}"] = f(float(np.median(h["random_drops"])))
        P[f"m_base_s{s}"] = f(h["base_ld"]); P[f"m_rho_s{s}"] = f(h["spearman_att_drop"])
        P[f"m_maxdrop_s{s}"] = f(max(np.ravel(h["drop"])))
        P[f"m_rem_s{s}"] = f(h["base_ld"] - h["candidate_drop"])
    P["m_rho"] = rng([x["rho"] for x in hs]); P["m_cand_drop"] = rng([x["cand_drop"] for x in hs]); P["m_cand_att"] = rng([x["cand_att"] for x in hs])
    P["m_rand_med"] = rng([float(np.median(x["rand_drop"])) for x in hs]); P["m_base"] = rng([x["base"] for x in hs])
    P["m_maxdrop"] = rng([max(x["drop"]) for x in hs])
    P["m_rem"] = rng([x["base"] - x["cand_drop"] for x in hs])
    P["m_share"] = rng([x["cand_drop"] / x["base"] for x in hs])
    m["heads"] = hs
    # heads that attend to the indirect object (weight above 0.2) other than the candidate, and their drops
    quiet, topd = [], []
    for s_, x in zip(S, hs):
        ci = [i for i in range(36) if IL(i) == x["cand"]][0]
        q = [i for i in range(36) if x["att"][i] > 0.2 and i != ci]; quiet.append((len(q), max(x["drop"][i] for i in q) if q else 0.0))
        j = int(np.argmax(x["drop"])); topd.append((IL(j), x["att"][j], x["drop"][j]))
        P[f"m_topd_head_s{s_}"] = topd[-1][0]; P[f"m_topd_att_s{s_}"] = f(topd[-1][1]); P[f"m_topd_drop_s{s_}"] = f(topd[-1][2])
    P["m_quiet_n"] = rng([q[0] for q in quiet], 0); P["m_quiet_maxdrop"] = f(max(q[1] for q in quiet))
    P["m_topd_att"] = rng([t[1] for t in topd]); P["m_topd_drop"] = rng([t[2] for t in topd])
    # saliency
    sal = [M[f"seed{s}_saliency"] for s in S]
    P["m_sal_tr"] = rng([x["share_names_trained"] for x in sal]); P["m_sal_un"] = rng([x["share_names_untrained"] for x in sal])
    P["m_sal_uni"] = f(sal[0]["share_uniform"]); P["m_sal_rho"] = rng([x["rank_corr"] for x in sal])
    P["m_sal_io_tr"] = rng([x["share_io_trained"] for x in sal]); P["m_sal_io_un"] = rng([x["share_io_untrained"] for x in sal])
    m["sal"] = dict(tokens=sal[0]["example_tokens"], trained=sal[0]["example_trained"], untrained=sal[0]["example_untrained"], text=sal[0]["example_text"])
    P["m_sal_text"] = sal[0]["example_text"]
    P["held_names"] = ", ".join(M["meta"]["names_held"]); P["example_prompt"] = M["meta"]["example"]
    P["n_train_names"] = str(len(M["meta"]["names_train"]))
    P["n_train_frames"] = str(len(M["meta"]["templates"]) - len(M["meta"]["held_templates"]))
    P["m_acc_baba_all"] = rng([tr(s)["behaviour"][c]["acc_baba"] for s in S for c, _ in CONDS])
    P["m_pru_b3_3"] = rng([pr["test_u"][s][sites.index("block 3")] for s in S], 3)
    import json, os
    ua = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "untrained_attention.json")))
    ln = ua.pop("_lengths"); P["ua_len"] = f"{ln['min']} to {ln['max']}"; P["ua_len_mean"] = str(round(ln["mean"]))
    P["ua_max"] = rng([v["mean_max_weight"] for v in ua.values()], 3); P["ua_even"] = f(list(ua.values())[0]["even_spread"], 3)
    P["ua_s"] = rng([v["weight_on_S_both"] for v in ua.values()], 3); P["ua_io"] = rng([v["weight_on_IO"] for v in ua.values()], 3)
    # the review's follow-up runs (review_checks.py): three more draws of 600 prompts for the heads, a second behaviour draw,
    # verbatim overlap with the training documents, and the frame groups mean ablation averages over
    rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "review_checks.json")
    R = json.load(open(rp)); RH = R["heads"]
    P["r_acc2_held_both"] = rng([R["behaviour_draw2"][f"seed{s}_trained"]["held_both"]["acc"] for s in S])
    P["r_accu2_all"] = rng([R["behaviour_draw2"][f"seed{s}_untrained"][c]["acc"] for s in S for c, _ in CONDS])
    ov = R["overlap"]["trained_draw1"]; P["ov_tr"] = f"{round(ov * 1000)} of 1,000"
    P["r_grp"] = f"{min(R['mean_groups_draw7'])} to {max(R['mean_groups_draw7'])}"
    dr = [d for d in RH["seed0"]]; P["r_ndraws"] = str(len(dr))
    allv = [v for s in S for v in RH[f"seed{s}"].values()]
    P["r_rho_p"] = rng([RH[f"seed{s}"]["7"]["spearman_p"] for s in S]); P["r_rho_p_all"] = rng([v["spearman_p"] for v in allv])
    P["r_rho_all"] = rng([v["spearman"] for v in allv]); P["r_pearson_all"] = rng([v["pearson"] for v in allv])
    _o = lambda r: str(r) + {1: "st", 2: "nd", 3: "rd"}.get(r, "th")
    _rk = [v["candidate_rank"] for v in allv]; P["r_cand_rank_all"] = _o(min(_rk)) if min(_rk) == max(_rk) else f"{_o(min(_rk))} to {_o(max(_rk))}"
    P["r_beats"] = rng([RH[f"seed{s}"]["7"]["candidate_beats_random"] for s in S], 0)
    for s in S:
        vs = list(RH[f"seed{s}"].values())
        P[f"r_cand_drop_s{s}"] = rng([v["candidate_drop"] for v in vs]); P[f"r_top_drop_s{s}"] = rng([v["top_drop"] for v in vs])
        P[f"r_top_s{s}"] = "/".join(sorted({HL(v["top"]) for v in vs}))
        P[f"r_cand_first_s{s}"] = str(sum(v["candidate_rank"] == 1 for v in vs))
    P["r_s0_top"] = rng([v["drop"][(int(P["m_topd_head_s0"][0]) - 1) * 6 + int(P["m_topd_head_s0"][2]) - 1] for v in RH["seed0"].values()])
    P["m_topd_att_s12"] = rng([topd[1][1], topd[2][1]])
    P["m_ld_pairs"] = "; ".join(f"seed {s_}: {f(tr(s_)['behaviour']['trained']['ld'])} to {f(tr(s_)['behaviour']['held_templates']['ld'])}" for s_ in S)
    P["m_top1_pairs"] = ", ".join(f(tr(s_)["behaviour"]["held_templates"]["top1"]) for s_ in S)
    # the course's rule (stated once in the lesson's opening):
    #  two groups with no natural pairing: gap = difference of the means; spread = the larger of the two ranges; counts when gap >= 3 x spread
    #  (no such comparison in this lesson: trained against untrained is paired by seed);
    #  paired (the same seeds or draws measured twice): the per-seed differences must each be beyond 0 by more than their own range;
    #  at the edge: a result that passes but falls under when rerun on a fresh draw (or a different probe on a fresh draw) is cannot tell.
    # Computed from the printed (rounded half-up) values, so a reader can redo each row of the aside "The numbers behind each verdict".
    R_ = lambda x, n: float(f(x, n))
    from decimal import Decimal as _D, ROUND_HALF_UP as _HU
    def mean_(xs, n):
        m = sum(_D(f(x, n)) for x in xs) / len(xs); return float(m.quantize(_D(1).scaleb(-n), rounding=_HU))
    def gs(a_, b_, n=3):
        ma, mb = mean_(a_, n), mean_(b_, n)
        return R_(abs(_D(repr(ma)) - _D(repr(mb))), n), R_(max(_D(f(max(a_), n)) - _D(f(min(a_), n)), _D(f(max(b_), n)) - _D(f(min(b_), n))), n)
    VR = []
    def paired(key, label, names, ds, n=2, extra=""):
        rd = [R_(d, n) for d in ds]; sp = R_(max(_D(f(x, n)) for x in ds) - min(_D(f(x, n)) for x in ds), n); lo = min(rd)
        ok = lo > sp; vd = "counts" if ok else "cannot tell"
        P[f"ok_{key}"] = vd
        VR.append(f"<tr><td>{label}</td><td>differences, " + ", ".join(f"{a}: {f(d, n)}" for a, d in zip(names, ds)) + f"{extra}</td><td>paired: smallest {f(lo, n)} against their spread {f(sp, n)}</td><td>{vd}</td></tr>")
        return ok
    i3, i0, i5 = sites.index("block 3"), sites.index("block 0"), sites.index("block 5")
    # trained against untrained magpie is paired by seed (each seed's own step-0 checkpoint is its control):
    #  per-seed differences, all of one sign, each beyond 0 by more than the differences' spread.
    # At the edge: the same test on the course reviewer's rerun (a different probe, Adam with L2, on a fresh draw of
    #  prompts; ../expert_l1/recompute_magpie.json, copied per seed into out/reviewer_draw.json as "probe") must agree.
    XR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "reviewer_draw.json")))
    def pform(ds, n=3):
        rd = [_D(f(d, n)) for d in ds]; sp = max(rd) - min(rd); lo = min(abs(x) for x in rd)
        ok = (all(x > 0 for x in rd) or all(x < 0 for x in rd)) and lo > sp
        return ok, rd, sp, lo
    def tvu(key, label, a_, b_, rerun=None, n=3, na="trained", nb="untrained"):
        ok, rd, sp, lo = pform([x - y for x, y in zip(a_, b_)], n)
        vd = "counts" if ok else "cannot tell"
        if ok and rerun is not None:
            ok2, rd2, sp2, lo2 = pform([x - y for x, y in zip(*rerun)], n)
            if not ok2:
                vd = f"cannot tell (at the edge: a different probe on a fresh draw gives differences " + ", ".join(f(float(x), n) for x in rd2) + \
                     f"; smallest {f(float(lo2), n)} against their spread {f(float(sp2), n)})"
        P[f"ok_{key}"] = vd; P[f"va_{key}"] = rng(a_, n); P[f"vb_{key}"] = rng(b_, n)
        P[f"lo_{key}"], P[f"sp_{key}"], P[f"d_{key}"] = f(float(lo), n), f(float(sp), n), ", ".join(f(float(x), n) for x in rd)
        VR.append(f"<tr><td>{label}</td><td>{na}: " + ", ".join(f(x, n) for x in a_) + f"; {nb}: " + ", ".join(f(x, n) for x in b_) +
                  f"; differences by seed: {P[f'd_{key}']}</td><td>paired by seed: smallest {P[f'lo_{key}']} against their spread {P[f'sp_{key}']}</td><td>{vd}</td></tr>")
    RP = lambda site, tr_: [XR[f"seed{s}"]["probe"][site][tr_] for s in S]

    tvu("beh", "1: accuracy, both never trained", [tr(s)["behaviour"]["held_both"]["acc"] for s in S], [un(s)["behaviour"]["held_both"]["acc"] for s in S])
    paired("ld", "1: logit difference, trained frames minus new frames", [f"seed {s}" for s in S],
           [tr(s)["behaviour"]["trained"]["ld"] - tr(s)["behaviour"]["held_templates"]["ld"] for s in S])
    tvu("pr0", "2: probe after block 1", [pr["test_u"][s][i0] for s in S], [pr["test"][s][i0] for s in S], (RP("block 0", "un"), RP("block 0", "tr")), na="untrained", nb="trained")
    tvu("pr5", "2: probe after block 6", [pr["test"][s][i5] for s in S], [pr["test_u"][s][i5] for s in S], (RP("block 5", "tr"), RP("block 5", "un")))
    # section 3's per-seed table (4 columns): story (c)'s head, heads that drop more in some draw, the random heads
    rows = []
    X = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "reviewer_draw.json")))   # the reviewer's 5th draw
    for s_ in S:
        vs = list(RH[f"seed{s_}"].values()); cand = vs[0]["candidate"]; ci = int(cand[0]) * 6 + int(cand[2])
        above = {}
        for v in vs:
            for k in range(36):
                if v["drop"][k] > v["drop"][ci]: above.setdefault(k, []).append(v["drop"][k])
        # a head ahead in only some draws: its range over all the draws, and in how many it is ahead
        ab = "; ".join(f"{IL(k)}: {rng([v['drop'][k] for v in vs])}" + ("" if len(d) == len(vs) else f" (ahead in {len(d)} of {len(vs)} draws)")
                       for k, d in sorted(above.items(), key=lambda t: -max(t[1])))
        rh = M[f"seed{s_}_trained"]["heads"]["random_heads"]; ri = [int(h[0]) * 6 + int(h[2]) for h in rh]
        med = rng([float(np.median([v["drop"][k] for k in ri])) for v in vs])
        beats = rng([sum(v["drop"][ci] > v["drop"][k] for k in ri) for v in vs], 0)
        lost = sorted({k for v in vs for k in ri if v["drop"][k] >= v["drop"][ci]})
        lz = "" if not lost else " (not " + ", ".join(IL(k) for k in lost) + ")"
        P[f"r_lost_s{s_}"] = ", ".join(IL(k) for k in lost) or "none"
        rows.append(f"<tr><td>{s_}</td><td>{HL(cand)}: {rng([v['drop'][ci] for v in vs])}</td><td>{ab}</td><td>median {med}; it beats {beats} of 20{lz}</td></tr>")
        # paired over the draws: the head that drops most (on average) minus story (c)'s head, per draw, plus the reviewer's 5th draw
        ti = max(range(36), key=lambda k: np.mean([v["drop"][k] for v in vs]) if k != ci else -1e9)
        xd = X[f"seed{s_}"]["drop"]; x5 = xd[ti] - xd[ci]
        ds = [v["drop"][ti] - v["drop"][ci] for v in vs] + [x5]
        paired(f"h{s_}", f"3: seed {s_}, head {IL(ti)} minus head {HL(cand)} (drop)", ["draw 1", "draw 2", "draw 3", "draw 4", "reviewer's draw 5"], ds)
        P[f"r_other_s{s_}"] = IL(ti)
    P["r_heads_rows"] = "".join(rows)
    tvu("sal", "5: saliency share on the names", [M[f"seed{s}_saliency"]["share_names_trained"] for s in S], [M[f"seed{s}_saliency"]["share_names_untrained"] for s in S])
    tvu("pr3", "5: probe after block 4", [pr["test"][s][i3] for s in S], [pr["test_u"][s][i3] for s in S], (RP("block 3", "tr"), RP("block 3", "un")))
    P["v_rows"] = "".join(VR)
    P["m_acc_held_both_3"] = rng([tr(s)["behaviour"]["held_both"]["acc"] for s in S], 3); P["m_accu_held_both_3"] = rng([un(s)["behaviour"]["held_both"]["acc"] for s in S], 3)
    D["m"] = m
