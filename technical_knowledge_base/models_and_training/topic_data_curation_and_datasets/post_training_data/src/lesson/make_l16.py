"""Lesson 16's prose numbers and figure data, from the lesson's outputs and runs.
Reads lesson/out/l16_task.json, l16_row.json, l16_gate.json, l16_dolci.json and the runs' result.json under
$L16/runs (copied into lesson/out/l16_runs.json so the page builds without them). Writes data/facts_l16.json (every
@@key@@ of the new prose) and parts/40_js_l16_data.js (window.L16). A run that has not finished leaves its facts as
PENDING(key), which the build reports.  usage: make_l16.py"""
import json, os, math, re, html
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); SRC = os.path.join(HERE, "..")
L16 = os.path.expanduser(os.environ.get("L16", "~/kb_data/data/l16"))
J = lambda f: json.load(open(os.path.join(OUT, f)))
f0 = lambda x: f"{x:,.0f}"
pc = lambda x, d=1: f"{100 * x:.{d}f}%"
E = html.escape
F = {}
_gs = open(os.path.join(HERE, 'l16_gate.py')).read(); _gn = {'re': re}  # the gate's own words() and rouge_l(), without its numpy import
exec(_gs[_gs.index('def words'):_gs.index('def gate')], _gn); _gw, _grl = _gn['words'], _gn['rouge_l']
F["para_score"] = f"{_grl(_gw('What is a verb?'), _gw('Define the word verb.')):.2f}"  # a paraphrase the gate admits
task, row, gate, dol = J("l16_task.json"), J("l16_row.json"), J("l16_gate.json"), J("l16_dolci.json")

# ---------------------------------------------------------------- section 1 to 4
F.update(rows=f0(task["rows"]), bad_rows=f0(task["bad_rows"]), nd_distinct=f0(task["distinct"]["neardup30"]),
         nd_rows=f0(task["rows"] - task["distinct"]["neardup30"]), test_n=f0(task["test"]), nocarry=pc(task["test_no_carry_share"]),
         toy_tokens=str(row["toy"]["tokens"]), toy_graded=str(row["toy"]["graded"]), dolly_tokens=str(row["dolly"]["tokens"]),
         dolly_graded=str(row["dolly"]["graded"]), arm_graded_pct=pc(row["arm_graded"] / row["arm_tokens"]),
         dolly_n=f0(row["dolly_n"]), dolly_ctx=f0(row["dolly_with_context"]))
g = gate["dolly"]; n = g["n"]
F.update(gate2k=f0(g["printed_gate_first2000_rejected"]), dolly_over=f0(g["rows_with_neighbour_ge_07"]),
         dolly_over_pct=pc(g["rows_with_neighbour_ge_07"] / n), dolly_rej=f0(g["rejected_file_order"]),
         dolly_rej_pct=pc(g["rejected_file_order"] / n), dolly_rej_strict=f0(g["rejected_file_order_strict"]),
         dolly_exact=f0(g["pairs_exact_same_words"]), dolly_rej_code=f0(g["rejected_file_order_released_code"]),
         dolly_pairs07=f0(g["pairs_exactly_07"]), dolly_pairs07_over=f0(g["pairs_exactly_07_float_over"]),
         dolly_above=f0(g["rows_with_neighbour_over_07"]), dolly_above_pct=pc(g["rows_with_neighbour_over_07"] / n))
t = gate["toy"]
F.update(nd_share=pc(t["neardup_share_ge_07"]), nd_pairs=f0(t["neardup_pairs"]), nd_min=f"{t['neardup_min']:.2f}",
         rnd_share=pc(t["random_share_ge_07"], 2))
# ---------------------------------------------------------------- section 6
F.update(dolci_rows=f0(dol["source_rows"]), dolci_removed=f0(dol["v2_rows"]), dolci_pct=pc(dol["v2_share"]),
         dolci_tok_pct=pc(dol["tokens_dropped"] / dol["tokens_source"]))
trs = "".join(f'<tr><td>{E(x["group"])}</td><td class="n">{f0(x["rows"])}</td><td class="n">{pc(x["rows"] / dol["source_rows"], 2)}</td></tr>' for x in dol["groups"])
F["dolci_table"] = (f'<tr><th>Reason (each row under the first group, in this table\'s order, that one of its labels falls in)</th><th class="n">Rows removed</th><th class="n">Share of the set</th></tr>{trs}'
                    f'<tr><td><b>all removed rows</b></td><td class="n"><b>{f0(dol["v2_rows"])}</b></td><td class="n"><b>{pc(dol["v2_share"], 2)}</b></td></tr>')
F["dolci_multi"] = f0(dol["multi_reason"])

# ---------------------------------------------------------------- runs
ARMS = [("correct", "all correct"), ("wrong20", "20% wrong answers"), ("shuffled20", "20% shuffled steps"), ("neardup30", "30% near repeats")]
runs = {}
rdir = os.path.join(L16, "runs")
for name in ["base"] + [f"{a}_s{s}" for a, _ in ARMS for s in (0, 1, 2)]:
    p = os.path.join(rdir, name, "result.json")
    if os.path.exists(p):
        r = json.load(open(p))
        runs[name] = dict(final=r["final"], sampled=r.get("sampled", {}),
                          bench=r.get("bench", {}), evals=[{k: v for k, v in e.items() if k not in ("per_item", "p_answer_items")} for e in r["evals"]],
                          demo=r.get("demo", []), samples=r.get("samples", [])[:3], sampled_samples=r.get("sampled_samples", [])[:3],
                          steps=r.get("steps"), seconds=r.get("seconds"), losses=r.get("losses", []))
if runs:
    json.dump(runs, open(os.path.join(OUT, "l16_runs.json"), "w"), indent=0)
elif os.path.exists(os.path.join(OUT, "l16_runs.json")):
    runs = J("l16_runs.json")
PEND = lambda k: f"PENDING({k})"
have = lambda *ns: all(x in runs for x in ns)
STEPS = json.load(open(os.path.join(OUT, "l16_steps.json")))["steps"] if os.path.exists(os.path.join(OUT, "l16_steps.json")) else None
F["steps"] = str(STEPS) if STEPS else PEND("steps"); F["train_rows"] = f0(STEPS * 64) if STEPS else PEND("train_rows")
F["bad_read"] = f0(round(STEPS * 64 * task["bad_rows"] / task["rows"], -2)) if STEPS else PEND("bad_read")


def ms(vals):                       # mean and sample sd (n-1) of a list
    m = sum(vals) / len(vals); sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) if len(vals) > 1 else None
    return m, sd


def pooled(a, b):                   # pooled spread of two arms, each with its own seeds (as lesson 2 defines it)
    ss = sum((v - sum(x) / len(x)) ** 2 for x in (a, b) for v in x); dof = len(a) + len(b) - 2
    return math.sqrt(ss / dof) if dof > 0 else None


def seeds(arm, get):
    return [get(runs[f"{arm}_s{s}"]) for s in (0, 1, 2) if f"{arm}_s{s}" in runs]


EXACT = lambda r: r["final"]["exact"]; SAMP = lambda r: r["sampled"]["exact"]; C4 = lambda r: r["bench"]["bpb_c4_domains"]
PANS = lambda r: r["final"]["p_answer"]


def item_se(arm, key):
    """Standard error of one run's score from its test items: binomial for exact match (1,000 problems), the items' sd /
    sqrt(n) for the right digits' probability (300 problems); the larger of the two sets' values."""
    out = 0.0
    for name in (f"correct_s0", f"{arm}_s0"):
        r = runs[name]
        if key == "pans":
            xs = r["final"]["p_answer_items"]; m = sum(xs) / len(xs); out = max(out, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)))
        else:
            p = (r["final"] if key == "exact" else r["sampled"])["exact"]; n_ = len((r["final"] if key == "exact" else r["sampled"])["per_item"])
            out = max(out, math.sqrt(p * (1 - p) / n_))
    return out


CHI2_LO = {2: 0.0506, 3: 0.2158, 4: 0.4844, 5: 0.8312, 6: 1.2373}   # 2.5% quantile of chi-square, by degrees of freedom


def verdict(arm, get, floor=None, key=None, ref="correct"):
    """The rule written before the runs (lesson_plan.md): spread = max(pooled spread of the two sets' seeds, the item-level
    standard error (key), the course floor (C4)); 3 spreads or more tells, otherwise "cannot tell". Course rule for few
    seeds: a gap that is 3 spreads but under 3 at the top of the pooled spread's 95% range (df = seeds - 2) is "marginal"."""
    a, b = seeds(ref, get), seeds(arm, get)
    if len(a) < 2 or not b: return None
    pl = pooled(a, b) if len(b) > 1 else ms(a)[1]; df = len(a) + len(b) - 2
    other = max(item_se(arm, key) if key and ref == "correct" else 0.0, floor or 0.0)
    if key and ref != "correct": other = max(other, item_se_pair(ref, arm, key))
    sp = max(pl, other); sp_hi = max(pl * math.sqrt(df / CHI2_LO[df]), other)
    gap = sum(b) / len(b) - sum(a) / len(a); n = abs(gap) / sp if sp else float("inf"); n_hi = abs(gap) / sp_hi if sp_hi else float("inf")
    kind = "tells" if n_hi >= 3 else ("marginal" if n >= 3 else "cannot tell")
    return dict(gap=gap, spread=sp, n=n, n_hi=n_hi, kind=kind, tell=kind == "tells")


def item_se_pair(a_arm, b_arm, key):
    """item_se for two named arms (seed 0 of each)."""
    out = 0.0
    for name in (f"{a_arm}_s0", f"{b_arm}_s0"):
        r = runs[name]
        if key == "pans":
            xs = r["final"]["p_answer_items"]; m = sum(xs) / len(xs); out = max(out, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)))
        else:
            src = r["final"] if key == "exact" else r["sampled"]; p = src["exact"]; out = max(out, math.sqrt(p * (1 - p) / len(src["per_item"])))
    return out


done = have("base", *[f"{a}_s{s}" for a, _ in ARMS for s in (0, 1, 2)])
if done:
    base = runs["base"]; V = {}
    for arm, lab in ARMS[1:]:
        V[arm] = dict(exact=verdict(arm, EXACT, key="exact"), sampled=verdict(arm, SAMP, key="sampled"), c4=verdict(arm, C4, 0.0114), pans=verdict(arm, PANS, key="pans"))
    COLS = [("sampled", SAMP, "Sampled, T = 1"), ("pans", PANS, "Right digits' probability"), ("exact", EXACT, "Greedy")]
    num = lambda k, x: f"{x:.4f}" if k == "c4" else f"{100 * x:.1f}"
    def cell(arm, k, get):
        xs = seeds(arm, get); m = sum(xs) / len(xs)
        seedtxt = ", ".join((f"{x:.3f}" if k == "c4" else f"{100 * x:.2f}" if k == "pans" else f"{100 * x:.1f}") for x in xs)
        out = f'<b>{num(k, m)}</b><span class="l16-sd">seeds {seedtxt}</span>'
        if arm != "correct":
            v = V[arm][k]; gap = f"{v['gap']:+.4f}" if k == "c4" else f"{100 * v['gap']:+.2f}" if k == "pans" else f"{100 * v['gap']:+.1f}"
            out += f'<span class="l16-vd{" t" if v["tell"] else ""}">gap {gap}, {v["n"]:.1f} spreads: {"tells&dagger;" if v["kind"] == "marginal" else v["kind"]}</span>'
        return f'<td class="n">{out}</td>'
    rows_html = [f'<tr><td>before SFT</td><td class="n">{num("sampled", base["sampled"]["exact"])}</td><td class="n">{"&lt;0.01" if base["final"]["p_answer"] < 1e-4 else num("pans", base["final"]["p_answer"])}</td>'
                 f'<td class="n">{num("exact", base["final"]["exact"])}</td></tr>']
    for arm, lab in ARMS:
        rows_html.append(f'<tr class="{"on" if arm == "correct" else ""}"><td>{lab}</td>' + "".join(cell(arm, k, g_) for k, g_, _ in COLS) + "</tr>")
    F["exp_table"] = ('<div class="tw"><table class="l16-t l16-exp"><tr><th>Set</th>' + "".join(f'<th class="n">{h}</th>' for _, _, h in COLS) + '</tr>' + "".join(rows_html) +
                      f'<tr><td>adding without carrying</td><td class="n">{num("sampled", task["test_no_carry_share"])}</td><td class="n">not a model</td><td class="n">{num("exact", task["test_no_carry_share"])}</td></tr></table></div>'
                      '<p class="small mute">Last row: the share of test problems that need no carry, what a model that never carries would get. &dagger;: tells, but would not if three seeds have underestimated the spread (the closed box).</p>')
    F["_V"] = V
else:
    for k in ("exp_table",):
        F[k] = f'<p class="l16-pend">{PEND(k)}: the runs are queued on card 1.</p>'
for k in ("exp_read", "exp_slogan", "exp_wrongidea", "exp_pans", "exp_curve", "exp_recap", "exp_cap", "sum_exp",
          "fmt_sentence", "demo_after", "demo_cap", "demo_base_lily", "gpu_correct_range", "gpu_jump", "bad_read", "worked_cell", "sd_pans", "sd_samp", "sd_greedy", "c_greedy_mean", "band_factor", "c_greedy_seeds", "para_score", "samp_cols3", "samp_cols5", "cpu_s0_300", "gpu_s0_300", "nd_seen", "exp_more"):
    F.setdefault(k, PEND(k))
if have("base"):
    out = runs["base"]["demo"][0]["output"]
    first = out.strip().split("\n")[0]; reps = out.count(first)
    F["demo_base_lily"] = (f'it writes "{E(first)}" {reps} times over, as a list, in the first 60 tokens, where the output was cut, with no end token (the token that marks where a reply stops): words that fit, '
                           'with none of the shape of a reply.')
# ---------------------------------------------------------------- prose read from the runs (written 2026-12-31 after reading them; numbers computed here)
if done:
    mean = lambda arm, get: sum(seeds(arm, get)) / len(seeds(arm, get))
    P0 = lambda x: pc(x, 0); P1 = lambda x: pc(x, 1)
    c_sa, w_sa, s_sa, n_sa = (mean(a_, SAMP) for a_ in ("correct", "wrong20", "shuffled20", "neardup30"))
    c_pa, w_pa, s_pa, n_pa = (mean(a_, PANS) for a_ in ("correct", "wrong20", "shuffled20", "neardup30"))
    c_gr, w_gr, s_gr, n_gr = (mean(a_, EXACT) for a_ in ("correct", "wrong20", "shuffled20", "neardup30"))
    c_c4 = mean("correct", C4); b_c4 = runs["base"]["bench"]["bpb_c4_domains"]
    vw, vs, vn = V["wrong20"], V["shuffled20"], V["neardup30"]
    tl = lambda v: "tells" if v["tell"] else "cannot tell"
    cur = runs["correct_s0"]["evals"]
    fmt_first = next(e for e in cur if e["format_ok"] >= 0.99)
    sd_pts = lambda get: 100 * ms(seeds("correct", get))[1]
    F.update(sd_pans=f"{sd_pts(PANS):.1f}", sd_samp=f"{sd_pts(SAMP):.1f}", sd_greedy=f"{sd_pts(EXACT):.1f}", c_greedy_mean=P1(c_gr), c_greedy_seeds=", ".join(f"{100 * x:.1f}" for x in seeds("correct", EXACT)),
             band_factor=f"{math.sqrt(4 / CHI2_LO[4]):.2f}")
    calx = {(x["steps"], x["seed"]): x for x in json.load(open(os.path.join(OUT, "l16_calib.json")))["runs"]}
    F["cpu_s0_300"] = P1(calx[(int(F["steps"]), 0)]["greedy"]); F["gpu_s0_300"] = P1(cur[-1]["exact_first300"])
    seen = json.load(open(os.path.join(OUT, "l16_seen.json")))
    nd_seen = [v_["distinct"] for v_ in seen["neardup30"]["seen"].values()]; F["nd_seen"] = f"{f0(min(nd_seen))} to {f0(max(nd_seen))}"
    all_c4 = [r_["bench"]["bpb_c4_domains"] for k_, r_ in runs.items() if k_ != "base"]
    sft_gap = sum(all_c4) / len(all_c4) - b_c4
    ws = {k_: verdict("shuffled20", g_, key=k_, ref="wrong20") for k_, g_ in (("sampled", SAMP), ("pans", PANS), ("exact", EXACT))}
    F["demo_after"] = "asked about cats, it answers with a sum, column by column, the only kind of answer it was trained to give: training on answers changes the form of what a model writes."
    cg = seeds("correct", EXACT); F["gpu_correct_range"] = f"{P1(min(cg))} to {P1(max(cg))} on 1,000 problems (three seeds)"
    F["demo_cap"] = "It answers every question as a sum."
    F["fmt_sentence"] = (f"after {fmt_first['step']} training steps of 64 rows each, {P1(fmt_first['format_ok'])} of sparrow's answers already have the right shape (step lines such as \"5 + 9 = 14, write 4, carry 1.\", then \"Answer:\" and digits), "
                         f"but {P0(fmt_first['exact_first300'])} have the right sum; the sum comes right only near the end, {P1(cur[-1]['exact_first300'])} after the run's {cur[-1]['step']} steps "
                         f"(seed 0, first 300 test problems; section 7 averages three seeds on all 1,000). The form comes long before the skill.")
    _g = json.load(open(os.path.join(OUT, "l16_gpucal.json")))["runs"]
    samp_at = {k: sum(x["sampled"] for x in _g if x["steps"] == k) / 2 for k in (175, 215)}
    F["exp_read"] = (f"<b>Shuffled steps did the most harm</b>: sampled exact match fell from {P1(c_sa)} to {P1(s_sa)}, and the right digits' probability from {P1(c_pa)} to {P1(s_pa)}. Greedy fell too ({P1(c_gr)} to {P1(s_gr)}, &dagger;; one reading: the closed box below). "
                                          "Same direction as Li et al.; one task, one small model.")
    F["exp_more"] = (f"<b>Against Li et al.</b>, labs still remove wrong rows (section 6) and check answers with programs ({{lesson 17|n:4475c17b0d0d815786d8eea09eedb5cf}}). <b>Wrong answers, greedy</b>: +0.5 points, 0.2 spreads: no measurable change. <b>Why greedy fell on shuffled steps</b>, one reading, not shown by these runs: shuffled rows contradict the carry procedure, so the skill is learned more slowly (A4's curves). <b>Section 3's {P1(cur[-1]['exact_first300'])}</b> is seed 0, greedy, on the first 300 test problems; on all 1,000, {100 * seeds('correct', EXACT)[0]:.0f}%. <b>Shuffled steps, sampled</b>: {P1(s_sa)} is below the {F['nocarry']} that a model that never carries would get; why it falls that low, these runs do not show. <b>Shuffled steps, greedy</b>: {P1(s_gr)}, {vs['exact']['n']:.1f} spreads, but {vs['exact']['n_hi']:.1f} at the top of the spread's likely range: marginal. <b>Why \"cannot tell\" is not \"no effect\"</b>: sampled accuracy is far from its ceiling (all-correct set: about {P0(samp_at[175])} at 175 steps, {P0(c_sa)} at {F['steps']}, {P0(samp_at[215])} at 215, the GPU check above) and noisy across seeds, so a 10-point drop can hide in the spread; greedy near its ceiling limits gains, not losses. <b>C4</b> (general text): SFT itself cost general text, lesson 13's forgetting, and no set differed from another; the 12 trained runs average {sum(all_c4) / len(all_c4):.4f} bits per byte ({min(all_c4):.4f} to {max(all_c4):.4f}) against {b_c4:.4f} for the one model before SFT (each run: Advanced, A4): {sft_gap / 0.0114:.1f} times the course's floor of 0.0114, which tells. "
                     f"<b>Wrong answers against shuffled steps, directly</b>: sampled {ws['sampled']['kind']} ({ws['sampled']['n']:.1f} spreads), greedy {ws['exact']['kind']} ({ws['exact']['n']:.1f}), "
                     f"the right digits' probability {ws['pans']['kind']} ({ws['pans']['n']:.1f}). Shuffling changes every step token of a row where a wrong answer changes one digit, "
                     "and in column addition the order of the steps carries the carry, so \"structure\" here is partly content too. "
                     f"<b>Near repeats</b>: that set's runs read about {F['nd_seen']} different problems in their {F['train_rows']} rows, against {F['train_rows']} for the other sets, "
                     "so repetition is mixed with seeing fewer problems; its \"cannot tell\" cannot separate the two.")
    F["exp_slogan"] = "A wrong final answer moves the model's probabilities; scrambled steps cut the skill most (at 195 steps; longer training not tested)."
    _w = vw["pans"]
    _sa = [100 * x for x in seeds("correct", PANS)]; _sb = [100 * x for x in seeds("wrong20", PANS)]
    F["worked_cell"] = (f"wrong answers, right digits' probability: {P1(c_pa)} to {P1(w_pa)} is {100 * abs(_w['gap']):.1f} points. "
                        f"The two sets' seeds (in the table) have standard deviations {ms(_sa)[1]:.2f} and {ms(_sb)[1]:.2f}; "
                        f"pooled, the spread is &radic;(({ms(_sa)[1]:.2f}&sup2; + {ms(_sb)[1]:.2f}&sup2;) / 2) = {100 * _w['spread']:.2f}; "
                        f"{100 * abs(_w['gap']):.1f} / {100 * _w['spread']:.2f} = {_w['n']:.1f} spreads: tells.")
    F["exp_wrongidea"] = (f"It is half right: greedy hides the wrong share, while the right digits' probability and sampled answers each lost about a fifth of their value "
                          f"({100 * (c_pa - w_pa) / c_pa:.0f}% and {100 * (c_sa - w_sa) / c_sa:.0f}%, the second too noisy to tell), matching the 20% wrong share.")
    F["exp_pans"] = (f"{P1(c_pa)} for the all-correct set, {P1(w_pa)} for the 20% wrong-answer set (seed means). "
                     "Close to the share of rows whose final digits were right: the model learned the rows' frequencies.")
    F["exp_curve"] = (f"On the all-correct set (seed 0) the share with the right shape was {P1(cur[0]['format_ok'])} at the first check, step {cur[0]['step']}, "
                      f"while greedy exact match on the first 300 problems went {', '.join(P0(e['exact_first300']) for e in cur)} at steps {', '.join(str(e['step']) for e in cur)}.")
    _T = [json.loads(l) for l in open(os.path.expanduser("~/kb_data/data/l16/sft/test.jsonl"))]   # sampled accuracy by sum length, all-correct set, mean of 3 seeds
    _cols = [max(len(str(t["a"])), len(str(t["b"]))) for t in _T]
    for _c in (3, 5):
        _ix = [i for i, x in enumerate(_cols) if x == _c]
        F[f"samp_cols{_c}"] = f"{100 * sum(sum(runs[f'correct_s{k}']['sampled']['per_item'][i] for i in _ix) / len(_ix) for k in range(3)) / 3:.0f}%"
    F["exp_recap"] = (f"On sums, a wrong final digit cost probability ({P0(c_pa)} to {P0(w_pa)}) but not greedy accuracy; shuffled steps cost both (greedy: &dagger;), though here step order also carries the carry; near repeats: cannot tell.")
    F["exp_cap"] = (f"After {F['steps']} steps of SFT, on held-out sums: exact match on 1,000 (sampled, greedy) and the right digits' probability on 300. Bars: the mean of three seeds; dots: each seed. "
                    "Shuffled steps lower every measure; wrong answers lower the right digits' probability (sampled points the same way but cannot tell; greedy does not move).")
    F["sum_exp"] = (f"on sparrow at 195 steps, 20% shuffled steps cut the skill most (sampled {P0(c_sa)} to {P0(s_sa)}); 20% wrong answers made no measurable change to greedy but moved probability "
                    f"to wrong digits ({P0(c_pa)} to {P0(w_pa)}); near repeats: cannot tell.")
    gcal = json.load(open(os.path.join(OUT, "l16_gpucal.json")))["runs"]; by = {}
    for x in gcal: by.setdefault(x["steps"], []).append(x["greedy"])
    by[int(F["steps"])] = [runs[f"correct_s{k}"]["final"]["exact"] for k in (0, 1)]
    sb = {}
    for x in gcal: sb.setdefault(x["steps"], []).append(x["sampled"])
    sb[int(F["steps"])] = [runs[f"correct_s{k}"]["sampled"]["exact"] for k in (0, 1)]
    F["gpu_jump"] = ("A GPU check after the main runs (the all-correct set, seeds 0 and 1, greedy on 1,000 problems) found no jump there: "
                     + ", ".join(f"{' and '.join(P0(v_) for v_ in by[k_])} at {k_} steps" for k_ in sorted(by))
                     + "; sampled exact match, at temperature 1, is far lower and still climbing: "
                     + ", ".join(f"{' and '.join(P0(v_) for v_ in sb[k_])} at {k_} steps" for k_ in sorted(sb))
                     + f". On the GPU, {F['steps']} steps sits on the upper shoulder of greedy's smooth rise, near the ceiling, with seeds about 5 points apart; the main results are unchanged.")
# the prose read from the runs (written by hand after reading them; see l16_prose.json)
pp = os.path.join(OUT, "l16_prose.json")
if os.path.exists(pp) and done:
    F.update(json.load(open(pp)))


# ---------------------------------------------------------------- Advanced A4 tables
F["a4_reasons"] = '<tr><th>Card label</th><th class="n">Rows carrying it</th></tr>' + "".join(
    f'<tr><td><code>{E(k)}</code></td><td class="n">{f0(v)}</td></tr>' for k, v in sorted(dol["per_reason"].items(), key=lambda kv: -kv[1]))
F["a4_sources"] = '<tr><th>Source inside Dolci-Think-SFT</th><th class="n">Rows removed</th></tr>' + "".join(
    f'<tr><td>{E(k)}</td><td class="n">{f0(v)}</td></tr>' for k, v in dol["by_source"].items())
F["a4_gate_mid"] = "".join(f'<li>"{E(x["a"])}" and "{E(x["b"])}": {x["f"]:.2f}</li>' for x in g["examples_mid"])
F["nd_mean"] = f"{t['neardup_mean']:.2f}"; F["rnd_mean"] = f"{t['random_mean']:.2f}"; F["rnd_max"] = f"{t['random_max']:.2f}"
if runs:
    names = [n_ for n_ in ["base"] + [f"{a}_s{s_}" for a, _ in ARMS for s_ in (0, 1, 2)] if n_ in runs]
    hd = '<tr><th>Run</th><th class="n">C4</th><th class="n">Wikipedia</th><th class="n">FineWeb-Edu</th><th class="n">HellaSwag</th><th class="n">ARC-Easy</th><th class="n">PIQA</th><th class="n">SciQ</th></tr>'
    F["a4_bench"] = hd + "".join(f'<tr><td>{n_}</td>' + "".join(f'<td class="n">{runs[n_]["bench"].get(k, float("nan")):.4f}</td>' for k in
        ("bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc")) + "</tr>" for n_ in names if runs[n_]["bench"])
    tr = [n_ for n_ in names if n_ != "base"]
    steps_ = sorted({e["step"] for n_ in tr for e in runs[n_]["evals"][:-1]})
    F["a4_curves"] = ('<tr><th>Run</th>' + "".join(f'<th class="n">step {st} ({f0(st * 64)} rows)</th>' for st in steps_) + '</tr>' +
        "".join(f'<tr><td>{n_}</td>' + "".join(f'<td class="n">{pc(e["exact"], 0)} ({pc(e["format_ok"], 0)})</td>' for e in runs[n_]["evals"][:-1]) + '</tr>' for n_ in tr))
    F["a4_samples"] = "".join(f'<p class="small"><b>{n_}</b>, sampled at temperature 1:</p><pre class="l16-json">{E(x["prompt"] + x["output"])}</pre>'
                              for n_ in ("wrong20_s0", "shuffled20_s0") if n_ in runs for x in runs[n_]["sampled_samples"][:1])
    F["a4_secs"] = ", ".join(f"{n_} {runs[n_]['seconds']} s" for n_ in names)
else:
    for k in ("a4_bench", "a4_curves", "a4_samples", "a4_secs"): F[k] = PEND(k)

cal = json.load(open(os.path.join(OUT, "l16_calib.json")))["runs"]
F["calib_line"] = "; ".join(f"{x['steps']} steps{'' if x['seed'] == 0 else ' (seed 1)'} {pc(x['greedy'], 0)}" for x in cal)

# ---------------------------------------------------------------- reading time (set by hand from the audit, html_utils/audit_pages)
F["read_min"] = json.load(open(os.path.join(OUT, "l16_time.json")))["header"] if os.path.exists(os.path.join(OUT, "l16_time.json")) else "PENDING(read_min)"

# ---------------------------------------------------------------- figure data
V = F.pop("_V", None)
data = dict(toy=dict(pieces=row["toy"]["pieces"], mask=row["toy"]["mask"], messages=row["toy"]["messages"]),
            dolly_cat=row["dolly_cat"], gate=g["rejected_first2000"], gate_hi=g["examples_high"][2:3],
            dolci=[dict(g=x["group"], n=x["rows"]) for x in dol["groups"]], dolci_total=dol["v2_rows"], dolci_rows=dol["source_rows"],
            runs={k: dict(final={a_: b_ for a_, b_ in v["final"].items() if a_ not in ("per_item", "p_answer_items")}, sampled={a_: b_ for a_, b_ in v["sampled"].items() if a_ != "per_item"}, c4=v["bench"].get("bpb_c4_domains"), evals=[{k_: e[k_] for k_ in ("step", "exact_first300", "format_ok") if k_ in e} for e in v["evals"]], demo=v["demo"]) for k, v in runs.items()},
            nocarry=task["test_no_carry_share"], arms=ARMS)
open(os.path.join(SRC, "parts", "40_js_l16_data.js"), "w").write("// written by src/lesson/make_l16.py: lesson 16's figure data\nwindow.L16=" + json.dumps(data, ensure_ascii=False) + ";\n")
json.dump(F, open(os.path.join(SRC, "data", "facts_l16.json"), "w"), ensure_ascii=False, indent=0)
print(len(F), "facts;", sum("PENDING(" in str(v) for v in F.values()), "pending")
