"""round4.py: the numbers added in review round 4 (2026-12-23), stdlib only, seconds on one CPU.

Inputs: votes.json and gpt4_votes.json (mk_votes.py). Output: out/round4.json. Run: nice -n 15 python3 round4.py
1. GPT-4 against the experts, paired: at the same 892 turn-1 positions, GPT-4's credit minus the left-out expert's
   credit against the same majority of the other experts; bootstrap over comparisons (2,000 resamples, seed 5,
   the bootstrap's own random seed).
2. The robin plan (a plan, not a measurement): three votes on each of 155 comparisons, each vote scored 1 if
   robin-grpo wins, 0.5 for a tie, 0 if robin-dpo wins; the win rate is the mean score. Its 95% half-width
   1.96 sqrt(Var(comparison mean) / 155), with Var(comparison mean) = s2 / 3 + (2/3) cov, where s2 is one vote's
   variance and cov the covariance of two votes on the same comparison, both taken from MT-Bench's turn-1 expert
   votes (A coded as the win; A and B are almost equally common there, so the rate sits near 50%).
"""
import collections, json, os, random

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


items = []
for k, v in sorted(by.items()):
    if k[0] != 1: continue
    ex = [w for j, w in sorted(v.items()) if j.startswith("expert")]
    if len(ex) < 2: continue
    items.append([(maj_credit(ex[i], ex[:i] + ex[i + 1:]), maj_credit(G4[k], ex[:i] + ex[i + 1:])) for i in range(len(ex))])
n = sum(map(len, items)); E = sum(e for r in items for e, g in r) / n; G = sum(g for r in items for e, g in r) / n
rng = random.Random(5); d = []
for _ in range(2000):
    s = [items[rng.randrange(len(items))] for _ in items]; m = sum(map(len, s))
    d.append(sum(g - e for r in s for e, g in r) / m)
d.sort()
out["gpt4_minus_expert"] = {"positions": n, "comparisons": len(items), "expert": r4(E), "gpt4": r4(G), "diff": r4(G - E),
                            "ci": [r4(d[50]), r4(d[1949])], "resamples": 2000, "seed": 5}

# 2. the robin plan
sc = {"A": 1.0, "T": 0.5, "B": 0.0}
votes = []; pairs = []
for k, v in by.items():
    if k[0] != 1: continue
    ex = [sc[w] for j, w in v.items() if j.startswith("expert")]
    if len(ex) < 2: continue
    votes += ex
    pairs += [(ex[i], ex[j]) for i in range(len(ex)) for j in range(len(ex)) if i != j]
mu = sum(votes) / len(votes); s2 = sum((x - mu) ** 2 for x in votes) / len(votes)
cov = sum((x - mu) * (y - mu) for x, y in pairs) / len(pairs)
var3 = s2 / 3 + 2 / 3 * cov
hw = lambda var, N: 1.96 * (var / N) ** 0.5
out["robin_plan"] = {"comparisons": 155, "votes_per": 3, "mean_score": r4(mu), "vote_var": r4(s2), "cov_same_comparison": r4(cov),
                     "corr": r4(cov / s2), "var_comparison_mean": r4(var3), "half_width": r4(hw(var3, 155)),
                     "half_width_independent": r4(hw(s2 / 3, 155)), "half_width_identical": r4(hw(s2, 155))}
json.dump(out, open(os.path.join(HERE, "out", "round4.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
