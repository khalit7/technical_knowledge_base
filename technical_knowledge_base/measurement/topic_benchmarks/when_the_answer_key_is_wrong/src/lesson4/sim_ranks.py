"""How much do scores and ranks move by the choice of questions alone? (section 3, Advanced A2; after the course's expert review, 2027-01-01)
Ten invented models have the HELM scores of MMLU-Redux's Table 2 on all questions of a subject, and NO question is faulty. Then a random part of the questions is kept, as many as there are good ones.
Assumption: models partly find the same questions hard (rho: the share of a common difficulty). Answers are drawn for 3,000 rounds. Run: python3 sim_ranks.py"""
import json, math, os, random, statistics as st
from statistics import NormalDist as N
H = os.path.dirname(os.path.realpath(__file__)); J = lambda f: json.load(open(f'{H}/../inputs/{f}'))
T, size, sub = J('tables.json')['REDUX_T2'], J('mmlu_test_sizes.json')['test_n'], J('redux_all.json')['subjects']; random.seed(1)
rank = lambda z: [1 + sum(w > y for w in z) for y in z]
for i, k in ((0, 'virology'), (1, 'logical_fallacies'), (3, 'professional_law')):
    p, rise, n, m = [v[i][0] for v in T.values()], [round(100 * (v[i][2] - v[i][0])) for v in T.values()], size[k], sub[k]['ok']
    for rho in (.5, .7, .85) if k != 'professional_law' else (.7,):
        ch, move = [], [[] for _ in p]
        for _ in range(3000 if n < 1000 else 300):
            L = [random.gauss(0, 1) for _ in range(n)]
            X = [[math.sqrt(rho) * l + math.sqrt(1 - rho) * random.gauss(0, 1) < c for l in L] for c in (N().inv_cdf(q) for q in p)]
            b, a = [sum(x) for x in X], [sum(x[:m]) for x in X]; ch.append(sum(u != v for u, v in zip(rank(b), rank(a))))
            for g, x, y in zip(move, a, b): g.append(100 * (x / m - y / n))
        lim = [1.96 * st.pstdev(g) for g in move]
        print(f'{k}: {m} of {n}, common difficulty {rho}: ranks changed on average {st.mean(ch):.1f} of 10; one score moves by up to {min(lim):.1f} to {max(lim):.1f} points (95%); real changes {rise}; not beyond chance: {sum(abs(r) <= l for r, l in zip(rise, lim))}')
