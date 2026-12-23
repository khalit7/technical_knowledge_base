"""round2.py: the numbers added in review round 2 (2026-12-23), stdlib only, seconds on one CPU.

Inputs: votes.json and gpt4_votes.json (mk_votes.py). Output: out/round2.json. Run: nice -n 15 python3 round2.py
1. GPT-4 scored exactly as a left-out expert is: on each turn-1 comparison with two or more expert votes, at each
   expert's position, against the majority of the OTHER experts (a tie among them splits the credit).
2. The two raters' kappa interval (author_4, expert_24) over five seeds, resampling a question with its two chatbots
   (both turns) as one unit.
3. The rater monitor: how many of the 42 experts have an interval wholly below the median, and the lowest rater's
   interval with a Bonferroni adjustment for 42 raters.
4. The ordinal distances of section 5, worked from the pooled counts.
"""
import collections, json, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, "votes.json")))["votes"]
G4 = {(t, q, a, b): w for t, q, a, b, w in json.load(open(os.path.join(HERE, "gpt4_votes.json")))["votes"]}
r4 = lambda x: round(x, 6)
by = collections.defaultdict(dict)
for t, q, a, b, w, j in V:
    by[(t, q, a, b)][j] = w
out = {}


def maj_credit(x, rest):
    c = collections.Counter(rest); top = max(c.values()); win = [k for k in c if c[k] == top]
    return (x in win) / len(win)


def loo(drop):
    e_n = e_a = g_n = g_a = 0
    for k, v in sorted(by.items()):
        if k[0] != 1: continue
        ex = [w for j, w in sorted(v.items()) if j.startswith("expert") and not (drop and w == "T")]
        if len(ex) < 2: continue
        g = G4[k]
        for i in range(len(ex)):
            rest = ex[:i] + ex[i + 1:]
            e_n += 1; e_a += maj_credit(ex[i], rest)
            if not (drop and g == "T"):
                g_n += 1; g_a += maj_credit(g, rest)
    return {"expert": r4(e_a / e_n), "expert_positions": e_n, "gpt4": r4(g_a / g_n), "gpt4_positions": g_n}
out["loo"] = {"ties_in": loo(False), "ties_out": loo(True)}

# 2. the two raters over seeds
ra, rb = "author_4", "expert_24"
units = collections.defaultdict(list)
for k, v in sorted(by.items()):
    if ra in v and rb in v: units[k[1:]].append((v[ra], v[rb]))


def kappa(s, cats):
    n = len(s); po = sum(x == y for x, y in s) / n
    c1 = collections.Counter(x for x, y in s); c2 = collections.Counter(y for x, y in s)
    pe = sum(c1[c] * c2[c] for c in cats) / n / n; return (po - pe) / (1 - pe)


seeds = {}
for drop, cats in ((True, "AB"), (False, "ABT")):
    GG = [[p for p in g if not (drop and "T" in p)] for g in units.values()]; GG = [g for g in GG if g]
    res = []
    for seed in (1, 2, 3, 5, 11):
        rng = random.Random(seed); ks = []
        for _ in range(2000):
            s = [p for _ in GG for p in GG[rng.randrange(len(GG))]]
            try: ks.append(kappa(s, cats))
            except ZeroDivisionError: pass
        ks.sort(); n = len(ks)
        res.append([seed, r4(ks[int(.025 * n)]), r4(ks[int(.975 * n) - 1]), r4(sum(k > .9999 for k in ks) / n)])
    seeds["ties_out" if drop else "ties_in"] = {"units": len(GG), "comparisons": sum(map(len, GG)), "by_seed": res,
                                                "lo_range": [min(r[1] for r in res), max(r[1] for r in res)],
                                                "hi_range": [min(r[2] for r in res), max(r[2] for r in res)],
                                                "perfect_range": [min(r[3] for r in res), max(r[3] for r in res)]}
out["two_raters_seeds"] = seeds

# 3. the rater monitor
per = collections.defaultdict(list)
for k, v in by.items():
    ex = {j: w for j, w in v.items() if j.startswith("expert")}
    for j in ex:
        n = sum(1 for o in ex if o != j); a = sum(ex[j] == ex[o] for o in ex if o != j)
        if n: per[j].append((n, a))
R = sorted((sum(a for n, a in L) / sum(n for n, a in L), j) for j, L in per.items() if sum(n for n, a in L) >= 40)
med = statistics.median(r[0] for r in R)


def boot(L, B, seed):
    rng = random.Random(seed)
    return sorted(sum(a for n, a in s) / sum(n for n, a in s) for s in ([L[rng.randrange(len(L))] for _ in L] for _ in range(B)))


below = 0
for p, j in R:
    v = boot(per[j], 2000, 5)
    below += v[int(.975 * 2000) - 1] < med
lo = R[0][1]; v = boot(per[lo], 20000, 5); a = 0.05 / len(R) / 2
out["rater_monitor"] = {"experts": len(R), "median": r4(med), "lowest": lo, "lowest_ci": [r4(v[int(.025 * 20000)]), r4(v[int(.975 * 20000) - 1])],
                        "intervals_below_median": below, "expected_by_chance": r4(len(R) * 0.025),
                        "lowest_bonferroni_hi": r4(v[int((1 - a) * 20000) - 1])}

# 4. ordinal distances (Krippendorff): delta(c, k) = (sum of pooled counts from c to k, minus half of n_c and n_k)^2
n = collections.Counter()
for k, vv in by.items():
    if k[0] != 1: continue
    ex = [w for j, w in vv.items() if j.startswith("expert")]
    if len(ex) >= 2: n.update(ex)
nA, nT, nB = n["A"], n["T"], n["B"]
dAT = ((nA + nT) / 2) ** 2; dTB = ((nT + nB) / 2) ** 2; dAB = (nA / 2 + nT + nB / 2) ** 2
out["ordinal"] = {"n_A": nA, "n_T": nT, "n_B": nB, "AT_root": (nA + nT) / 2, "TB_root": (nT + nB) / 2, "AB_root": nA / 2 + nT + nB / 2,
                  "AT_over_AB": r4(dAT / dAB), "TB_over_AB": r4(dTB / dAB)}
json.dump(out, open(os.path.join(HERE, "out", "round2.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
