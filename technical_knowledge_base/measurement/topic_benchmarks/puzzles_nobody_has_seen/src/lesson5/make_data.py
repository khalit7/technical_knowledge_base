"""Writes parts/40_js_px_data.js, the numbers behind the figures: the five real puzzles (inputs/arc_tasks.json), the leaderboard rows (inputs/arcprize_2026-12-21.json), and the 216 chains on our two puzzles (search.py)."""
import json, os, re, sys
from itertools import product
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H); import search
I = lambda f: json.load(open(f'{H}/../inputs/{f}'))
src = open(f'{H}/search.py').read(); grid = lambda s: [[int(c) for c in r] for r in s.split()]
fits = []
for name, shown, test in re.findall(r"'([AB])': \(\[(.*?)\], '([\d ]+)'\)", src, re.S):
    ex = [[grid(x) for x in e.split('>')] for e in re.findall(r"'([^']+)'", shown)]
    fits.append([name, ''.join(str(sum(search.run(c, a) == b for a, b in ex)) for c in product(search.moves, repeat=3))])
assert len(fits) == 2 and all(len(f[1]) == 216 for f in fits)
B = I('arcprize_2026-12-21.json')
cost = [[r[0], r[2], r[3]] for r in B['v1']['rows'] if not r[0].startswith(('Human', 'o3 (Preview'))]
def best(v, keep):
    out, top = [], -1
    for r in sorted((r for r in B[v]['rows'] if r[1] == 'Semi_Private' and r[5] and 'Human' not in r[0] and keep(r[0])), key=lambda r: (r[5], r[2])):
        if r[2] > top: top = r[2]; out.append([r[5], r[2], r[0]])
    return out
# Two dates of the file are those of the contest's year, not of the entry: the program of 2020 (Icecuber) is drawn at 2020, NVARC (winner of 2025, dated 2024 in the file) is left out of the steps.
lines = dict(v1=best('v1', lambda n: True), v2=best('v2', lambda n: n != 'NVARC'), v3=best('v3', lambda n: True), v3s=best('v3', lambda n: 'Provider Adapter' not in n))
lines['v1'][0][0] = '2020-05-27'
old = [x for x in lines['v2'] if x[0] < '2025-03-24']; lines['v2'] = [['2025-03-24', *old[-1][1:]]] + lines['v2'][len(old):]   # older models were run again when ARC-AGI-2 came out
T = [dict(id=t['id'], v=t['v'], train=[dict(input=p['input'], output=p['output']) for p in t['train']], test=[t['test'][0]]) for t in I('arc_tasks.json')]
open(f'{H}/../parts/40_js_px_data.js', 'w').write('// Written by lesson5/make_data.py\nwindow.PXD=' + json.dumps(dict(tasks=T, fits=fits, cost=cost, lines=lines), separators=(',', ':'), ensure_ascii=False) + ';\n')
