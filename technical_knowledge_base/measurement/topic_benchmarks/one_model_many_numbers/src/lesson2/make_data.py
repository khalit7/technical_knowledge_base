"""Writes ../parts/40_js_mn_data.js (the figures' numbers) from our runs (../../../src/world/runs), the two extracts and the makers' counts in inputs/. Shows a few derived numbers."""
import json, os
from collections import Counter
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, '../../../src/world/runs')
T = json.load(open(f'{R}/numbers.json'))['think']; G = json.load(open(f'{R}/grades/think.json'))
arc = {e['name']: e for e in json.load(open(f'{H}/inputs/arc_agi_3.json'))}; tb = json.load(open(f'{H}/inputs/tbench_4_1.json')); mx = json.load(open(f'{H}/inputs/arxivmath_nov_2026.json'))
fast, think = T['fast'], T['think']; L = ('256', '512', '1024', '2048', '4096', '8192')
D = dict(limit=dict(at=[int(x) for x in L], fast=[fast['under_limit'][x]['pct'] for x in L[:4]], think=[think['under_limit'][x]['pct'] for x in L]),
         effort=[{k: r[k] for k in ('effort', 'passed', 'pct', 'cost')} for e in ('low', 'medium', 'high', 'xhigh', 'max') for r in tb if r['model'] == 'GPT-6 Astra' and r['effort'] == e],
         five=dict(one=fast['each_try']['pct'], vote=fast['majority_of_5']['pct'], any=fast['any_of_5']['pct'], all=fast['all_5']['pct']), runs=fast['single_runs'], math={k: mx[k] for k in ('problems', 'right', 'refused')})
open(f'{H}/../parts/40_js_mn_data.js', 'w').write('// written by src/lesson2/make_data.py; do not edit by hand\nwindow.MND=' + json.dumps(D, separators=(',', ':')) + ';\n')
if __name__ == '__main__' and 'show' in os.environ:
    f = [(x[0], g) for _, g, v in G['fast'] for x in v if x[0]]; t = [(v[0][0], g) for _, g, v in G['think'] if v[0][0]]
    print('finished and right: fast', sum(a == g for a, g in f), 'of', len(f), ' think', sum(a == g for a, g in t), 'of', len(t))
    c = Counter(sum(x[0] == g for x in v) for _, g, v in G['fast']); print('questions by number of right tries', sorted(c.items()))
    mixed = [(g, v) for _, g, v in G['fast'] if 0 < sum(x[0] == g for x in v) < 5]; w = lambda v: Counter(x[0] for x in v if x[0]).most_common(1)[0][0]
    print('mixed', len(mixed), 'with an unfinished try', sum(any(x[0] is None for x in v) for g, v in mixed), 'vote right there', sum(w(v) == g for g, v in mixed if any(x[0] is None for x in v)), 'vote right in all mixed', sum(w(v) == g for g, v in mixed)); print(D)
