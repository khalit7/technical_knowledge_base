"""make_l6_data.py: writes ../parts/22_js_it6_data.js (the Reading tab's figures) and out/prose.json (every @@key@@ number
in the page's text) from out/l6_summary.json (condense.py), out/curves.json, out/wired_atp.json, out/cost.json,
out/atp_one.json. Rounding: decimal half-up. Ranges are over seeds 0, 1, 2 ("a to b"); "_each" keys list the seeds as a / b / c."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
S = json.load(open(f"{O}/l6_summary.json")); C = json.load(open(f"{O}/curves.json")); W = json.load(open(f"{O}/wired_atp.json"))
K = json.load(open(f"{O}/cost.json")); A1 = json.load(open(f"{O}/atp_one.json"))
SEEDS = ["0", "1", "2"]
assert all(s in S["seeds"] for s in SEEDS) and all(s in S["ig"] for s in SEEDS) and all(s in S["untrained"] for s in SEEDS), "missing seeds"
PC = json.load(open(f"{O}/pieces.json")); TOK = PC["tokens"]


def f(x, d=2):
    q = Decimal(1).scaleb(-d)
    v = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    s = format(v, "f")
    if s.startswith("-") and float(v) == 0: s = s[1:]
    return s.replace("-", "&minus;")


def rng(vals, d=2):
    a, b = f(min(vals), d), f(max(vals), d)
    return a if a == b else f"{a} to {b}"


def each(vals, d=2): return " / ".join(f(v, d) for v in vals)


def pct(x, d=0): return f(100 * x, d) + "%"


def prng(vals, d=0):
    a, b = pct(min(vals), d), pct(max(vals), d)
    return a if a == b else f"{a} to {b}"


def cname(k): return f'"{k.strip()}"' if k.startswith(" ") else k


def g(x): return f(x, 1).removesuffix(".0")


def sd(s, dn="denoise"): return S["seeds"][s][dn]


P = {}
# cost and counts
P["nodes_pair"] = K["nodes"]; P["fwd_exact"] = K["exact"]["forward_passes"]; P["fwd_atp"] = K["atp"]["forward_passes"]
P["sec_exact"] = f(K["exact"]["seconds"], 1); P["sec_atp"] = f(K["atp"]["seconds"], 2)
P["speedup"] = int(Decimal(K["exact"]["seconds"] / K["atp"]["seconds"]).quantize(Decimal(10), rounding=ROUND_HALF_UP))
P["n_pairs0"] = S["seeds"]["0"]["n_pairs"]
P["runs_seed"] = "{:,}".format(int(round(P["n_pairs0"] * K["exact"]["forward_passes"], -4)))
P["nodes_qk"] = 36 * K["n_positions"] * 2
P["n_pairs_each"] = each([S["seeds"][s]["n_pairs"] for s in SEEDS], 0)
# the page pair, seed 0
pg = S["seeds"]["0"]["page"]; P["ld_clean0"] = f(pg["ld_clean"]); P["ld_corr0"] = f(pg["ld_corr"]); P["total0"] = f(pg["total"])
c0 = C["seeds"]["0"]; th = c0["nodes"]["top head"]; tot0 = c0["total"]
P["th0"] = th["label"].replace("head ", ""); assert TOK[th["pos"]] == " of"
P["th0_exact_nats"] = f(th["curve"][-1]); P["th0_exact"] = f(th["curve"][-1] / tot0); P["th0_atp_nats"] = f(th["atp"]); P["th0_atp"] = f(th["atp"] / tot0)
assert abs(A1["estimate"] - th["atp"]) < 1e-3, "printed code disagrees with the full run"
P["th0_little"] = f(th["little"], 4); P["th0_little_pred"] = f(th["little_pred"], 4)
parts = []
for s in SEEDS:
    t = C["seeds"][s]["nodes"]["top head"]; tt = C["seeds"][s]["total"]
    parts.append(f"seed {s}, {t['label']} at \"{TOK[t['pos']].strip() or TOK[t['pos']]}\": real {f(t['curve'][-1] / tt)}, estimate {f(t['atp'] / tt)}")
P["th_all"] = "; ".join(parts)
m1 = c0["nodes"]["mlp1 name"]; P["ff1_piece0"] = '"' + TOK[m1["pos"]].strip() + '"'
P["ff1_exact"] = f(m1["curve"][-1] / tot0); P["ff1_atp"] = f(m1["atp"] / tot0)
P["ff1_all"] = "; ".join(f"seed {s} (piece \"{TOK[C['seeds'][s]['nodes']['mlp1 name']['pos']].strip()}\"): real {f(C['seeds'][s]['nodes']['mlp1 name']['curve'][-1] / C['seeds'][s]['total'])}, estimate {f(C['seeds'][s]['nodes']['mlp1 name']['atp'] / C['seeds'][s]['total'])}" for s in SEEDS)
P["r_page0"] = f(pg["denoise"]["r"])
# section 2
for key, fld, dn, d in (("r_pair", "r_pair_median", "denoise", 2), ("r_pair_noise", "r_pair_median", "noise", 2), ("top10", "top10_mean", "denoise", 1),
                        ("verify", "verify_median", "denoise", 0), ("r_map", "r_mean_map", "denoise", 2)):
    vals = [sd(s, dn)[fld] for s in SEEDS]; P[key] = rng(vals, d); P[key + "_each"] = each(vals, d)
P["r_pair_q_each"] = " / ".join("[" + ", ".join(f(x) for x in sd(s)["r_pair_q"]) + "]" for s in SEEDS)
P["top10_noise_each"] = each([sd(s, "noise")["top10_mean"] for s in SEEDS], 1)
P["verify_noise_each"] = " / ".join(g(sd(s, "noise")["verify_median"]) for s in SEEDS)
P["verify_mean_each"] = each([sd(s)["verify_mean"] for s in SEEDS], 1)
P["r_pair_noise_each"] = each([sd(s, "noise")["r_pair_median"] for s in SEEDS])
# wired
tw = W["total"]; N = W["nodes"]
def ws(k, fld="exact"): return N[k]["denoise"][fld] / tw
P["w_n"] = "2,000"; P["w_pos"] = "20,188"
for k, nm_ in (("1.1 z", "11"), ("1.2 z", "12"), ("2.1 z", "21"), ("2.2 z", "22")):
    P[f"w_{nm_}_exact"] = f(ws(k)); P[f"w_{nm_}_atp"] = f(ws(k, "atp"))
for k, nm_ in (("2.1 k", "21k"), ("2.2 k", "22k")):
    P[f"w_{nm_}_exact"] = f(ws(k)); P[f"w_{nm_}_atp"] = f(ws(k, "atp")); P[f"w_{nm_}_fix"] = f(ws(k, "qkfix"))
P["w_11_exact_nats"] = f(N["1.1 z"]["denoise"]["exact"])
for st_ in (1, 5, 20, 50, 300): P[f"w_ig{st_}"] = f(N["1.1 z"]["denoise"][f"ig{st_}"])
P["w_sat"] = f(W["saturation"]["mean_top_weight"], 4)
# untrained control (paired by seed)
U = S["untrained"]; TR = S["trained_first30"]
P["u_total"] = rng([U[s]["total_ld"][0] for s in SEEDS] + [U[s]["total_ld"][1] for s in SEEDS])
P["t_total"] = rng([TR[s]["total_ld"][0] for s in SEEDS] + [TR[s]["total_ld"][1] for s in SEEDS])
um = [max(U[s]["denoise"]["max_exact_nats"], U[s]["noise"]["max_exact_nats"]) for s in SEEDS]
P["u_max"] = f(max(um))
for dn, suf in (("denoise", ""), ("noise", "_noise")):      # one direction at a time, never mixed
    u_ = [U[s][dn]["max_exact_nats"] for s in SEEDS]; t_ = [TR[s][dn] for s in SEEDS]; d_ = [b - a for a, b in zip(u_, t_)]
    assert min(d_) > max(d_) - min(d_)
    P["u_max" + suf + "_each"] = each(u_); P["t_max" + suf + "_each"] = each(t_); P["t_max" + suf] = f(min(t_))
    P["ut_diff" + suf + "_each"] = each(d_) + f" (spread {f(max(d_) - min(d_))})"
tm = [TR[s]["denoise"] for s in SEEDS]
P["u_max_atp"] = f(max(max(U[s]["denoise"]["max_atp_nats"], U[s]["noise"]["max_atp_nats"]) for s in SEEDS))
assert all(t > u for t, u in zip(tm, um))
# section 3
for key, fld in (("m6_ex", "mlp6of_ex"), ("m6_es", "mlp6of_es"), ("m6_exl", "mlp6of_exl"), ("m6_esl", "mlp6of_esl"), ("m1_ex", "mlp1name_ex"), ("m1_es", "mlp1name_es"),
                 ("err_none", "err_none"), ("err_p", "err_p"), ("err_l", "err_l"), ("err_pl", "err_pl"), ("miss", "miss_per_pair"), ("gd_miss", "gd_miss_per_pair")):
    vals = [sd(s)[fld] for s in SEEDS]; P[key] = rng(vals); P[key + "_each"] = each(vals)
P["miss_plain"] = P["miss"]; P["miss_gd"] = P["gd_miss"]
gv = [sd(s)["gd_verify_median"] for s in SEEDS]; P["gd_verify"] = rng(gv, 0); P["gd_verify_each"] = each(gv, 0)
P["gd_top10_each"] = each([sd(s)["gd_top10_mean"] for s in SEEDS], 1)
gdd = [sd(s)["verify_median"] - sd(s)["gd_verify_median"] for s in SEEDS]; assert min(gdd) > max(gdd) - min(gdd)
P["gd_diff_each"] = each(gdd, 0) + f" (spread {f(max(gdd) - min(gdd), 0)})"
for v in ("none", "p", "l", "pl"):
    vals = [sd(s)["rel_" + v] for s in SEEDS]; P["rel_" + v] = rng(vals); P["rel_" + v + "_each"] = each(vals)
    P["abs_" + v] = rng([sd(s)["abs_" + v] for s in SEEDS], 1)
fr = [sd(s)["miss_mlp1_name"] / sd(s)["miss_total"] for s in SEEDS]; P["m1_miss_frac"] = prng(fr)
P["m1_miss_each"] = each([sd(s)["miss_mlp1_name"] for s in SEEDS], 0) + " of " + each([sd(s)["miss_total"] for s in SEEDS], 0)
drop = [sd(s)["err_none"] - sd(s)["err_pl"] for s in SEEDS]
assert min(drop) > max(drop) - min(drop)
P["err_drop_each"] = each(drop) + f" (spread {f(max(drop) - min(drop))})"
P["p_corr0"] = f(PC["p_corr0"], 4)
P["p_ex"] = rng([sd(s)["p_max_exact_median"] for s in SEEDS]); P["p_es"] = rng([sd(s)["p_max_est_median"] for s in SEEDS], 4)
P["p_ex_noise"] = rng([sd(s, "noise")["p_max_exact_median"] for s in SEEDS]); P["p_es_noise"] = rng([sd(s, "noise")["p_max_est_median"] for s in SEEDS])
P["r_resid_each"] = each([sd(s)["r_resid_median"] for s in SEEDS]); P["r_v_each"] = each([sd(s)["r_v_median"] for s in SEEDS])
# section 4
for g in ("q", "k"):
    for fld in ("r_atp", "r_fix"):
        vals = [sd(s)[f"{g}_{fld}"] for s in SEEDS]; P[f"{g}_{fld}"] = rng(vals); P[f"{g}_{fld}_each"] = each(vals)
    for fld in ("miss_atp", "miss_fix"):
        vals = [sd(s)[f"{g}_{fld}"] for s in SEEDS]; P[f"{g}_{fld}"] = rng(vals); P[f"{g}_{fld}_each"] = each(vals)
gain = [sd(s)["k_r_fix"] - sd(s)["k_r_atp"] for s in SEEDS]; assert min(gain) > max(gain) - min(gain)
P["k_gain_each"] = each(gain) + f" (spread {f(max(gain) - min(gain))})"
# sections 6 and 7 (integrated gradients on tokens)
I = S["ig"]; ip = I["0"]["page"]
totp = ip["Fx"] - ip["partner"]["Fb"]; P["ig_tot0"] = f(totp)
for st_ in ("1", "5", "20", "50", "300"): P[f"ig_s{st_}_0"] = f(sum(ip["partner"]["attr"][st_]))
for st_ in ("1", "5", "20", "50", "300"):
    vals = [I[s]["partner"]["gap_median"][st_] for s in SEEDS]; P[f"gap{st_}"] = prng(vals, 1 if float(st_) >= 20 else 0); P[f"gap{st_}_each"] = " / ".join(pct(v, 1) for v in vals)
for st_ in ("1", "50", "300"):
    P[f"zgap{st_}_each"] = " / ".join(pct(I[s]["zero"]["gap_median"][st_], 1) for s in SEEDS)
P["ig_pieces0"] = ", ".join(f"\"{TOK[i].strip()}\" {f(ip['partner']['attr']['300'][i])}" for i in range(1, 6))
P["ig_n_each"] = each([I[s]["n_pairs"] for s in SEEDS], 0)
pc = PC
P["piece_ex0"] = ", ".join(f"\"{TOK[i + 1].strip()}\" {f(v)}" for i, v in enumerate(pc["0"]["page"]))
P["piece_sum0"] = f(sum(pc["0"]["page"]))
P["piece_q1"] = f(min(pc[s]["q"][0] for s in SEEDS)); P["piece_q3"] = f(max(pc[s]["q"][2] for s in SEEDS))
P["piece_q_each"] = " / ".join("[" + ", ".join(f(x) for x in pc[s]["q"]) + "]" for s in SEEDS)
P["b_tot_partner0"] = f(totp); P["b_tot_zeroname0"] = f(ip["Fx"] - ip["zeroname"]["Fb"]); P["b_fb_zeroname0"] = f(ip["zeroname"]["Fb"])
P["b_tot_zero0"] = f(ip["Fx"] - ip["zero"]["Fb"])
za = ip["zero"]["attr"]["300"]; P["b_start0"] = f(za[0]); P["b_of0"] = f(za[10]); P["b_the0"] = f(za[8])
P["b_name_zero"] = rng([I[s]["zero"]["name_share_median"] for s in SEEDS]); P["b_name_zero_each"] = each([I[s]["zero"]["name_share_median"] for s in SEEDS])
P["b_name_partner_each"] = each([I[s]["partner"]["name_share_median"] for s in SEEDS]); P["b_name_zeroname_each"] = each([I[s]["zeroname"]["name_share_median"] for s in SEEDS])
outside = []
for s in SEEDS:
    tc = dict(I[s]["zero"]["top_token_column"]); n = sum(tc.values())
    outside.append(sum(v for k, v in tc.items() if k not in ("first piece", "middle pieces", "last piece")) / n)
P["b_out_zero"] = prng(outside)
P["b_top_zero_each"] = " / ".join("; ".join(f"{cname(k)} {v}" for k, v in I[s]["zero"]["top_token_column"]) for s in SEEDS)
# Advanced table
rows = [("Pairs", "n_pairs", None, 0)]
def row(label, fld, dn, d=2): return "<tr><td>" + label + "</td>" + "".join(f"<td class=\"n\">{f(S['seeds'][s][dn][fld], d)}</td>" for s in SEEDS) + "</tr>"
T = ["<tr><td>Pairs</td>" + "".join(f"<td class=\"n\">{S['seeds'][s]['n_pairs']}</td>" for s in SEEDS) + "</tr>"]
for dn, nm_ in (("denoise", "denoising"), ("noise", "noising")):
    T += [row(f"{nm_}: correlation within a pair, median", "r_pair_median", dn), row(f"{nm_}: correlation of the mean map", "r_mean_map", dn),
          row(f"{nm_}: real top 10 in the estimate's top 10", "top10_mean", dn, 1), row(f"{nm_}: patches to cover the top 10, median", "verify_median", dn, 1),
          row(f"{nm_}: missed parts per pair", "miss_per_pair", dn), row(f"{nm_}: missed per pair with GradDrop", "gd_miss_per_pair", dn), row(f"{nm_}: GradDrop, real top 10 in its top 10", "gd_top10_mean", dn, 1), row(f"{nm_}: GradDrop, patches to cover the top 10, median", "gd_verify_median", dn, 1),
          row(f"{nm_}: summed error, real model", "err_none", dn), row(f"{nm_}: summed error, patterns held", "err_p", dn),
          row(f"{nm_}: summed error, LayerNorm held", "err_l", dn), row(f"{nm_}: summed error, both held", "err_pl", dn), row(f"{nm_}: error as a share of the real effects' size, real model", "rel_none", dn), row(f"{nm_}: the same, both held", "rel_pl", dn),
          row(f"{nm_}: keys, correlation, AtP", "k_r_atp", dn), row(f"{nm_}: keys, correlation, QK fix", "k_r_fix", dn),
          row(f"{nm_}: queries, correlation, AtP", "q_r_atp", dn), row(f"{nm_}: queries, correlation, QK fix", "q_r_fix", dn),
          row(f"{nm_}: block 6 feed-forward at \" of\", real", "mlp6of_ex", dn), row(f"{nm_}: the same, estimate", "mlp6of_es", dn),
          row(f"{nm_}: block 1 feed-forward at the name, real", "mlp1name_ex", dn), row(f"{nm_}: the same, estimate", "mlp1name_es", dn)]
P["adv_table"] = "".join(T)
P["miss_where0"] = "; ".join(f"{k.split(' | ')[0]} at {cname(k.split(' | ')[1]) if k.split(' | ')[1].startswith(' ') else 'the ' + k.split(' | ')[1]} {v}" for k, v in sd("0")["miss_where"])
CC = json.load(open(f"{O}/cancel.json")); b2 = CC["2"]["best"]
P["cc_real"] = f(b2["exact"]); P["cc_atp"] = f(b2["atp"]); P["cc_gd5"] = f(b2["gd"][4]); P["cc_gd4"] = f(b2["gd"][3])
P["cc_frac"] = prng([CC[s]["cancel"] / CC[s]["miss"] for s in SEEDS])
P["w_total"] = f(tw)
L5 = json.load(open(os.path.join(HERE, "..", "..", "..", "activation_patching", "src", "l5", "out", "prose.json"))); P["l5_w11_dp"] = L5["w_00_dp"]; P["l5_w22_dp"] = L5["w_11_dp"]
mc = C["seeds"]["0"]["nodes"]["mlp1 name"]; al = C["alphas"]; k = min(range(len(al)), key=lambda i: mc["curve"][i])
P["es_dip"] = f(-mc["curve"][k]); P["es_dip_at"] = pct(al[k]); P["es_end"] = f(mc["curve"][-1])
import re
P["miss_where0"] = re.sub(r"feed-forward (\d)", r"block \1 feed-forward", P["miss_where0"])
json.dump(P, open(f"{O}/prose.json", "w"), indent=0, ensure_ascii=False)

# figure data
def r3(x):
    if isinstance(x, list): return [r3(v) for v in x]
    return round(x, 3)
D = dict(tok=TOK, cols=["start", "first piece", "middle", "last piece", " lives", " in", " the", " town", " of"], seeds=[])
for s in SEEDS:
    Ss = S["seeds"][s]; cs = C["seeds"][s]
    D["seeds"].append(dict(
        page={dn: dict(z_ex=r3(Ss["page"][dn]["z_exact"]), z_es=r3(Ss["page"][dn]["z_atp"]), m_ex=r3(Ss["page"][dn]["mlp_exact"]), m_es=r3(Ss["page"][dn]["mlp_atp"]), r=Ss["page"][dn]["r"]) for dn in ("denoise", "noise")},
        mean={dn: dict(z_ex=r3(Ss[dn]["mean_z_exact"]), z_es=r3(Ss[dn]["mean_z_atp"]), m_ex=r3(Ss[dn]["mean_mlp_exact"]), m_es=r3(Ss[dn]["mean_mlp_atp"]), r=round(Ss[dn]["r_mean_map"], 3)) for dn in ("denoise", "noise")},
        curves={k: dict(label=v["label"], pos=v["pos"], curve=r3(v["curve"]), atp=round(v["atp"], 3)) for k, v in cs["nodes"].items()},
        ig={b: dict(attr=r3(I[s]["page"][b]["attr"]["300"]), tot=round(I[s]["page"]["Fx"] - I[s]["page"][b]["Fb"], 3)) for b in ("partner", "zeroname", "zero")},
        gap={b: {k: v for k, v in I[s][b]["gap_median"].items()} for b in ("partner", "zero")}))
D["alphas"] = C["alphas"]
w11 = N["1.1 z"]["denoise"]
D["wired11"] = dict(alphas=W["alphas"], curve=w11["curve"], atp=w11["atp"], exact=w11["exact"], ig={k: w11[k] for k in ("ig1", "ig5", "ig20", "ig50", "ig300")})
js = "// written by src/l6/make_l6_data.py from src/l6/out/*.json; do not edit by hand\nwindow.IT6D=" + json.dumps(D, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "..", "parts", "22_js_it6_data.js"), "w").write(js)
print(len(P), "prose keys;", len(js), "bytes of figure data")
