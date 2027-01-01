"""The IFEval numbers of section 7, from the kept verdicts of the official checker on our small model (../../../src/world/runs/grades/ifeval.json,
written by src/world/runs/grade_ifeval.py). Each answer: [key, [strict verdict per rule], [lenient verdict per rule]]. Writes ifeval_tables.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(H + '/../../../src/world/runs/grades/ifeval.json'))['answers']
pm = lambda k, n: round(196 * (k / n * (1 - k / n) / n) ** .5, 1); row = lambda k, n: dict(right=k, of=n, pct=round(100 * k / n, 1), pm=pm(k, n))
out = {'prompt_strict': row(sum(all(s) for _, s, l in A), len(A)), 'prompt_lenient': row(sum(all(l) for _, s, l in A), len(A))}
for i, w in ((1, 'strict'), (2, 'lenient')): out['rule_' + w] = row(sum(sum(map(bool, a[i])) for a in A), sum(len(a[i]) for a in A))
for n in (1, 2, 3): g = [a for a in A if len(a[1]) == n]; out[f'rules_{n}'] = row(sum(all(a[1]) for a in g), len(g))
out['only_lenient'] = sum(all(l) and not all(s) for _, s, l in A); out['only_strict'] = sum(all(s) and not all(l) for _, s, l in A)
json.dump(out, open(H + '/ifeval_tables.json', 'w'), indent=1); print(out)
