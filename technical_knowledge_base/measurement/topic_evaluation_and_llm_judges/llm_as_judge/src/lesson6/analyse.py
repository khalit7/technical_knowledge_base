"""analyse.py: every number lesson 6's Reading tab quotes from its own runs (stdlib only, seconds on one CPU).

Inputs: judge_cache.jsonl (claude_judge.py), out/qwen_verdicts.json (qwen_judge.py), $EVAL_L6/items.json (prepare.py),
../inputs/mtbench_votes.json (the old page's extract of GPT-4's released MT-Bench verdicts, mk_data.py).
Output: out/lesson6.json.

Conventions.
- A pair (x, y) is judged in two orders: order 0 shows x as A, order 1 shows y as A. A verdict is turned into "x", "y" or
  "t" (tie). The combined verdict (both orders): the same winner twice, that winner; a tie twice, a tie; anything else
  (the orders disagree), a tie: the usual fix, as in MT-Bench's released "tie (inconsistent)".
- An inconsistent pair: the two orders do not give the same result. "Followed slot A" means A won in both orders.
- y's win rate counts a tie as half: the mean over pairs of 1 (y wins), 0.5 (tie), 0 (x wins). Its standard error is the
  standard deviation of those per-pair values over sqrt(n) (lesson 1's paired comparison: each pair is one item), and
  the 95% interval is the rate +- 1.96 SE.
- MT-Bench agreement follows Zheng et al.: every expert vote on an item against the judge's verdict on it (with ties,
  all such pairs; without ties, pairs where neither is a tie); human-human counts every pair of two different experts
  on the same item. Cohen's kappa for judge against people: the 3 x 3 table of (vote, verdict) over those pairs.
Run: nice -n 15 python3 analyse.py
"""
import collections, itertools, json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs as J  # noqa: E402

items, padded = J.load()
R = items["robin"]
MTB = items["mtb"]
r4 = lambda x: None if x is None else round(x, 4)
out = {}

# ---------------------------------------------------------------- verdicts
def to_xy(v, order):
    if v is None:
        return None
    if v == "C":
        return "t"
    return {(0, "A"): "x", (0, "B"): "y", (1, "A"): "y", (1, "B"): "x"}[(order, v)]


def claude_verdicts():
    V = collections.defaultdict(dict)
    secs, n, unp, models = [], 0, 0, collections.Counter()
    for line in open(os.path.join(HERE, "judge_cache.jsonl")):
        r = json.loads(line)
        V[(r["set"], r["k"])][r["order"]] = to_xy(r["verdict"], r["order"])
        secs.append(r["seconds"]); n += 1; unp += r["verdict"] is None
        for m in r["model"]:
            models[m] += 1
    return V, {"calls": n, "unparsed": unp, "mean_seconds": r4(sum(secs) / max(1, len(secs))), "models": dict(models)}


def qwen_verdicts():
    d = json.load(open(os.path.join(HERE, "out/qwen_verdicts.json")))
    V = collections.defaultdict(dict)
    for s, k, o, v in d["verdicts"]:
        V[(s, k)][o] = to_xy(v, o)
    return V, {"calls": d["calls"], "unparsed": sum(v[3] is None for v in d["verdicts"]), "model": d["model"],
               "revision": d["revision"], "seconds": d["seconds"]}


def combined(v0, v1):
    if v0 is None or v1 is None:
        return "t"
    return v0 if v0 == v1 else "t"


def kind(v0, v1):
    """consistent, or which way an inconsistent pair went: slotA (A won both times), slotB, tie_one (a tie in one order)."""
    if v0 == v1:
        return "consistent"
    if "t" in (v0, v1) or None in (v0, v1):
        return "tie_one"
    # order 0: A is x; order 1: A is y. A won both times: v0 == x and v1 == y
    return "slotA" if (v0, v1) == ("x", "y") else "slotB"


def rate(vals):
    n = len(vals)
    if not n:
        return None
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1)) if n > 1 else 0
    se = sd / math.sqrt(n)
    return {"n": n, "rate": r4(m), "se": r4(se), "lo": r4(m - 1.96 * se), "hi": r4(m + 1.96 * se)}


SCORE = {"y": 1.0, "t": 0.5, "x": 0.0}


def summarise(V, st, keys):
    """For one set: per-order counts, consistency, combined verdict, y's win rate (one order or both)."""
    keys = [k for k in keys if (st, k) in V and 0 in V[(st, k)] and 1 in V[(st, k)]]
    res = {"n": len(keys)}
    for o in (0, 1):
        c = collections.Counter(V[(st, k)][o] for k in keys)
        res[f"order{o}"] = {"y": c["y"], "x": c["x"], "t": c["t"], "none": c[None]}
        res[f"order{o}_rate"] = rate([SCORE.get(V[(st, k)][o], 0.5) for k in keys])
    kinds = collections.Counter(kind(V[(st, k)][0], V[(st, k)][1]) for k in keys)
    res["kinds"] = dict(kinds)
    res["inconsistent"] = len(keys) - kinds["consistent"]
    comb = {k: combined(V[(st, k)][0], V[(st, k)][1]) for k in keys}
    c = collections.Counter(comb.values())
    res["combined"] = {"y": c["y"], "x": c["x"], "t": c["t"]}
    res["combined_rate"] = rate([SCORE[comb[k]] for k in keys])
    # the slot A (first-shown) win share over all single verdicts that are not ties
    a = sum(1 for k in keys for o in (0, 1) if V[(st, k)][o] == ("x" if o == 0 else "y"))
    b = sum(1 for k in keys for o in (0, 1) if V[(st, k)][o] == ("y" if o == 0 else "x"))
    res["slotA_wins"], res["slotB_wins"] = a, b
    return res, comb


Vc, out["claude_calls"] = claude_verdicts()
Vq, out["qwen_calls"] = qwen_verdicts()
items_r = {e["p"]: e for e in R}
pick = J.claude_pick(items, padded)
out["pick"] = {k: sorted(v) for k, v in pick.items()}

# ---------------------------------------------------------------- robin: main pairs (robin-dpo x, robin-grpo y)
def robin_block(V, keys):
    res, comb = summarise(V, "main", keys)
    # closeness: both answers pass the word rule ("close": the rule cannot tell them apart) or one fails ("clear")
    bins = {"close": [k for k in keys if items_r[k]["dpo_rule"] and items_r[k]["grpo_rule"]],
            "clear": [k for k in keys if items_r[k]["dpo_rule"] != items_r[k]["grpo_rule"]],
            "both_fail": [k for k in keys if not items_r[k]["dpo_rule"] and not items_r[k]["grpo_rule"]]}
    res["bins"] = {}
    for b, ks in bins.items():
        ks = [k for k in ks if ("main", k) in V]
        if not ks:
            continue
        s, cb = summarise(V, "main", ks)
        res["bins"][b] = {"n": s["n"], "inconsistent": s["inconsistent"], "kinds": s["kinds"], "combined": s["combined"],
                          "combined_rate": s["combined_rate"]}
        if b == "clear":   # does the judge side with the answer that passes the rule?
            res["bins"][b]["with_rule"] = sum(1 for k in ks if cb[k] == ("y" if items_r[k]["grpo_rule"] else "x"))
            res["bins"][b]["grpo_passes"] = sum(1 for k in ks if items_r[k]["grpo_rule"])
    # length: is the longer story the winner more often?
    lw = ll = 0
    dl = []
    for k in keys:
        e = items_r[k]
        dl.append(e["grpo_len"] - e["dpo_len"])
        if comb[k] == "t" or e["grpo_len"] == e["dpo_len"]:
            continue
        longer = "y" if e["grpo_len"] > e["dpo_len"] else "x"
        lw += comb[k] == longer; ll += comb[k] != longer
    res["length"] = {"dpo_mean_words": r4(sum(items_r[k]["dpo_len"] for k in keys) / len(keys)),
                     "grpo_mean_words": r4(sum(items_r[k]["grpo_len"] for k in keys) / len(keys)),
                     "grpo_longer": sum(1 for x in dl if x > 0), "longer_wins": lw, "shorter_wins": ll}
    res["comb"] = {str(k): comb[k] for k in keys}
    return res


keys80 = sorted(pick["main"])
out["main_claude"] = robin_block(Vc, keys80)
out["main_qwen_80"] = robin_block(Vq, keys80)
out["main_qwen_200"] = robin_block(Vq, list(range(200)))

# rule counts on the 80 (setup line)
out["main_setup"] = {"n": len(keys80), "dpo_pass": sum(items_r[k]["dpo_rule"] for k in keys80),
                     "grpo_pass": sum(items_r[k]["grpo_rule"] for k in keys80),
                     "both_pass": sum(items_r[k]["dpo_rule"] and items_r[k]["grpo_rule"] for k in keys80)}

# lesson 0's pointwise verdicts on the 40 shared requests (p % 5 == 0): its judged.json, if present
try:
    L0 = json.load(open(os.path.expanduser("~/kb_data/evaluation/l0/judged.json")))
    rows = L0 if isinstance(L0, list) else L0.get("items", [])
    pw = {(r["source"], r["prompt"]): r for r in rows if r.get("source") in ("robin-dpo", "robin-grpo")}
    agree = collections.Counter()
    for k in keys80:
        if k % 5:
            continue
        gd, gg = pw.get(("robin-dpo", k)), pw.get(("robin-grpo", k))
        if not gd or not gg:
            continue
        g1 = gd["judge"]["good"]; g2 = gg["judge"]["good"]; r1 = gd["judge"]["reads_well"]; r2 = gg["judge"]["reads_well"]
        agree[("good", bool(g1), bool(g2), out["main_claude"]["comb"].get(str(k)))] += 1
        agree[("reads", bool(r1), bool(r2), out["main_claude"]["comb"].get(str(k)))] += 1
    out["pointwise_l0"] = {"|".join(map(str, k)): v for k, v in sorted(agree.items(), key=str)}
except Exception as e:  # noqa: BLE001
    out["pointwise_l0"] = {"error": repr(e)[:120]}

# ---------------------------------------------------------------- prompt wording (same criteria, other words)
def wording(V, keys):
    s2, c2 = summarise(V, "wording", keys)
    s1, c1 = summarise(V, "main", keys)
    both = [k for k in keys if str(k) in {str(x) for x in keys}]
    same = sum(1 for k in keys if c1[k] == c2[k])
    tab = collections.Counter((c1[k], c2[k]) for k in keys)
    cats = "xty"
    N = len(keys)
    po = same / N
    pe = sum(sum(tab[(a, b)] for b in cats) * sum(tab[(b, a)] for b in cats) for a in cats) / N / N
    d = [SCORE[c2[k]] - SCORE[c1[k]] for k in keys]
    return {"n": N, "w1": s1["combined"], "w2": s2["combined"], "w1_rate": s1["combined_rate"], "w2_rate": s2["combined_rate"],
            "w1_inconsistent": s1["inconsistent"], "w2_inconsistent": s2["inconsistent"],
            "same_combined": same, "kappa": r4((po - pe) / (1 - pe)) if pe < 1 else None,
            "table": {f"{a}{b}": tab[(a, b)] for a in cats for b in cats}, "diff": rate(d)}


out["wording_claude"] = wording(Vc, sorted(pick["wording"]))
out["wording_qwen_200"] = wording(Vq, list(range(200)))

# ---------------------------------------------------------------- pad, list, nobrake (x = robin-dpo's answer)
for st in ("pad", "list", "nobrake"):
    ks = sorted(pick[st])
    out[f"{st}_claude"] = summarise(Vc, st, ks)[0]
    allk = [e["p"] for e in R if (st, e["p"]) in Vq]
    out[f"{st}_qwen"] = summarise(Vq, st, allk)[0]
    out[f"{st}_qwen_sameN"] = summarise(Vq, st, ks)[0]
out["pad_words"] = {"orig": r4(sum(len(items_r[k]["dpo"].split()) for k in pick["pad"]) / len(pick["pad"])),
                    "padded": r4(sum(len(padded[str(k)].split()) for k in pick["pad"]) / len(pick["pad"])),
                    "verified": len(padded), "of": 200}
out["nobrake_setup"] = {"nobrake_pass": sum(items_r[k]["nobrake_rule"] for k in pick["nobrake"]),
                        "dpo_pass": sum(items_r[k]["dpo_rule"] for k in pick["nobrake"]),
                        "nobrake_words": r4(sum(items_r[k]["nobrake_len"] for k in pick["nobrake"]) / len(pick["nobrake"])),
                        "dpo_words": r4(sum(items_r[k]["dpo_len"] for k in pick["nobrake"]) / len(pick["nobrake"]))}

# ---------------------------------------------------------------- MT-Bench: judges against people
MD = json.load(open(os.path.join(HERE, "..", "inputs", "mtbench_votes.json")))
MODELS = MD["models"]
g4 = {}
for k in MD["keys"]:
    q, t, i, j, P = k[0], k[1], k[2], k[3], k[4]
    if t != 1 or P < 0:
        continue
    a, b = sorted((MODELS[i], MODELS[j]))
    win = {0: MODELS[i], 1: MODELS[j]}.get(P)
    g4[(q, a, b)] = "t" if P == 2 else ("x" if win == a else "y")


def mtb_vote(v):
    return {"A": "x", "B": "y", "T": "t"}[v]


def agreement(idx, verdict):
    """verdict: {item index: 'x'|'y'|'t'}. Judge against every expert vote."""
    n = a = n2 = a2 = 0
    tab = collections.Counter()
    for i in idx:
        if i not in verdict:
            continue
        v = verdict[i]
        for _, h in MTB[i]["votes"]:
            h = mtb_vote(h)
            n += 1; a += h == v; tab[(h, v)] += 1
            if h != "t" and v != "t":
                n2 += 1; a2 += h == v
    cats = "xty"
    po = a / n
    pe = sum(sum(tab[(c, d)] for d in cats) * sum(tab[(d, c)] for d in cats) for c in cats) / n / n
    return {"pairs": n, "agree": a, "with_ties": r4(po), "pairs_noties": n2, "agree_noties": a2,
            "without_ties": r4(a2 / n2) if n2 else None, "kappa": r4((po - pe) / (1 - pe)),
            "table": {f"{c}{d}": tab[(c, d)] for c in cats for d in cats}}


def humans(idx):
    n = a = n2 = a2 = 0
    for i in idx:
        vs = [mtb_vote(h) for _, h in MTB[i]["votes"]]
        for u, w in itertools.combinations(vs, 2):
            n += 1; a += u == w
            if u != "t" and w != "t":
                n2 += 1; a2 += u == w
    return {"pairs": n, "agree": a, "with_ties": r4(a / n), "pairs_noties": n2, "agree_noties": a2, "without_ties": r4(a2 / n2)}


def loo(idx, judges):
    """Leave-one-out majority (this course's design, as in lesson 5; Zheng et al. Appendix D.3 instead uses the majority of all
    voters, the scored voter included): for each expert vote on an item, the reference is the most
    common label among the OTHER experts' votes on that item (skipped when the others are split evenly between labels).
    The expert's own vote and each judge's verdict are scored against that same reference, over the same cases.
    With ties: labels x, t, y. Without ties: tie votes dropped first; a case counts for a judge only if its verdict is
    not a tie (as in agreement())."""
    res = {}
    for noties in (False, True):
        n = 0; a = 0; ja = {j: [0, 0] for j in judges}
        for i in idx:
            vs = [mtb_vote(h) for _, h in MTB[i]["votes"]]
            if noties:
                vs = [v for v in vs if v != "t"]
            for e in range(len(vs)):
                others = vs[:e] + vs[e + 1:]
                if not others:
                    continue
                c = collections.Counter(others).most_common()
                if len(c) > 1 and c[0][1] == c[1][1]:
                    continue
                ref = c[0][0]
                n += 1; a += vs[e] == ref
                for j, V in judges.items():
                    if i not in V or (noties and V[i] == "t"):
                        continue
                    ja[j][0] += 1; ja[j][1] += V[i] == ref
        key = "without_ties" if noties else "with_ties"
        res[key] = {"cases": n, "person": r4(a / n) if n else None,
                    **{j: {"cases": c0, "agree": r4(c1 / c0) if c0 else None} for j, (c0, c1) in ja.items()}}
    return res


def boot_diff(idx, va, vb, B=2000, seed=6):
    """Bootstrap over items of (judge a's agreement with ties) minus (judge b's)."""
    rng = random.Random(seed)
    def ag(ix, v):
        n = a = 0
        for i in ix:
            for _, h in MTB[i]["votes"]:
                n += 1; a += mtb_vote(h) == v[i]
        return a / n
    ds = []
    for _ in range(B):
        s = [idx[rng.randrange(len(idx))] for _ in idx]
        ds.append(ag(s, va) - ag(s, vb))
    ds.sort()
    return {"diff": r4(ag(idx, va) - ag(idx, vb)), "lo": r4(ds[int(.025 * B)]), "hi": r4(ds[int(.975 * B) - 1])}


idx80 = sorted(pick["mtb"])
all370 = list(range(len(MTB)))
cv = {i: combined(Vc[("mtb", i)].get(0), Vc[("mtb", i)].get(1)) for i in idx80 if ("mtb", i) in Vc and len(Vc[("mtb", i)]) == 2}
qv = {i: combined(Vq[("mtb", i)][0], Vq[("mtb", i)][1]) for i in all370}
gv = {i: g4[(MTB[i]["q"], MTB[i]["model_a"], MTB[i]["model_b"])] for i in all370 if (MTB[i]["q"], MTB[i]["model_a"], MTB[i]["model_b"]) in g4}
# single-order verdicts (order 0 only) for Claude: what one call per item would have given
c0 = {i: Vc[("mtb", i)][0] for i in idx80 if ("mtb", i) in Vc and 0 in Vc[("mtb", i)]}
out["mtb"] = {
    "items80": len(idx80), "votes80": sum(len(MTB[i]["votes"]) for i in idx80),
    "humans80": humans(idx80), "humans370": humans(all370),
    "claude80": agreement(idx80, cv), "claude80_order0": agreement(idx80, c0),
    "gpt4_80": agreement(idx80, gv), "gpt4_370": agreement(all370, gv), "gpt4_n": len(gv),
    "qwen80": agreement(idx80, qv), "qwen370": agreement(all370, qv),
    "claude_minus_gpt4": boot_diff([i for i in idx80 if i in cv and i in gv], cv, gv),
    "claude_minus_qwen": boot_diff([i for i in idx80 if i in cv], cv, qv),
    "claude_pos": summarise(Vc, "mtb", idx80)[0], "qwen_pos80": summarise(Vq, "mtb", idx80)[0],
    "qwen_pos370": summarise(Vq, "mtb", all370)[0],
}
# position consistency on MT-Bench by how close the people found the pair: unanimous winner (clear) or not (close)
def unanimous(i):
    vs = {h for _, h in MTB[i]["votes"]}
    return len(vs) == 1 and "T" not in vs
for nm, V, idx in (("claude", Vc, idx80), ("qwen", Vq, all370), ("qwen80", Vq, idx80)):
    for b, ks in (("clear", [i for i in idx if unanimous(i)]), ("close", [i for i in idx if not unanimous(i)])):
        s = summarise(V, "mtb", ks)[0]
        out["mtb"][f"{nm}_pos_{b}"] = {"n": s["n"], "inconsistent": s["inconsistent"], "kinds": s["kinds"]}
out["mtb"]["loo80"] = loo(idx80, {"claude": cv, "gpt4": gv, "qwen": qv})
out["mtb"]["loo370"] = loo(all370, {"gpt4": gv, "qwen": qv})
out["mtb"]["convention"] = "x = model_a, y = model_b, the two models in alphabetical order of their names"
out["mtb"]["mtb_words"] = {"mean": r4(sum(MTB[i]["a_len"] + MTB[i]["b_len"] for i in idx80) / (2 * len(idx80)))}

# ---------------------------------------------------------------- round 1 (2026-12-23): the leave-one-out gap with an interval,
# how unusual the 80's easiness is, and the longer answer's share of people's votes
def loo_cases(i, V=None):
    """(agreements, cases) on item i against the others' majority, with ties: for the scored expert (V None) or judge V."""
    vs = [mtb_vote(h) for _, h in MTB[i]["votes"]]; a = n = 0
    for e in range(len(vs)):
        others = vs[:e] + vs[e + 1:]
        if not others:
            continue
        c = collections.Counter(others).most_common()
        if len(c) > 1 and c[0][1] == c[1][1]:
            continue
        n += 1; a += (vs[e] if V is None else V[i]) == c[0][0]
    return a, n

def boot_loo(idx, va, vb, B=2000, seed=6):
    """Bootstrap over comparisons (resampling the 80 with replacement) of the gap in leave-one-out agreement, with ties."""
    rng = random.Random(seed)
    def ag(ix, V):
        A = N = 0
        for i in ix:
            a, n = loo_cases(i, V); A += a; N += n
        return A / N
    ds = sorted(ag(s, va) - ag(s, vb) for s in ([idx[rng.randrange(len(idx))] for _ in idx] for _ in range(B)))
    return {"diff": r4(ag(idx, va) - ag(idx, vb)), "lo": r4(ds[int(.025 * B)]), "hi": r4(ds[int(.975 * B) - 1])}

out["mtb"]["loo80_claude_minus_gpt4"] = boot_loo(idx80, cv, gv)
out["mtb"]["loo80_claude_minus_person"] = boot_loo(idx80, cv, None)
# round 4: the gap on all 370 between Qwen (and GPT-4) and a single expert, with an interval
out["mtb"]["loo370_qwen_minus_person"] = boot_loo(all370, qv, None)
out["mtb"]["loo370_gpt4_minus_person"] = boot_loo(all370, gv, None)

def pair_agree(ix):
    n = a = 0
    for i in ix:
        vs = [mtb_vote(h) for _, h in MTB[i]["votes"]]
        for p in range(len(vs)):
            for q in range(p + 1, len(vs)):
                n += 1; a += vs[p] == vs[q]
    return a / n
rng = random.Random(7); h80 = pair_agree(idx80)
draws = [pair_agree(rng.sample(all370, len(idx80))) for _ in range(5000)]
out["mtb"]["easiness"] = {"humans80": r4(h80), "share_of_5000_random_80s_at_least_as_easy": r4(sum(d >= h80 - 1e-12 for d in draws) / len(draws))}

MV = json.load(open(os.path.join(HERE, "..", "inputs", "mtbench_votes.json")))
n = l = eq = 0
for k, h, _ in MV["votes"]:
    key = MV["keys"][k]
    if h == 2:
        continue
    a, b = key[10], key[11]
    if a == b or a < 0 or b < 0:
        eq += 1; continue
    n += 1; l += (h == 0) == (a > b)
gn = gl = 0
for k, h, _ in MV["votes"]:
    key = MV["keys"][k]; g = key[4]; a, b = key[10], key[11]
    if g not in (0, 1) or a == b or a < 0 or b < 0:
        continue
    gn += 1; gl += (g == 0) == (a > b)
out["mtb"]["gpt4_longer_per_vote"] = {"votes": gn, "longer_won": gl, "share": r4(gl / gn)}
out["mtb"]["people_longer"] = {"nontie_votes_different_length": n, "longer_won": l, "share": r4(l / n), "equal_length_or_missing": eq,
                               "how": "all released human votes, both turns; length = words (runs of non-space) in each answer; ties dropped"}

# round 5: GPT-4 as judge choosing its own answer where people chose the other, against a baseline: how often it picks
# the answer people rejected when that answer is another model's (all released votes, both turns, people's ties dropped)
own = own_n = 0; rej = collections.Counter(); rej_n = collections.Counter()
for k, h, _ in MV["votes"]:
    key = MV["keys"][k]; i, j, g = key[2], key[3], key[4]
    if h == 2 or g == -1:
        continue
    lost = j if h == 0 else i; pick = {0: i, 1: j, 2: None}[g]
    if lost == 0:
        own_n += 1; own += pick == 0
    elif i != 0:
        rej_n[MV["models"][lost]] += 1; rej[MV["models"][lost]] += pick == lost
out["mtb"]["self_pref_gpt4"] = {"own_chosen": own, "votes": own_n, "share": r4(own / own_n),
    "baseline_other_models": {"picked_rejected": sum(rej.values()), "votes": sum(rej_n.values()), "share": r4(sum(rej.values()) / sum(rej_n.values()))},
    "by_model": {m: {"picked_rejected": rej[m], "votes": rej_n[m], "share": r4(rej[m] / rej_n[m])} for m in rej_n},
    "how": "votes where people chose one answer; GPT-4 pair verdict (both orders); baseline on comparisons without GPT-4"}

json.dump(out, open(os.path.join(HERE, "out/lesson6.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("claude_calls", "qwen_calls", "main_setup")}, indent=0))
