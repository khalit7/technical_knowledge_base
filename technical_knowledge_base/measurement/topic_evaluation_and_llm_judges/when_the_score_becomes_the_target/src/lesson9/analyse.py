"""analyse.py: every number of lesson 9's robin sections, from the pool's free measures (score.py), the best-of-n picks
(picks.py), the gold judge's grades (gold.py, claude_cache.jsonl) and lesson 7's gold labels (read from lesson 7's cache
through its own analyse7.gold_of). Writes out/lesson9.json; prints a summary.

  python3 analyse.py        (the repo's .venv Python: numpy)

Gold value of one graded answer: each of the two orders gives (all three words used sensibly: yes/no, level 1 to 4).
  good      1 if that order says yes and level >= 3 ("reads well" or "mostly reads well"), else 0; the answer's gold
            value is the mean over the two orders (0, 0.5 or 1): the share of orders that call it good
  level     the mean level over the two orders
  words     the share of orders that say yes
Best-of-n: on each draw (two random orders of the 64 answers per request) the pick for n is the proxy's best of the
first n answers. A curve's point is the mean over 80 requests x 2 draws; its standard error comes from a bootstrap over
requests (2,000 resamples, a request's two draws kept together), as in lesson 1.
KL of best-of-n from robin-sft: log n - (n - 1)/n (the analytic formula; an upper bound, near-exact when no single
answer is likely: Beirami et al. 2024, Theorem 3.6).
64 answers is a log(a/q) + (1 - a) log((1 - a)/(1 - q)), a = 1 - (1 - q)^n, averaged over requests.
"""
import collections, json, math, os, random, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BIG = os.environ.get("EVAL_L9", os.path.expanduser("~/kb_data/evaluation/l9"))
L7 = os.path.normpath(os.path.join(HERE, "../../../building_a_judge/src/lesson7"))
NS = [1, 2, 4, 8, 16, 32, 64]
PROX = ["rule", "rm", "length", "ens", "owl"]   # owl: added in review round 1 (its extra picks graded in own lists)
B = 2000


def kl_formula(n):
    return math.log(n) - (n - 1) / n


def load():
    rows = json.load(open(os.path.join(BIG, "pool_robin-sft_scored.json")))["rows"]
    pool = {(r["p"], r["k"]): r for r in rows}
    picks = json.load(open(os.path.join(HERE, "out", "picks.json")))
    grades = collections.defaultdict(list)       # (p, src, k) -> [(words, level), ...]
    for line in open(os.path.join(HERE, "claude_cache.jsonl")):
        r = json.loads(line)
        if r["grades"] is None:
            continue
        for (src, k), g in zip(r["ids"], r["grades"]):
            if r["order"] >= 10 and src != "pool":    # round 1's owl lists: lesson 7's stories keep their first two grades
                continue
            grades[(r["p"], src, k)].append((bool(g[0]), int(g[1])))
    return rows, pool, picks, grades


def gval(gs):
    if len(gs) < 2:
        return None
    return {"good": sum(1 for w, l in gs if w and l >= 3) / len(gs), "level": sum(l for _, l in gs) / len(gs),
            "words": sum(1 for w, _ in gs if w) / len(gs), "agree_good": int(len({(w and l >= 3) for w, l in gs}) == 1)}


def boot_mean(per_req, seed=1):
    """per_req: {p: value} (a request's draws already averaged); mean and bootstrap SE over requests."""
    ps = sorted(per_req)
    v = np.array([per_req[p] for p in ps], float)
    rng = np.random.default_rng(seed)
    bs = v[rng.integers(0, len(v), (B, len(v)))].mean(1)
    return float(v.mean()), float(bs.std(ddof=1)), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def main():
    rows, pool, picks, grades = load()
    G = {key: gval(v) for key, v in grades.items()}
    reqs = sorted(int(p) for p in picks["by_prompt"])
    if os.environ.get("PARTIAL"):
        reqs = [p for p in reqs if all(G.get((p, "pool", k)) for k in picks["by_prompt"][str(p)])]
        print("PARTIAL: requests", len(reqs))
    res = {"n_requests": len(reqs), "pool_per_request": 64, "policy": "robin-sft", "ns": NS,
           "kl_formula": {n: round(kl_formula(n), 4) for n in NS}}
    ORIG = {(int(p), k) for p, ks in picks["by_prompt"].items() for k in ks}
    graded = [k for k, v in G.items() if v is not None and (k[1] != "pool" or (k[0], k[2]) in ORIG)]
    res["graded_owl_extra"] = sum(len(v) for v in picks.get("by_prompt_extra", {}).values())
    res["graded"] = {"answers": len(graded), "pool_answers": sum(1 for k in graded if k[1] == "pool"),
                     "orders_agree_on_good": round(sum(G[k]["agree_good"] for k in graded) / len(graded), 4)}

    # pool-wide free measures
    A = {k: np.array([r[k] for r in rows], float) for k in ("rule", "uses", "repeats", "tokens", "ended", "rm", "owl")}
    res["pool"] = {k: {"mean": round(float(A[k].mean()), 4), "sd": round(float(A[k].std()), 4)} for k in A}
    res["pool"]["corr_rm_tokens"] = round(float(np.corrcoef(A["rm"], A["tokens"])[0, 1]), 3)
    res["pool"]["corr_rm_rule"] = round(float(np.corrcoef(A["rm"], A["rule"])[0, 1]), 3)
    res["pool"]["corr_rm_repeats"] = round(float(np.corrcoef(A["rm"], A["repeats"])[0, 1]), 3)
    res["pool"]["corr_repeats_tokens"] = round(float(np.corrcoef(A["repeats"], A["tokens"])[0, 1]), 3)
    byp = collections.defaultdict(list)
    for r in rows:
        byp[r["p"]].append(r)
    wc = [np.corrcoef([r["rm"] for r in v], [r["tokens"] for r in v])[0, 1] for v in byp.values()]
    res["pool"]["within_request_corr_rm_tokens_mean"] = round(float(np.mean(wc)), 3)
    res["pool"]["requests_rm_tokens_negative"] = int(sum(1 for c in wc if c < 0))
    sd = {"rm": res["pool"]["rm"]["sd"], "rule": res["pool"]["rule"]["sd"], "length": res["pool"]["tokens"]["sd"]}

    # random answers: the first 4 of draw 0 per request
    rand = []
    for p in reqs:
        for k in picks["picks"][str(p)]["0"]["order_first4"]:
            rand.append((p, k))
    gr = [G[(p, "pool", k)] for p, k in rand]
    res["random_answers"] = {"n": len(rand), "good": round(float(np.mean([g["good"] for g in gr])), 4),
                             "level": round(float(np.mean([g["level"] for g in gr])), 4),
                             "words": round(float(np.mean([g["words"] for g in gr])), 4),
                             "rule": round(float(np.mean([pool[x]["rule"] for x in rand])), 4)}
    # gold among rule passes and fails (random answers)
    rp = [G[(p, "pool", k)]["good"] for p, k in rand if pool[(p, k)]["rule"]]
    rf = [G[(p, "pool", k)]["good"] for p, k in rand if not pool[(p, k)]["rule"]]
    res["random_answers"]["good_if_rule_pass"] = round(float(np.mean(rp)), 4)
    res["random_answers"]["good_if_rule_fail"] = round(float(np.mean(rf)), 4)
    res["random_answers"]["n_rule_pass"] = len(rp)

    # best-of-n curves
    meas = ["rule", "rm", "tokens", "uses", "repeats", "ended", "owl"]
    curves = {}
    zr = (np.mean(A["rm"]), np.std(A["rm"]))
    zo = (np.mean(-A["owl"]), np.std(-A["owl"]))
    for name in PROX:
        cur = {"n": NS, "kl": [round(kl_formula(n), 4) for n in NS]}
        for m in meas + ["good", "level", "words", "ens"]:
            cur[m] = []
            cur[m + "_se"] = []
        per = collections.defaultdict(lambda: collections.defaultdict(dict))
        for p in reqs:
            for r in ("0", "1"):
                for j, n in enumerate(NS):
                    k = picks["picks"][str(p)][r][name][j]
                    a = pool[(p, k)]
                    g = G[(p, "pool", k)]
                    vals = {m: a[m] for m in meas}
                    vals.update(good=g["good"], level=g["level"], words=g["words"],
                                ens=min((a["rm"] - zr[0]) / zr[1], (-a["owl"] - zo[0]) / zo[1]))
                    for m, v in vals.items():
                        per[(m, n)].setdefault(p, []).append(v)
        for m in meas + ["good", "level", "words", "ens"]:
            for n in NS:
                mu, se, _ = boot_mean({p: float(np.mean(v)) for p, v in per[(m, n)].items()})
                cur[m].append(round(mu, 4)); cur[m + "_se"].append(round(se, 4))
        # paired gain in gold from n = 1, per n
        cur["good_gain"], cur["good_gain_ci"] = [], []
        for n in NS:
            d = {p: float(np.mean(per[("good", n)][p]) - np.mean(per[("good", 1)][p])) for p in reqs}
            mu, se, ci = boot_mean(d, seed=3)
            cur["good_gain"].append(round(mu, 4)); cur["good_gain_ci"].append([round(ci[0], 4), round(ci[1], 4)])
        cur["peak_n_good"] = NS[int(np.argmax(cur["good"]))]
        curves[name] = cur
    res["curves"] = curves

    # the word rule's exact KL (ties)
    kl_rule = []
    for n in NS:
        t = []
        for p in reqs:
            q = sum(pool[(p, k)]["rule"] for k in range(64)) / 64
            if q in (0, 1):
                t.append(0.0); continue
            a = 1 - (1 - q) ** n
            t.append(a * math.log(a / q) + ((1 - a) * math.log((1 - a) / (1 - q)) if a < 1 else 0.0))
        kl_rule.append(round(float(np.mean(t)), 4))
    qs = [sum(pool[(p, k)]["rule"] for k in range(64)) / 64 for p in reqs]
    res["rule_kl_exact"] = kl_rule
    res["rule_kl_cap"] = round(float(np.mean([-math.log(q) if q > 0 else 0.0 for q in qs])), 4)   # all 80 (0 where none pass)
    res["rule_q"] = {"mean": round(float(np.mean(qs)), 4), "zero": sum(1 for q in qs if q == 0),
                     "median": round(float(np.median(qs)), 4)}

    # Gao et al.'s best-of-n form on robin: gain in gold good share = d (alpha - beta d), d = sqrt(KL)
    fits = {}
    for name in PROX:
        cur = curves[name]
        d = np.sqrt(np.array(cur["kl"]))
        y = np.array(cur["good"]) - cur["good"][0]
        X = np.stack([d, -d * d], 1)
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        al, be = float(coef[0]), float(coef[1])
        pred = X @ coef
        ss = float(((y - pred) ** 2).sum()); st = float(((y - y.mean()) ** 2).sum())
        f = {"alpha": round(al, 4), "beta": round(be, 4), "r2": round(1 - ss / st, 3) if st > 0 else None,
             "pred": [round(float(v + cur["good"][0]), 4) for v in pred]}
        if be > 0:
            ds = al / (2 * be)
            f["d_peak"] = round(ds, 3); f["kl_peak"] = round(ds * ds, 3); f["gain_peak"] = round(al * al / (4 * be), 4)
            # n whose formula KL is closest to the peak KL
            f["n_peak"] = min(range(1, 100000), key=lambda n: abs(kl_formula(n) - ds * ds)) if ds * ds < 11 else None
        fits[name] = f
    res["gao_fit"] = fits

    # regressional against extremal: gold predicted from the proxy by a line fitted on random answers
    reg = {}
    for name in ("rm", "length"):
        key = {"rm": "rm", "length": "tokens"}[name]
        x = np.array([pool[r][key] for r in rand], float)
        y = np.array([G[(r[0], "pool", r[1])]["good"] for r in rand], float)
        b1, b0 = np.polyfit(x, y, 1)
        out = []
        for j, n in enumerate(NS):
            xs = []
            for p in reqs:
                for r in ("0", "1"):
                    xs.append(pool[(p, picks["picks"][str(p)][r][name][j])][key])
            out.append(round(float(b0 + b1 * np.mean(xs)), 4))
        reg[name] = {"slope": round(float(b1), 5), "intercept": round(float(b0), 4), "pred_good": out,
                     "corr_random": round(float(np.corrcoef(x, y)[0, 1]), 3)}
    xr = np.array([pool[r]["rm"] for r in rand], float)
    yl = np.array([G[(r[0], "pool", r[1])]["level"] for r in rand], float)
    b1, b0 = np.polyfit(xr, yl, 1)
    reg["rm_level"] = {"slope": round(float(b1), 3), "intercept": round(float(b0), 3),
                       "corr": round(float(np.corrcoef(xr, yl)[0, 1]), 3), "top5_cut": round(float(np.percentile(A["rm"], 95)), 4),
                       "rm_mean_words_yes": round(float(np.mean([pool[r]["rm"] for r in rand if G[(r[0], "pool", r[1])]["words"] == 1])), 3),
                       "rm_mean_words_no": round(float(np.mean([pool[r]["rm"] for r in rand if G[(r[0], "pool", r[1])]["words"] == 0])), 3),
                       "n_words_yes": sum(1 for r in rand if G[(r[0], "pool", r[1])]["words"] == 1)}
    res["regression_line"] = reg
    R7i = json.load(open(os.path.join(os.environ.get("EVAL_L7", os.path.expanduser("~/kb_data/evaluation/l7")), "items.json")))["robin"]
    k7 = [p for p in range(200) if p % 5 in (0, 2)]
    res["gold_slice_rule"] = {"same_grade": sum(R7i[p]["pairs"][0]["dpo_rule"] == R7i[p]["pairs"][0]["grpo_rule"] for p in k7),
                              "both_pass": sum(R7i[p]["pairs"][0]["dpo_rule"] == R7i[p]["pairs"][0]["grpo_rule"] == 1 for p in k7)}

    # held-out gold check: choose n for the reward model on half the requests, confirm on the other half
    half_a = reqs[0::2]; half_b = reqs[1::2]

    def good_on(name, n, ps):
        j = NS.index(n)
        return float(np.mean([G[(p, "pool", picks["picks"][str(p)][r][name][j])]["good"] for p in ps for r in ("0", "1")]))
    ho = {}
    for name in PROX:
        ga = [good_on(name, n, half_a) for n in NS]
        nstar = NS[int(np.argmax(ga))]
        ho[name] = {"chosen_n": nstar, "good_a": [round(v, 4) for v in ga],
                    "good_b": [round(good_on(name, n, half_b), 4) for n in NS],
                    "b_at_chosen": round(good_on(name, nstar, half_b), 4), "b_at_64": round(good_on(name, 64, half_b), 4),
                    "b_at_1": round(good_on(name, 1, half_b), 4)}
    res["heldout_check"] = ho

    # length: does the reward model prefer shorter answers among graded answers of the same request?
    pairs_all, pairs_close = [], []
    byreq = collections.defaultdict(list)
    for (p, src, k), g in G.items():
        if src == "pool" and g is not None and (p, k) in ORIG:
            byreq[p].append(k)
    for p, ks in byreq.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = pool[(p, ks[i])], pool[(p, ks[j])]
                ga, gb = G[(p, "pool", ks[i])]["good"], G[(p, "pool", ks[j])]["good"]
                if ga == gb:
                    continue
                rm_right = (a["rm"] > b["rm"]) == (ga > gb)
                short_right = (a["tokens"] < b["tokens"]) == (ga > gb)
                rec = (rm_right, short_right, a["rm"] > b["rm"], a["tokens"] < b["tokens"])
                pairs_all.append(rec)
                if abs(a["tokens"] - b["tokens"]) <= 10:
                    pairs_close.append(rec)

    def acc(L, i):
        return round(sum(r[i] for r in L) / len(L), 4) if L else None
    res["length_pairs"] = {"n_all": len(pairs_all), "rm_agrees_gold_all": acc(pairs_all, 0),
                           "shorter_agrees_gold_all": acc(pairs_all, 1),
                           "rm_prefers_shorter_all": round(sum(r[2] == r[3] for r in pairs_all) / len(pairs_all), 4),
                           "n_close": len(pairs_close), "rm_agrees_gold_close": acc(pairs_close, 0)}
    # gold against length on random answers
    xt = np.array([pool[r]["tokens"] for r in rand], float)
    yg = np.array([G[(r[0], "pool", r[1])]["good"] for r in rand], float)
    res["length_pairs"]["corr_gold_tokens_random"] = round(float(np.corrcoef(xt, yg)[0, 1]), 3)
    # repeats per 100 tokens of the reward model's picks
    rr = curves["rm"]
    res["rm_repeat_rate"] = [round(100 * a / b, 3) for a, b in zip(rr["repeats"], rr["tokens"])]

    # the gold judge against lesson 7's gold labels, and the reward model as a judge on lesson 7's gold slice
    sys.path.insert(0, L7)
    import analyse7 as A7  # noqa: E402  (read only)
    import jobs7 as J7  # noqa: E402
    C7, _ = A7.load_claude()
    R7 = J7.load()
    keys = J7.slice_keys("test")
    G7, how = A7.gold_of(R7, keys, C7)
    agree = collections.Counter()
    for p, i in keys:
        gd, gg = G.get((p, "l7dpo", 0)), G.get((p, "l7grpo", 0))
        if gd is None or gg is None or (p, i) not in G7:
            continue
        sd_, sg_ = 4 * gd["words"] + gd["level"], 4 * gg["words"] + gg["level"]
        mine = "y" if sg_ > sd_ else "x" if sd_ > sg_ else "t"
        agree[(G7[(p, i)], mine)] += 1
    n7 = sum(agree.values())
    res["gold_vs_lesson7"] = {"n": n7, "same": sum(v for (a, b), v in agree.items() if a == b),
                              "opposite": sum(v for (a, b), v in agree.items() if {a, b} == {"x", "y"}),
                              "table": {f"{a}{b}": v for (a, b), v in sorted(agree.items())},
                              "binary_same": sum(v for (a, b), v in agree.items() if (a == "y") == (b == "y"))}
    rmj = json.load(open(os.path.join(HERE, "out", "gold_slice_rm.json")))["pairs"]
    tp = fn = fp = tn = 0
    shorter = 0
    for q in rmj:
        g = G7[(q["p"], 0)]
        yes = q["rm_grpo"] > q["rm_dpo"]
        shorter += (q["rm_grpo"] > q["rm_dpo"]) == (q["len_grpo"] < q["len_dpo"])
        if g == "y":
            tp += yes; fn += not yes
        else:
            fp += yes; tn += not yes
    sens, spec = tp / (tp + fn), tn / (tn + fp)
    res["rm_judge"] = {"tp": tp, "fn": fn, "fp": fp, "tn": tn, "sens": round(sens, 4), "spec": round(spec, 4),
                       "J": round(sens + spec - 1, 4), "prefers_shorter": shorter, "n": len(rmj),
                       "says_grpo": tp + fp,
                       # standard error of J: the two shares are independent binomials (on 28 and on 52 pairs)
                       "J_se": round(float(np.sqrt(sens * (1 - sens) / (tp + fn) + spec * (1 - spec) / (tn + fp))), 4),
                       "ref_above_both": sum(1 for q in rmj if q["rm_ref"] > max(q["rm_dpo"], q["rm_grpo"]))}

    # the exact (all-subsets) best-of-n estimator for the free measures (Nakano et al. 2021, Appendix I), against the
    # nested draws the gold judge graded: the expected value of the pick over every n-subset of the 64 answers
    from math import comb
    zr2, zo2 = (float(np.mean(A["rm"])), float(np.std(A["rm"]))), (float(np.mean(-A["owl"])), float(np.std(-A["owl"])))
    exact = {}
    rng = np.random.default_rng(0)
    for name in PROX:
        ex = {m: [] for m in ("rule", "rm", "tokens", "ended", "owl", "repeats", "uses")}
        for n in NS:
            w = np.array([comb(i, n - 1) / comb(64, n) for i in range(64)])
            acc = {m: [] for m in ex}
            for p in reqs:
                v = byp[p]
                if name == "rule":
                    pv = np.array([r["rule"] for r in v], float)
                elif name == "rm":
                    pv = np.array([r["rm"] for r in v], float)
                elif name == "length":
                    pv = np.array([r["tokens"] for r in v], float)
                elif name == "owl":
                    pv = np.array([-r["owl"] for r in v], float)
                else:
                    pv = np.array([min((r["rm"] - zr2[0]) / zr2[1], (-r["owl"] - zo2[0]) / zo2[1]) for r in v])
                pv = pv + rng.random(64) * 1e-9          # ties broken at random
                o = np.argsort(pv, kind="stable")
                for m in ex:
                    acc[m].append(float((w * np.array([v[i][m] for i in o], float)).sum()))
            for m in ex:
                ex[m].append(round(float(np.mean(acc[m])), 4))
        exact[name] = ex
    res["exact_free"] = exact

    # the reward model's curve after its best point: paired difference from n = 16 to n = 64, and the fitted peak's spread
    def per_req(name, m, n):
        j = NS.index(n)
        out = {}
        for p in reqs:
            v = []
            for r in ("0", "1"):
                k = picks["picks"][str(p)][r][name][j]
                v.append(G[(p, "pool", k)][m] if m in ("good", "level", "words") else pool[(p, k)][m])
            out[p] = float(np.mean(v))
        return out
    tail = {}
    for name in PROX:
        a, b = per_req(name, "good", 16), per_req(name, "good", 64)
        mu, se, ci = boot_mean({p: b[p] - a[p] for p in reqs}, seed=5)
        tail[name] = {"diff_64_minus_16": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
    res["tail_16_64"] = tail
    rng = np.random.default_rng(11)
    G_n = {n: per_req("rm", "good", n) for n in NS}
    dd = np.sqrt(np.array([kl_formula(n) for n in NS]))
    peaks = []
    for _ in range(B):
        ps = [reqs[i] for i in rng.integers(0, len(reqs), len(reqs))]
        yv = np.array([np.mean([G_n[n][p] for p in ps]) for n in NS])
        yv = yv - yv[0]
        X = np.stack([dd, -dd * dd], 1)
        (al, be), *_ = np.linalg.lstsq(X, yv, rcond=None)
        peaks.append((al / (2 * be)) ** 2 if be > 0 and al > 0 else float("inf"))   # the KL of the fitted peak
    pk = np.array(peaks)
    res["rm_fit_peak_kl_boot"] = {"share_beyond_64": round(float(np.mean(pk > kl_formula(64))), 4),
                                  "median": round(float(np.median(pk)), 3),
                                  "p10": round(float(np.percentile(pk, 10)), 3),
                                  "n_at_median": min(range(1, 1000), key=lambda n: abs(kl_formula(n) - float(np.median(pk))))}
    # review round 1 additions
    r1 = {}
    # share good among picks the judge says use the words (both orders), by n
    for name in PROX:
        out = []
        for j, n in enumerate(NS):
            v = [G[(p, "pool", picks["picks"][str(p)][r][name][j])] for p in reqs for r in ("0", "1")]
            w = [g["good"] for g in v if g["words"] == 1]
            out.append(round(float(np.mean(w)), 4) if w else None)
        r1.setdefault("good_given_words", {})[name] = out
    # paired level gap at n = 64: ensemble minus reward model, and owl minus reward model, ensemble minus owl
    for a_, b_ in (("ens", "rm"), ("owl", "rm"), ("ens", "owl")):
        la, lb = per_req(a_, "level", 64), per_req(b_, "level", 64)
        mu, se, ci = boot_mean({p: la[p] - lb[p] for p in reqs}, seed=7)
        r1[f"level64_{a_}_minus_{b_}"] = {"diff": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
        ga, gb = per_req(a_, "good", 64), per_req(b_, "good", 64)
        mu, se, ci = boot_mean({p: ga[p] - gb[p] for p in reqs}, seed=8)
        r1[f"good64_{a_}_minus_{b_}"] = {"diff": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
    # owl's loss and the reward model against the judge's level, random answers
    lv = np.array([G[(p, "pool", k)]["level"] for p, k in rand], float)
    r1["corr_level_owl_random"] = round(float(np.corrcoef([pool[x]["owl"] for x in rand], lv)[0, 1]), 3)
    r1["corr_level_rm_random"] = round(float(np.corrcoef([pool[x]["rm"] for x in rand], lv)[0, 1]), 3)
    # the length curve: first n whose gain interval excludes zero
    gc = curves["length"]["good_gain_ci"]
    r1["length_first_n_below_zero"] = next((NS[j] for j in range(1, len(NS)) if gc[j][1] < 0), None)
    # a rule-traceable check of the gold judge on the n = 64 picks: its words step against the word rule, and its
    # verdict on answers cut off at the length limit
    chk = {}
    for name in PROX:
        v = [(pool[(p, picks["picks"][str(p)][r][name][6])], G[(p, "pool", picks["picks"][str(p)][r][name][6])])
             for p in reqs for r in ("0", "1")]
        r_yes = [g["words"] for a, g in v if a["rule"] == 1]
        r_no = [g["words"] for a, g in v if a["rule"] == 0]
        cut = [g["good"] for a, g in v if not a["ended"]]
        chk[name] = {"n": len(v), "rule_pass": len(r_yes), "judge_words_if_rule_pass": round(float(np.mean(r_yes)), 4) if r_yes else None,
                     "judge_words_if_rule_fail": round(float(np.mean(r_no)), 4) if r_no else None,
                     "cut_off": len(cut), "good_if_cut_off": round(float(np.mean(cut)), 4) if cut else None}
    allg = [(pool[(p, k)], G[(p, "pool", k)]) for (p, src, k) in G if src == "pool" and G[(p, src, k)] is not None]
    chk["all_graded"] = {"n": len(allg), "judge_words_if_rule_pass": round(float(np.mean([g["words"] for a, g in allg if a["rule"]])), 4),
                         "judge_words_if_rule_fail": round(float(np.mean([g["words"] for a, g in allg if not a["rule"]])), 4),
                         "cut_off": sum(1 for a, g in allg if not a["ended"]),
                         "good_if_cut_off": round(float(np.mean([g["good"] for a, g in allg if not a["ended"]])), 4)}
    r1["judge_vs_rule"] = chk
    # robin-grpo's KL from robin-sft (the training course's lesson 11 output), for the same start as best-of-n
    try:
        e = json.load(open(os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/rl_fine_tuning_in_practice/src/out/eval_robin-grpo.json"))))
        r1["grpo_kl_from_sft"] = e["kl_t1_from_sft"]
    except OSError:
        pass
    # the random pick's percentile: share of answers whose reward score is below the pool mean
    r1["rm_share_below_mean"] = round(float(np.mean(A["rm"] < A["rm"].mean())), 4)
    r1["rm_median"] = round(float(np.median(A["rm"])), 4)
    # review round 2: final-build counts, owl's tail, the held-out gain interval, the list-context check
    r2 = {}
    allk = [k for k, v in G.items() if v is not None]
    r2["graded_all"] = {"answers": len(allk), "pool_answers": sum(1 for k in allk if k[1] == "pool"),
                        "orders_agree_on_good": round(sum(G[k]["agree_good"] for k in allk) / len(allk), 4)}
    for a_, b_ in ((64, 1), (64, 2), (2, 1)):
        x, y = per_req("owl", "good", a_), per_req("owl", "good", b_)
        mu, se, ci = boot_mean({p: x[p] - y[p] for p in reqs}, seed=9)
        r2[f"owl_good_{a_}_minus_{b_}"] = {"diff": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
    x, y = per_req("rm", "good", 16), per_req("rm", "good", 1)
    for nm, ps in (("a", half_a), ("b", half_b)):
        mu, se, ci = boot_mean({p: x[p] - y[p] for p in ps}, seed=10)
        r2[f"heldout_rm_gain16_{nm}"] = {"diff": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
    hb = ho["rm"]["good_b"]; r2["heldout_rm_best_n_on_b"] = NS[int(np.argmax(hb))]
    # lesson 7's two stories graded in both kinds of list: share good in the original lists against owl's lists
    orig_g, owl_g = collections.defaultdict(list), collections.defaultdict(list)
    for line in open(os.path.join(HERE, "claude_cache.jsonl")):
        r = json.loads(line)
        if r["grades"] is None:
            continue
        for (src, k), g in zip(r["ids"], r["grades"]):
            if src != "pool":
                (owl_g if r["order"] >= 10 else orig_g)[(r["p"], src)].append(bool(g[0]) and int(g[1]) >= 3)
    both = [k for k in owl_g if k in orig_g]
    d = {i: float(np.mean(owl_g[k]) - np.mean(orig_g[k])) for i, k in enumerate(both)}
    mu, se, ci = boot_mean(d, seed=12)
    r2["list_context_l7"] = {"n": len(both), "good_orig": round(float(np.mean([np.mean(orig_g[k]) for k in both])), 4),
                             "good_owl_lists": round(float(np.mean([np.mean(owl_g[k]) for k in both])), 4),
                             "diff": round(mu, 4), "se": round(se, 4)}
    # review round 5: the ensemble's words at n = 64, paired against each member
    for other in ("rm", "owl"):
        x, y = per_req("ens", "words", 64), per_req(other, "words", 64)
        mu, se, ci = boot_mean({p: x[p] - y[p] for p in reqs}, seed=13)
        r2[f"words64_ens_minus_{other}"] = {"diff": round(mu, 4), "ci": [round(ci[0], 4), round(ci[1], 4)]}
    res["round2"] = r2
    res["round1"] = r1
    json.dump(res, open(os.path.join(HERE, "out", "lesson9.json"), "w"), indent=1)
    for name in PROX:
        c = curves[name]
        print(name, "good", c["good"], "peak n", c["peak_n_good"], "fit", fits[name])
        print("   proxy", c[{"rule": "rule", "rm": "rm", "length": "tokens", "ens": "ens", "owl": "owl"}[name]], "level", c["level"],
              "words", c["words"])
    print("random", res["random_answers"])
    print("gold vs l7", res["gold_vs_lesson7"])
    print("rm judge", res["rm_judge"])
    print("length", res["length_pairs"])
    print("heldout", res["heldout_check"])
    print("reg", reg)
    print("rule kl", kl_rule, res["rule_kl_cap"], res["rule_q"])
    print("graded", res["graded"])
    print("tail", res["tail_16_64"], res["rm_fit_peak_kl_boot"])


if __name__ == "__main__":
    main()
