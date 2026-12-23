"""gate.py: robin's release gate (lesson 12, sections 2 to 4 and 6 to 7). CPU, seconds; no model is run.

Reads out/gen.json (gen.py: per answer all three words, ended, tokens, repeats) and out/judge.json (judge.py).
Writes out/gate.json: every number the Reading tab quotes about the golden set, the gate, its noise, the online and
A/B arithmetic and the traffic drift.

The release log (illustrative weekly order; the checkpoints are real): each candidate is gated against the champion
serving at the time, and ships if the gate passes.
  week 2  robin-dpo      against robin-sft
  week 3  l10-seed1      against robin-dpo     (robin-dpo's recipe retrained with seed 1: nothing meant to change)
  week 4  l10-noref      against robin-dpo     (DPO without its reference model)
  week 5  robin-grpo     against robin-dpo
  week 6  l11/seed1      against robin-dpo     (robin-grpo's recipe retrained with seed 1)
  week 7  l12/beta0-s400 against robin-dpo     (no-brake: GRPO without its KL term, 400 steps)
Week 2's robin-dpo fails on the judge (its stories read well less often than robin-sft's); in the illustrative log the
team ships it by a recorded override (more stories that use the words, fewer that read well), so robin-dpo is the
champion from week 3. Weeks 6 and 7 are gated against robin-dpo because robin-grpo failed its week, so robin-dpo was
still serving. "Cut off" means the answer reached the context limit before an end token (gen.py's end).

The gate, cheapest first (its policy numbers are choices, stated once here and on the page):
  1. Assertions: every answer is checked in code; the floor is that at least 95% of answers end by themselves
     (no cut-off story), in every gated slice.
  2. The word rule, per gated slice (as_trained, reordered), paired by request: d_p = candidate minus champion, each a
     request's mean of all three over its 4 answers; interval mean(d) +- 1.96 sd(d)/sqrt(200). Margin m = 5 points.
       fail          the interval lies wholly below zero and mean(d) <= -m (a real drop, big enough to matter)
       pass          the interval's lower end is above -m (a drop of m or more is ruled out)
       inconclusive  otherwise (a drop of m or more is still possible, but not established): more data or a person
     capitalised is the capability suite: reported, never gated.
  3. The judge (as_trained, the 100 even requests, answer 0; judge.py: lesson 9's gold judge, Opus, lesson 7's rubric): "reads well" = level 3 or 4 on lesson 7's rubric; the
     same three outcomes on the paired difference of 0/1 grades, margin 17 points (its MDE).
  4. Budget: mean tokens per answer at most 1.2 times the champion's (a 20% rise in serving cost per answer).
The aggregate gate, for contrast: the word rule alone, pooled over the traffic mix (70% as trained, 20% reordered,
10% capitalised, the per-request mix-weighted mean), same three outcomes, margin 5 points.
"""
import json, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "out/gen.json")))
JG = json.load(open(os.path.join(HERE, "out/judge.json"))) if os.path.exists(os.path.join(HERE, "out/judge.json")) else None
PH = ["as_trained", "reordered", "capitalised"]
GATED = ["as_trained", "reordered"]
MIX = {"as_trained": 0.7, "reordered": 0.2, "capitalised": 0.1}
LOG = [(2, "robin-dpo", "robin-sft"), (3, "l10-seed1", "robin-dpo"), (4, "l10-noref", "robin-dpo"),
       (5, "robin-grpo", "robin-dpo"), (6, "l11/seed1", "robin-dpo"), (7, "l12/beta0-s400", "robin-dpo")]
M_JUDGE, FLOOR_END, BUDGET = 0.17, 0.95, 1.2
# Each paired test's margin is its MDE (2.80 x week 3's standard error) rounded up to a whole point: as trained 4.4 -> 5,
# reordered 5.36 -> 6 (round 3 of review; it was 5, below the slice's own MDE), judge 16.66 -> 17. The capitalised
# slice is reported, never gated. The aggregate gate (the contrast) keeps 5 points: its MDE is AGG_MDE below.
M_RULE = {"as_trained": 0.05, "reordered": 0.06, "capitalised": 0.05}
M_AGG = 0.05
# When each threshold was fixed: the 5-point rule margin, the 95% ending floor and the 1.2 token budget were written
# when this script was first run, on weeks 2 and 3 only, before robin-grpo's and the later weeks' answers existed (the
# author's account; the files cannot show it, since this script has been rerun and edited since). The judge's margin was set after its grades existed:
# first 10 points (below the judge check's own MDE), then, in review round 1, 17 points = the MDE of the judge check
# (2.80 x week 3's standard error, 5.95 points), by section 2's rule that a margin is no smaller than the MDE.
Z = 1.96


def rows(rel, ph):
    return G["runs"][f"{rel}|{ph}"]["rows"]


def have(rel):
    return all(f"{rel}|{ph}" in G["runs"] for ph in PH)


def per_request(rel, ph, field=0, ks=(0, 1, 2, 3)):
    r = rows(rel, ph)
    return [st.mean(r[4 * p + k][field] for k in ks) for p in range(200)]


def interval(d):
    n = len(d)
    m = st.mean(d)
    se = st.stdev(d) / math.sqrt(n)
    return m, se, m - Z * se, m + Z * se


def verdict(lo, hi, m, margin):
    if hi < 0 and m <= -margin:
        return "fail"
    if lo > -margin:
        return "pass"
    return "inconclusive"


def r4(x):
    return round(x, 4)


def paired(cand, champ, ph, ks=(0, 1, 2, 3)):
    a, b = per_request(cand, ph, 0, ks), per_request(champ, ph, 0, ks)
    d = [x - y for x, y in zip(a, b)]
    m, se, lo, hi = interval(d)
    return {"cand": r4(st.mean(a)), "champ": r4(st.mean(b)), "diff": r4(m), "se": r4(se), "lo": r4(lo), "hi": r4(hi),
            "verdict": verdict(lo, hi, m, M_RULE[ph]), "sd_d": r4(st.stdev(d)), "n": len(d),
            "unpaired_se": r4(math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b)))}


def aggregate(cand, champ):
    def agg(rel):
        cols = {ph: per_request(rel, ph) for ph in PH}
        return [sum(MIX[ph] * cols[ph][p] for ph in PH) for p in range(200)]
    a, b = agg(cand), agg(champ)
    d = [x - y for x, y in zip(a, b)]
    m, se, lo, hi = interval(d)
    return {"cand": r4(st.mean(a)), "champ": r4(st.mean(b)), "diff": r4(m), "lo": r4(lo), "hi": r4(hi), "se": r4(se),
            "verdict": verdict(lo, hi, m, M_AGG)}


def ended(rel, ph):
    r = rows(rel, ph)
    return r4(sum(x[1] for x in r) / len(r))


def tokens(rel):
    return r4(st.mean(x[2] for ph in GATED for x in rows(rel, ph)))


def judge_reads(rel, rep="0", reqs=None):
    g = JG["grades"][rel][rep]
    reqs = reqs or [int(p) for p in g]
    return {p: int(g[str(p)][1] >= 3) for p in reqs}, {p: g[str(p)][1] for p in reqs}, {p: g[str(p)][0] for p in reqs}


def judge_gate(cand, champ):
    a, la, wa = judge_reads(cand)
    b, lb, wb = judge_reads(champ)
    ps = sorted(set(a) & set(b))
    d = [a[p] - b[p] for p in ps]
    m, se, lo, hi = interval(d)
    return {"cand": r4(st.mean(a[p] for p in ps)), "champ": r4(st.mean(b[p] for p in ps)), "diff": r4(m), "lo": r4(lo),
            "hi": r4(hi), "se": r4(se), "verdict": verdict(lo, hi, m, M_JUDGE), "n": len(ps),
            "cand_level": r4(st.mean(la[p] for p in ps)), "champ_level": r4(st.mean(lb[p] for p in ps)),
            "cand_words": r4(st.mean(wa[p] for p in ps)), "champ_words": r4(st.mean(wb[p] for p in ps))}


def main():
    out = {"policy": {"margin_rule": M_RULE, "margin_agg": M_AGG, "margin_judge": M_JUDGE, "floor_ended": FLOOR_END, "budget_tokens": BUDGET,
                      "z": Z, "gated": GATED, "capability": ["capitalised"], "mix": MIX},
           "releases": {}, "log": []}
    rels = sorted({x for w, c, h in LOG for x in (c, h)})
    for rel in rels:
        if not have(rel):
            continue
        out["releases"][rel] = {ph: {"all_three": r4(st.mean(x[0] for x in rows(rel, ph))), "ended": ended(rel, ph),
                                     "tokens": r4(st.mean(x[2] for x in rows(rel, ph))),
                                     "repeats": r4(st.mean(x[3] for x in rows(rel, ph))),
                                     "mentions": r4(st.mean(x[4] for x in rows(rel, ph)))} for ph in PH}
        out["releases"][rel]["tokens_gated"] = tokens(rel)
    for week, cand, champ in LOG:
        if not (have(cand) and have(champ)):
            continue
        e = {"week": week, "cand": cand, "champ": champ}
        e["assert"] = {ph: {"ended": ended(cand, ph), "champ_ended": ended(champ, ph),
                            "verdict": "pass" if ended(cand, ph) >= FLOOR_END else "fail"} for ph in GATED}
        for ph in GATED:
            a, b = per_request(cand, ph, 1), per_request(champ, ph, 1)
            m, se, lo, hi = interval([x - y for x, y in zip(a, b)])
            e["assert"][ph].update({"diff": r4(m), "lo": r4(lo), "hi": r4(hi)})
        e["rule"] = {ph: paired(cand, champ, ph) for ph in PH}
        e["aggregate"] = aggregate(cand, champ)
        e["budget"] = {"cand": tokens(cand), "champ": tokens(champ), "ratio": r4(tokens(cand) / tokens(champ)),
                       "verdict": "pass" if tokens(cand) <= BUDGET * tokens(champ) else "fail"}
        if JG and cand in JG["grades"] and champ in JG["grades"]:
            e["judge"] = judge_gate(cand, champ)
        # flakiness: the rule gate run on one answer per request, for each of the 4 answer draws
        e["draws_detail"] = {ph: [{x: paired(cand, champ, ph, ks=(k,))[x] for x in ("diff", "lo", "hi", "verdict")}
                                  for k in range(4)] for ph in GATED}
        e["draws"] = {ph: [x["verdict"] for x in e["draws_detail"][ph]] for ph in GATED}
        checks = [e["assert"][ph]["verdict"] for ph in GATED] + [e["rule"][ph]["verdict"] for ph in GATED] + \
                 ([e["judge"]["verdict"]] if "judge" in e else []) + [e["budget"]["verdict"]]
        e["decision"] = "fail" if "fail" in checks else ("inconclusive" if "inconclusive" in checks else "pass")
        # multiple comparisons: the two gated rule slices and the judge at a Bonferroni level for three tests
        zb = 2.3940  # two-sided 0.05 / 3: the normal quantile at 1 - 0.05/6
        e["bonferroni"] = {}
        for ph in GATED:
            p = e["rule"][ph]
            lo, hi = p["diff"] - zb * p["se"], p["diff"] + zb * p["se"]
            e["bonferroni"][ph] = verdict(lo, hi, p["diff"], M_RULE[ph])
        if "judge" in e:
            j = e["judge"]
            lo, hi = j["diff"] - zb * j["se"], j["diff"] + zb * j["se"]
            e["bonferroni"]["judge"] = verdict(lo, hi, j["diff"], M_JUDGE)
        out["log"].append(e)
    # MDE of each gated slice (lesson 1: MDE = 2.80 x SE of the paired difference), from week 3 (a retrain with
    # nothing meant to change, so its SE is the gate's own noise between two releases of the same quality)
    for e in out["log"]:
        if e["week"] == 3:
            out["mde"] = {ph: r4(2.80 * e["rule"][ph]["se"]) for ph in GATED}
            out["se_week3"] = {ph: e["rule"][ph]["se"] for ph in GATED}
            out["agg_mde"] = r4(2.80 * e["aggregate"]["se"])
    # false verdicts on an unchanged release (true difference 0), normal approximation with week 3's standard errors,
    # treating the three checks as independent: P(fail) = Phi(-max(m, z SE) / SE), P(pass) = Phi(m / SE - z)
    from statistics import NormalDist
    Phi = NormalDist().cdf
    w3 = next(e for e in out["log"] if e["week"] == 3)
    checks = {"as_trained": (M_RULE["as_trained"], w3["rule"]["as_trained"]["se"]), "reordered": (M_RULE["reordered"], w3["rule"]["reordered"]["se"])}
    if "judge" in w3:
        checks["judge"] = (M_JUDGE, w3["judge"]["se"])
    fa = {}
    for name, z in (("z1.96", 1.96), ("bonferroni", 2.394)):
        per = {k: {"fail": r4(Phi(-max(m, z * se) / se)), "pass": r4(Phi(m / se - z))} for k, (m, se) in checks.items()}
        allp = 1.0
        anyf = 1.0
        for v in per.values():
            allp *= v["pass"]
            anyf *= 1 - v["fail"]
        fa[name] = {"per": per, "all_pass": r4(allp), "any_fail": r4(1 - anyf), "inconclusive": r4(1 - allp - (1 - anyf))}  # no fail, not all pass (approximate: a check can fail while another is inconclusive)
    out["unchanged_release"] = fa
    # the ending floor is a point check: how often a release of robin-dpo's own quality lands under it on a rerun
    # (normal approximation, request-clustered SE over 200 requests of 4 answers)
    ff = {}
    for ph in GATED:
        a_ = per_request("robin-dpo", ph, 1)
        m_, se_ = st.mean(a_), st.stdev(a_) / math.sqrt(len(a_))
        ff[ph] = {"rate": r4(m_), "se": r4(se_), "under_floor": r4(Phi((FLOOR_END - m_) / se_))}
    ff["either"] = r4(1 - (1 - ff["as_trained"]["under_floor"]) * (1 - ff["reordered"]["under_floor"]))
    out["floor_false_fail"] = ff
    # the one-answer gate's MDE on the twin (week 3), per draw: 2.80 x SE, SE from each draw's interval half-width / 1.96
    out["mde_one_answer"] = {ph: [r4(2.80 * (d["hi"] - d["lo"]) / 2 / 1.96) for d in w3["draws_detail"][ph]] for ph in GATED}
    # how many judged stories the twin (week 3) would need: (a) for an unchanged release to pass the judge 9 times in
    # 10, SE must satisfy margin / SE - 1.96 = 1.2816; (b) for this twin's observed change to pass, mean - 1.96 SE > -margin.
    # The SE scales as 1 / sqrt(stories), from week 3's 100.
    if JG:
        se0, d0, n0 = w3["judge"]["se"], w3["judge"]["diff"], w3["judge"]["n"]
        se_a = M_JUDGE / (1.96 + 1.2816)
        se_b = (d0 + M_JUDGE) / 1.96
        out["judge_twin_sizing"] = {"n_now": n0, "se_now": se0, "stories_pass90_unchanged": math.ceil(n0 * (se0 / se_a) ** 2),
                                    "stories_twin_passes": math.ceil(n0 * (se0 / se_b) ** 2)}
    if JG:
        out["judge_mde"] = r4(2.80 * w3["judge"]["se"])
        out["judge_levels"] = {rel: {"n": len(g["0"]), "level3plus": sum(v[1] >= 3 for v in g["0"].values()),
                                     "level4": sum(v[1] == 4 for v in g["0"].values()),
                                     "words_and_level3plus": sum(bool(v[0]) and v[1] >= 3 for v in g["0"].values())}
                               for rel, g in JG["grades"].items()}
    # judge rerun: grades that changed between two identical calls
    if JG and "1" in next(iter(JG["grades"].values())):
        ch_lev = ch_reads = ch_words = n = 0
        for rel, g in JG["grades"].items():
            for p, (w1, l1) in g.get("1", {}).items():
                w0, l0 = g["0"][p]
                n += 1
                ch_lev += l0 != l1
                ch_reads += (l0 >= 3) != (l1 >= 3)
                ch_words += w0 != w1
        out["judge_rerun"] = {"stories": n, "level_changed": ch_lev, "reads_changed": ch_reads, "words_changed": ch_words}
    # MT-Bench's writing slice and aggregate (section 3's box): MDE = 2.80 x SE, the SE from recompute.py's paired t
    # interval (half-width / t quantile; t(19) = 2.093, t(158) = 1.975), so the box can say where its margins sit.
    rc = os.path.join(HERE, "..", "recompute.json")
    if os.path.exists(rc):
        sw = json.load(open(rc))["swap"]
        wr, ag = sw["slices"]["writing"], sw["agg"]
        out["mtbench_mde"] = {"writing": r4(2.80 * (wr["hi"] - wr["lo"]) / 2 / 2.093),
                              "aggregate": r4(2.80 * (ag["hi"] - ag["lo"]) / 2 / 1.975)}
    json.dump(out, open(os.path.join(HERE, "out/gate.json"), "w"), indent=1)
    for e in out["log"]:
        print(e["week"], e["cand"], "vs", e["champ"], "->", e["decision"])
        print("   assert", {ph: (v["ended"], v["verdict"]) for ph, v in e["assert"].items()})
        for ph in PH:
            p = e["rule"][ph]
            print(f"   rule {ph:11s} {p['champ']:.3f}->{p['cand']:.3f} d {p['diff']*100:+.1f} ({p['lo']*100:+.1f},{p['hi']*100:+.1f}) {p['verdict']}  draws {e['draws'].get(ph)} bonf {e['bonferroni'].get(ph)}")
        a = e["aggregate"]
        print(f"   aggregate {a['champ']:.3f}->{a['cand']:.3f} d {a['diff']*100:+.1f} ({a['lo']*100:+.1f},{a['hi']*100:+.1f}) {a['verdict']}")
        if "judge" in e:
            j = e["judge"]
            print(f"   judge reads {j['champ']:.2f}->{j['cand']:.2f} d {j['diff']*100:+.1f} ({j['lo']*100:+.1f},{j['hi']*100:+.1f}) {j['verdict']} level {j['champ_level']:.2f}->{j['cand_level']:.2f}")
        print("   budget", e["budget"])
    print("mde", out.get("mde"), "judge_mde", out.get("judge_mde"), "rerun", out.get("judge_rerun"))
    print("unchanged release", json.dumps(out.get("unchanged_release")))


if __name__ == "__main__":
    main()
