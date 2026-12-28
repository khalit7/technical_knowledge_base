"""Write parts/22_js_lr_data.js (window.LR, the figures' data) and data/facts.json (every [[key]] of the prose) from
data/counts.json (runs/analyse.py), data/recipes.json and data/runs.json (runs/collect_runs.py), data/examples.json (runs/examples.py), data/runs.json (runs/collect_runs.py) and
data/prose.json (sentences written by the author around the measured numbers, with {key} slots filled from the facts).
Standard library only; exact decimals (half-up) so the output is the same on every machine."""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "..", "parts")
C = json.load(open(os.path.join(H, "counts.json"))); X = json.load(open(os.path.join(H, "examples.json")))
R = json.load(open(os.path.join(H, "runs.json"))) if os.path.exists(os.path.join(H, "runs.json")) else {}
PROSE = json.load(open(os.path.join(H, "prose.json")))
C["recipes"] = json.load(open(os.path.join(H, "recipes.json")))   # runs/collect_runs.py, newer than counts.json's copy


def d(x, n):  # fixed decimals, half-up
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


c = lambda x: f"{int(x):,}"
pc = lambda a, b, n=1: d(100 * a / b, n)
F = {}
F["n_warcs"] = C["n_warcs"]; F["pages"] = c(C["pages"]); F["pages_c"] = c(C["pages"]); F["tokens_c"] = c(C["tokens"])
F["en_top_pct"] = pc(C["en_top"]["pages"], C["pages"], 0)
F["en_top_c"] = c(C["en_top"]["pages"]); F["en_top_tok_c"] = c(C["en_top"]["tokens"])
F["en_065_c"] = c(C["en_065"]["pages"]); F["en_065_tok_c"] = c(C["en_065"]["tokens"])
F["band_tok_pct"] = pc(C["band"]["tokens"], C["en_top"]["tokens"], 0); F["nonen_tok_pct"] = pc(C["tokens"] - C["en_top"]["tokens"], C["tokens"], 0)
F["band_c"] = c(C["band"]["pages"]); F["band_tok_c"] = c(C["band"]["tokens"])
F["band_median_chars"] = c(C["band"]["median_chars"]); F["kept_median_chars"] = c(C["band"]["median_chars_kept"])
F["short_en_top"] = c(C["short"]["en_top"]); F["short_kept"] = c(C["short"]["kept"])
thr = {t: (n, tk) for t, n, tk in C["thresholds"]}
F["thr_09_extra"] = c(thr[0.65][0] - thr[0.9][0])
F["url_removed_c"] = c(C["url"]["removed"])
F["url_reasons"] = "; ".join(f"{k} {c(v)}" for k, v in C["url"]["reasons"])
F["ex_clear_warc"] = f'{X["clear"]["warc"]}, page {X["clear"]["n"]}'
F["ex_code_en"] = d(X["code"]["en"], 2); F["ex_brace_en"] = d(X["brace"]["en"], 2)
name = {"clear": "painter's blog post", "short": "JavaScript notice", "code": "PHP note", "mixed": "cookie notice, German and English"}
F["lid_rows"] = "\n".join(f'<tr><td>{name[k]}</td><td>{X[k]["top"][0][0]} ({d(X[k]["top"][0][1], 3)})</td><td class="n">{d(X[k]["en"], 3)}</td></tr>' for k in name)

# labels
LB = C.get("labels", {})
def lab(g):
    s = LB[g]; return s, pc(s["good"], s["n"], 0), f'{d(100 * s["ci"][0], 0)} to {d(100 * s["ci"][1], 0)}%'
s, p, ci = lab("lid_band"); F.update(lab_band_n=s["n"], lab_band_good=s["good"], lab_band_pct=p, lab_band_ci=ci)
F["lab_n_each"] = LB["gopher_rep"]["n"] if LB else "?"
F["lab_c4_pct"] = lab("c4")[1]; F["lab_tp_pct"] = lab("tp_drop")[1]

# chain table
CH = C["chain"]; N, T = C["chain_total"]["pages"], C["chain_total"]["tokens"]
fam = [("gopher_rep", "Gopher repetition"), ("gopher_q", "Gopher quality"), ("c4", "C4 line rules (pages)"), ("fineweb", "FineWeb's rules")]
rows = []
for g, nm in fam:
    s, p, ci = lab(g)
    rows.append(f'<tr><td>{nm}</td><td class="n">{pc(CH[g]["pages"], N)}%</td><td class="n">{pc(CH[g]["tokens"], T)}%</td><td class="n">{p}% ({ci})</td></tr>')
EDK = CH["kept"]["tokens"] - CH["kept"]["tokens_after_edits"]   # lines C4 deleted from the pages all four keep (pages removed later are counted whole above)
rows.append(f'<tr><td>C4 line edits on the pages all four keep</td><td class="n">0%</td><td class="n">{pc(EDK, T)}%</td><td class="n">not read</td></tr>')
s, p, ci = lab("kept")
rows.append(f'<tr class="on"><td>kept by all four</td><td class="n">{pc(CH["kept"]["pages"], N)}% kept</td><td class="n">{pc(CH["kept"]["tokens_after_edits"], T)}% kept</td><td class="n">{pc(s["junk"], s["n"], 0)}% JUNK ({d(100 * (1 - s["ci"][1]), 0)} to {d(100 * (1 - s["ci"][0]), 0)}%)</td></tr>')
assert sum(CH[g]["tokens"] for g, _ in fam) + EDK + CH["kept"]["tokens_after_edits"] == T and sum(CH[g]["pages"] for g, _ in fam) + CH["kept"]["pages"] == N
rows.append(f'<tr><td>total (shares rounded)</td><td class="n">{c(N)} pages</td><td class="n">{c(T)} tokens</td><td></td></tr>')
F["c4_edit_kept_pct"] = pc(EDK, T)
F["chain_rows"] = "\n".join(rows)
F["gq_tok_per_page"] = c(round(CH["gopher_q"]["tokens"] / CH["gopher_q"]["pages"])); F["en_tok_per_page"] = c(round((T - CH["gopher_rep"]["tokens"]) / (N - CH["gopher_rep"]["pages"])))   # the pages Gopher quality reads (chain order)
RS = dict(CH["c4"]["reasons"]); F["c4_first_c"] = c(CH["c4"]["pages"]); F["c4_brace_c"] = c(RS["c4: curly bracket"]); F["c4_few_c"] = c(RS["c4: fewer than 5 sentences"])
F["kept_pct_pages"] = pc(CH["kept"]["pages"], N, 0); F["kept_pct_tokens"] = pc(CH["kept"]["tokens_after_edits"], T, 0)
A = C["alone"]; F["c4_alone_c"] = c(A["c4"]["pages"])
F["al_grep_pages"] = d(A["gopher_rep"]["pct_pages"], 1); F["al_grep_tok"] = d(A["gopher_rep"]["pct_tokens"], 1)
F["al_fw_tok"] = d(A["fineweb"]["pct_tokens"], 1); F["ch_fw_tok"] = pc(CH["fineweb"]["tokens"], T)
F["al_gq_pages"] = d(A["gopher_q"]["pct_pages"], 1); F["al_gq_tok"] = d(A["gopher_q"]["pct_tokens"], 1)
F["gopher_reasons"] = "; ".join(f'{k.split(": ", 1)[1]} ({c(v)})' for k, v in (CH["gopher_rep"]["reasons"][:3] + CH["gopher_q"]["reasons"][:3]))
F["tp_pct_tokens"] = d(A["tp_pages"]["pct_tokens_with_lines"], 0); F["tp_pages_c"] = c(A["tp_pages"]["pages"]); F["tp_pct_pages"] = d(A["tp_pages"]["pct_pages"], 0)
# examples of section 4
Xr, Xw, Qr, Qw = X["rep_right"], X["rep_wrong"], X["q_right"], X["q_wrong"]
F["ex_rep_right_stat"] = f'{d(100 * Xr["dup_lines"], 0)}% of its {Xr["lines"]} lines are duplicates, over the 30% limit'
F["ex_q_right_stat"] = f'of its {c(Qr["words"])} "words", {d(100 * Qr["alpha_share"], 1)}% contain a letter, under the 80% limit'
F["ex_rep_wrong_stat"] = f'{d(100 * Xw["rep5"], 1)}%'; F["ex_q_wrong_alpha"] = f'{d(100 * Qw["alpha_share"], 1)}%'
# method
M = C.get("method", {}); F["m_n"] = c(M.get("n", 0)); F["m_good"] = c(M.get("good", 0)); F["m_junk"] = c(M.get("junk", 0))
if M.get("hist"):
    hn = M["hist"]["st_nl"]; i = hn["edges"].index(0.1); g1, j1 = sum(hn["good"][i:]), sum(hn["junk"][i:])
    hp = M["hist"]["st_punct"]; ip = hp["edges"].index(0.1); g2, j2 = sum(hp["good"][:ip]), sum(hp["junk"][:ip])
    F.update(m_nl_good=c(g1), m_nl_junk=c(j1), m_nl_good_pct=pc(g1, M["good"], 0), m_nl_junk_pct=pc(j1, M["junk"], 0),
             m_nl_mid_good=c(sum(hn["good"][2:i])), m_nl_mid_junk=c(sum(hn["junk"][2:i])),
             m_p_good_pct=pc(g2, M["good"], 0), m_p_junk_pct=pc(j2, M["junk"], 0),
             m_fw_good=c(M["fw_dropped"]["good"]), m_fw_junk=c(M["fw_dropped"]["junk"]),
             m_fw_good_pct=pc(M["fw_dropped"]["good"], M["good"], 0), m_fw_junk_pct=pc(M["fw_dropped"]["junk"], M["junk"], 0))
# paper and code
S = C["c4_swap"]
F["swap_text"] = f'of {c(S["pages"])} pages reaching C4, the paper\'s numbers keep {c(S["paper_kept"])}, the code\'s {c(S["lib_kept"])} ({c(S["paper_only"])} kept only by the paper\'s, {c(S["lib_only"])} only by the code\'s, most of whose sentences sit in lines of 3 or 4 words that the paper\'s 5-word minimum deletes)'
FD = C["fw_dup"]; F["fw_dup_kept01"] = c(FD["kept_at_01"]); F["fw_dup_001"] = c(FD["dropped_at_001"])
F["dup_text"] = f'{c(FD["dropped_at_001"])} pages removed at 0.01 by this rule; {c(FD["kept_at_01"])} of them would be kept at 0.1'
F["eq065_text"] = f'{c(C["en_exactly_065"])} pages score exactly 0.65 (a float equal to the threshold), so the difference never mattered here'
F["lid_dedup_pages"] = c(C["recipes"]["lid"]["after_minhash"])
F["dup_left_pct"] = pc(C["recipes"]["all"]["pages_before_dedup"] - C["recipes"]["all"]["after_exact"], C["recipes"]["all"]["pages_before_dedup"])

# runs
RC = [("none", "no language ID, no rules", "any language"), ("lid", "language ID only", ""), ("gopher", "+ Gopher", ""),
      ("c4", "+ C4 (no terminal punctuation)", ""), ("all", "+ FineWeb's rules: all rules", ""), ("tp", "language ID + terminal punctuation alone", "")]
WHAT = {"none": "none", "lid": "English above 0.65", "gopher": "lid + both Gopher families", "c4": "gopher + C4 line rules",
        "all": "c4 + FineWeb's rules (the first pipeline without quality)", "tp": "lid + terminal punctuation"}
F["recipe_rows"] = "\n".join(f'<tr><td>{nm}</td><td>{WHAT[k]}</td><td class="n">{c(C["recipes"][k]["after_minhash"])}</td><td class="n">{d(C["recipes"][k]["tokens"] / 1e6, 1)}M</td></tr>' for k, nm, _ in RC if k in C["recipes"])
F["all_epochs"] = d(159973376 / C["recipes"]["all"]["tokens"], 2)
TESTS = [("hellaswag_acc", "HellaSwag", 0.25), ("arc_easy_acc", "ARC-Easy", 0.25), ("piqa_acc", "PIQA", 0.5), ("sciq_acc", "SciQ", 0.25)]
MEAS = [("bpb_c4_domains", "C4 bits per byte", None)] + TESTS


def seeds(k, m):
    return [r["final"][m] for r in R.values() if r["recipe"] == "l4_" + k]


def mean(v): return sum(v) / len(v)
def sd(v): return math.sqrt(sum((x - mean(v)) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else None


EP = lambda k: d(159973376 / C["recipes"][k]["tokens"], 2)
TM = [("bpb_c4_domains", "C4 bpb"), ("bpb_wikipedia", "Wikipedia bpb<br><span class=\"lr-ch\">biased contrast</span>")] + [(m, f'{t}<br><span class="lr-ch">chance {ch}</span>') for m, t, ch in TESTS]
res = ['<tr><th>Recipe</th><th class="n">Read (times)</th>' + "".join(f'<th class="n">{t}</th>' for _, t in TM) + "</tr>"]
for k, nm, _ in RC:
    cells = []
    for m, _ in TM:
        v = seeds(k, m)
        cells.append(f'<td class="n">{"pending" if not v else " / ".join(d(x, 3) for x in v)}</td>')
    res.append(f'<tr><td>{nm}</td><td class="n">{EP(k)}</td>{"".join(cells)}</tr>')
F["res_rows"] = "\n".join(res)


def verdict(a, b, m):
    va, vb = seeds(a, m), seeds(b, m)
    if len(va) < 2 or len(vb) < 2: return None
    pool = math.sqrt((sd(va) ** 2 + sd(vb) ** 2) / 2); gap = mean(vb) - mean(va)
    used = max(pool, FLOOR[m])          # the course's noise floor: never below FineWeb's three-seed spread
    better = (gap < 0) if m.startswith("bpb") else (gap > 0)
    n = abs(gap) / used
    return dict(pool=pool, used=used, gap=gap, n=n, v=("cannot tell" if n < 3 else (f"{b} better" if better else f"{a} better")))


FLOOR = dict(bpb_c4_domains=0.0114, hellaswag_acc=0.0015, arc_easy_acc=0.0041, piqa_acc=0.0033, sciq_acc=0.0053)   # common_lesson.txt, NOISE FLOOR


V = {m: verdict("lid", "all", m) for m, _, _ in MEAS}
F["sciq_sp"] = f'{V["sciq_acc"]["n"]:.1f}'; F["sciq_margin"] = str(round(100 * (V["sciq_acc"]["n"] / 3 - 1)))
vc = V["bpb_c4_domains"]
if not vc: F.update(pool_c4="pending", gap_c4="pending", gap_c4_sp="pending", verdict_c4="pending", verdict_rows="")
if vc:
    F["pool_c4"] = d(vc["pool"], 4); F["used_c4"] = d(vc["used"], 4); F["gap_c4"] = d(vc["gap"], 3); F["gap_c4_sp"] = d(vc["n"], 1)
    F["verdict_c4"] = {"cannot tell": "cannot tell", "all better": "a real difference, the rules help sparrow", "lid better": "a real difference, the rules hurt sparrow"}[vc["v"]]
    VN = {"cannot tell": "cannot tell", "all better": "all rules better", "lid better": "language ID only better"}
    F["verdict_rows"] = "\n".join(f'<tr><td>{t}</td><td class="n">{d(mean(seeds("lid", m)), 3 if m.startswith("bpb") else 4)}, {d(mean(seeds("all", m)), 3 if m.startswith("bpb") else 4)}</td><td class="n">{d(V[m]["gap"], 3 if m.startswith("bpb") else 4)}</td><td class="n">{d(V[m]["used"], 4)} ({d(FLOOR[m], 4)})</td><td class="n">{d(V[m]["n"], 1)}</td><td>{VN[V[m]["v"]]}</td></tr>' for m, t in [("bpb_c4_domains", "C4 bits per byte")] + [(m, f"{t} accuracy (chance {ch})") for m, t, ch in TESTS])
for k in ("none", "lid", "gopher", "c4", "all", "tp"):
    v = seeds(k, "bpb_c4_domains"); F[f"r_{k}_c4"] = ", ".join(d(x, 3) for x in v) if v else "pending"
    F[f"m_{k}_c4"] = d(mean(v), 3) if v else "pending"
F["r_lid_seeds"] = len(seeds("lid", "bpb_c4_domains"))
for k in ("none", "gopher", "c4", "tp", "lid", "all"):
    v = seeds(k, "bpb_wikipedia"); F[f"w_{k}"] = d(mean(v), 3) if v else "pending"
F["lid_epochs"] = EP("lid"); F["none_epochs"] = EP("none")
_w = seeds("lid", "bpb_wikipedia"); F["lid_wiki_diff"] = d(max(_w) - min(_w), 3)
F["acc_verdicts"] = ("; ".join(f'{t} {d(mean(seeds("lid", m)), 3)} against {d(mean(seeds("all", m)), 3)} (spread {d(V[m]["used"], 4)}, {d(V[m]["n"], 1)} spreads): {"cannot tell" if V[m]["v"] == "cannot tell" else ("all rules better" if V[m]["v"] == "all better" else "language ID only better")}' for m, t, ch in TESTS)) if vc else "pending"
F["verdict_short"] = (f'all rules against language ID only, the one two-seed pair: {F["gap_c4"]} bits per byte on C4, {F["gap_c4_sp"]} spreads of {F["used_c4"]}, with all rules read {F["all_epochs"]} times and language ID only {EP("lid")} times: {F["verdict_c4"]}' if vc else "the two-seed verdict is pending")
for k in ("none", "lid", "gopher", "c4", "all", "tp"):
    for m, t, _ in TESTS:
        v = seeds(k, m); F[f"a_{k}_{m.split('_acc')[0]}"] = d(mean(v), 3) if v else "pending"

F["adv_seed_note"] = "; ".join(f'{k}: ' + ", ".join(f'{t} spread {d(sd(seeds(k, m)), 4)}' for m, t, _ in MEAS if len(seeds(k, m)) > 1) for k in ("lid", "all") if len(seeds(k, "bpb_c4_domains")) > 1)
# Advanced tables
F["adv_alone_rows"] = "\n".join(f'<tr><td>{nm}</td><td class="n">{c(A[g]["pages"])}</td><td class="n">{d(A[g]["pct_pages"], 1)}%</td><td class="n">{d(A[g].get("pct_tokens_with_lines", A[g]["pct_tokens"]), 1)}%</td></tr>'
                               for g, nm in [("gopher_rep", "Gopher repetition"), ("gopher_q", "Gopher quality"), ("gopher", "both Gopher families"), ("c4", "C4 without terminal punctuation (pages, then lines)"),
                                             ("fineweb", "FineWeb's rules on the unedited text"), ("tp_pages", "terminal punctuation alone (pages emptied, then lines)"), ("c4_strict", "C4 as in the T5 paper, with terminal punctuation")])
F["adv_reason_rows"] = "\n".join(f'<tr><td>{nm}</td><td>{"; ".join(f"{k} ({c(v)})" for k, v in CH[g]["reasons"])}</td></tr>' for g, nm in fam)
GN = dict(lid_band="top guess English, score 0.65 or below (removed by the threshold)", gopher_rep="removed first by Gopher repetition", gopher_q="removed first by Gopher quality",
          c4="removed first by C4's page rules", fineweb="removed first by FineWeb's rules", kept="kept by every rule", tp_drop="emptied by terminal punctuation alone",
          method="the histogram method's set: random pages of the c4 recipe")
F["adv_label_rows"] = "\n".join(f'<tr><td>{GN[g]}{" (" + str(s["unparsed"]) + " more replies not in the asked form, left out)" if s["unparsed"] else ""}</td><td class="n">{s["n"]}</td><td class="n">{s["good"]}</td><td class="n">{s["junk"]}</td><td class="n">{pc(s["good"], s["n"], 0)}% ({d(100 * s["ci"][0], 0)} to {d(100 * s["ci"][1], 0)}%)</td></tr>' for g in GN for s in [LB[g]])
AM = [("bpb_c4_domains", "C4 bpb", 3), ("bpb_wikipedia", "Wikipedia bpb", 3), ("bpb_fineweb_edu", "FineWeb-Edu bpb", 3)] + [(m, t + " acc", 4) for m, t, _ in TESTS] + [(m.replace("_acc", "_pc"), t + " prob.", 4) for m, t, _ in TESTS]
F["adv_run_rows"] = '<tr><th>Run</th><th class="n">Read</th>' + "".join(f'<th class="n">{t}</th>' for _, t, _ in AM) + "</tr>\n" + "\n".join(
    f'<tr><td>{n}</td><td class="n">{d(r["epochs"], 2)}x</td>' + "".join(f'<td class="n">{d(r["final"][m], k)}</td>' for m, _, k in AM) + "</tr>" for n, r in sorted(R.items()))
SR = [("Gopher repetition", f'{pc(CH["gopher_rep"]["tokens"], T)}%', "gopher_rep"),
      ("Gopher quality", f'{pc(CH["gopher_q"]["tokens"], T)}%', "gopher_q"),
      ("C4 line rules (FineWeb's version)", f'{pc(CH["c4"]["tokens"], T)}% (pages) + {pc(EDK, T)}% (lines)', "c4"),
      ("FineWeb's rules", f'{pc(CH["fineweb"]["tokens"], T)}%', "fineweb")]
F["sum_out"] = (f'Outside the chain: the language threshold removes {pc(C["band"]["tokens"], C["en_top"]["tokens"], 0)}% of the tokens of the top-guess-English pages, '
                f'{LB["lid_band"]["good"]} of {LB["lid_band"]["n"]} sampled pages wrong drops; terminal punctuation alone would empty {d(A["tp_pages"]["pct_pages"], 0)}% of the English pages '
                f'({lab("tp_drop")[1]}% of those GOOD) and, with the lines it deletes, remove {d(A["tp_pages"]["pct_tokens_with_lines"], 0)}% of their tokens.')
F["sum_rows"] = "\n".join(f'<tr><td>{a}</td><td class="n">{c_}</td><td class="n">{lab(g)[1]}% GOOD</td></tr>' for a, c_, g in SR)
# hand-written prose around the numbers
R4 = json.load(open(os.path.join(H, "round4.json")))   # runs/round4.py
RG = dict(CH["gopher_rep"]["reasons"]); RQ = dict(CH["gopher_q"]["reasons"])
F["gr_dl_c"] = c(RG["gopher rep: duplicate lines"]); F["gr_t2_c"] = c(RG["gopher rep: top 2-gram"])
F["gq_al_c"] = c(RQ["gopher quality: too few words with letters"]); F["gq_50_c"] = c(RQ["gopher quality: fewer than 50 words"])
F["c4_brace_alone_c"] = c(R4["brace_alone"])
F["ex_short_en"] = f'{X["short"]["en"]:.2f}'
F["r4_mean"] = f'{R4["dup_mean"]:.4f}'; F["r4_under"] = c(R4["dup_under_001_pages"]); F["r4_read"] = c(R4["fw_read_pages"])
F["r4_tok001"] = str(R4["above_001"]["pct_tokens"]); F["r4_tok01"] = str(R4["above_01"]["pct_tokens"])
F["r4_pg001"] = c(R4["above_001"]["pages"]); F["r4_pg01"] = c(R4["above_01"]["pages"]); F["r4_bdiff"] = c(R4["boundary_differs"])
F["fam_g_step"] = f'{float(F["m_lid_c4"]) - float(F["m_gopher_c4"]):.3f}'; F["fam_c_step"] = f'{float(F["m_gopher_c4"]) - float(F["m_c4_c4"]):.3f}'; F["fam_f_step"] = f'{float(F["m_c4_c4"]) - float(F["m_all_c4"]):.3f}'
for k, v in PROSE.items():
    F[k] = v.format(**F) if isinstance(v, str) else v
json.dump(F, open(os.path.join(H, "facts.json"), "w"), indent=1, ensure_ascii=False)
SHORT = dict(none="no language ID", lid="language ID only", gopher="+ Gopher", c4="+ C4 line rules", all="+ FineWeb's: all rules", tp="terminal punct. alone")
LR = dict(examples={k: v for k, v in X.items()}, en_hist=C["en_hist"], thresholds=C["thresholds"], pages=C["pages"],
          chain=CH, chain_total=C["chain_total"], method=C.get("method"), labels=LB,
          chance={m: ch for m, _, ch in TESTS}, dcw_order=["l4_" + k for k, _, _ in RC],
          dcw_runs={"l4_" + k: dict(label=SHORT[k], color=col, seeds=[dict(seed=r["seed"], final=r["final"]) for r in sorted(R.values(), key=lambda r: r["seed"]) if r["recipe"] == "l4_" + k])
                    for (k, nm, _), col in zip(RC, ["--c4", "--c6", "--c2", "--c1", "--c5", "--mute"])})
open(os.path.join(P, "22_js_lr_data.js"), "w").write("// ---- lesson 4 data: written by src/data/make_page_data.py from src/data/*.json; do not edit by hand ----\nwindow.LR=" + json.dumps(LR, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("facts", len(F))
