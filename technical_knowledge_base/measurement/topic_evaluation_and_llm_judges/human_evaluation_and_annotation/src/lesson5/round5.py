"""round5.py: the numbers added in review round 5 (2026-12-23), stdlib only, seconds on one CPU.

Input: votes.json (mk_votes.py). Output: out/round5.json. Run: nice -n 15 python3 round5.py
1. The robin plan within one chatbot pair: each turn-1 expert vote scored 1 (A wins), 0.5 (tie), 0 (B wins) and
   centred on its own chatbot pair's mean, so spread between pairs of very different strength is left out; the
   covariance of two votes on the same comparison and the half-width 1.96 sqrt((s2/3)(1 + 2 r) / 155).
2. The median rater against pooled agreement: pooled over both turns, and the median over all 58 experts.
3. Two-vote comparisons in the leave-one-out reference (turn 1).
"""
import collections, itertools, json, math, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, "votes.json")))["votes"]
r4 = lambda x: round(x, 6)
by = collections.defaultdict(dict)
for t, q, a, b, w, j in V:
    by[(t, q, a, b)][j] = w
sc = {"A": 1.0, "T": 0.5, "B": 0.0}
U = [(k, [sc[w] for j, w in v.items() if j.startswith("expert")]) for k, v in by.items() if k[0] == 1]
U = [(k, u) for k, u in U if len(u) >= 2]
allv = [x for k, u in U for x in u]; mu = statistics.mean(allv); s2 = statistics.pvariance(allv)
pairs = [(k, x, y) for k, u in U for x, y in itertools.combinations(u, 2)]
cov = sum((x - mu) * (y - mu) for k, x, y in pairs) / len(pairs)
g = collections.defaultdict(list)
for k, u in U: g[k[2:]].extend(u)
m = {p: statistics.mean(v) for p, v in g.items()}
cw = sum((x - m[k[2:]]) * (y - m[k[2:]]) for k, x, y in pairs) / len(pairs)
vw = statistics.mean([(x - m[k[2:]]) ** 2 for k, u in U for x in u])
rw = cw / vw
hw = lambda v, r: 1.96 * math.sqrt(v / 3 * (1 + 2 * r) / 155)
out = {"robin_plan_within": {"chatbot_pairs": len(g), "vote_var_all": r4(s2), "corr_all": r4(cov / s2), "vote_var_within": r4(vw),
                             "corr_within": r4(rw), "var_mean3_at_s2": r4(s2 / 3 * (1 + 2 * rw)), "half_width": r4(hw(s2, rw)),
                             "half_width_between_too": r4(hw(s2, cov / s2))}}
med = {}
for name, turns in (("turn1", {1}), ("both", {1, 2})):
    per = collections.defaultdict(lambda: [0, 0]); P = A = 0
    for k, v in by.items():
        if k[0] not in turns: continue
        ex = {j: w for j, w in v.items() if j.startswith("expert")}
        for x, y in itertools.combinations(ex.values(), 2): P += 1; A += x == y
        for j in ex:
            for o in ex:
                if o != j: per[j][0] += 1; per[j][1] += ex[j] == ex[o]
    R = [a / n for n, a in per.values() if n >= 40]; R2 = [a / n for n, a in per.values()]
    med[name] = {"pooled": r4(A / P), "median_40": r4(statistics.median(R)), "raters_40": len(R), "median_all": r4(statistics.median(R2)), "raters_all": len(R2)}
out["median_rater"] = med
two = [u for k, u in U if len(u) == 2]
out["loo_two_vote"] = {"comparisons": len(two), "of": len(U), "positions": 2 * len(two), "of_positions": len(allv)}
json.dump(out, open(os.path.join(HERE, "out", "round5.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
