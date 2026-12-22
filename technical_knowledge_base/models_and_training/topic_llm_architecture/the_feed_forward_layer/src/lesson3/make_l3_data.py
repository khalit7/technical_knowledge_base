"""make_l3_data.py: every number the page prints, from out/ -> out/prose.json (the @@key@@ fills, build.sh) and ../parts/22_js_l3_data.js
(window.L3D, the figures). Run by build.sh; do not edit the outputs by hand. Rounding: decimal, half up."""
import json, glob, os, statistics as S
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = lambda f: json.load(open(os.path.join(H, "out", f)))
def r(x, n=3): return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
def pc(x, n=0): return r(100 * x, n) + "%"
def th(x): return f"{int(x):,}"
P = {}
R = {}
for f in sorted(glob.glob(os.path.join(H, "out/runs/*.json"))):
    d = json.load(open(f)); R.setdefault(d["variant"], []).append(d)
L = {v: S.mean(x["heldout"] for x in rs) for v, rs in R.items()}; SP = {v: max(x["heldout"] for x in rs) - min(x["heldout"] for x in rs) for v, rs in R.items()}
for v in R: assert len(R[v]) == 3, v
for v in ("base", "noffn", "attn18", "linear", "relu", "swiglu"):
    P[f"l_{v}"] = r(L[v]); P[f"sp_{v}"] = r(SP[v], 3); P[f"p_{v}"] = th(R[v][0]["params"]); P[f"t_{v}"] = r(R[v][0]["train_s"], 0)
P["d_glu"] = r(L["base"] - L["swiglu"]); W_ = [("h256", "h256"), ("h512", "h512"), ("base", "h1024"), ("h2048", "h2048")]
for v, k in W_: P[k] = r(L[v])
P["sp_h"] = r(max(SP[v] for v, _ in W_), 3); P["d1"], P["d2"], P["d3"] = (r(L[a] - L[b]) for a, b in (("h256", "h512"), ("h512", "base"), ("base", "h2048")))
for v in ("h256", "h2048"): P[f"p_{v}"] = r(R[v][0]["params"] / 1e6, 1); P[f"t_{v}"] = r(R[v][0]["train_s"], 0)
for v, k in (("h256", "p_h256f"), ("h512", "p_h512f"), ("base", "p_basef"), ("h2048", "p_h2048f")): P[k] = th(R[v][0]["params"])
# kinds of token
T = O("wren_tokens.json"); kind = lambda v, c: S.mean(T["runs"][f"{v}_s{s}"][c] for s in range(3))
for v in ("base", "noffn", "attn18"):
    for c, k in (("in_context", "ic"), ("new", "new"), ("rest_of_word", "rw")): P[f"{k}_{v}"] = r(kind(v, c), 2)
P["all_base"] = r(kind("base", "all"), 3); P["n_tok"] = th(T["n_tokens"]); P["n_win"] = th(T["n_tokens"] // 256)
P["sh_ic"] = pc(T["share"]["in_context"]); P["sh_rw"] = pc(T["share"]["rest_of_word"])
# robin
RF = O("robin_ffn.json"); RR = O("robin_read.json"); c = RF["counts"]
P["r_ffn"] = th(c["ffn"]); P["r_tot"] = th(c["total"]); P["sum_diff"] = "%.0e" % RF["sum_of_units"]["max_abs_diff"]; P["sum_diff"] = P["sum_diff"].replace("e-0", " × 10<sup>−") + "</sup>"
P["sum_len"] = r(RF["sum_of_units"]["size"], 1)
P["aw_b8"] = pc(RF["awake"][7]); P["aw_b2"] = pc(RF["awake"][1], 1)
P["rr_all"] = pc(RR["all"], 1); P["rr_b1"] = pc(RR["by_block"][0], 1); P["rr_b8"] = pc(RR["by_block"][7], 1); P["rr_kept"] = th(RR["kept_tokens"]); P["rr_thr"] = r(RR["threshold"], 2)
P["rr_first"] = pc(RF["readable"]["all"], 1)
bu = RF["bone_units"]; P["ru_neg_n"] = th(bu["n_neg"]); P["ru_pos_n"] = th(16384 - bu["n_neg"]); P["ru_neg"] = r(bu["neg_total"], 2).replace("-", "−"); P["ru_pos"] = "+" + r(bu["pos_total"], 2)
P["ru_top1"] = r(bu["strongest"][0][2], 2).replace("-", "−"); rb = RF["remove"]["bone"]; P["ru_rm1"] = r(rb["top1"]["p_thing"], 2); P["ru_rm10"] = r(rb["top10"]["p_thing"], 2)
rn = [x["p_thing"] for x in rb["rand10"]]; P["ru_rnd10"] = r(min(rn), 2) + " and " + r(max(rn), 2)
# guest
G = O("guest_ffn.json"); U2 = O("guest_units2.json"); gc = G["counts"]
P["g_ffn"] = th(gc["ffn"]); P["g_tot"] = th(gc["total"]); P["g_attn"] = th(gc["attn"]); P["g_ffn_share"] = pc(gc["ffn"] / gc["total"], 1); P["g_attn_share"] = pc(gc["attn"] / gc["total"], 1)
P["g_ratio"] = r(gc["ffn"] / gc["attn"], 1); P["g_per_layer"] = th(gc["per_layer_ffn"])
rd = G["read"]["by_layer"]; P["gr_all"] = pc(G["read"]["all"], 1); P["gr_thr"] = r(G["read"]["threshold"], 2)
P["gr_early"] = pc(min(x["any"] for x in rd[:13]), 0) + " to " + pc(max(x["any"] for x in rd[:13]), 0); P["gr_late"] = pc(min(x["any"] for x in rd[19:]), 0) + " to " + pc(max(x["any"] for x in rd[19:]), 0)
P["gf_n"] = th(G["facts"]["n"]); P["gf_known"] = th(G["facts"]["right"]); us = G["units_summary"]
P["gf_eiffel"] = r(next(u["p"] for u in G["units"] if u["subject"] == "The Eiffel Tower"), 2)
P["gf_sh1"] = pc(us["share_top"]["1"], 1); P["gf_sh10"] = pc(us["share_top"]["10"], 1); P["gf_half"] = th(round(us["units_for_half_median"], -2))
s2 = U2["summary"]; P["gu_gen10"] = pc(s2["gen10"][1]); P["gu_geno10"] = pc(s2["gen_other10"][1]); P["gu_rand10"] = pc(s2["rand10"][1], 1)
P["gu_spec10"] = pc(s2["spec10"][1]); P["gu_speco10"] = pc(s2["spec_other10"][1]); P["gu_spec1"] = pc(s2["spec1"][1])
top = U2["gen_top10_most_shared"][0]; assert (top[0], top[1]) == (23, 3141); P["gu_shared"] = th(top[2])
P["gu_shared_list"] = "; ".join(f"{b + 1}, {u}: {n}" for b, u, n in U2["gen_top10_most_shared"]); P["gu_sshared_list"] = "; ".join(f"{b + 1}, {u}: {n}" for b, u, n in U2["spec_top10_most_shared"])
P["gu_rand1000"] = pc(us["1000"]["rand_right"]); P["gf_kinds"] = ", ".join(f"{n} distinct {k} answers" for k, n in sorted(U2["kinds"].items()))
rl = G["relay"]["windows"]; P["rl_base"] = r(G["relay"]["base_p"], 2)
for a, k in (("6-11", "6"), ("18-23", "18")):
    for w, kk in (("subject", "s"), ("last", "l"), ("other", "o")): P[f"rl_{k}{kk}"] = pc(rl[f"{a} {w}"][1])
lab = {"0-5": "1 to 6", "6-11": "7 to 12", "12-17": "13 to 18", "18-23": "19 to 24"}
P["tbl_relay_rows"] = "".join(f"<tr><td>{lab[a]}</td>" + "".join(f'<td class="n">{r(rl[f"{a} {w}"][0], 3)}, {pc(rl[f"{a} {w}"][1])}</td>' for w in ("subject", "last", "other")) + "</tr>" for a in lab)
row = lambda k: f'<tr><td>{k}</td>' + "".join(f'<td class="n">{r(s2[f"{c}{k}"][0], 3)}, {pc(s2[f"{c}{k}"][1])}</td>' for c in ("gen", "gen_other", "spec", "spec_other", "rand")) + "</tr>"
P["tbl_remove_rows"] = "".join(row(k) for k in (1, 10, 100))
rm = RF["remove"]; P["ro_base"] = r(S.mean(v["base"]["p_thing"] for v in rm.values()), 3)
P["tbl_robin_rows"] = "".join(f'<tr><td>{k}</td><td class="n">{r(S.mean(v[f"top{k}"]["p_thing"] for v in rm.values()), 3)}</td><td class="n">{r(S.mean(S.median(x["p_thing"] for x in v[f"rand{k}"]) for v in rm.values()), 3)}</td></tr>' for k in (1, 10, 100, 1000))
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
q = lambda ws: ", ".join(f'"{esc(w)}"' for w in ws)
P["tbl_robin_units"] = "".join(f'<tr><td>{c["block"]}, {c["unit"]}</td><td>{q(c["words"][0])}</td><td>{q(c["words"][1])}</td><td>{"up " if c["readable"][0] else ""}{"down" if c["readable"][1] else ""}{"" if any(c["readable"]) else "no"}</td></tr>' for c in RR["sample"])
P["tbl_robin_keys"] = "; ".join(f'block {s["block"]}, unit {s["unit"]}: ' + ", ".join(f'"…{esc(k["context"][-24:])}<b>{esc(k["token"])}</b>"' for k in s["keys"][:3]) for s in RF["sample_keys"]) + "."
P["tbl_guest_units"] = "".join(f'<tr><td>{c["layer"] + 1}, {c["unit"]}</td><td>{q(c["pos"][:6])}</td><td>{q(c["neg"][:6])}</td><td>{"up " if c["readable"][0] else ""}{"down" if c["readable"][1] else ""}{"" if any(c["readable"]) else "no"}</td></tr>' for c in G["read"]["sample"])
nm = {"base": "As built", "noffn": "No feed-forward", "attn18": "18 attention layers"}
P["tbl_kinds_rows"] = "".join(f'<tr><td>{nm[v]}</td>' + "".join(f'<td class="n">{r(kind(v, c), 3)}</td>' for c in ("all", "in_context", "new", "rest_of_word", "word_start")) + "</tr>" for v in nm)
pr = T["runs"]["base_s0"]["prompts"]
P["tbl_prompts"] = "".join(f'<tr><td>{esc(p)}</td>' + "".join("<td>" + ", ".join(f'"{esc(w.strip())}" {r(x, 2)}' for w, x in T["runs"][f"{v}_s0"]["prompts"][p][:3]) + "</td>" for v in nm) + "</tr>" for p in pr)
E = O("edit_gpt2.json"); P["ed_upd"] = r(E["update_norm"], 2); P["ed_w"] = r(E["weight_norm"], 1); P["ed_italy"] = r(E["before"]["consequence"]["Italy"], 4) + " before, " + r(E["after"]["consequence"]["Italy"], 4) + " after"
P["ed_tok"] = th(E["key_tokens"])
nmE = dict(direct="direct", paraphrase="paraphrase", consequence="consequence", reverse="reverse", neighbour_louvre="neighbour", neighbour_colosseum="neighbour")
P["tbl_edit_rows"] = "".join(f'<tr><td>{esc(E["tests"][k])} <i>({nmE[k]})</i></td><td>"{esc(E["before"][k]["top"][0].strip())}"</td><td>"{esc(E["after"][k]["top"][0].strip())}"</td><td class="n">{r(E["before"][k]["Rome"], 3)}, {r(E["after"][k]["Rome"], 3)}</td><td class="n">{r(E["before"][k]["Paris"], 3)}, {r(E["after"][k]["Paris"], 3)}</td></tr>' for k in E["tests"])

# round 1 review: net against gross pushes; the negative side of the bend; robin readable by block
U=G["units"]; e=next(u for u in U if u["subject"] == "The Eiffel Tower")
P["gn_net"] = r(e["ffn_direct"], 2); P["gn_pos"] = r(e["pos_total"], 1); P["gn_e10g"] = pc(e["share_top"][1]); P["gn_e10"] = pc(e["share_top"][1] * e["pos_total"] / e["ffn_direct"]); P["gn_e1"] = pc(e["share_top"][0] * e["pos_total"] / e["ffn_direct"])
P["gn_m10"] = pc(S.median(u["share_top"][1] * u["pos_total"] / u["ffn_direct"] for u in U)); P["gn_m1"] = pc(S.median(u["share_top"][0] * u["pos_total"] / u["ffn_direct"] for u in U))
P["g_blk"] = pc(gc["per_layer_ffn"] / (gc["per_layer_ffn"] + gc["attn"] / 24))
NS = O("neg_side.json"); rb_ = NS["robin_blocks"]
P["ns_lo"] = pc(min(b["pos"] for b in rb_), 1); P["ns_hi"] = pc(max(b["pos"] for b in rb_), 1); P["ns_zero"] = pc(max(b["zero"] for b in rb_), 0)
assert min(range(8), key=lambda i: rb_[i]["pos"]) == 1 and max(range(8), key=lambda i: rb_[i]["pos"]) == 7
P["ns_sent"] = r(NS["robin_sentence"]["from_below_zero"], 2).replace("-", "−"); P["ns_guest"] = pc(NS["guest_gated_neg"]["mean"])
P["ns_b2n"], P["ns_b2p"], P["ns_b8n"], P["ns_b8p"] = (r(x, 1) for x in (rb_[1]["out_neg"], rb_[1]["out_pos"], rb_[7]["out_neg"], rb_[7]["out_pos"]))
P["rr_b7"] = pc(RR["by_block"][6], 1); P["rr_lo"] = pc(min(RR["by_block"][:6]), 1); P["rr_hi6"] = pc(max(RR["by_block"][:6]), 1)
assert sum(1 for b, u, x in RF["bone_units"]["strongest"][:10] if b == 8) == 6

# round 2 review
P["gn_neg"] = r(e["ffn_direct"] - e["pos_total"], 1).replace("-", "−"); P["gn_t10"] = "+" + r(e["share_top"][1] * e["pos_total"], 2); P["gn_pos"] = "+" + P["gn_pos"]; P["gn_net"] = "+" + P["gn_net"]
ab = RF["awake_big"]; P["ab_lo"] = pc(min(ab), 1); P["ab_hi"] = pc(max(ab), 1); P["ns_b5n"], P["ns_b5p"] = r(rb_[4]["out_neg"], 1), r(rb_[4]["out_pos"], 1)
U9 = O("unit1690.json"); P["u90_barked"], P["u90_bone"], P["u90_ball"] = (r(U9[w], 2).replace("-", "−") for w in ("barked", "bone", "ball"))

RK = O("relay_kinds.json"); nmK = dict(city="City of a landmark", capital="Capital of a country", language="Language of a country")
P["tbl_relay_kinds"] = "".join(f'<tr><td>{nmK[k]}</td><td class="n">{RK["n"][k]}</td><td class="n">{pc(RK["right"][f"6-11 subject {k}"])}</td><td class="n">{pc(RK["right"][f"6-11 other {k}"])}</td><td class="n">{pc(RK["right"][f"18-23 last {k}"])}</td></tr>' for k in nmK)

# round 3: the running fact is the capital of France
fc = next(u for u in U if u["subject"] == "France" and u["answer"] == " Paris"); c10 = fc["share_top"][1] * fc["pos_total"]
P["gc_p"] = r(fc["p"], 2); P["gc_pos"] = "+" + r(fc["pos_total"], 1); P["gc_neg"] = r(fc["ffn_direct"] - fc["pos_total"], 1).replace("-", "−"); P["gc_net"] = "+" + r(fc["ffn_direct"], 2)
P["gc_t10"] = "+" + r(c10, 2); P["gc_t1n"] = pc(fc["share_top"][0] * fc["pos_total"] / fc["ffn_direct"]); P["gc_t100n"] = pc(fc["share_top"][2] * fc["pos_total"] / fc["ffn_direct"]); P["gc_t10g"] = pc(fc["share_top"][1]); P["gc_t10n"] = pc(c10 / fc["ffn_direct"])
json.dump(P, open(os.path.join(H, "out/prose.json"), "w"), indent=0, ensure_ascii=False)
# figure data
TOY = O("toy.json")
D = dict(kinds={v: [round(kind(v, c), 4) for c in ("in_context", "new", "rest_of_word")] for v in ("base", "noffn", "attn18")},
         width=dict(h=[256, 512, 1024, 2048], runs=[[x["heldout"] for x in R[v]] for v, _ in W_], noffn=round(L["noffn"], 4), attn18=round(L["attn18"], 4)),
         share=dict(robin=[c["ffn"], c["attn"], c["total"]], guest=[gc["ffn"], gc["attn"], gc["total"]]),
         mats=dict(robin=[512, 2048, 2], guest=[896, 4864, 3]), toy=TOY["tokens"],
         unit=dict(keys=[[k["context"][-30:], k["token"], k["next"]] for k in next(s for s in RF["sample_keys"] if s["unit"] == 392)["keys"]],
                   words=next(c for c in RR["sample"] if c["unit"] == 392)["words"][0]),
         push=[fc["pos_total"], fc["ffn_direct"] - fc["pos_total"], fc["ffn_direct"], c10], readable=dict(robin=RR["by_block"], guest=[x["any"] for x in rd]),
         remove={k: [s2[f"{c}{k}"][1] for c in ("gen", "gen_other", "spec", "spec_other", "rand")] for k in (1, 10, 100)})
open(os.path.join(H, "../parts/22_js_l3_data.js"), "w").write("// written by src/lesson3/make_l3_data.py from src/lesson3/out/; do not edit by hand\nwindow.L3D=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n")
print(len(P), "prose numbers")
