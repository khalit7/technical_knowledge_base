"""analyse.py: every agreement number lesson 5's Reading tab quotes (stdlib only, a few seconds on one CPU).

Inputs: votes.json (mk_votes.py: the published MT-Bench human votes) and ../inputs/agree.json (mk_data.py: the
HelpSteer2 individual ratings as coincidence and pair matrices). Output: out/lesson5.json.
Run: nice -n 15 python3 analyse.py
Conventions: an "item" is one comparison (turn, question, pair of models); a "pair" is two votes on the same item.
Percent agreement counts matching pairs over all pairs (Zheng et al.'s count). Bootstrap: 2,000 resamples of items
with replacement, random.Random(5), 2.5th and 97.5th percentiles.
"""
import collections, itertools, json, math, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, "votes.json")))["votes"]
AG = json.load(open(os.path.join(HERE, "..", "inputs", "agree.json")))
r4 = lambda x: round(x, 6)  # six decimals, so that the one-decimal percentages and three-decimal statistics round from the exact value
out = {}


def items(turns, who="expert", drop_ties=False):
    by = collections.defaultdict(dict)
    for t, q, a, b, w, j in V:
        if t in turns and j.startswith(who):
            by[(t, q, a, b)][j] = w
    U = []
    for k in sorted(by):
        lab = [by[k][j] for j in sorted(by[k])]
        if drop_ties:
            lab = [x for x in lab if x != "T"]
        if len(lab) >= 2:
            U.append(lab)
    return U


def pooled(U, cats):
    """Percent agreement over pairs, pooled shares, Fleiss/Scott chance, kappa, Krippendorff's alpha (nominal, and
    ordinal with the categories in the order given)."""
    k = len(cats); ix = {c: i for i, c in enumerate(cats)}
    co = [[0.0] * k for _ in range(k)]; P = A = 0
    for u in U:
        v = [ix[x] for x in u]; m = len(v)
        for i, j in itertools.permutations(range(m), 2):
            co[v[i]][v[j]] += 1 / (m - 1)
        for i, j in itertools.combinations(range(m), 2):
            P += 1; A += v[i] == v[j]
    nc = [sum(r) for r in co]; n = sum(nc)
    sh = [x / n for x in nc]; pe = sum(x * x for x in sh); po = A / P

    def alpha(d):
        Do = sum(co[c][j] * d(c, j) for c in range(k) for j in range(k)) / n
        De = sum(nc[c] * nc[j] * d(c, j) for c in range(k) for j in range(k)) / (n * (n - 1))
        return 1 - Do / De, Do, De
    def ordd(c, j):
        lo, hi = min(c, j), max(c, j)
        s = sum(nc[g] for g in range(lo, hi + 1)) - (nc[c] + nc[j]) / 2
        return s * s
    an, Do, De = alpha(lambda c, j: 0 if c == j else 1)
    r = {"items": len(U), "votes": sum(map(len, U)), "pairs": P, "agree_pairs": A, "po": r4(po),
         "shares": [r4(x) for x in sh], "pe": r4(pe), "kappa": r4((po - pe) / (1 - pe)),
         "alpha": r4(an), "Do": r4(Do), "De": r4(De)}
    if k > 2:
        r["alpha_ordinal"] = r4(alpha(ordd)[0])
    return r


def boot(U, cats, keys, B=2000, seed=5):
    rng = random.Random(seed); vals = {k: [] for k in keys}
    for _ in range(B):
        s = pooled([U[rng.randrange(len(U))] for _ in U], cats)
        for k in keys:
            vals[k].append(s[k])
    res = {}
    for k in keys:
        v = sorted(vals[k]); m = sum(v) / B
        res[k] = {"lo": r4(v[int(0.025 * B)]), "hi": r4(v[int(0.975 * B) - 1]),
                  "sd": r4(math.sqrt(sum((x - m) ** 2 for x in v) / (B - 1)))}
    return res


# 1. Pooled expert votes, turn 1 (Zheng et al. Table 5: 63% with ties, 81% without)
T1 = items({1}); T1n = items({1}, drop_ties=True)
out["mt_t1"] = pooled(T1, "ATB"); out["mt_t1_noties"] = pooled(T1n, "AB")
out["mt_t1"]["votes_per_item"] = dict(sorted(collections.Counter(len(u) for u in T1).items()))
out["mt_t1_boot"] = boot(T1, "ATB", ["po", "kappa", "alpha"])
out["mt_t1_noties_boot"] = boot(T1n, "AB", ["po", "kappa", "alpha"])
out["mt_t2"] = pooled(items({2}), "ATB"); out["mt_t2_noties"] = pooled(items({2}, drop_ties=True), "AB")

# 2. Two fixed people: the pair of judges who voted on the most items in common (both turns)
pairc = collections.Counter(); by = collections.defaultdict(dict)
for t, q, a, b, w, j in V:
    by[(t, q, a, b)][j] = w
for k, v in by.items():
    for x, y in itertools.combinations(sorted(v), 2):
        pairc[(x, y)] += 1
(ra, rb), nshared = pairc.most_common(1)[0]
out["pair_top5"] = [[x, y, c] for (x, y), c in pairc.most_common(5)]
out["pair_max_expert_expert"] = max(c for (x, y), c in pairc.items() if x.startswith("expert") and y.startswith("expert"))
both = [(v[ra], v[rb]) for k, v in sorted(by.items()) if ra in v and rb in v]


def cohen(rows, cats):
    n = len(rows); tab = {(x, y): 0 for x in cats for y in cats}
    for x, y in rows:
        tab[(x, y)] += 1
    m1 = {c: sum(tab[(c, y)] for y in cats) for c in cats}; m2 = {c: sum(tab[(x, c)] for x in cats) for c in cats}
    po = sum(tab[(c, c)] for c in cats) / n
    pe = sum(m1[c] * m2[c] for c in cats) / n ** 2
    pool = {c: (m1[c] + m2[c]) / (2 * n) for c in cats}; pe_s = sum(v * v for v in pool.values())
    return {"n": n, "table": [[tab[(x, y)] for y in cats] for x in cats], "rows": [m1[c] for c in cats],
            "cols": [m2[c] for c in cats], "po": r4(po), "pe": r4(pe), "kappa": r4((po - pe) / (1 - pe)),
            "scott_pi": r4((po - pe_s) / (1 - pe_s)), "se_po": r4(math.sqrt(po * (1 - po) / n))}


def cohen_boot(groups, cats, B=2000, seed=5):
    """Round 1 (2026-12-23): resample question-and-chatbot pairs with both their turns, not single comparisons."""
    rng = random.Random(seed); ks = []; ps = []
    groups = [g for g in groups if g]
    for _ in range(B):
        s = [r for _ in groups for r in groups[rng.randrange(len(groups))]]
        try:
            c = cohen(s, cats); ks.append(c["kappa"]); ps.append(c["po"])
        except ZeroDivisionError:
            pass
    ks.sort(); ps.sort(); n = len(ks)
    return {"kappa_lo": ks[int(.025 * n)], "kappa_hi": ks[int(.975 * n) - 1], "po_lo": ps[int(.025 * n)], "po_hi": ps[int(.975 * n) - 1], "B": n}


dec = [(x, y) for x, y in both if x != "T" and y != "T"]
grp = collections.defaultdict(list)
for k, v in sorted(by.items()):
    if ra in v and rb in v:
        grp[k[1:]].append((v[ra], v[rb]))
grp_all = list(grp.values()); grp_dec = [[(x, y) for x, y in g if "T" not in (x, y)] for g in grp_all]
out["pair"] = {"raters": [ra, rb], "shared_items": nshared,
               "ties_in": cohen(both, "ABT"), "ties_out": cohen(dec, "AB"),
               "question_model_pairs": len(grp_all), "boot_ties_in": cohen_boot(grp_all, "ABT"), "boot_ties_out": cohen_boot(grp_dec, "AB")}

# 3. Splits on items with three or more expert votes, turn 1 (real disagreement made visible)
big = [u for u in T1 if len(u) >= 3]
def kind(u):
    c = collections.Counter(u)
    if len(c) == 1: return "unanimous"
    if c["A"] and c["B"]: return "opposite_wins"
    return "win_and_tie"
out["mt_t1_splits"] = {"items_3plus": len(big), **collections.Counter(kind(u) for u in big)}
out["mt_t1_splits_examples"] = {}
for u in big:
    out["mt_t1_splits_examples"].setdefault("".join(sorted(u)), 0)
    out["mt_t1_splits_examples"]["".join(sorted(u))] += 1

# 4. Each expert against the other experts on the same items (both turns): the simplest rater monitor
per = collections.defaultdict(lambda: [0, 0])
for k, v in by.items():
    ex = {j: w for j, w in v.items() if j.startswith("expert")}
    for j in ex:
        for o in ex:
            if o != j:
                per[j][0] += 1; per[j][1] += ex[j] == ex[o]
rows = sorted(([j, n, a, r4(a / n)] for j, (n, a) in per.items() if n >= 40), key=lambda r: r[3])
out["per_expert_40"] = {"experts": len(rows), "lo": rows[0], "hi": rows[-1],
                        "median": r4(statistics.median(r[3] for r in rows)),  # round 1 (2026-12-23): the true median, not the upper middle value
                        "half_width_at_lo": r4(1.96 * math.sqrt(rows[0][3] * (1 - rows[0][3]) / rows[0][1]))}

# 5. HelpSteer2: coherence (one label dominates) and helpfulness, all responses with 2+ ratings
def hs(att):
    m = AG["hs2"][att]["all"]; co = m["co"]; pr = m["pairs"]; k = 5
    nc = [sum(r) for r in co]; n = sum(nc); sh = [x / n for x in nc]
    P = sum(map(sum, pr)) / 2; po = sum(pr[c][c] for c in range(k)) / 2 / P; pe = sum(x * x for x in sh)
    def alpha(d):
        Do = sum(co[c][j] * d(c, j) for c in range(k) for j in range(k)) / n
        De = sum(nc[c] * nc[j] * d(c, j) for c in range(k) for j in range(k)) / (n * (n - 1))
        return 1 - Do / De
    w1 = sum(pr[c][j] for c in range(k) for j in range(k) if abs(c - j) <= 1) / 2 / P
    return {"responses": m["units"], "ratings": m["votes"], "pairs": int(P), "po": r4(po), "within1": r4(w1),
            "shares": [r4(x) for x in sh], "pe": r4(pe), "kappa": r4((po - pe) / (1 - pe)),
            "alpha_nominal": r4(alpha(lambda c, j: 0 if c == j else 1)), "alpha_interval": r4(alpha(lambda c, j: (c - j) ** 2))}
out["hs_coherence"] = hs("coherence"); out["hs_helpfulness"] = hs("helpfulness")

# 6. The prevalence toy: 100 answers, 90 good by a careful rater; a second rater says "good" to every answer
a, b, c, d = 90, 10, 0, 0  # rows: careful rater good/not; columns: always-good rater good/not
po = (a + d) / 100; pe = (a + b) / 100 * (a + c) / 100 + (c + d) / 100 * (b + d) / 100
out["toy_always_good"] = {"po": po, "pe": r4(pe), "kappa": r4((po - pe) / (1 - pe))}

# 7. Planning: items needed for a 95% interval of half-width h on percent agreement p (one pair per item)
out["plan_items"] = {f"p{p}_h{h}": math.ceil(1.959964 ** 2 * p * (1 - p) / h ** 2) for p in (0.63, 0.8) for h in (0.05, 0.03)}

json.dump(out, open(os.path.join(HERE, "out", "lesson5.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
