"""Lesson 13: turn src/data/runs.json (written by collect.py from the runs) into data/facts.json (the @@key@@ values of the
prose) and parts/23_js_l13_data.js (window.L13, for the figures). Run by build.sh. A run not finished yet shows as
"queued" (the build then reports PENDING), so the page can be built while the GPU queue waits.
Verdict rule (the course's noise floor, lesson 2): spread = max(pooled spread of the two arms' seeds, the reference seed
spread of three whole FineWeb runs: C4 0.0114 ...); a difference counts when it is at least 3 spreads."""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
R = json.load(open(os.path.join(SRC, "data", "runs.json")))
D, RUNS = R["data"], R["runs"]
FLOOR = {"bpb_c4_domains": 0.0114, "bpb_web_heldout": 0.0114, "bpb_german_heldout": 0.0114, "bpb_wikipedia": 0.0139,
         "bpb_fineweb_edu": 0.0102, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}
CHANCE = {"hellaswag_acc": 0.25, "arc_easy_acc": 0.25, "piqa_acc": 0.5, "sciq_acc": 0.25}


def q(x, d=3):                 # exact half-up rounding, the same on every Python
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def sg(x, d=3):
    s = q(x, d); return s if s.startswith("-") else "+" + s


f = lambda n: f"{n:,}"
PEND = "PENDING(runs)"
F = {}
de_all = D["german_pages_lid"]; de_after = D["german_pages_after_exact_dedup"]
F.update(de_pages_all=f(de_all), de_dups=f(de_all - de_after), de_held=f(D["german_heldout"]["pages"]),
         de_pages=f(D["german_train"]["pages"]), de_tok=f"{D['german_train']['tokens']/1e6:.1f}M",
         de_ep=q(29982721 / D["german_train"]["tokens"], 2) + " of them, under half", de_bpt=q(D["german_train"]["bytes"] / D["german_train"]["tokens"], 2),
         wk_art=f(D["wiki_train"]["articles"]), wk_tok=f"{D['wiki_train']['tokens']/1e6:.1f}M",
         fw_rows=f(D["fineweb"]["rows"]), fw_seen=f(D["fineweb"]["seen_by_base"]),
         fw_seen_pct=f"{100*D['fineweb']['seen_by_base']/D['fineweb']['rows']:.0f}%")
assert D["german_train"]["pages"] + D["german_heldout"]["pages"] == de_after
LK = D["leak"]
F.update(de_held_before=f(LK["german"]["held"]), de_held=f(LK["german"]["kept"]), de_held_mb=q(LK["german"]["kept_bytes"] / 1e6, 1),
         de_leak=f(LK["german"]["jaccard_ge_0.5"]), de_leak75=f(LK["german"]["jaccard_ge_0.75"]), de_leak90=f(LK["german"]["jaccard_ge_0.9"]),
         fw_held_before=f(LK["web"]["held"]), fw_held=f(LK["web"]["kept"]), fw_leak=f(LK["web"]["jaccard_ge_0.5"]),
         wk_leak=f(LK["wikipedia_report_only"]["jaccard_ge_0.5"]), wk_ref=f(LK["wikipedia_report_only"]["held"]))
assert LK["german"]["held"] - LK["german"]["kept"] == LK["german"]["jaccard_ge_0.5"] and 2113085 not in LK["german"]["removed_docs"]
F["ex_de_doc"] = "2113085"
F["ex_de_text"] = ("Artefakt im Hauptteil der Seite<br>Der Text im Hauptteil der Seite k&ouml;nnte mit Artefakten versehen sein. "
                   "Diese Qualit&auml;tspr&uuml;fung warnt, wenn Artefakt-Text im Hauptteil der Seite vorhanden ist.<br>Um diese "
                   "Qualit&auml;tspr&uuml;fung zu beheben, taggen Sie den betreffenden Inhalt &hellip;")      # exact, from refs/german_heldout.parquet

have = lambda *ns: all(n in RUNS for n in ns)
fin = lambda n: RUNS[n]["evals"][-1]
base = RUNS["base"]["evals"][-1] if "base" in RUNS else None
dom = lambda n: "bpb_wikipedia" if n.startswith("wiki") else "bpb_german_heldout"
if base:
    F.update(b_c4=q(base["bpb_c4_domains"]), b_web=q(base["bpb_web_heldout"]), b_wiki=q(base["bpb_wikipedia"]), b_de=q(base["bpb_german_heldout"]))
else:
    for k in ("b_c4", "b_web", "b_wiki", "b_de"): F[k] = PEND


def forget(n, m="bpb_c4_domains"): return fin(n)[m] - base[m]
def adapt(n): return base[dom(n)] - fin(n)[dom(n)]


ARMS = {"de0": "de_r0_s0", "de1": "de_r1_s0", "de5": "de_r5_s0", "de25": "de_r25_s0", "de0b": "de_r0_s1", "de5b": "de_r5_s1",
        "wk0": "wiki_r0_s0", "wk5": "wiki_r5_s0", "nr": "de_r0_s0_norewarm", "lr6": "de_r0_s0_lr6e-4"}
for k, n in ARMS.items():
    if base and n in RUNS:
        F[k + "_c4"] = q(fin(n)["bpb_c4_domains"]); F[k + "_fc4"] = sg(forget(n)); F[k + "_fweb"] = sg(forget(n, "bpb_web_heldout"))
        F[k + "_ade"] = q(adapt(n)); F[k + "_de"] = q(fin(n)[dom(n)])
    else:
        for s in ("_c4", "_fc4", "_fweb", "_ade", "_de"): F[k + s] = PEND


# ------------------------------------------------------------------ the noise floor (lesson 2) on every comparison
# A seed spread is measured where two seeds of an arm exist (German 0%, 5% and 25%). C4 and the other English sets use
# max(that pooled seed spread, the course's whole-run floor). German has no floor in the course: its spread is the pooled German
# seed spread alone (fix list 2, D1). The unseen FineWeb rows borrow C4's floor (said on the page). Under 3 spreads: "cannot tell";
# Marginal (lead's ruling, fix list 3): a verdict is marginal when it would fall under 3 spreads with its spread at the top of the spread's
# 95% range. Measures on their own seed spread (3 pairs, 3 degrees of freedom, up to 3.7 times): marginal from 3 to 11 spreads. Measures on
# the course floor get no band: the floor is already larger than the seed spread measured here (4.2 times on C4).
PAIRS = [("de_r0_s0", "de_r0_s1"), ("de_r5_s0", "de_r5_s1"), ("de_r25_s0", "de_r25_s1")]
def seed_sd(m):
    """pooled sample spread of the seed pairs present (each pair: |a - b| / sqrt 2), None if no pair has run"""
    v = [(fin(a)[m] - fin(b)[m]) ** 2 / 2 for a, b in PAIRS if have(a, b)]
    return math.sqrt(sum(v) / len(v)) if v else None
def spr(m):
    sd = seed_sd(m)
    if m == "bpb_german_heldout": return sd if sd else FLOOR[m]
    return max(FLOOR[m], sd or 0.0)
def kk(d, m): return abs(d) / spr(m)
def vt(d, m, unit="bits per byte"):
    """a signed difference with its verdict, in words"""
    k = kk(d, m)
    own = m == "bpb_german_heldout" or (seed_sd(m) or 0) > FLOOR[m]      # the spread used is the measure's own seed spread
    return f"{sg(d)} {unit} ({k:.1f} spreads{': cannot tell' if k < 3 else (', marginal' if own and k < 11 else '')})"
def mean(arm, m, fn):
    """mean of fn over the seeds of an arm that have run (arm without the _s suffix)"""
    ns = [f"{arm}_s{i}" for i in (0, 1) if have(f"{arm}_s{i}")]; return sum(fn(n, m) for n in ns) / len(ns), len(ns)
MF = lambda r, m="bpb_c4_domains": mean(f"de_r{r}", m, lambda n, mm: forget(n, mm))[0]      # German forgetting at replay r%, mean of the seeds run
MA = lambda r: mean(f"de_r{r}", "bpb_german_heldout", lambda n, mm: adapt(n))[0]
NM = {"hellaswag_acc": "HellaSwag", "arc_easy_acc": "ARC-Easy", "piqa_acc": "PIQA", "sciq_acc": "SciQ"}
AFTER = {}
ap = os.path.join(HERE, "after_runs.json")      # sentences written by hand once the runs are in (never before them)
if os.path.exists(ap): AFTER = json.load(open(ap))
for k in ("key4", "key5", "key6"):
    F[k] = AFTER.get(k, "PENDING(after_runs)")

# ------------------------------------------------------------------ section 2: forgetting over the run
if base and have("de_r0_s0"):
    ev = RUNS["de_r0_s0"]["evals"]; c4 = [e["bpb_c4_domains"] - base["bpb_c4_domains"] for e in ev]
    F["forget_story"] = (f"C4 goes from {F['b_c4']} bits per byte at the base to {q(ev[1]['bpb_c4_domains'])} after the first 5M tokens and "
                         f"{F['de0_c4']} at the end: {vt(forget('de_r0_s0'), 'bpb_c4_domains')}. The unseen FineWeb rows: "
                         f"{vt(forget('de_r0_s0', 'bpb_web_heldout'), 'bpb_web_heldout')}. Held-out German goes from {F['b_de']} to {F['de0_de']}.")
    pk = max(range(1, len(c4)), key=lambda t: c4[t])
    if kk(c4[-1], "bpb_c4_domains") < 3:
        F["forget_fast"] = f"Measured: C4 moved {sg(c4[1])} after the first 5M tokens and {sg(c4[-1])} at the end; the end change is under 3 spreads, so the timing cannot be read."
    elif c4[1] >= c4[-1]:
        F["forget_fast"] = (f"Measured: not so. After the first 5M tokens (a sixth of the run) C4 had already moved {sg(c4[1])}, more than the {sg(c4[-1])} it ends at; "
                            f"it peaked at {sg(c4[pk])} after {pk*5}M tokens and came back down a little as the learning rate fell.")
    else:
        F["forget_fast"] = (f"Measured: after the first 5M tokens (a sixth of the run) C4 had moved {sg(c4[1])}, against {sg(c4[-1])} at the end: "
                            f"{100*c4[1]/c4[-1]:.0f}% of the end change after a sixth of the run.")
    F["curve_cap"] = ("C4: " + ", ".join(q(e["bpb_c4_domains"]) for e in ev) + ". Unseen FineWeb rows: " + ", ".join(q(e["bpb_web_heldout"]) for e in ev)
                      + ". German: " + ", ".join(q(e["bpb_german_heldout"]) for e in ev) + ".")
    acc = "; ".join(f"{NM[m]} {q(base[m])} to {q(fin('de_r0_s0')[m])} ({vt(fin('de_r0_s0')[m]-base[m], m, 'accuracy').split('(')[1][:-1]}; chance {CHANCE[m]})" for m in CHANCE)
    F["forget_check"] = (f"Measured: C4 {vt(forget('de_r0_s0'), 'bpb_c4_domains')}, unseen FineWeb rows {vt(forget('de_r0_s0', 'bpb_web_heldout'), 'bpb_web_heldout')}. "
                         f"The tests: {acc}. A test whose accuracy sits near chance has little room to fall, so a small model's tests are a coarse "
                         "measure of forgetting; the loss on held-out text is the finer one." + AFTER.get("acc_note", ""))
    sb, sa = RUNS["base"].get("samples", {}), RUNS["de_r0_s0"].get("samples", {})
    F["forget_samples"] = AFTER.get("forget_samples", "PENDING(after_runs)") if sb and sa else PEND
    F["recap2"] = (f"Continued on German alone, sparrow's C4 bits per byte moved by {vt(forget('de_r0_s0'), 'bpb_c4_domains')} over 30M tokens.")
    F["sum_early"] = (f"on German alone, C4 had moved {sg(c4[1])} after the first 5M tokens and {sg(c4[-1])} after 30M")
else:
    for k in ("forget_story", "forget_fast", "curve_cap", "forget_check", "forget_samples", "recap2", "sum_early"): F[k] = PEND
F["recap3"] = (f"Adaptation is the fall in new-domain loss, forgetting the rise in old-domain loss; one run is one point on those two axes: the German-only run "
               f"ends at ({F['de0_ade']}, {F['de0_fc4']}).") if base and have("de_r0_s0") else PEND

# ------------------------------------------------------------------ section 4: learning rate
LR = [("nr", "de_r0_s0_norewarm", "no re-warm (constant 0.0002)"), ("lr6", "de_r0_s0_lr6e-4", "peak 0.0006"), ("de0", "de_r0_s0", "peak 0.002")]
if base and have(*[n for _, n, _ in LR]):
    pts = "; ".join(f"{lab}: adaptation {F[k+'_ade']}, forgetting {F[k+'_fc4']}" for k, n, lab in LR)
    cmp = lambda a, b: (f"forgetting {vt(forget(b) - forget(a), 'bpb_c4_domains')}, adaptation "
                        f"{vt(adapt(b) - adapt(a), 'bpb_german_heldout')}")
    F["lr_story"] = (f"End points (adaptation, forgetting): " + "; ".join(f"{lab} ({F[k+'_ade']}, {F[k+'_fc4']})" for k, n, lab in LR) + f". Against no re-warm, peak 0.0006 differs by {cmp('de_r0_s0_norewarm', 'de_r0_s0_lr6e-4')}; "
                     f"peak 0.002 by {cmp('de_r0_s0_norewarm', 'de_r0_s0')}. Each is a single run; the spreads are section 2's.")
    F["lr_wrong"] = f"On sparrow, no re-warm still forgot, {kk(forget('de_r0_s0_norewarm'), 'bpb_c4_domains'):.1f} spreads from the base on C4."
    F["lr_cap"] = "End points as in the text."
    F["recap4"] = "A higher peak learned more German and forgot more English; never re-warming still forgot."
    F["sum_lr"] = "on German: " + "; ".join(f"{lab} learned {F[k+'_ade']} and forgot {F[k+'_fc4']}" for k, n, lab in LR) + "."
else:
    for k in ("lr_story", "lr_wrong", "lr_cap", "recap4", "sum_lr"): F[k] = PEND

# ------------------------------------------------------------------ section 5: replay
rm = {}
REP = [(1, "de_r1_s0"), (5, "de_r5_s0"), (25, "de_r25_s0")]
if base and have("de_r0_s0", *[n for _, n in REP]):
    f0 = forget("de_r0_s0")
    f0 = MF(0)
    for r, n in REP: rm[r] = (f0 - MF(r)) / f0 if kk(f0, "bpb_c4_domains") >= 3 else None
    fg = lambda n, m: forget(n, m); ag = lambda n, m: adapt(n)
    def part(r, n):
        (mf, sf), (m0, s0) = mean(f"de_r{r}", "bpb_c4_domains", fg), mean("de_r0", "bpb_c4_domains", fg)
        (ma, sa), (a0, _) = mean(f"de_r{r}", "bpb_german_heldout", ag), mean("de_r0", "bpb_german_heldout", ag)
        seeds = "mean of two seeds" if sf == 2 else "one seed"
        return (f"{r}% ({seeds}): forgetting {sg(mf)}, against 0%: {vt(mf - m0, 'bpb_c4_domains')}"
                + (f", {100*rm[r]:.0f}% of the forgetting removed" if rm[r] is not None and kk(mf - m0, 'bpb_c4_domains') >= 3 else "")
                + f"; adaptation {q(ma)}, against 0%: {vt(ma - a0, 'bpb_german_heldout')}")
    def vs(d, m):
        k = kk(d, m); own = m == "bpb_german_heldout" or (seed_sd(m) or 0) > FLOOR[m]
        return f"{sg(d)}<br>({k:.1f}{', cannot tell' if k < 3 else (', marginal' if own and k < 11 else '')})"
    a0 = mean('de_r0', 'bpb_german_heldout', ag)[0]
    fw0_ = MF(0, "bpb_web_heldout")
    trs = [f'<tr><td>0%<br>two seeds<br>(baseline)</td><td class="n">{sg(f0)}</td><td class="n">&ndash;</td><td class="n">{q(a0)}</td></tr>']
    for r, n in REP:
        (mf, sf) = mean(f"de_r{r}", "bpb_c4_domains", fg); ma = mean(f"de_r{r}", "bpb_german_heldout", ag)[0]
        seeds = "two seeds" if sf == 2 else "one run"
        rmw_ = (fw0_ - MF(r, "bpb_web_heldout")) / fw0_
        trs.append(f'<tr><td>{r}%<br>{seeds}</td><td class="n">{sg(mf)}<br>{vs(mf - f0, "bpb_c4_domains")}</td>'
                   f'<td class="n">{100*rm[r]:.0f}%<br>{100*rmw_:.0f}%</td><td class="n">{q(ma)}<br>{vs(ma - a0, "bpb_german_heldout")}</td></tr>')
    F["rep_story"] = (f"Every row is compared with the mean of the two 0% runs (+0.658 on C4 and 1.470 adaptation, the two seeds' mean; sections 2 to 4 quoted seed 0 alone, +0.659 and 1.476). "
                      f"Values and differences against 0% are in bits per byte, with the difference's size in spreads in brackets; \"removed\" is the share of the 0% forgetting that replay took away.</p>"
                      '<div class="tw"><table class="l13-t"><tr><th>Replay</th><th class="n">C4 forgetting<br>against 0%</th><th class="n">Removed: C4<br>unseen rows</th>'
                      '<th class="n">German adaptation<br>against 0%</th></tr>' + "".join(trs) + "</table></div><p>")
    assert abs(f0 - 0.658) < 0.0006 and abs(a0 - 1.470) < 0.0006
    mfs = ", ".join(sg(MF(r)) for r in (0, 1, 5, 25))
    F["rep_recap"] = f"C4 forgetting at 0%, 1%, 5% and 25% replay: {mfs} (means of the seeds run), so {100*rm[1]:.0f}%, {100*rm[5]:.0f}% and {100*rm[25]:.0f}% removed."
    F["sum_rep"] = (f"on sparrow's German runs, C4 forgetting at 0%, 1%, 5% and 25%: {mfs}, so {100*rm[1]:.0f}%, {100*rm[5]:.0f}% and {100*rm[25]:.0f}% removed"
                    + "; Ibrahim et al. at 405M removed 52%, 71% and 89% with 1%, 5% and 25%.")
    F["rep_wrong"] = (f"On sparrow, 1% replay (300,000 of the 30M tokens) removed {100*rm[1]:.0f}% of the forgetting on C4 (their 52%): "
                      f"{vt(MF(1) - f0, 'bpb_c4_domains')} against none, the same comparison as above.")
    fw0 = MF(0, "bpb_web_heldout")
    rmw = {r: (fw0 - MF(r, "bpb_web_heldout")) / fw0 for r, n in REP}
    F["ib_cmp"] = (f"Theirs is the loss on the old data's own distribution, at 405M, after a continued run of 67% of their base's tokens (200B after 300B); "
                   f"ours is C4 after 19% of our base's (30M after 160M). On the unseen FineWeb rows, the base's own distribution, sparrow's shares removed are "
                   f"{100*rmw[1]:.0f}%, {100*rmw[5]:.0f}% and {100*rmw[25]:.0f}%, close to its C4 values {100*rm[1]:.0f}%, {100*rm[5]:.0f}% and {100*rm[25]:.0f}%.")
else:
    for k in ("rep_story", "rep_recap", "sum_rep", "rep_wrong", "ib_cmp"): F[k] = PEND
if base and have("wiki_r0_s0", "wiki_r5_s0"):
    F["rep_wiki"] = (f"Continued on Wikipedia alone, sparrow's C4 moved {vt(forget('wiki_r0_s0'), 'bpb_c4_domains')} from the base, and the course's Wikipedia measuring set (articles from another part of the same dump, none trained on) fell by {F['wk0_ade']} bits per byte; "
                     f"with 5% replay, C4 {vt(forget('wiki_r5_s0'), 'bpb_c4_domains')} and the Wikipedia measuring set fell by {F['wk5_ade']}. 5% against 0% (one seed each): C4 {vt(forget('wiki_r5_s0') - forget('wiki_r0_s0'), 'bpb_c4_domains')}; "
                     f"the unseen FineWeb rows, the base's own distribution, {vt(forget('wiki_r5_s0', 'bpb_web_heldout') - forget('wiki_r0_s0', 'bpb_web_heldout'), 'bpb_web_heldout')}, "
                     f"where Wikipedia alone had cost {F['wk0_fweb']}. Why Wikipedia costs more on the unseen FineWeb rows ({F['wk0_fweb']}) than on C4 ({F['wk0_fc4']}) these runs do not explain.")
else:
    F["rep_wiki"] = PEND
if base and have("de_r0_s0", "de_r0_s1", "de_r5_s0", "de_r5_s1"):
    out = []
    for m, lab in (("bpb_c4_domains", "C4"), ("bpb_german_heldout", "German")):
        out.append(f"{lab}: the seeds' own spread {q(seed_sd(m), 4)}, the spread used {q(spr(m), 4)}")
    F["rep_verdict"] = "; ".join(out) + "."
    F["spread_rule"] = ("<p><b>How a difference is judged.</b> Two runs differ by chance too, so every difference in this lesson is given in <b>spreads</b>, "
        "the course's noise yardstick from lesson 2, and under 3 spreads we <b>cannot tell</b>. On German and on the three tests judged by their own spread between "
        "repeated runs with different <b>data seeds</b> (the number that fixes every random draw of pages), a result from 3 to 11 spreads is <b>marginal</b>; the aside says why.</p>")
    F["marg_detail"] = ("Which spread each measure uses. C4 and the unseen FineWeb rows use the course floor, "
        f"{q(FLOOR['bpb_c4_domains'], 4)} bits per byte (the spread of three whole training runs of sparrow; the unseen rows borrow C4's floor because they are English web text like C4 and their own spread between data seeds, {q(seed_sd('bpb_web_heldout'), 4)}, is close to C4's, {q(seed_sd('bpb_c4_domains'), 4)}). "
        f"German has no floor in the course, so it uses its own spread between repeated runs, {q(spr('bpb_german_heldout'), 4)} bits per byte: three settings were each run with two data seeds "
        "(named in section 5); each pair's spread is the difference of its two results divided by &radic;2 (a difference of two runs has &radic;2 times one run's spread), "
        "and the three are pooled as the square root of the mean of their squares. The four tests use the larger of their floor and their own spread from those pairs. "
        "Why marginal from 3 to 11: a spread measured on three pairs is a rough estimate; the usual 95% range for the true spread, from the chi-square distribution "
        "that such estimates follow, is about 0.6 to 3.7 times the estimate, and at 3.7 times the spread a result of 11 spreads falls to 3. That applies to German, ARC-Easy, PIQA and SciQ, "
        "which use their own spread here. The measures judged on the course floor (C4, the unseen FineWeb rows, HellaSwag) get no band: the floor, from three whole runs, is already "
        f"larger than the spread between data seeds measured here ({q(FLOOR['bpb_c4_domains'], 4)} against {q(seed_sd('bpb_c4_domains'), 4)} on C4, "
        f"{FLOOR['bpb_c4_domains']/seed_sd('bpb_c4_domains'):.1f} times), because the floor's whole runs differ in their starting weights and in the order of all 160M tokens, while the continued runs share one base and differ only in which pages are drawn for 30M tokens; so the floor already holds a margin.")
else:
    F["rep_verdict"] = PEND; F["marg_detail"] = PEND; F["spread_rule"] = PEND
byr = {}
for n in RUNS:
    if RUNS[n].get("replay", 0) > 0 and "replay_share_by_tenth" in RUNS[n]:
        byr.setdefault(RUNS[n]["replay"], []).extend(RUNS[n]["replay_share_by_tenth"])
F["rep_check"] = ("the share of old tokens in each tenth of a run's stream was " + ", ".join(
    f"{100*min(v):.1f} to {100*max(v):.1f}% at r = {100*r:.0f}%" for r, v in sorted(byr.items()))
    + ", so the old pages are spread through the run, not bunched" if byr else PEND)
F["gap_wk"] = sg(base["bpb_wikipedia"] - base["bpb_web_heldout"]) if base else PEND
F["gap_de"] = sg(base["bpb_german_heldout"] - base["bpb_web_heldout"]) if base else PEND
F["seed_c4"] = q(seed_sd("bpb_c4_domains"), 4) if base and seed_sd("bpb_c4_domains") is not None else PEND
F["seed_de"] = q(seed_sd("bpb_german_heldout"), 4) if base and seed_sd("bpb_german_heldout") is not None else PEND

# ------------------------------------------------------------------ section 6 and 7
if base and have("de_r0_s0", "wiki_r0_s0"):
    F["shift_story"] = (f"Over the same 30M tokens with no replay, C4 moved {vt(forget('wiki_r0_s0'), 'bpb_c4_domains')} on Wikipedia and "
                        f"{vt(forget('de_r0_s0'), 'bpb_c4_domains')} on German; German against Wikipedia: {vt(forget('de_r0_s0') - forget('wiki_r0_s0'), 'bpb_c4_domains')}.")
    F["shift_recap"] = f"On sparrow, with no replay, German moved C4 by {F['de0_fc4']} and Wikipedia by {F['wk0_fc4']}, at the same budget."
else:
    F["shift_story"] = PEND; F["shift_recap"] = PEND
if base and have("de_r0_s0", "de_r1_s0", "de_r5_s0", "de_r25_s0"):
    pts = [(100, 0), (99, 1), (95, 5), (75, 25)]
    tol = 0.05
    within = [d for d, r in pts if MF(r) <= tol]
    F["cmr_story"] = ("Our four German runs are domain shares of 100%, 99%, 95% and 75%, with C4 forgetting of "
                      + ", ".join(sg(MF(r)) for _, r in pts) + f" bits per byte (means of the seeds run). Our reading uses the tolerance only, our simplification: {tol} bits per byte on C4 ({tol/spr('bpb_c4_domains'):.1f} spreads; the aside compares it with Gu et al.'s). "
                      + (f"The largest of these shares within it is {max(within)}%" if within else "None of the four is within it, so sparrow's critical share for German at 30M tokens lies below 75%")
                      + ". Four points are too few to fit the CMR law itself; Gu et al. fit it on many short runs.")
else:
    F["cmr_story"] = PEND

# ------------------------------------------------------------------ written after the runs (2026-12-31): each claim asserted on the numbers
if base and len(RUNS) >= 12:
    fo = {n: forget(n) for n in RUNS if n != "base"}; ad = {n: adapt(n) for n in RUNS if n != "base"}
    # section 4: a lower peak forgot less and learned less, every step clear of 3 spreads
    lr = ["de_r0_s0_norewarm", "de_r0_s0_lr6e-4", "de_r0_s0"]
    assert all(fo[a] < fo[b] and ad[a] < ad[b] and kk(fo[b] - fo[a], "bpb_c4_domains") >= 3 and kk(ad[b] - ad[a], "bpb_german_heldout") >= 3 for a, b in zip(lr, lr[1:]))
    F["key4"] = "On sparrow, each lower peak forgot less English and learned less German: the peak moves a run along the trade, it does not escape it."
    nr = [e["bpb_c4_domains"] - base["bpb_c4_domains"] for e in RUNS["de_r0_s0_norewarm"]["evals"]]
    rw = [e["bpb_c4_domains"] - base["bpb_c4_domains"] for e in RUNS["de_r0_s0"]["evals"]]
    assert all(x < y for x, y in zip(nr, nr[1:])) and rw[1] > rw[-1]
    F["lr_story"] += (f" The paths differ too (figure): re-warmed to 0.002, C4 jumped {sg(rw[1])} in the first 5M tokens and eased back to {sg(rw[-1])} as the rate fell; "
                      f"never re-warmed, it crept up at every evaluation, from {sg(nr[1])} to {sg(nr[-1])}.")
    # section 5: 5% removed most of the forgetting at no German cost the runs can see; compare with no re-warm
    m5 = mean("de_r5", "bpb_german_heldout", lambda n, m: adapt(n))[0] - mean("de_r0", "bpb_german_heldout", lambda n, m: adapt(n))[0]
    assert kk(m5, "bpb_german_heldout") < 3 and kk(fo["de_r5_s0"] - fo["de_r0_s0"], "bpb_c4_domains") >= 3
    assert ad["de_r5_s0"] > ad["de_r0_s0_norewarm"] and kk(ad["de_r5_s0"] - ad["de_r0_s0_norewarm"], "bpb_german_heldout") >= 3
    F["key5"] = (f"On sparrow, 5% of old data removed {100*rm[5]:.0f}% of the forgetting with no cost in German that two seeds can see; "
                 f"25% removed {100*rm[25]:.0f}%.")
    F["lr_why"] = (f"<b>So why re-warm at all?</b> Because the re-warmed run's forgetting can be bought back more cheaply than its learning: re-warmed to 0.002 with 5% old FineWeb rows mixed "
                   f"back in (section 5; mean of two seeds), sparrow forgot about as much as with no re-warm ({sg(MF(5))} against {F['nr_fc4']}) and learned {q(MA(5) - ad['de_r0_s0_norewarm'])} bits per byte more German "
                   f"({q(MA(5))} against {F['nr_ade']}, {kk(MA(5) - ad['de_r0_s0_norewarm'], 'bpb_german_heldout'):.1f} spreads).")
    F["rep_story"] += "As section 4 showed, 5% at the full peak forgot about as much as no re-warm but learned clearly more German."
    # section 6: the strong shift forgot several times more than the mild one at the same budget
    ratio = fo["de_r0_s0"] / fo["wiki_r0_s0"]; assert ratio > 3
    rweb = forget("de_r0_s0", "bpb_web_heldout") / forget("wiki_r0_s0", "bpb_web_heldout"); assert rweb > 3
    F["key6"] = (f"The farther the new text from the old, the more a run forgets: for the same tokens, German cost sparrow {ratio:.1f} times what Wikipedia did on C4, "
                 f"and {rweb:.1f} times on the unseen FineWeb rows.")
    wrm = (forget("wiki_r0_s0") - forget("wiki_r5_s0")) / forget("wiki_r0_s0")
    wrw = (forget("wiki_r0_s0", "bpb_web_heldout") - forget("wiki_r5_s0", "bpb_web_heldout")) / forget("wiki_r0_s0", "bpb_web_heldout")
    F["shift_own"] = (f"Published runs suggest that a new language needs a larger replay share than a new kind of English. Sparrow's own runs cannot confirm it: with only one replay share tried on Wikipedia, "
                      f"5% removed about {100*wrm:.0f}% of Wikipedia's small C4 forgetting (a difference we cannot tell from noise; {100*wrw:.0f}% on the unseen FineWeb rows) against {100*rm[5]:.0f}% of German's much larger one, "
                      "and a share removed says nothing about which share each shift needs. What sparrow does show is that the stronger shift forgets more.")
    kept = fo["de_r0_s0_norewarm"] / fo["de_r0_s0"]; assert kept < 0.5
    F["lr_share"] = (f"<p>Their run without re-warming forgot 76% as much as the re-warmed run ((3.22 - 2.17) / (3.56 - 2.17)); sparrow's only {100*kept:.0f}% as much ({F['nr_fc4']} of {F['de0_fc4']}), "
                     "so most of sparrow's forgetting came with the re-warm. The two settings differ in three ways, and these runs cannot say which matters:</p>"
                     "<ul><li><b>size</b>: 405M weights against sparrow's 60M;</li>"
                     "<li><b>length</b>: their 200B continued tokens are 67% of their base's 300B, our 30M are 19% of 160M;</li>"
                     "<li><b>peak</b>: each re-warmed to its own base's peak, theirs 0.0003, ours 0.002.</li></ul>")
    sq = [fin(n)["sciq_acc"] - base["sciq_acc"] for n in RUNS if n.startswith("de_")]; assert min(sq) > 0
    n3 = sum(kk(x, "sciq_acc") >= 3 for x in sq)
    F["forget_check"] += (f" One oddity: SciQ rose in all {len(sq)} German runs (by {sg(min(sq))} to {sg(max(sq))}), by 3 spreads or more in {n3}; these runs do not explain it. "
                          "A guess, not measured: in most SciQ items the answer is in the passage given with the question, and a model with weaker English habits may lean more on copying from it. "
                          "Either way it is one more reason not to read forgetting off a small model's test scores.")
    F["forget_samples"] = ("The base stays in English. After 30M tokens of German, all three tries slide into German, one at once and the others within a sentence "
                           "or two.")

F.setdefault("lr_share", "<p>PENDING(runs)</p>"); F.setdefault("lr_why", PEND)
# ------------------------------------------------------------------ summary table rows, timing
rows = []
for lab, n in [("no re-warm (constant 0.0002), no replay, one run", "de_r0_s0_norewarm"), ("peak 0.0006, no replay, one run", "de_r0_s0_lr6e-4")]:
    rows.append(f'<tr><td>{lab}</td><td class="n">{sg(forget(n))}</td><td class="n">{q(adapt(n))}</td></tr>' if base and n in RUNS else
                f'<tr><td>{lab}</td><td class="n">queued</td><td class="n">queued</td></tr>')
for r in (0, 1, 5, 25):
    ns = mean(f"de_r{r}", "bpb_c4_domains", lambda n, m: 0)[1] if base and have(f"de_r{r}_s0") else 0
    lab = f"peak 0.002, {r}% replay" if r else "peak 0.002, no replay"
    lab += ", mean of two seeds" if ns == 2 else ", one run"
    rows.append(f'<tr><td>{lab}</td><td class="n">{sg(MF(r))}</td><td class="n">{q(MA(r))}</td></tr>' if ns else
                f'<tr><td>{lab}</td><td class="n">queued</td><td class="n">queued</td></tr>')
F["sum_rows"] = "\n".join(rows)
secs = [RUNS[n]["seconds"] for n in RUNS if n != "base" and "seconds" in RUNS[n]]
F["a0_time"] = (f"Each run took {min(secs)} to {max(secs)} s on one NVIDIA GeForce RTX 5090, evaluations and samples included." if secs else "")
F["read_min"] = "25 min, plus 11 in closed asides; Advanced and the other tabs: about 32 min"   # measured 2026-12-31 at 230 words a minute

pend = [k for k, v in F.items() if "PENDING(" in v]
json.dump(F, open(os.path.join(SRC, "data", "facts.json"), "w"), indent=1, ensure_ascii=False)
L = {"floor": FLOOR, "chance": CHANCE, "runs": {n: {k: RUNS[n][k] for k in ("evals", "samples", "replay", "variant", "domain", "seed") if k in RUNS[n]} for n in RUNS},
     "rm": {str(k): v for k, v in rm.items()}, "spr_c4": spr("bpb_c4_domains") if base else None}
with open(os.path.join(SRC, "parts", "23_js_l13_data.js"), "w") as fh:
    fh.write("// written by src/lesson/make_l13.py from src/data/runs.json; do not edit by hand\nwindow.L13=" + json.dumps(L, separators=(",", ":")) + ";\n")
print("facts", len(F), "pending", len(pend))
