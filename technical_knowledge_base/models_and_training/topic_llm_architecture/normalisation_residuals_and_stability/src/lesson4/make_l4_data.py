"""make_l4_data.py: the lesson's figure data and every run number printed in its text, from out/ -> ../parts/22_js_l4_data.js (window.L4D)
and out/prose.json (the @@key@@ values build.sh puts into the page). A key the page uses that is missing here stops the build."""
import glob, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
WORLD = json.load(open(os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world/numbers.json")))
runs = {}
for f in sorted(glob.glob(os.path.join(O, "runs/*.json"))):
    d = json.load(open(f)); runs.setdefault(d["name"], {})[d["seed"]] = d
def hv(name): return [runs[name][s]["heldout"] for s in sorted(runs.get(name, {}))]
def mean(v): v = [x for x in v if x is not None]; return st.mean(v) if v else None
f3 = lambda v: f"{v:.3f}"
P = {}; D = {}
P["unigram"] = f"{WORLD['floors']['unigram']:.3f}"
for k in ("base", "noresid", "nonorm", "rms", "nofinal", "base_w0"): P[k + "_mean"] = f3(mean(hv(k)))
b0 = runs["base"][0]; n0 = runs["noresid"][0]; P["steps"] = f"{b0['steps']:,}"
spread = lambda k: max(hv(k)) - min(hv(k))
P["spread_main"] = f"{max(spread('base'), spread('noresid'), spread('nonorm')):.3f}"
P["noresid_floor_step"] = str(next(s for s, l in n0["rows"] if l < 6.1))
g = lambda d, step, b: d["grad_blocks"][str(step)][b]
P["g1_base_b1"] = f"{g(b0, 1, 0):.2f}"; P["g1_nores_b1"] = f"{g(n0, 1, 0):.2f}"
P["g10_nores_b1"] = f"{g(n0, 10, 0):.3f}"; P["g10_nores_b6"] = f"{g(n0, 10, 5):.2f}"; P["g100_base_b1"] = f"{g(b0, 100, 0):.2f}"
assert all(runs["noresid"][s]["grad_blocks"]["100"][0] < 1e-6 for s in runs["noresid"]), "a no-residual run kept gradient at block 1"
P["rms_gap"] = f"{abs(round(mean(hv('rms')), 3) - round(mean(hv('base')), 3)):.3f}"
assert abs(mean(hv('rms')) - mean(hv('base'))) < max(spread('rms'), spread('base')), "RMSNorm gap larger than the seed spread"
nn0 = runs["nonorm"][0]; P["nonorm_g1_ratio"] = f"{round(mean([g(runs['base'][s], 1, 0) / g(runs['nonorm'][s], 1, 0) for s in range(3)]), -2):,.0f}"
l_at = lambda d, s: dict(d["rows"])[s]; P["nonorm_l275"] = f"{mean([l_at(runs['nonorm'][s], 275) for s in range(3)]):.2f}"; P["base_l275"] = f"{mean([l_at(runs['base'][s], 275) for s in range(3)]):.2f}"
D["f1"] = dict(loss={k: [runs[k][s]["rows"] for s in sorted(runs[k])] for k in ("base", "noresid", "nonorm")}, unigram=WORLD["floors"]["unigram"],
               grad={k: {st_: runs[k][0]["grad_blocks"][str(st_)] for st_ in (1, 10, 100)} for k in ("base", "noresid")})
# robin
R = json.load(open(os.path.join(O, "robin.json"))); S = R["sizes"]
P["rs_emb"] = f"{S['stream'][0]:.1f}"; P["rw_a1"] = f"{S['write'][1]:.1f}"; P["rw_f1"] = f"{S['write'][2]:.0f}"; P["rs_f1"] = f"{S['stream'][2]:.0f}"
P["rw_min"] = f"{min(S['write'][3:]):.0f}"; P["rw_max"] = f"{max(S['write'][3:]):.0f}"; P["rs_end"] = f"{S['stream'][-1]:.0f}"
P["grow_ratio"] = f"{S['stream'][-2] / S['stream'][0]:.0f}"; P["grow_a8"] = f"{S['stream'][-3] / S['stream'][0]:.0f}"
RC = json.load(open(os.path.join(O, "robin_cos.json"))); cw = RC["cos_with_stream"]
P.update(rc_right=f"{RC['at_right_angles']:.0f}", rc_actual=f"{RC['actual']:.0f}", rc_same=f"{RC['same_direction']:.0f}", rc_pair=f"{RC['pair_median']:.3f}".replace("-", "\u2212"),
         rc_f1=f"{cw[2]:.2f}", rc_lo=f"{min(cw[:2] + cw[3:]):.2f}".replace("-", "\u2212"), rc_hi=f"{max(cw[:2] + cw[3:]):.2f}")
P["robin_base0"] = f"{R['base'][0]:.2f}"
fx = R["fixed_norm"]; P["fix_all"] = f"{mean(fx['delta']):.1f}"; P["fix_final"] = f"{mean(fx['final_only']):.2f}"; P["fix_blocks"] = f"{mean(fx['blocks_only']):.1f}"
D["f2"] = dict(points=S["points"], stream=S["stream"], write=S["write"])
D["robin"] = dict(removal=R["removal"], base=R["base"], max_entry=S["max_entry"], median_entry=S["median_entry"], first=S["max_token_is_first"])
# placement runs (filled when present)
for k in ("post", "post_w0", "post_lr1e-3", "base_lr1e-3", "post_w1500"):
    v = hv(k)
    if v: D.setdefault("place", {})[k] = v
D["place_curves"] = {k: [runs[k][s]["rows"] for s in sorted(runs[k])] for k in ("base", "post", "post_w0", "base_w0", "post_lr1e-3", "base_lr1e-3", "post_w1500") if k in runs}
def cell(k):
    v = hv(k); ok = [x for x in v if x < 5]
    if not v: return "pending"
    return (f"{st.mean(ok):.3f} ({len(ok)} of {len(v)})" if ok else f"did not train (0 of {len(v)})")
for key, k in (("post_cell", "post"), ("post_w0_cell", "post_w0"), ("base_lr_cell", "base_lr1e-3"), ("post_lr_cell", "post_lr1e-3"), ("post_w1500_cell", "post_w1500")): P[key] = cell(k)
pv = hv("post"); P["post_n"] = str(len(pv)); P["post_fail"] = str(sum(x > 5 for x in pv)); P["post_ok"] = f3(mean([x for x in pv if x < 5])) if any(x < 5 for x in pv) else "none"
fails = [runs["post"][s_] for s_ in sorted(runs["post"]) if runs["post"][s_]["heldout"] > 5]
P["post_g100_b1"] = f"{mean([g(d, 100, 0) for d in fails]):.5f}" if fails else "n/a"; P["post_g100_b6"] = f"{mean([g(d, 100, 5) for d in fails]):.3f}" if fails else "n/a"
oks = [runs["post"][s_] for s_ in sorted(runs["post"]) if runs["post"][s_]["heldout"] < 5]
P["post_g100_ok_max"] = f"{max(g(d, 100, 0) for d in oks):.4f}"; P["post_g1_b1"] = f"{g(runs['post'][0], 1, 0):.3f}"; P["post_g1_b6"] = f"{g(runs['post'][0], 1, 5):.3f}"
P["post_l75_all"] = f"{min(r[1] for d in runs['post'].values() for r in d['rows'] if r[0] == 75):.2f} to {max(r[1] for d in runs['post'].values() for r in d['rows'] if r[0] == 75):.2f}"
assert all(min(r[1] for r in d['rows'] if r[0] >= 125 and r[0] <= 125) < 5.8 for d in oks) and all(min(r[1] for r in d['rows']) > 5.9 for d in fails)
P["post_g100_ok_min"] = f"{min(g(d, 100, 0) for d in oks):.4f}"
lst = lambda k: ", ".join(f3(x) for x in hv(k)); P["base_lr_list"] = lst("base_lr1e-3"); P["post_lr_list"] = lst("post_lr1e-3"); P["post_list"] = lst("post"); P["post_maxseed"] = str(max(runs["post"]))
D["place"] = {k: hv(k) for k in ("base", "post", "base_w0", "post_w0", "base_lr1e-3", "post_lr1e-3", "post_w1500")}
# guest
GP = os.path.join(O, "guest.json")
if os.path.exists(GP):
    G = json.load(open(GP)); D["guest"] = {k: G[k] for k in ("base", "removal", "giant")}
    F = [f for f in G["facts"] if f.get("kept")]; nf = len(F); avg = lambda v: sum(v) / len(v)
    D["facts"] = dict(n=nf, embed=avg([f["push"]["embed"] for f in F]), attn=[avg([f["push"]["attn"][i] for f in F]) for i in range(24)],
                      ffn=[avg([f["push"]["ffn"][i] for f in F]) for i in range(24)], lens=[st.median([f["lens_rank"][i] for f in F]) for i in range(25)])
    FA = D["facts"]; tot = [f["logit_minus_mean"] for f in F]
    P["push_total"] = f"{avg(tot):.1f}"; err = max(abs(f["push_sum"] - f["logit_minus_mean"]) for f in F); assert err < 0.02; P["push_check"] = "0.01"
    P["push_early"] = f"{sum(FA['attn'][:17]) + sum(FA['ffn'][:17]):+.1f}".replace("-", "−")
    P["push_last4_pct"] = f"{round(100 * st.median([(sum(f['push']['attn'][20:]) + sum(f['push']['ffn'][20:])) / f['logit_minus_mean'] for f in F]))}%"
    P["push_a22"] = f"{FA['attn'][21]:+.1f}"; P["push_f21"] = f"{FA['ffn'][20]:+.1f}"; P["push_f22"] = f"{FA['ffn'][21]:+.1f}"; P["push_f24"] = f"{FA['ffn'][23]:+.1f}"
    rk = lambda v: f"{int(v):,}"; P["lens_mid"] = rk(FA["lens"][12]); P["lens_20"] = rk(FA["lens"][20]); P["lens_21"] = rk(FA["lens"][21])
    assert FA["lens"][22] == 1 and FA["lens"][21] > 1
    P["guest_check"] = "within 0.000001" if G["check_max_logit_diff"] < 1e-6 else f"{G['check_max_logit_diff']:.1e}"
    P["fact_p"] = f"{avg([f['p'] for f in F]):.2f}"
    # removal
    rb = [mean(x) for x in R["removal"]["block"]]; rs = [mean(x) for x in R["removal"]["swap"]]; RG = G["removal"]
    gb = [mean(x) for x in RG["layer"]]; gs = [mean(x) for x in RG["swap"]]; f2_ = lambda v: f"{v:.2f}"
    P.update(rb_1=f2_(rb[0]), rb_8=f2_(rb[7]), rb_mid_lo=f2_(min(rb[2:7])), rb_mid_hi=f2_(max(rb[2:7])), gb_1=f2_(gb[0]), gb_2=f2_(gb[1]), gb_24=f2_(gb[23]),
             gb_mid_lo=f2_(min(gb[3:23])), gb_mid_hi=f2_(max(gb[3:23])), rs_12=f2_(rs[0]), rs_mid_lo=f2_(min(rs[2:6])), rs_mid_hi=f2_(max(rs[2:6])),
             gs_12=f2_(gs[0]), gs_mid_lo=f2_(min(gs[2:22])), gs_mid_hi=f2_(max(gs[2:22])))
    gk = {d["k"]: mean(d["delta"]) for d in RG["middle_k"]}; rkk = {d["k"]: mean(d["delta"]) for d in R["removal"]["middle_k"]}
    P.update(gk_1=f2_(gk[1]), gk_4=f2_(gk[4]), gk_8=f2_(gk[8]), gk_12=f2_(gk[12]), rk_1=f2_(rkk[1]), rk_3=f2_(rkk[3]), rk_5=f2_(rkk[5]))
    rbr = [round(v, 2) for v in rb]; gbr = [round(v, 2) for v in gb]; RK = {d["k"]: d["skipped"] for d in R["removal"]["middle_k"]}; GK = {d["k"]: d["skipped"] for d in RG["middle_k"]}
    assert RK[3] == [3, 4, 5] and RK[5] == [2, 3, 4, 5, 6] and RK[2] == [4, 5] and GK[12] == list(range(6, 18))   # robin.json: 1-based; guest.json: 0-based
    P.update(rb_2=f2_(rb[1]), gb_3=f2_(gb[2]), rk_2=f2_(rkk[2]), rk_2_sep=f2_(sum(rbr[i - 1] for i in RK[2])), rk_3_sep=f2_(sum(rbr[i - 1] for i in RK[3])), rk_5_sep=f2_(sum(rbr[i - 1] for i in RK[5])), gk_4_sep=f2_(sum(gbr[i] for i in GK[4])), gk_9=f2_(gk[9]), gk_9_sep=f2_(sum(gbr[i] for i in GK[9])), gk_12_sep=f2_(sum(gbr[i] for i in GK[12])), gk_8_sep=f2_(sum(gbr[i] for i in GK[8])))
    assert all(gk[k + 1] > gk[k] for k in range(12)) and all(rkk[k + 1] > rkk[k] for k in range(8)), "removal cost not rising with every block"
    P["robin_bases"] = ", ".join(f"{v:.2f}" for v in R["base"]); P["guest_bases"] = ", ".join(f"{v:.2f}" for v in G["base"])
    D["removal"] = dict(robin=rb, robin_swap=rs, guest=gb, guest_swap=gs, robin_k=[[k, v] for k, v in sorted(rkk.items()) if k <= 5], guest_k=[[k, v] for k, v in sorted(gk.items())])
    # giant values
    g_ = G["giant"]; P["gx_mid"] = f"{round(g_['first_max'][10], -1):,.0f}"; P["gmed_mid"] = f"{g_['median_entry'][10]:.2f}"
    P["gx_ratio"] = f"{round(g_['first_max'][10] / g_['median_entry'][10], -3):,.0f}"; P["go_max"] = f"{max(g_['other_max'][1:24]):.0f}"; P["go_top"] = f"{max(g_['other_top'][1:24]):.0f}"
    P["gx_end"] = f"{g_['first_max'][24]:.0f}"; P["gx_b3"] = f"{g_['first_max'][3]:.0f}"; P["gx_b4"] = f"{round(g_['first_max'][4], -1):,.0f}"; P["gx_b22"] = f"{g_['first_max'][22]:.0f}"
    assert min(g_['first_max'][4:22]) > 1500 and g_['first_max'][22] < 100; P["gcos"] = f"{min(g_['first_cos_across_texts'][3:22]):.3f}"
    P["gcos100"] = f"{min(g_['pos100_cos_across_texts'][3:22]):.1f} to {max(g_['pos100_cos_across_texts'][3:22]):.1f}"
    P["gsink_lo"] = f"{min(g_['sink'][3:22]):.2f}"; P["gsink_hi"] = f"{max(g_['sink'][3:22]):.2f}"; P["gsink_early"] = f"{max(g_['sink'][:3]):.2f}"; P["gsink_late"] = f"{max(g_['sink'][22:]):.2f}"
    assert g_["giant_channels"] == [62] and g_["appears_after_layer"] == 2
    P["gzero"] = f"{mean(g_['edit']['zero']):.2f}"; P["gmean"] = f"{mean(g_['edit']['mean']):.3f}"; P["grand"] = "less than 0.001" if abs(mean(g_['edit']['zero_random_channels'])) < 0.0005 else f"{abs(mean(g_['edit']['zero_random_channels'])):.3f}"
    mx = S["max_entry"][4:15]; md_ = S["median_entry"][4:15]; P["rbig"] = f"{round(min(mx), -1):.0f} to {round(max(mx), -1):.0f}"; P["rbig_med"] = f"{min(md_):.1f} to {max(md_):.1f}"
    P.update(sun_pre="3,818", sun_sand="520", sun_qk="92", sun_sink_pre="46.0%", sun_sink_sand="44.7%", sun_sink_qk="42.0%")   # Sun et al. 2026, arXiv 2603.05498, normalisation table
    FZ = json.load(open(os.path.join(O, "robin_freeze0.json"))); P["fix_ex0"] = f"{mean(FZ['frozen_except_first']):.2f}"
    P["fz_sp0"] = f"{FZ['spread_block4_first']:.1f}"; P["fz_sp1"] = f"{FZ['spread_block4_others']:.1f}"
    D["giant"] = {k: g_[k] for k in ("first_max", "other_max", "median_entry", "sink")}
    # relay
    R2 = json.load(open(os.path.join(O, "relay2.json"))); F2 = R2["facts"]; WN = R2["windows"]
    rv = lambda w, k: avg([f["res"][w][k] for f in F2 if k in f["res"][w]]); f2r = lambda v: f"{v:.2f}" if v >= 0.1 else f"{v:.3f}"
    s_, o_ = [f["res"]["3-5"]["ffn_subject"] for f in F2], [f["res"]["3-5"]["ffn_others"] for f in F2]
    P["rl_l2"] = f2r(rv("3-5", "ffn_last")); P["rl_win"] = str(sum(a < b for a, b in zip(s_, o_))); P["rl_nf"] = str(len(F2))
    P["rl_med_s2"] = f"{st.median(s_):.2f}"; P["rl_med_o2"] = f"{st.median(o_):.2f}"
    P["rl_ctl3"] = str(sum(f["res"]["6-8"]["ffn_others"] < f["res"]["6-8"]["ffn_subject"] for f in F2))
    assert [f["subject"] for f in F] == [f["subject"] for f in F2]
    from math import comb
    sign_p = lambda k, n: sum(comb(n, i) for i in range(n + 1) if comb(n, i) <= comb(n, k)) / 2 ** n   # two-sided sign test
    P["rl_p_win"] = f"{sign_p(int(P['rl_win']), len(F2)):.2f}"
    for rel, nm in (("city", "city"), ("capital", "cap"), ("language", "lang")):
        ix = [i for i, f in enumerate(F) if f["rel"] == rel]; P[f"rl_n_{nm}"] = str(len(ix))
        for w, tag in (("3-5", "2"), ("6-8", "3")):
            for k, kk in (("ffn_subject", "s"), ("ffn_others", "o"), ("ffn_last", "l")):
                P[f"rl_{nm}_{kk}{tag}"] = f"{avg([F2[i]['res'][w][k] for i in ix]):.2f}"
        P[f"rl_ntok_{nm}"] = f"{avg([len(F[i]['subject_pos']) for i in ix]):.1f}"
    P["rl_ctl3_p"] = "below 0.0001" if sign_p(int(P["rl_ctl3"]), len(F2)) < 1e-4 else f"{sign_p(int(P['rl_ctl3']), len(F2)):.4f}"
    P["dp_f19_21"] = f"{sum(FA['ffn'][18:21]):.1f}"; P["dp_f22_24"] = f"{sum(FA['ffn'][21:24]):.1f}"
    D["relay_rel"] = {nm: [P[f"rl_{nm}_s2"], P[f"rl_{nm}_o2"], P[f"rl_{nm}_l2"]] for nm in ("city", "cap", "lang")}
    P["rl_base"] = f"{avg([f['p'] for f in F2]):.2f}"
    P.update(rl_s1=f2r(rv("0-2", "ffn_subject")), rl_o1=f2r(rv("0-2", "ffn_others")), rl_s2=f2r(rv("3-5", "ffn_subject")), rl_o2=f2r(rv("3-5", "ffn_others")),
             rl_l1=f2r(rv("0-2", "ffn_last")), rl_l5=f2r(rv("12-14", "ffn_last")), rl_l8=f2r(rv("21-23", "ffn_last")), rl_o3=f2r(rv("6-8", "ffn_others")), rl_l6=f2r(rv("15-17", "ffn_last")), rl_l7=f2r(rv("18-20", "ffn_last")),
             rl_s_late_lo=f2r(min(rv(w, "ffn_subject") for w in WN[2:])), rl_s_late_hi=f2r(max(rv(w, "ffn_subject") for w in WN[2:])),
             rl_l_mid_lo=f2r(min(rv(w, "ffn_last") for w in WN[2:4])), rl_l_mid_hi=f2r(max(rv(w, "ffn_last") for w in WN[2:4])),
             rl_a6=f2r(rv("15-17", "attn_subject")), rl_a8=f2r(rv("21-23", "attn_subject")),
             rl_ao=f2r(min(rv("15-17", "attn_others"), rv("21-23", "attn_others"))))
    assert abs(rv("15-17", "attn_others") - rv("21-23", "attn_others")) < 0.01
    r1_ = lambda k: avg([f["relay"]["0-5"][k] for f in F]); P.update(rl1_s=f2r(r1_("subject")), rl1_o=f2r(r1_("others")), rl1_l=f2r(r1_("last")))
    D["relay"] = dict(windows=WN, base=avg([f["p"] for f in F2]), rows={k: [rv(w, k) for w in WN] for k in ("ffn_subject", "ffn_others", "ffn_last", "attn_subject", "attn_others")})
open(os.path.join(O, "prose.json"), "w").write(json.dumps(P, indent=1))
open(os.path.join(H, "../parts/22_js_l4_data.js"), "w").write("window.L4D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(P), "prose numbers;", ", ".join(f"{k}={v}" for k, v in P.items()))
