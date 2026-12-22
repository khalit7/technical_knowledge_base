"""sd_numbers.py: every number lesson 10's Reading tab prints, from this page's runs (src/runs/sd_*.json) and the course
world's numbers.json. Writes out/l10.json ({"fill": {key: text as printed}}) and parts/22_js_l10_data.js (window.L10, for
the figures). build.sh replaces each @@key@@ in the page with fill[key]; an unknown key stops the build.
usage: python3 src/code/sd_numbers.py
"""
import json, math, os, sys
from html import escape as esc
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); RUNS = os.path.join(SRC, "runs")
W = json.load(open(os.path.join(SRC, "..", "..", "src", "world", "numbers.json")))


def f(v, d=0):                                     # half-up, thousands separated
    return f"{Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP):,.{d}f}"


def load(name):
    p = os.path.join(RUNS, f"sd_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


fill, data = {}, {}
FL, READ, MM, BW = 14.14, 14.14, 220.7, 1684        # GFLOP a token, GB a step (lessons 0, 3), TFLOP/s and GB/s measured (hardware course)
floor = READ / BW * 1e3
fill |= {"bw": f(BW), "floor": f(floor, 2), "matmul": f(MM, 1), "arith5": f(5 * FL / MM, 2), "xtok": f(MM * floor / FL),
         "chk8": f(8 * MM / FL), "chk8m": f(round(8 * MM / FL) - 1), "h200_read": f(READ / 4.8, 2), "h200_tok": f(989.5 * (READ / 4.8) / FL)}

# ---- section 1
P = load("pass"); b1 = {r["n"]: r["ms"] for r in P["target_b1"]}; dr = P["draft_b1"][0]["ms"]
cols = [1, 2, 5, 9, 17, 65, 129, 257, 513]
fill["pass_h"] = "".join(f"<th>{n}</th>" for n in cols)
fill["pass_t"] = "".join(f'<td class="n">{f(b1[n], 1)}</td>' for n in cols)
fill["pass_x"] = "".join(f'<td class="n">{f(b1[n] / b1[1], 2)}</td>' for n in cols)
fill |= {"p1": f(b1[1], 1), "p2": f(b1[2], 1), "p5": f(b1[5], 2), "p9": f(b1[9], 1), "pass5_x": f(b1[5] / b1[1], 2), "be1": f(b1[2] / b1[1] - 1, 2)}
data["pass"] = {"pts": [[n, b1[n]] for n in sorted(b1)], "floor": floor, "per": FL / MM}

# ---- section 2
G = load("greedy"); st = G["stories"]
vis = lambda s: s.replace("\n", "⏎")
rows, text, n5 = [], "", 0
for i, r in enumerate(st["chat"]["rounds"][:5]):
    k = r["kept"]
    g = " ".join(f'<code>{esc(vis(t))}</code>' if j < k else f'<code style="color:var(--mute);text-decoration:line-through">{esc(vis(t))}</code>' for j, t in enumerate(r["gt"]))
    rows.append(f'<tr><td class="n">{i + 1}</td><td>{g}</td><td class="n">{k} of 4</td><td><code><b>{esc(vis(r["ownt"]))}</b></code>{" (bonus)" if k == 4 else ""}</td></tr>')
    text += "".join(r["gt"][:k]) + r["ownt"]; n5 += k + 1
r1 = st["chat"]["rounds"][0]
c = G["check"]
fill |= {"rounds": "".join(rows), "r5_tokens": str(n5), "r5_text": esc(text), "r1_ptop": f(100 * r1["ptop"][3]) + "%", "r1_p": f(100 * r1["p"][3], 1) + "%",
         "chk_edit_n": str(c["edit"]["4"]["answers"]), "chk_chat_n": str(c["chat"]["4"]["answers"]), "chk_chat_d": str(c["chat"]["4"]["differ"]),
         "chk_gap": f(max(x["top_two_gap"] for x in c["chat"]["4"]["first"]), 2), "v_real": "151,665", "v_7b": "152,064", "v_05b": "151,936", "v_pad": "128"}
assert c["edit"]["4"]["differ"] == 0
data["rounds"] = {w: [{"g": [vis(t) for t in r["gt"]], "k": r["kept"], "o": vis(r["ownt"]), "p": r["p"], "pt": r["ptop"], "t": [vis(t) for t in r["topt"]]} for r in st[w]["rounds"][:8]] for w in st}
R = load("refuse")
fill["refuse"] = esc((R["errors"] or ["?"])[0]).split(" (")[0].rstrip(".") if R else "?"

# ---- section 3
E = load("exact"); B = load("exact_big"); A = load("alpha")
ru = E["rules"]
name = [("plain", "The 7B alone (the control)"), ("standard", "Keep with min(1, p &divide; q), residual"), ("greedy_draft", "The same with a greedy draft (aside)"),
        ("compare", "Draw the target's own, keep if equal (aside)"), ("bug_resample_p", "Wrong: on a refusal, draw from p"), ("no_check", "Wrong: keep every guess")]
pv = lambda v: "below 0.0001" if v < 1e-4 else f(v, 3)
t = ""
for k, n in name:
    t += f'<tr><td>{n}</td><td class="n">40,000</td><td class="n">{f(ru[k]["chi2"])}</td><td class="n">{pv(ru[k]["p_value"])}</td></tr>'
    if B and k in B["rules"]:
        q = B["rules"][k]
        t += f'<tr><td>&nbsp;&nbsp;again, new seed, five times as many (chance: about {f(B["rules"][k]["df"])})</td><td class="n">200,000</td><td class="n">{f(q["chi2"])}</td><td class="n">{pv(q["p_value"])}</td></tr>'
fill |= {"ex_rows": t, "ex_a": f(100 * E["alpha_first"]), "ex_n": "40,000", "ex_df": str(ru["plain"]["df"]), "ex_cat": str(E["categories"]), "ex_mass": f(100 * E["category_mass"], 1),
         "ex_p1": f(ru["standard"]["p_value"], 3), "ex_multi": f(100 * (1 - (1 - ru["standard"]["p_value"]) ** 4))}
_s1, _s2 = ru["standard"], B["rules"]["standard"]
fill |= {"ex_p2": f(_s2["p_value"], 2), "ex_p2c": f(B["rules"]["plain"]["p_value"], 2), "ex_x2": f(_s2["chi2"]), "ex_df2": f(_s2["df"]), "ex_exc": f(_s1["chi2"] - _s1["df"]), "ex_exc5": f(round(5 * (_s1["chi2"] - _s1["df"]), -1))}
data["real"] = [{"t": vis(x["t"]), "p": x["p"], "q": x["q"]} for x in E["first"]]
for w in ("chat", "edit"):
    a = A["per"][w]
    fill |= {f"al_ov_{w}": f(100 * a["overlap"]), f"al_pg_{w}": f(100 * a["p_top_q"]), f"al_pq_{w}": f(100 * a["sum_pq"]), f"al_n_{w}": f(a["positions"])}

# ---- section 4
form = lambda a, k: (1 - a ** (k + 1)) / (1 - a)
sw, SA = G["sweep"], load("sampled")["sweep"]
errs, data["yk"], data["ms"] = [], {}, {}
plain = {w: 1e3 * G["plain"][w]["s"] / G["plain"][w]["tokens"] for w in ("chat", "edit")}
for w in ("chat", "edit"):
    a4 = sw[w]["4"]["alpha"]
    ar = float(f(a4, 2)) if w == "chat" else float(f(a4, 3))
    data["yk"][w] = {"a": a4, "pts": [[int(k), v["tokens_per_pass"]] for k, v in sw[w].items()]}
    data["ms"][w] = [[int(k), 1e3 * v["s"] / v["tokens"]] for k, v in sw[w].items()]
    errs += [abs(form(a4, int(k)) / v["tokens_per_pass"] - 1) for k, v in sw[w].items()]
    cost = 4 * dr + b1[5]; m = sw[w]["4"]["tokens_per_pass"]
    fill |= {f"a_{w}": f(a4, 2 if w == "chat" else 3), f"a_{w}_pct": f(100 * a4), f"ytk_m_{w}": f(m, 2), f"ytk_m_{w}8": f(sw[w]["8"]["tokens_per_pass"], 2),
             f"cap_{w}": f(1 / (1 - ar), 1 if w == "chat" else 0), f"su_{w}_pred": f(float(f(m, 2)) * float(f(sum(plain.values()) / 2, 1)) / (4 * float(f(dr, 2)) + float(f(b1[5], 2))), 2), f"su_{w}": f(plain[w] / data["ms"][w][3][1], 2),
             f"sh_{w}": f(100 * sw[w]["4"]["kept"] / sw[w]["4"]["drafted"]), f"as_{w}": f(100 * SA[w]["4"]["alpha"]), f"ys_{w}": f(SA[w]["4"]["tokens_per_pass"], 2)}
    if w == "chat":
        p = [float(f(ar ** i, 2)) for i in (2, 3, 4)]
        fill |= {"a2": f(p[0], 2), "a3": f(p[1], 2), "a4": f(p[2], 2), "ytk_f_chat": f(1 + ar + sum(p), 2)}
    else:
        fill["ytk_f_edit"] = f(form(ar, 4), 2)
data["plain_ms"] = plain
fill |= {"ytk_err": f(100 * max(errs), 1), "pl_ms": f(sum(plain.values()) / 2, 1), "dr_ms": f(dr, 2), "dr_pct": f(100 * dr / b1[1]), "dr_read": f(0.988 / BW * 1e3, 2)}

# ---- section 5: lookup by hand
LK = load("lookup")
fill |= {"lk_none": str(LK["chat"]["no_match"]), "lk_passes": str(LK["chat"]["passes"]), "lk_edit": f(LK["edit"]["tokens_per_pass"], 2), "lk_chat": f(LK["chat"]["tokens_per_pass"], 2)}
data["lookup"] = [{k: ([vis(t) for t in r[k]] if isinstance(r[k], list) else vis(r[k]) if isinstance(r[k], str) else r[k]) for k in ("tail", "draft", "kept", "own")} for r in LK["edit"]["rounds"][2:4] + LK["edit"]["rounds"][7:8] + LK["edit"]["rounds"][10:11]]

# ---- sections 5 to 7: vLLM. One dict per configuration and level: speed (median of 3), tokens a pass (all 3 repeats), step time
V = {}
for c in ["plain", "ngram_k4", "eagle_k4", "draft_k4", "sched"] + [f"eagle_k{k}" for k in (1, 2, 3, 6, 8)] + [f"ngram_k{k}" for k in (2, 8, 16)] + ["draft_k2", "draft_k8"]:
    d = load("vllm_" + c)
    V[c] = {}
    for lv, x in (d["levels"] if d else {}).items():
        u = int(lv.split("_c")[1]); sp = x["spec"]
        tpp = 1 + sp["spec_accepted_tokens"] / sp["spec_drafts"] if sp["spec_drafts"] else 1.0
        cb = x["combined"]; v = cb["out_tok_s"]["median"]
        V[c][lv] = {"v": v, "tpp": tpp, "step": 1e3 * u * tpp / v, "tpot": cb["tpot_ms.median"]["median"], "itl": cb["itl_ms.median"]["median"], "spread": cb["out_tok_s"]["spread"]}
get = lambda c, lv: V[c][lv]                        # a missing run raises: nothing is ever made up
TODO = '<b style="color:var(--bad)">TODO</b>'       # a cell whose run is still to do (src/README.md, "GPU runs still to do")
waits = []


def cell(c, lv, g):
    if lv in V[c]:
        return g(c, lv)
    waits.append(f"{c} {lv}")
    return TODO


sr = lambda c, lv: f(round(get(c, lv)["step"], 2) / round(get("plain", lv)["step"], 2), 2)      # step ratio, from the steps as printed
rat = lambda c, lv: get(c, lv)["v"] / get("plain", lv)["v"]
KEY = {"ng": "ngram_k4", "ea": "eagle_k4", "dr": "draft_k4"}
puzrow = lambda lv: "".join(f'<td class="n">{f(get(c, lv)["v"])}{"" if c == "plain" else " (" + f(rat(c, lv), 2) + " times)"}</td>' for c in ("plain", "ngram_k4", "eagle_k4"))
fill |= {"puz_e1": puzrow("edit_c1"), "puz_c1": puzrow("chat_c1"), "puz_c256": puzrow("chat_c256")}
data["puz"] = [{"t": t, "rows": [{"k": k, "v": rat(KEY[k], lv)} for k in ("ng", "ea")]} for t, lv in (("One user, edit", "edit_c1"), ("One user, chat", "chat_c1"), ("256 users, chat", "chat_c256"))]
data["served1"] = [{"t": t, "rows": [{"k": k, "v": rat(KEY[k], lv)} for k in ("ng", "dr", "ea")]} for t, lv in (("edit", "edit_c1"), ("chat", "chat_c1"))]
row = lambda n, c, w: f'<tr><td>{n}</td><td><i>{w}</i></td><td class="n">{f(get(c, w + "_c1")["tpp"], 2)}</td><td class="n">{f(get(c, w + "_c1")["step"], 2)}</td><td class="n">{f(get(c, w + "_c1")["v"])}</td><td class="n">{"1.00" if c == "plain" else f(rat(c, w + "_c1"), 2)}</td></tr>'
fill["dr_rows"] = "".join(row(n, c, w) for w in ("edit", "chat") for n, c in (("none", "plain"), ("n-gram lookup", "ngram_k4"), ("the 0.5B", "draft_k4")))
fill["srv_ng_step_x"] = f(get("ngram_k4", "chat_c1")["step"] / get("plain", "chat_c1")["step"], 2)
ks = (1, 2, 3, 4, 6, 8)
er = lambda w, lab, g: f"<tr><td><i>{w}</i>, {lab}</td>" + "".join(f'<td class="n">{cell(f"eagle_k{k}", w + "_c1", g)}</td>' for k in ks) + "</tr>"
fill["ek_rows"] = "".join(er(w, "tokens a pass", lambda c, l: f(get(c, l)["tpp"], 2)) + er(w, "speed", lambda c, l: f(rat(c, l), 2)) for w in ("chat", "edit"))
data["ek"] = {w: [[0, get("plain", w + "_c1")["v"]]] + [[k, get(f"eagle_k{k}", w + "_c1")["v"]] for k in ks if w + "_c1" in V[f"eagle_k{k}"]] for w in ("chat", "edit")}
kr = lambda n, d, w, K: f"<tr><td>{n}, <i>{w}</i></td>" + "".join(f'<td class="n">{cell(f"{d}_k{k}", w + "_c1", lambda c, l: f(rat(c, l), 2) + " (" + f(get(c, l)["tpp"], 2) + ")") if k in K else "not run"}</td>' for k in (2, 4, 8, 16)) + "</tr>"
fill["nk_rows"] = "".join(kr(n, d, w, K) for n, d, K in (("n-gram lookup", "ngram", (2, 4, 8, 16)), ("the 0.5B", "draft", (2, 4, 8))) for w in ("edit", "chat"))
US = (1, 4, 16, 64, 256)
fill["xo_rows"] = "".join(f'<tr><td class="n">{u}</td><td class="n">{u}, {f(5 * u)}</td><td class="n">{f(get("plain", f"chat_c{u}")["step"], 2)}</td><td class="n">{f(get("eagle_k4", f"chat_c{u}")["step"], 2)}</td><td class="n">{sr("eagle_k4", f"chat_c{u}")}</td><td class="n">{f(get("eagle_k4", f"chat_c{u}")["tpp"], 2)}</td><td class="n"><b>{f(rat("eagle_k4", f"chat_c{u}"), 2)}</b></td></tr>' for u in US)
data["xo"] = {w: [{"k": k, "pts": [[u, rat(c, f"{w}_c{u}")] for u in US if f"{w}_c{u}" in V[c]]} for k, c in list(KEY.items()) + ([("sch", "sched")] if w == "chat" and V["sched"] else [])] for w in ("chat", "edit")}
for n in (64, 320, 256, 1280):
    fill[f"x_a{n}"] = f(n * FL / MM, 1)
ng = get("ngram_k4", "chat_c64"); r64 = ng["step"] / get("plain", "chat_c64")["step"]
fill |= {"ng64_t": f(ng["tpp"], 2), "ng64_r": f(r64, 2), "ng64_s": f(float(f(ng["tpp"], 2)) / float(f(r64, 2)), 2), "gap_pl": f(get("plain", "chat_c1")["itl"], 1), "gap_ea": f(get("eagle_k4", "chat_c1")["itl"], 1),
         "tp_pl": f(get("plain", "chat_c1")["tpot"], 1), "tp_ea": f(get("eagle_k4", "chat_c1")["tpot"], 1),
         "s_ng_e": f(rat("ngram_k4", "edit_c1"), 2), "s_ng_c": f(rat("ngram_k4", "chat_c1"), 2), "s_ea_c": f(rat("eagle_k4", "chat_c1"), 2), "s_ea_256": f(rat("eagle_k4", "chat_c256"), 2),
         "xo_users": str(next((u for u in US if rat("eagle_k4", f"chat_c{u}") < 1), 0))}
fill["k64_rows"] = "".join(f"<tr><td>{lab}</td>" + "".join(f'<td class="n">{cell(f"eagle_k{k}", "chat_c64", g)}</td>' for k in ks) + "</tr>" for lab, g in (
    ("Tokens in a step", lambda c, l: f(64 * (int(c.split("_k")[1]) + 1))), ("Tokens a pass", lambda c, l: f(get(c, l)["tpp"], 2)), ("Speed against plain", lambda c, l: "<b>" + f(rat(c, l), 2) + "</b>")))
_s = load("vllm_sched")["levels"]["chat_c64"]
fill["sch_share"] = f(100 * (_s["spec"]["spec_drafts"] + _s["spec"]["spec_accepted_tokens"]) / sum(r["metrics"]["generation_tokens"] for r in _s["repeats"]))
_pairs = [(x["summary"]["out_tok_s"], y["summary"]["out_tok_s"]) for k in (8, 16) for x, y in zip(*(load(f"vllm_ngram_k{k}{d}")["levels"]["edit_c1"]["repeats"] for d in ("", "_day")))]
fill["nk_rep"] = f(max(0.1, 100 * max(abs(a / b - 1) for a, b in _pairs)), 1)          # the largest difference between a repeat and its rerun
fill["sp_ngram_k16"] = f(100 * get("ngram_k16", "edit_c1")["spread"])
fill["dr_add"] = f(float(f(get("draft_k4", "chat_c1")["step"], 1)) - float(f(get("plain", "chat_c1")["step"], 1)), 1)
PL = load("places")                                 # section 6: kept at each place, read from the servers' logs by code/sd_places.py
prow = lambda n, c, w: f"<tr><td>{n}, <i>{w}</i></td>" + "".join(f'<td class="n">{f(100 * x)}</td>' for x in PL["places"][f"{c}_{w}"]["cond"][:4]) + "</tr>"
fill["pl_rows"] = "".join(prow(n, c, w) for w in ("chat", "edit") for n, c in (("EAGLE-3 head", "eagle_k8"), ("the 0.5B", "draft_k8")))
_lk = PL["places"]["ngram_k4_edit"]["cond"]
SUS = W["vllm.achieved_tflops_at_best"]["value"]; sus = float(f(SUS))      # what vLLM sustains on this card over whole steps, the read included (lesson 3)
fill |= {"lkp1": f(100 * _lk[0]), "lkp2": f(100 * min(_lk[1:])), "sus": f(SUS)}
for _key, _c, _u, _k in (("256", "eagle_k4", 256, 4), ("64", "eagle_k4", 64, 4), ("641", "eagle_k1", 64, 1)):
    # section 7's aside: arithmetic of a whole step at that rate; a prompt token is 13.05 GFLOP (no output layer, lesson 3)
    _l = load("vllm_" + _c)["levels"][f"chat_c{_u}"]
    _pt = sum(r["metrics"]["prompt_tokens"] - r["metrics"]["prefix_cache_hits"] for r in _l["repeats"]) / (_l["spec"]["spec_drafts"] / _u)
    fill |= {f"fl_{_key}": f((_u * (_k + 1) * FL + _pt * 13.05) / sus, 1), f"pt_{_key}": f(_pt)}
for _c in ("sched", "plain"):
    _v = [r["summary"]["out_tok_s"] for r in load("vllm_" + _c)["levels"]["chat_c256"]["repeats"]]
    fill["rg_" + _c] = f"{f(min(_v))} to {f(max(_v))}"
_a, _b = load("vllm_plain")["server"]["from_log"], load("vllm_draft_k4")["server"]["from_log"]
fill["kv_two"] = f(round((_a["kv_tokens"] * 57344 - (_b["weights_gib"] - _a["weights_gib"]) * 2**30) / 69632, -3))   # bytes of cache a token: the 7B's, and both models'
_z = load("vllm_sched")["levels"]["chat_c256"]
fill["sch_256"] = f(100 * (_z["spec"]["spec_drafts"] + _z["spec"]["spec_accepted_tokens"]) / sum(r["metrics"]["generation_tokens"] for r in _z["repeats"]))
fill["voc_edit"] = f(100 * PL["vocab"]["edit_prompts"]["in_list"])
_p = load("vllm_plain"); _c = _p["levels"]["chat_c256"]["repeats"]
fill |= {"kv_ea": f(load("vllm_eagle_k4")["server"]["from_log"]["kv_tokens"]), "ea_per": f((get("eagle_k4", "chat_c1")["step"] - get("eagle_k1", "chat_c1")["step"]) / 3, 1) + " ms",
         "in_c256": f(sum(r["summary"]["in_tokens"] for r in _c) / sum(r["summary"]["requests"] for r in _c)),
         "kv_pl": f(_p["server"]["from_log"]["kv_tokens"]), "kv_dr": f(load("vllm_draft_k4")["server"]["from_log"]["kv_tokens"])}
assert f(get("plain", "chat_c256")["v"]) == "8,784" and f(W["vllm.sweep.c256.out_tok_s"]["value"]) == "4,128"
AU = json.load(open(os.path.join(SRC, "reading_times.json")))   # from html_utils/audit_pages.mjs, 230 words a minute
fill |= {"rt_" + k: v for k, v in AU.items()}
for c in V:
    for lv in V[c]:
        fill[f"v_{c}_{lv}"], fill[f"t_{c}_{lv}"], fill[f"r_{c}_{lv}"], fill[f"st_{c}_{lv}"] = f(V[c][lv]["v"]), f(V[c][lv]["tpp"], 2), f(rat(c, lv), 2), f(V[c][lv]["step"], 1)
        if c != "plain" and "plain" in V and lv in V["plain"]:
            fill[f"sr_{c}_{lv}"] = sr(c, lv)

# ---- section 3's aside: vLLM's own samples with and without a drafter, two at a time (chi-square of two count tables)
def p_chi2(x, df):                                  # upper tail, Wilson-Hilferty (accurate to about 0.001 for df over 30)
    z = ((x / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


def two(a, b):
    A_, B_ = ({tuple(k): n for k, n in load("exact_" + c)["counts"]} for c in (a, b))
    na, nb = (load("exact_" + c)["answers"] for c in (a, b))
    cats = [k for k in set(A_) | set(B_) if A_.get(k, 0) + B_.get(k, 0) >= 20 and k in A_ and k in B_]
    ra, rb = na - sum(A_[k] for k in cats), nb - sum(B_[k] for k in cats)
    x = 0
    for u, v in [(A_[k], B_[k]) for k in cats] + [(ra, rb)]:
        e = (u + v) * na / (na + nb); g = (u + v) * nb / (na + nb)
        x += (u - e) ** 2 / e + (v - g) ** 2 / g
    return x, len(cats), p_chi2(x, len(cats))


for key, b in (("again", "plain_again"), ("ea", "eagle_k4"), ("dr", "draft_k4")):
    if load("exact_plain") and load("exact_" + b):
        x, df, pval = two("plain", b)
        fill |= {f"vx_{key}_x": f(x), f"vx_{key}_df": str(df), f"vx_{key}_p": pv(pval)}

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"fill": fill}, open(os.path.join(SRC, "out", "l10.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(SRC, "parts", "22_js_l10_data.js"), "w").write("// lesson 10's measured numbers for the figures, written by code/sd_numbers.py\nwindow.L10=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
if waits:
    print("WAITING FOR RUNS", waits, file=sys.stderr)
for k in sorted(fill):
    print(k, "=", fill[k][:90])
