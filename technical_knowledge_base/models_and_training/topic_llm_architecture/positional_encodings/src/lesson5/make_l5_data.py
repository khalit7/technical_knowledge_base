"""make_l5_data.py: the lesson's figure data and prose numbers from the recorded outputs in out/ (never by hand).
Writes ../parts/26_js_l5_data.js (window.L5D) and out/prose.json (the @@key@@ numbers build.sh puts into the Reading tab)."""
import math, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); O = lambda f: json.load(open(os.path.join(H, "out", f)))
V = ["learned", "nope", "sin", "rope", "alibi"]; S = (0, 1, 2)
runs = {v: [json.load(open(os.path.join(H, f"out/runs/{v}_s{s}.json"))) for s in S] for v in V}
an, toy, rr, g1, g2 = O("analyze.json"), O("toy.json"), O("robin_rows.json"), O("guest.json"), O("guest2.json")
f3 = lambda x: f"{x:.3f}"; P = {}
D = dict(loss={v: [r["heldout"] for r in runs[v]] for v in V})
for v in V:
    xs = D["loss"][v]; P[f"loss_{v}"] = f3(st.mean(xs)); P[f"spread_{v}"] = f3(max(xs) - min(xs))
P["params"] = f"{runs['learned'][0]['params']:,}"; P["params_nope"] = f"{runs['nope'][0]['params']:,}"; P["train_s"] = str(round(st.mean(r["train_s"] for r in runs["nope"])))
P["train_s_rope"] = str(round(st.mean(r["train_s"] for r in runs["rope"])))
P["train_s_alibi"] = str(round(st.mean(r["train_s"] for r in runs["alibi"])))
P["gap_nope"] = f3(st.mean(D["loss"]["nope"]) - st.mean(D["loss"]["learned"]))
P["gap_rope"] = f3(st.mean(D["loss"]["learned"]) - st.mean(D["loss"]["rope"]))
# pair
pr = an["pair"]["threw"]; D["pair"] = dict(texts=pr["texts"], runs={k: v["top"] for k, v in pr["runs"].items()})
P["pair_nomask_diff"] = f"{max(v['max_logit_diff'] for k, v in pr['runs'].items() if 'nope_nomask' in k):.6f}"
P["pair_mask_diff"] = f"{min(v['max_logit_diff'] for k, v in pr['runs'].items() if 'nope_mask' in k):.1f}"
P["pair_gave_nomask_diff"] = f"{max(v['max_logit_diff'] for k, v in an['pair']['gave']['runs'].items() if 'nope_nomask' in k):.6f}"
t0 = pr["runs"]["nope_nomask_s0"]["top"][0]; P["pair_top1"], P["pair_top1_p"] = t0[0][0].strip(), f"{t0[0][1]:.3f}"
P["pair_top2"], P["pair_top2_p"] = t0[1][0].strip(), f"{t0[1][1]:.3f}"
m0 = pr["runs"]["nope_mask_s0"]["top"]; P["mask_a1"], P["mask_a1p"], P["mask_b1"], P["mask_b1p"] = m0[0][0][0].strip(), f"{m0[0][0][1]:.3f}", m0[1][0][0].strip(), f"{m0[1][0][1]:.3f}"
# probe: mean absolute error in places by block, mean of 3 seeds
pb = an["probe"]; tags = ["nope_mask", "nope_nomask", "learned_mask", "nope_untrained_mask"]
D["probe"] = {t: [round(st.mean(pb["runs"][f"{t}_s{s}"][b]["mae"] for s in S), 2) for b in range(7)] for t in tags}
D["probe_r2"] = {t: [round(st.mean(pb["runs"][f"{t}_s{s}"][b]["r2"] for s in S), 3) for b in range(7)] for t in tags}
D["probe_chance"] = pb["chance_mae"]; P["probe_chance"] = f"{pb['chance_mae']:.0f}"
best = lambda t: min(range(1, 7), key=lambda b: D["probe"][t][b])
bn = best("nope_mask"); P["probe_nope_block"] = str(bn); P["probe_nope_mae"] = f"{D['probe']['nope_mask'][bn]:.1f}"
P["probe_nope_range"] = f"{min(pb['runs'][f'nope_mask_s{s}'][bn]['mae'] for s in S):.1f} to {max(pb['runs'][f'nope_mask_s{s}'][bn]['mae'] for s in S):.1f}"
P["probe_nope_r2"] = f"{D['probe_r2']['nope_mask'][bn]:.2f}"
P["probe_nope_last"] = f"{D['probe']['nope_mask'][6]:.0f}"
P["probe_learned_blocks"] = ", ".join(f"{v:.1f}" for v in D["probe"]["learned_mask"])
P["probe_learned_last"] = f"{D['probe']['learned_mask'][6]:.0f}"
_names = {"nope_mask": "NoPE + mask", "nope_nomask": "no mask", "learned_mask": "learned", "nope_untrained_mask": "untrained"}
P["probe_table"] = '<table class="l5-t"><tr><th>Model</th>' + "".join(f'<th class="n">{i}</th>' for i in range(7)) + "</tr>" + "".join(
    f"<tr><td>{_names[t]}</td>" + "".join(f'<td class="n">{v:.1f}</td>' for v in D["probe"][t]) + "</tr>" for t in tags) + "</table>"
P["probe_nomask_min"] = f"{min(min(r['mae'] for r in pb['runs'][f'nope_nomask_s{s}']) for s in S):.1f}"
bl = best("learned_mask"); P["probe_learned_mae"] = f"{min(D['probe']['learned_mask']):.1f}"
P["probe_untrained_min"] = f"{min(D['probe']['nope_untrained_mask'][1:]):.0f}"
# past the trained length: mean of 3 seeds; places 129 to 256 (in range, enough context), 257 to 512, 513 to 1,024; per 32 places for the chart
past = an["past"]["runs"]; D["past"] = {}
for v in ["nope", "sin", "rope", "alibi"]:
    per = [[past[f"{v}_s{s}"]["per32"][i] for s in S] for i in range(32)]
    D["past"][v] = [round(st.mean(x), 3) for x in per]
    bands = dict(inr=(4, 8), b512=(8, 16), b1024=(16, 32))
    for k, (a, b) in bands.items():
        vals = [st.mean(past[f"{v}_s{s}"]["per32"][a:b]) for s in S]
        P[f"past_{v}_{k}"] = f"{st.mean(vals):.2f}"; P[f"past_{v}_{k}_rng"] = f"{min(vals):.2f} to {max(vals):.2f}"
P["past_learned_err"] = past["learned_s0"]["error"]
# robin's rows
D["robin_cos"] = rr["cos_by_distance"]
# sinusoidal rows of the same width (Vaswani 3.5): rows d apart have cosine = mean over pairs of cos(d * w_i), whatever the position
_w = [10000 ** (-2 * i / rr["width"]) for i in range(rr["width"] // 2)]
D["sin_cos"] = [round(sum(math.cos(d * w) for w in _w) / len(_w), 4) for d in range(1, len(rr["cos_by_distance"]) + 1)]
for _d in (1, 10, 100, 200): P[f"sin_cos_d{_d}"] = f"{D['sin_cos'][_d - 1]:.2f}"
_c = rr["cos_by_distance"]; P["robin_plateau"] = f"{sum(_c[4:70]) / 66:.2f}"; P["robin_neg_from"] = str(next(i + 1 for i, v in enumerate(_c) if v < 0))
P["robin_cos_min"] = f"{min(_c):.2f}"
for k in ("cos_d1", "cos_d10", "cos_d50", "cos_d100", "cos_d200"): P[f"robin_{k}"] = f"{rr[k]:.2f}"
P["robin_place_norm"] = f"{rr['place_norm_median']:.2f}"; P["robin_token_norm"] = f"{rr['token_norm_median']:.2f}"; P["robin_place1_norm"] = f"{rr['place_norm_first']:.2f}"
# guest
P["g_theta"] = f"{g1['rope_theta']:,.0f}"; P["g_maxpos"] = f"{g1['max_position_embeddings']:,}"; P["g_pairs"] = str(g1["pairs"])
sh = g1["sizes"]["share"]; D["g_share"] = sh
P["g_share_slow8"] = f"{g1['sizes']['share_slow8']:.2f}"; P["g_share_fast8"] = f"{g1['sizes']['share_fast8']:.2f}"
P["g_share_last"] = f"{sh[-1]:.3f}"; P["g_share_first"] = f"{sh[0]:.3f}"
rm = g1["remove"]; P["g_story"] = f"{rm['none']['story']:.3f}"; P["g_copy"] = f"{rm['none']['copy2']:.2f}"
for k in ("fast8", "slow8", "mid8"): P[f"g_rm_{k}"] = f"{rm[k]['story']:.2f}"; P[f"g_rmc_{k}"] = f"{rm[k]['copy2']:.2f}"
rs = sorted(x["story"] for x in rm["random8"]); P["g_rm_rand"] = f"{rs[0]:.2f} and {rs[-1]:.2f}"
D["g2"] = dict(prev={k: dict(m=v["margin"], all=v["all"], nf=v["no_fast8"], ns=v["no_slow8"], rmed=v["no_rand8_median"], rr=v["no_rand8_range"]) for k, v in g2["prev"].items()},
               copy={k: dict(m=v["margin"], all=v["all"], nf=v["no_fast8"], ns=v["no_slow8"], rmed=v["no_rand8_median"], rr=v["no_rand8_range"]) for k, v in g2["copy"].items()})
pv, cp = g2["prev"], g2["copy"]; avg = lambda d, f: st.mean(f(v) for v in d.values())
P["g_prev_n"] = str(len(pv)); P["g_copy_n"] = str(len(cp)); P["g_heads_n"] = str(len(pv) + len(cp))
P["g_prev_fastshare"] = f"{avg(pv, lambda v: v['margin']['fast8']):.2f}"; P["g_prev_slowshare"] = f"{avg(pv, lambda v: v['margin']['slow8']):.3f}"
P["g_copy_slowshare"] = f"{avg(cp, lambda v: v['margin']['slow8']):.2f}"; P["g_copy_fastshare"] = f"{avg(cp, lambda v: v['margin']['fast8']):.3f}"
P["g_prev_all"] = f"{avg(pv, lambda v: v['all']):.2f}"; P["g_prev_nf"] = f"{avg(pv, lambda v: v['no_fast8']):.2f}"; P["g_prev_ns"] = f"{avg(pv, lambda v: v['no_slow8']):.2f}"
P["g_prev_rmed"] = f"{avg(pv, lambda v: v['no_rand8_median']):.2f}"
P["g_copy_all"] = f"{avg(cp, lambda v: v['all']):.2f}"; P["g_copy_nf"] = f"{avg(cp, lambda v: v['no_fast8']):.2f}"; P["g_copy_ns"] = f"{avg(cp, lambda v: v['no_slow8']):.2f}"
P["g_copy_rmed"] = f"{avg(cp, lambda v: v['no_rand8_median']):.2f}"
P["g_check"] = f"{g2['weights_check_maxdiff']:.0e}"
P["g_slow_deg_1000"] = f"{toy['freq_1000000']['slow_deg_1000']:.2f}"; P["g_turn_256"] = str(toy["freq_1000000"]["turn_256"])
P["g_wl_slow"] = f"{toy['freq_1000000']['wavelength_slow']:,}"
P["g_pair24_deg80"] = f"{__import__('math').degrees(g1['freq'][24] * 80):.2f}"
P["g_pair24_rad80"] = f"{g1['freq'][24] * 80:.4f}"; P["g_slow_rad_1000"] = f"{math.radians(toy['freq_1000000']['slow_deg_1000']):.4f}"
# wren's RoPE pairs (head 32, base 10,000): the largest angle seen in training (255 back) and at 1,023 back
_th = [10000 ** (-2 * i / 32) for i in range(16)]
_a = lambda i, d: f"{_th[i] * d:.2f}" if _th[i] * d < 1 else (f"{_th[i] * d:.1f}" if _th[i] * d < 100 else f"{_th[i] * d:,.0f}")
P["w_p7_9_in"] = f"{_a(9, 255)} to {_a(7, 255)}"; P["w_p7_9_out"] = f"{_a(9, 1023)} to {_a(7, 1023)}"
P["w_p10_12_in"] = f"{_a(12, 255)} to {_a(10, 255)}"; P["w_p10_12_out"] = f"{_a(12, 1023)} to {_a(10, 1023)}"
P["w_p15_in"] = _a(15, 255); P["w_p15_out"] = _a(15, 1023)
_kind = lambda i: "fast" if _th[i] * 255 >= 2 * math.pi else ("slowest" if _th[i] * 255 < 0.2 else "middle")
P["w_pair_table"] = ('<table class="l5-t"><tr><th>Pair</th><th>Kind</th><th class="n">Largest angle in training (255 back)</th><th class="n">Angle 1,023 back (one turn: 6.28)</th></tr>'
    + "".join(f'<tr><td>{i}</td><td>{_kind(i)}</td><td class="n">{_a(i, 255)}</td><td class="n">{_a(i, 1023)}</td></tr>' for i in (0, 6, 7, 8, 9, 10, 12, 13, 15)) + "</table>")
_f32 = [an["past"]["runs"][k]["per32"][0] for k in an["past"]["runs"] if "per32" in an["past"]["runs"][k]]
P["first32"] = f"{min(_f32):.1f} to {max(_f32):.1f}" if round(min(_f32), 1) != round(max(_f32), 1) else f"{min(_f32):.1f}"
_gL = g1["max_position_embeddings"]; _gk = lambda i: "fast" if g1["freq"][i] * (_gL - 1) >= 2 * math.pi else ("middle" if g1["freq"][i] * 4 * (_gL - 1) >= 1 else "slowest")
_rng = lambda k: [i for i in range(32) if _gk(i) == k]
P["g_trained"] = f"{_gL:,}"; P["g_fast"] = f"{min(_rng('fast'))} to {max(_rng('fast'))}"; P["g_mid"] = f"{min(_rng('middle'))} to {max(_rng('middle'))}"; P["g_slowest"] = f"{min(_rng('slowest'))} to 31"
_rs = sorted(sum(g1["sizes"]["share"][i] for i in st_) for st_ in g2["random"]); P["g_rand_size"] = f"{_rs[0]:.2f} to {_rs[-1]:.2f}"
P["w_fast_n"] = str(sum(_kind(i) == "fast" for i in range(16))); P["w_mid"] = f"{min(i for i in range(16) if _kind(i) == 'middle')} to {max(i for i in range(16) if _kind(i) == 'middle')}"
P["w_slowest"] = f"{min(i for i in range(16) if _kind(i) == 'slowest')} to 15"; P["w_p15_x"] = f"{_th[15] * 1023 / (_th[15] * 255):.1f}"
_sp = lambda v: st.mean(D["loss"][v]) and (max(D["loss"][v]) - min(D["loss"][v]))
_gn = st.mean(D["loss"]["nope"]) - st.mean(D["loss"]["learned"]); _gr = st.mean(D["loss"]["learned"]) - st.mean(D["loss"]["rope"])
P["x_gap_nope"] = f"{_gn / _sp('nope'):.0f}"; P["x_gap_rope"] = f"{_gr / _sp('rope'):.0f} to {_gr / _sp('learned'):.0f}"
rc = O("rope_check.json"); P["rope_check"] = f"{rc['rope_vs_wren']:.6f}"; P["rope_shift"] = f"{rc['shift100_max_weight_diff']:.6f}"
D["toy"] = toy
json.dump(P, open(os.path.join(H, "out/prose.json"), "w"), indent=1, sort_keys=True)
open(os.path.join(H, "../parts/26_js_l5_data.js"), "w").write("// written by src/lesson5/make_l5_data.py from src/lesson5/out/; do not edit by hand\nwindow.L5D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(json.dumps(P, indent=0))
