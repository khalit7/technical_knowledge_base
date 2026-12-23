"""make_l7_data.py: lesson 7's figure data and every number its text quotes, from the recorded outputs in out/.
  python3 make_l7_data.py  ->  ../parts/22_js_l7_data.js (window.L7D) and out/prose.json (@@key@@ values, filled in by build.sh)
Standard library only (build.sh runs it with the repo's Python). Means are over the three runs; numbers are printed as in the outputs."""
import json, os, statistics as st
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
J = lambda f: json.load(open(os.path.join(O, f)))


def r(x, nd=2):
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def c(n):  # thousands separators
    return f"{n:,}"


P = {}
hand, cost, wp = J("hand.json"), J("cost.json"), J("wren_past.json")
runs = {f[:-5]: json.load(open(os.path.join(O, "runs", f))) for f in os.listdir(os.path.join(O, "runs"))}
S = (0, 1, 2)
# ---- hand
P["h_never"] = hand["n_pairs_never_full_turn"]; P["h_share200"] = f"{100 * hand['share_past_200']:.1f}%"
P["h_ms"] = r(hand["yarn_mscale"], 3); P["h_lf"] = r(hand["yarn_logit_factor"], 2)
# ---- cost
g = cost["guest"]; rows = {x["T"]: x for x in g["rows"]}
P["c_wflops"] = f"{g['weight_flops_per_token'] / 1e6:,.0f} million"
P["c_a1k"] = f"{rows[1024]['attn_flops_avg_token'] / 1e6:.0f} million"; P["c_s1k"] = f"{100 * rows[1024]['attn_share']:.0f}%"
P["c_a32k"] = f"{rows[32768]['attn_flops_avg_token'] / 1e9:.2f} billion"; P["c_s32k"] = f"{100 * rows[32768]['attn_share']:.0f}%"
P["c_s128k"] = f"{100 * rows[131072]['attn_share']:.0f}%"
P["c_kv32k"] = f"{rows[32768]['kv_mib']:.0f} MiB"; P["c_kv128k"] = f"{rows[131072]['kv_mib'] / 1024:.1f} GiB"
P["c_eq"] = c(int(round(g["cache_equals_weights_at"], -2)))
per_tok = 4 * 14 * 64 * 24
P["c_cross"] = c(int(round(2 * g["weight_flops_per_token"] / per_tok - 1, -3)))
P["c_rows"] = "".join(f"<tr><td>{c(x['T'])}</td><td class=\"n\">{100 * x['attn_share']:.0f}%</td><td class=\"n\">{x['kv_mib']:,.0f} MiB</td></tr>" for x in g["rows"])
# ---- timings (optional until run)
if os.path.exists(os.path.join(O, "guest_time.json")):
    t = J("guest_time.json")["ms_median_of_5"]
    P["t_1k"], P["t_8k"], P["t_32k"] = r(t["1024"], 1), r(t["8192"], 1), r(t["32768"], 0)
    P["t_r1"] = r(t["8192"] / t["1024"], 1); P["t_r2"] = r(t["32768"] / t["8192"], 1)
    fl = lambda T: T * (g["weight_flops_per_token"] + 86016 * (T + 1) / 2)
    P["t_pred"] = r(fl(32768) / fl(8192), 1)
    P["t_busy"] = J("guest_time.json").get("note", "other jobs may have been running on the other card")
# ---- wren
mean = lambda key, rng: st.mean(wp["past"][key.format(s=s)]["ranges"][rng] for s in S)
spread = lambda key, rng: max(wp["past"][key.format(s=s)]["ranges"][rng] for s in S) - min(wp["past"][key.format(s=s)]["ranges"][rng] for s in S)
RNG = ["0-255", "256-511", "512-1023", "1024-2047"]
for i, k in enumerate(RNG):
    P[f"w_none_{i}"] = r(mean("rope_s{s}_none", k))
P["w_none_spread"] = r(max(spread("rope_s{s}_none", k) for k in RNG[1:])); P["w_none_spread_in"] = "under 0.01" if spread("rope_s{s}_none", "0-255") < 0.01 else r(spread("rope_s{s}_none", "0-255"))
hb = [runs[f"rope_s{s}"]["heldout256"] for s in S]
P["w_heldout"] = r(st.mean(hb), 3); P["w_heldout_range"] = f"{min(hb):.3f} to {max(hb):.3f}"; P["w_params"] = c(runs["rope_s0"]["params"])
names = {"none": "plain RoPE", "linear8": "position interpolation", "ntk8": "NTK-aware", "yarn8": "YaRN"}
def m3(key):  # mean of 256-1023 as one range: average of the two ranges weighted by size
    return st.mean((wp["past"][key.format(s=s)]["ranges"]["256-511"] + 2 * wp["past"][key.format(s=s)]["ranges"]["512-1023"]) / 3 for s in S)
P["w_rule_rows"] = "".join(f"<tr><td>{names[k]}</td><td class=\"n\">{r(mean('rope_s{s}_' + k, '0-255'))}</td><td class=\"n\">{r(m3('rope_s{s}_' + k))}</td><td class=\"n\">{r(mean('rope_s{s}_' + k, '1024-2047'))}</td></tr>" for k in names if k != "yarn8")
for k in names:
    P[f"w_{k}_near"] = r(mean("rope_s{s}_" + k, "0-255")); P[f"w_{k}_mid"] = r(m3("rope_s{s}_" + k)); P[f"w_{k}_far"] = r(mean("rope_s{s}_" + k, "1024-2047"))
    P[f"w_{k}_sp"] = r(max(spread("rope_s{s}_" + k, q) for q in RNG))
# continued
cn = {"cont_none": "cont_rope_s{s}_c1024_none", "cont_linear4": "cont_rope_s{s}_c1024_linear4", "cont_yarn4": "cont_rope_s{s}_c1024_yarn4", "cont256": "cont_rope_s{s}_c256_none"}
cnames = {"cont_none": "plain RoPE, at 1,024", "cont_linear4": "interpolation x4, at 1,024", "cont_yarn4": "YaRN x4, at 1,024", "cont256": "control: plain, at 256"}
if all(k.format(s=0) in wp["past"] for k in cn.values()):
    P["ct_tokens"] = c(runs["cont_rope_s0_c1024_none"]["tokens"])
    P["ct_rows"] = "".join(f"<tr><td>{cnames[a]}</td><td class=\"n\">{r(mean(b, '0-255'))}</td><td class=\"n\">{r(mean(b, '512-1023'))}</td><td class=\"n\">{r(mean(b, '1024-2047'))}</td></tr>" for a, b in cn.items())
    for a, b in cn.items():
        for i, k in enumerate(RNG):
            P[f"{a}_{i}"] = r(mean(b, k))
        P[f"{a}_sp"] = r(max(spread(b, q) for q in RNG))
# window
P["sw_heldout"] = r(st.mean(runs[f"win64_s{s}"]["heldout256"] for s in S), 3)
for i, k in enumerate(RNG):
    P[f"sw_{i}"] = r(mean("win64_s{s}_none", k))
P["sw_sp"] = r(max(spread("win64_s{s}_none", q) for q in RNG))
cp = wp["copy"]
for nm in ("rope", "win64"):
    for n in ("50", "100"):
        P[f"cp_{nm}_{n}_first"] = r(st.mean(cp[f"{nm}_s{s}"][n]["first"] for s in S)); P[f"cp_{nm}_{n}_second"] = r(st.mean(cp[f"{nm}_s{s}"][n]["second"] for s in S))
        P[f"cp_{nm}_{n}_range"] = f"{min(cp[f'{nm}_s{s}'][n]['second'] for s in S):.2f} to {max(cp[f'{nm}_s{s}'][n]['second'] for s in S):.2f}"
        P[f"cp_{nm}_{n}_gain"] = r(st.mean(cp[f"{nm}_s{s}"][n]["first"] - cp[f"{nm}_s{s}"][n]["second"] for s in S))
        _g = [cp[f"{nm}_s{s}"][n]["first"] - cp[f"{nm}_s{s}"][n]["second"] for s in S]; P[f"cp_{nm}_{n}_gainrange"] = f"{min(_g):.2f} to {max(_g):.2f}"
# figure data
bins = lambda key: [round(st.mean(wp["past"][key.format(s=s)]["bins"][i] for s in S), 3) for i in range(len(wp["past"]["rope_s0_none"]["bins"]))]
D = {"wren": {"step": wp["bin"], "none_seeds": [wp["past"][f"rope_s{s}_none"]["bins"] for s in S],
              "mean": {k: bins("rope_s{s}_" + k) for k in names}, "yr": None},
     "hand": {"pairs": [dict(seen=p["seen_full_turn"], linear8=8, ntk8=p["ntk8_divided_by"], yarn8=p["yarn8_divided_by"]) for p in hand["pairs"]]},
     "cost": {"rows": [dict(T=T, w=g["weight_flops_per_token"], a=per_tok * (T + 1) / 2) for T in (256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072)]}}
D["wren"]["mean"]["win64"] = bins("win64_s{s}_none")
if "ct_rows" in P:
    for a, b in cn.items(): D["wren"]["mean"][a] = bins(b)
allv = [v for k, v in D["wren"]["mean"].items()]
D["wren"]["yr"] = [1.4, min(6.0, max(max(v) for v in allv) + 0.1)]
# guest past
if os.path.exists(os.path.join(O, "guest_past.json")):
    gp = J("guest_past.json"); D["guest"] = {"step": gp["bin"]}
    for k, v in gp["rules"].items(): D["guest"][k] = v["bins"]
    rn = gp["rules"]["none"]["r8k"]
    P["g_in"] = r(st.mean(rn[:4])); P["g_far"] = r(rn[-1]); P["g_nwin"] = len(gp["windows"]); P["g_rise"] = r(rn[-1] - st.mean(rn[:4]))
    for k, v in gp["rules"].items():
        P[f"g_{k}_in"] = r(st.mean(v["r8k"][:4])); P[f"g_{k}_far"] = r(v["r8k"][-1])
        P[f"g_{k}_first8k"] = r(v["r8k"][0])
    pw = lambda k: gp["rules"][k]["per_window_8k"]
    d_far = [a[-1] - b[-1] for a, b in zip(pw("none"), pw("yarn2"))]          # as released minus YaRN x2, last 8,192 places, per window
    d_in = [st.mean(b[:4]) - st.mean(a[:4]) for a, b in zip(pw("none"), pw("yarn2"))]  # YaRN x2 minus as released, places 0 to 32,767
    P["g_pair_min"], P["g_pair_max"] = r(min(d_far)), r(max(d_far)); P["g_pair_n"] = sum(x > 0 for x in d_far)
    P["g_in_cost_min"], P["g_in_cost_max"] = r(min(d_in)), r(max(d_in))
    P["g_lin2_cost"] = r(st.mean(gp["rules"]["linear2"]["r8k"][:4]) - st.mean(gp["rules"]["none"]["r8k"][:4]))
# needles
if os.path.exists(os.path.join(O, "guest_length.json")):
    gl = J("guest_length.json")["cells"]; D["len"] = {"one": [], "four": [], "four_yarn": []}
    for key, v in gl.items():
        rule, L, task = key.split("_"); pct = 100 * sum(x[2] for x in v) / len(v)
        P[f"n_{rule}_{L}_{task}"] = f"{sum(x[2] for x in v)} of {len(v)}"
        P[f"n_{rule}_{L}_{task}_other"] = sum(x[3] for x in v)
        if rule == "none": D["len"][task].append([int(L), round(pct, 1)])
        elif task == "four": D["len"]["four_yarn"].append([int(L), round(pct, 1)])
    for k in D["len"]: D["len"][k].sort()
    dep = lambda key: {d: sum(x[2] for x in gl[key] if x[1] == d) for d in (0.05, 0.25, 0.5, 0.75, 0.95)}
    for key in ("none_32768_four", "none_49152_one", "none_49152_four", "yarn2_49152_one", "yarn2_49152_four", "yarn2_32768_four"):
        for d, v in dep(key).items(): P[f"nd_{key}_{int(d * 100)}"] = v
    def cell(key):
        v = gl[key]; return f"{sum(x[2] for x in v)} of {len(v)}"
    rows_ = []
    for L in (2048, 4096, 8192, 16384, 32768, 49152):
        rows_.append(f"<tr><td>{L:,}</td><td class=\"n\">{cell(f'none_{L}_one')}</td><td class=\"n\">{cell(f'none_{L}_four')}</td></tr>")
    rows_.append(f"<tr><td>49,152, YaRN x2</td><td class=\"n\">{cell('yarn2_49152_one')}</td><td class=\"n\">{cell('yarn2_49152_four')}</td></tr>")
    P["n_rows"] = "".join(rows_)
    P["n_sum"] = f"one needle {cell('none_32768_one')} at 32,768, {cell('none_49152_one')} at 49,152; four needles {cell('none_32768_four')} at 32,768"
if os.path.exists(os.path.join(O, "guest_heads.json")):
    gh = J("guest_heads.json"); t = gh["test"]
    D["heads"] = {"n": t["none"]["n"], "none": t["none"]["right"], "top10": t["top10"]["right"], "top20": t["top20"]["right"],
                  "rand10": [t[f"rand10_{i}"]["right"] for i in range(10)], "rand20": [t[f"rand20_{i}"]["right"] for i in range(10)]}
    P["hd_n"] = t["none"]["n"]
    for k in ("none", "top10", "top20"):
        P[f"hd_{k}"] = t[k]["right"]; P[f"hd_{k}_loss"] = r(t[k]["answer_loss"]); P[f"hd_{k}_ord"] = r(t[k]["ordinary_loss"], 3)
        P[f"hd_{k}_six"] = t[k]["wrong_but_6_digits"]
    for k in (10, 20):
        rr = sorted(t[f"rand{k}_{i}"]["right"] for i in range(10)); ll = sorted(t[f"rand{k}_{i}"]["answer_loss"] for i in range(10))
        oo = sorted(t[f"rand{k}_{i}"]["ordinary_loss"] for i in range(10))
        P[f"hd_rand{k}"] = f"{rr[0]} to {rr[-1]}"; P[f"hd_rand{k}_med"] = rr[4] if rr[4] == rr[5] else f"{(rr[4] + rr[5]) / 2:g}"
        P[f"hd_rand{k}_loss"] = f"{r(ll[0])} to {r(ll[-1])}"; P[f"hd_rand{k}_ord"] = f"{r(oo[0], 3)} to {r(oo[-1], 3)}"
    P["hd_top20_list"] = ", ".join(f"{l}.{h}" for l, h, _ in gh["top20"][:10])
    P["hd_best"] = r(gh["top20"][0][2]); P["hd_above"] = gh["n_above_0.1"]; P["hd_rank_n"] = gh["rank_prompts"]
    ly = [l for l, h, _ in gh["top20"]]
    P["hd_lo"], P["hd_hi"] = min(ly), max(ly); P["hd_b16"] = sum(l == 16 for l in ly); P["hd_med"] = r(gh["score_quantiles"]["0.5"], 3)
    P["hd_best_l"], P["hd_best_h"] = gh["top20"][0][0], gh["top20"][0][1]
    P["hd_s10"] = r(gh["top20"][9][2]); P["hd_s20"] = r(gh["top20"][19][2])
    D["heads"]["top"] = [[l, h, round(x, 3)] for l, h, x in gh["top20"]]
os.makedirs(os.path.join(H, "../parts"), exist_ok=True)
open(os.path.join(H, "../parts/22_js_l7_data.js"), "w").write("// written by src/lesson7/make_l7_data.py from src/lesson7/out/; do not edit by hand\nwindow.L7D=" + json.dumps(D, separators=(",", ":")) + ";\n")
# NTK-aware at s = 8 by band of 64 places (section 3): where the middle pairs leave their trained angles
nb = bins("rope_s{s}_ntk8")
P["ntk_768"], P["ntk_832"], P["ntk_960"] = r(nb[12]), r(nb[13]), r(nb[15])
for i in (7, 8, 10):   # place from which pair i, under NTK-aware, passes the largest angle training showed (255 f_i)
    P[f"ntk_leave_{i}"] = f"{round(255 * hand['pairs'][i]['ntk8_divided_by']):,}"
# section 1's mechanism: what wren's heads do past the trained length (head_scores.py)
if os.path.exists(os.path.join(O, "head_scores.json")):
    hs = J("head_scores.json"); a256 = [hs[f"rope_s{s}"] for s in S]; a1k = [hs[f"cont_rope_s{s}_c1024_none"] for s in S]
    rg = lambda xs: f"{min(xs):.2f}" if round(min(xs), 2) == round(max(xs), 2) else f"{min(xs):.2f} to {max(xs):.2f}"
    pc = lambda xs: f"{round(100 * min(xs))}%" if round(100 * min(xs)) == round(100 * max(xs)) else f"{round(100 * min(xs))} to {round(100 * max(xs))}%"
    P["hs_prev_in"] = rg([x["prev_in"] for x in a256]); P["hs_prev_far"] = rg([x["prev_far"] for x in a256])
    P["hs_beyond"] = pc([x["beyond_mean"] for x in a256]); P["hs_last64"] = pc([x["last64_far_mean"] for x in a256])
    P["hs_prev_far_c"] = rg([x["prev_far"] for x in a1k]); P["hs_beyond_c"] = pc([x["beyond_mean"] for x in a1k])
    even = lambda tl: sum((t - tl) / (t + 1) for t in range(1024, 2048)) / 1024   # share of earlier tokens (first left out) further back than tl - 1
    P["hs_even256"] = f"{round(100 * even(256))}%"; P["hs_even1024"] = f"{round(100 * even(1024))}%"
    P["hs_prev_in_c"] = rg([x["prev_in"] for x in a1k])
    ar = [hs[f"cont_rope_s{s}_c1024_{k}"] for s in S for k in ("linear4", "yarn4") if f"cont_rope_s{s}_c1024_{k}" in hs]
    if ar:
        P["hs_beyond_r"] = pc([x["beyond_mean"] for x in ar]); P["hs_prev_far_r"] = rg([x["prev_far"] for x in ar])
    P["hs_beyond_max"] = f"{100 * max(x['beyond_max'] for x in a256):.1f}%"
if gp:
    bn = gp["rules"]["none"]["bins"]
    P["g_rise2"] = r(st.mean(bn[32:48]) - st.mean(bn[:32]))
# section 2: the prompt's work at 8,192 and 32,768 tokens, in trillions of FLOPs
rw = {x["T"]: x for x in cost["guest"]["rows"]}
for t in (8192, 32768):
    P[f"c_w_{t}"] = f"{rw[t]['prompt_weight_flops'] / 1e12:.1f}"; P[f"c_at_{t}"] = f"{rw[t]['prompt_attn_flops'] / 1e12:.1f}"
    P[f"c_tot_{t}"] = f"{(rw[t]['prompt_weight_flops'] + rw[t]['prompt_attn_flops']) / 1e12:.1f}"
# section 3: where pair 8, under NTK-aware at s = 8, leaves the angles training showed and where it wraps round
import math
dv8 = 8 ** (8 / 15); P["ntk_wrap_8"] = f"{round(2 * math.pi * dv8 / hand['pairs'][8]['freq'], -1):,.0f}"
if gp:   # section 1: in how many of the 12 stretches the last 8,192 places cost more than places 0 to 32,767
    P["g_far_n"] = sum(w[-1] > st.mean(w[:4]) for w in gp["rules"]["none"]["per_window_8k"])
    P["g_mid_n"] = sum(st.mean(w[4:6]) > st.mean(w[:4]) for w in gp["rules"]["none"]["per_window_8k"])   # places 32,768 to 49,151
if "n_none_49152_one" in P:
    _r, _n = str(P["n_none_49152_one"]).split(" of "); P["n_miss_49"] = int(_n) - int(_r)
if os.path.exists(os.path.join(O, "rescale8.json")):   # read at s = 8 after training at s = 4, and the fairer control, same 128 windows
    rs = J("rescale8.json")
    for k in ("linear4_read8", "yarn4_read8", "none_yarn2", "none_ntk2"):
        v = [rs[f"s{s}_{k}"] for s in S]
        for i, q in enumerate(RNG):
            P[f"rs_{k}_{i}"] = r(st.mean(x[q] for x in v))
        P[f"rs_{k}_farmin"] = r(min(x["1024-2047"] for x in v)); P[f"rs_{k}_farmax"] = r(max(x["1024-2047"] for x in v))
    # the post-training table, in two groups: read at the trained factor, and with the factor raised to the length read
    row = lambda name, v: f"<tr><td>{name}</td><td class=\"n\">{v[0]}</td><td class=\"n\">{v[2]}</td><td class=\"n\">{v[3]}</td></tr>"
    grp = lambda t: f"<tr class=\"l7-grp\"><td colspan=\"4\"><b>{t}</b></td></tr>"
    cv = lambda a: [P[f"{a}_{i}"] for i in range(4)]; rv = lambda k: [P[f"rs_{k}_{i}"] for i in range(4)]
    P["ct_rows"] = (grp("Read at the trained factor") + row("1,024, plain RoPE (no rule)", cv("cont_none"))
                    + row("1,024, interpolation, s = 4", cv("cont_linear4")) + row("1,024, YaRN, s = 4", cv("cont_yarn4"))
                    + row("256 (control), plain RoPE", cv("cont256"))
                    + grp("Read with the factor raised to the length read") + row("1,024, interpolation, read at s = 8", rv("linear4_read8"))
                    + row("1,024, YaRN, read at s = 8", rv("yarn4_read8")) + row("1,024, plain RoPE, read with YaRN, s = 2", rv("none_yarn2"))
                    + row("1,024, plain RoPE, read with NTK-aware, s = 2", rv("none_ntk2")))
    P["ct_main_rows"] = (grp("Read at the trained factor") + row("1,024, plain RoPE (no rule)", cv("cont_none"))
                         + row("1,024, YaRN, s = 4", cv("cont_yarn4"))
                         + grp("Read with the factor raised to the length read") + row("1,024, YaRN, read at s = 8", rv("yarn4_read8"))
                         + row("1,024, plain RoPE, read with YaRN, s = 2", rv("none_yarn2")))
P["w_lin8_cost"] = r(mean("rope_s{s}_linear8", "0-255") - mean("rope_s{s}_none", "0-255"))
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, default=str)
print(len(P), "prose numbers")
