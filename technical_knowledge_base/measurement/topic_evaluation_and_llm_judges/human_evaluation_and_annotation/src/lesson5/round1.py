"""round1.py: the numbers added in review round 1 (2026-12-23), stdlib only, seconds on one CPU.

Inputs: votes.json (MT-Bench expert and author votes, models in alphabetical order as A and B) and, for HelpSteer2's
selection effect, the released disagreements file (outside the repo: $EVAL_L5/raw/hs2_disagreements.jsonl.gz, default
~/kb_data/evaluation/l5). Output: out/round1.json. Run: nice -n 15 python3 round1.py
Bootstraps: 2,000 resamples with replacement, random.Random(5), 2.5th and 97.5th percentiles.
"""
import collections, gzip, itertools, json, math, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, "votes.json")))["votes"]
r4 = lambda x: round(x, 6)
out = {}
by = collections.defaultdict(dict)
for t, q, a, b, w, j in V:
    by[(t, q, a, b)][j] = w


def ci(v):
    v = sorted(v); n = len(v); return [r4(v[int(.025 * n)]), r4(v[int(.975 * n) - 1])]


# 1. The fixed pair (author_4, expert_24): 52 shared comparisons = 26 question-and-model pairs at both turns.
ra, rb = "author_4", "expert_24"
rows = [(k, v[ra], v[rb]) for k, v in sorted(by.items()) if ra in v and rb in v]
clusters = collections.defaultdict(list)
for k, x, y in rows:
    clusters[k[1:]].append((x, y))
G = list(clusters.values())


def cohen(rs, cats):
    n = len(rs); po = sum(x == y for x, y in rs) / n
    c1 = collections.Counter(x for x, y in rs); c2 = collections.Counter(y for x, y in rs)
    pe = sum(c1[c] * c2[c] for c in cats) / n / n
    return (po - pe) / (1 - pe)


def pair_boot(drop):
    rng = random.Random(5); ks = []; ps = []
    GG = [[(x, y) for x, y in g if not (drop and "T" in (x, y))] for g in G]
    GG = [g for g in GG if g]; cats = "AB" if drop else "ABT"
    for _ in range(2000):
        s = [p for _ in GG for p in GG[rng.randrange(len(GG))]]
        ps.append(sum(x == y for x, y in s) / len(s))
        try:
            ks.append(cohen(s, cats))
        except ZeroDivisionError:
            pass
    return {"clusters": len(GG), "rows": sum(map(len, GG)), "kappa_ci": ci(ks), "po_ci": ci(ps), "share_perfect": r4(sum(k > 0.9999 for k in ks) / len(ks)), "B": len(ks)}


out["pair_clusters"] = {"shared": len(rows), "question_model_pairs": len(G),
                        "turns": dict(collections.Counter(k[0] for k, _, _ in rows)),
                        "ties_out": pair_boot(True), "ties_in": pair_boot(False)}


# 2. Turn-1 expert votes: what dropping ties removes; standard Fleiss (mean per-item agreement); stronger model as A.
STRONG = ["gpt-4", "claude-v1", "gpt-3.5-turbo", "vicuna-13b-v1.2", "alpaca-13b", "llama-13b"]  # Zheng et al.'s ranking
def t1(drop=False, strong=False):
    U = []
    for (t, q, a, b), v in sorted(by.items()):
        if t != 1: continue
        flip = strong and STRONG.index(a) > STRONG.index(b)
        lab = [({"A": "B", "B": "A", "T": "T"}[w] if flip else w) for j, w in sorted(v.items()) if j.startswith("expert")]
        if drop: lab = [x for x in lab if x != "T"]
        if len(lab) >= 2: U.append(lab)
    return U


def stats(U):
    c = collections.Counter(x for u in U for x in u); N = sum(c.values()); pe = sum((x / N) ** 2 for x in c.values())
    P = A = 0; per = []
    for u in U:
        pr = list(itertools.combinations(u, 2)); a = sum(x == y for x, y in pr); P += len(pr); A += a; per.append(a / len(pr))
    po = A / P; pi = statistics.mean(per)
    return {"shares": {k: r4(v / N) for k, v in sorted(c.items())}, "po": r4(po), "pe": r4(pe), "kappa": r4((po - pe) / (1 - pe)),
            "po_item_mean": r4(pi), "kappa_fleiss_standard": r4((pi - pe) / (1 - pe))}


U, Un = t1(), t1(True)
tiepairs = sum(1 for u in U for x, y in itertools.combinations(u, 2) if "T" in (x, y))
tiemis = sum(1 for u in U for x, y in itertools.combinations(u, 2) if "T" in (x, y) and x != y)
out["ties"] = {"pairs_with_a_tie": tiepairs, "of_them_mismatched": tiemis, "comparisons_dropped": len(U) - len(Un),
               "comparisons_left": len(Un)}
out["fleiss_alpha_order"] = {"ties_in": stats(U), "ties_out": stats(Un)}
out["fleiss_strong_as_A"] = {"ties_in": stats(t1(strong=True)), "ties_out": stats(t1(True, True))}

# 3. Krippendorff's alpha by hand on the three example comparisons of section 3 (AAA, AAB, ABT) and the ordinal distances.
def kalpha(U, cats, ordinal=False):
    ix = {c: i for i, c in enumerate(cats)}; k = len(cats); co = [[0.0] * k for _ in range(k)]
    for u in U:
        m = len(u)
        for i, j in itertools.permutations(range(m), 2): co[ix[u[i]]][ix[u[j]]] += 1 / (m - 1)
    nc = [sum(r) for r in co]; n = sum(nc)
    def d(c, j):
        if not ordinal: return 0 if c == j else 1
        lo, hi = min(c, j), max(c, j); return (sum(nc[g] for g in range(lo, hi + 1)) - (nc[c] + nc[j]) / 2) ** 2
    Do = sum(co[c][j] * d(c, j) for c in range(k) for j in range(k)) / n
    De = sum(nc[c] * nc[j] * d(c, j) for c in range(k) for j in range(k)) / (n * (n - 1))
    return {"co": [[r4(x) for x in r] for r in co], "n_c": [r4(x) for x in nc], "n": r4(n), "Do": r4(Do), "De": r4(De), "alpha": r4(1 - Do / De),
            "dist": {f"{cats[c]}{cats[j]}": r4(d(c, j)) for c in range(k) for j in range(k) if c < j}}
out["alpha_hand"] = kalpha([list("AAA"), list("AAB"), list("ABT")], "ATB")
o = kalpha(U, "ATB", ordinal=True)
out["ordinal_t1"] = {"alpha": o["alpha"], "dist": o["dist"], "tie_to_win_over_A_to_B": r4(o["dist"]["AT"] / o["dist"]["AB"]),
                     "tie_to_win_over_A_to_B_TB": r4(o["dist"]["TB"] / o["dist"]["AB"])}

# 4. Leave-one-out: each expert against the majority of the OTHER experts on the same turn-1 comparison (ties in the
#    majority split the credit), the reference a judge is held to (Zheng et al. Appendix D.3 do it with authors included).
def loo(drop):
    agree = tot = 0
    for u in t1(drop):
        for i in range(len(u)):
            rest = u[:i] + u[i + 1:]; c = collections.Counter(rest); top = max(c.values()); win = [x for x in c if c[x] == top]
            agree += (u[i] in win) / len(win); tot += 1
    return {"agree": r4(agree / tot), "votes": tot}
out["loo_majority"] = {"ties_in": loo(False), "ties_out": loo(True)}

# 5. The lowest-agreement expert (>= 40 pairs, both turns): interval by resampling comparisons, and the true median
per = collections.defaultdict(lambda: [0, 0]); per_item = collections.defaultdict(list)
for k, v in by.items():
    ex = {j: w for j, w in v.items() if j.startswith("expert")}
    for j in ex:
        n = a = 0
        for o2 in ex:
            if o2 != j: n += 1; a += ex[j] == ex[o2]
        if n: per[j][0] += n; per[j][1] += a; per_item[j].append((n, a))
R = sorted(((a / n, n, j) for j, (n, a) in per.items() if n >= 40))
lo = R[0]; rng = random.Random(5); vals = []
it = per_item[lo[2]]
for _ in range(2000):
    s = [it[rng.randrange(len(it))] for _ in it]; vals.append(sum(a for n, a in s) / sum(n for n, a in s))
out["rater_monitor"] = {"experts": len(R), "lo": [lo[2], lo[1], r4(lo[0])], "lo_comparisons": len(it), "lo_ci_by_comparison": ci(vals),
                        "median": r4(statistics.median(r[0] for r in R)), "below_lo_ci_hi": sum(1 for r in R if r[0] < ci(vals)[1]),
                        "rank_of_median_vs_lo_ci": r4(statistics.median(r[0] for r in R)) > ci(vals)[1]}

# 6. HelpSteer2: how much of the helpfulness rise selection alone gives (keep each reply's three closest ratings)
raw = os.path.join(os.environ.get("EVAL_L5", os.path.expanduser("~/kb_data/evaluation/l5")), "raw", "hs2_disagreements.jsonl.gz")
if os.path.exists(raw):
    H = [json.loads(l)["helpfulness"] for l in gzip.open(raw, "rt")]
    H = [u for u in H if len(u) >= 2]
    def ai(UU):
        co = collections.Counter()
        for u in UU:
            m = len(u)
            for i, j in itertools.permutations(range(m), 2): co[(u[i], u[j])] += 1 / (m - 1)
        n = sum(co.values()); nc = [sum(co[(i, j)] for j in range(5)) for i in range(5)]
        Do = sum(v * (i - j) ** 2 for (i, j), v in co.items()) / n
        De = sum(nc[i] * nc[j] * (i - j) ** 2 for i in range(5) for j in range(5)) / (n * (n - 1)); return r4(1 - Do / De)
    def best3(u):
        if len(u) <= 3: return list(u)
        return list(min(itertools.combinations(u, 3), key=lambda c: (max(c) - min(c), sum((x - sum(c) / 3) ** 2 for x in c))))
    out["hs_select"] = {"replies": len(H), "alpha_interval_all": ai(H), "alpha_interval_best3": ai([best3(u) for u in H]),
                        "replies_over_3": sum(len(u) > 3 for u in H),
                        "alpha_interval_within2": ai([u for u in H if max(u) - min(u) <= 2]),
                        "replies_within2": sum(max(u) - min(u) <= 2 for u in H)}
else:
    out["hs_select"] = json.load(open(os.path.join(HERE, "out", "round1.json")))["hs_select"]

json.dump(out, open(os.path.join(HERE, "out", "round1.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
