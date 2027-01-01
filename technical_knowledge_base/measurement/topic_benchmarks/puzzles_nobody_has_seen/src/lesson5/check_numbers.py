"""Recomputes the derived numbers of the page and looks for them in the built text. usage: python3 check_numbers.py (after build.sh and count.py)"""
import html, json, os, re, subprocess, sys
from math import comb, sqrt
H = os.path.dirname(os.path.realpath(__file__)); page = open(f'{H}/../../index.html').read()
code = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<pre[^>]*id="px-code">(.*?)</pre>', page, re.S)[1])); out = html.unescape(re.search(r'<pre[^>]*id="px-out">(.*?)</pre>', page, re.S)[1])
txt = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<(script|style).*?</\1>', '', page, flags=re.S)))); bad = []
def ok(name, cond, *words):
    for w in words: cond = cond and w in txt
    print('ok  ' if cond else 'BAD ', name); cond or bad.append(name)
ok('the printed program gives the printed output', subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True).stdout.strip() == out.strip())
C = json.load(open(f'{H}/out/counts.json')); e = C['arc1_evaluation']
ok('evaluation counts', (e['three_examples'], e['hand_back']['grids'], e['hand_back']['mean_cells'], e['hand_back']['from_90'], e['hand_back']['exact']) == (218, 277, 77.8, 72, 0), 'The 400 puzzles have 419 test inputs', '218 (2; 7)', '77.8%')
ok('search counts', [C[k]['search']['found'] for k in C] == [10, 0, 0] and len(C['arc1_training']['search']['solved']) == 10, 'It solves 10 of the 400')
T = {t['id']: t for t in json.load(open(f'{H}/../inputs/arc_tasks.json'))}['007bbfb7']
A = lambda g, i, j: g[i % 3][j % 3] if g[i // 3][j // 3] else 0
B = lambda g, i, j: g[i // 3][j // 3]
n = lambda f, p: sum(f(p['input'], i, j) == p['output'][i][j] for i in range(9) for j in range(9))
ok('rule A and rule B', n(B, T['train'][0]) == 67 and all(n(A, p) == 81 for p in T['train'] + T['test']), '67 cells are right, 83%')
ok('5 to the 9', 5**9 == 1953125, '1,953,125')
ok('cost', round(2.11 / .059) == 36 and round(4560 / 26.8) == 170 and round(87.5 - 75.7, 1) == 11.8)
ok('error bar of 32 of 100', round(196 * sqrt(.32 * .68 / 100)) == 9)
ok('game by hand', round(100 * (1.15 + 2 * .25 + 3) / 6, 1) == 77.5 and round(600 / 21, 1) == 28.6 and round(1 / 2.4**2, 3) == .174, '77.5%', '28.6%', '0.174')
ok('people', round(100 * 145 / 342) == 42)
p = lambda won, lost: 2 * sum(comb(won + lost, k) for k in range(won, won + lost + 1)) / 2**(won + lost)
ok('card: Osier', p(29, 15) < .05 < p(30, 16) and p(32, 18) < .07 and 102 - 88 == 14, 'at most 44 puzzles')
ok('card: Sedge', p(13, 4) < .05 < p(14, 5) and 97 - 88 == 9, 'at most 17')
hyper = sum(comb(32, x) * comb(88, 18 - x) for x in range(3)) / comb(120, 18)
ok('card: at most 2 shared misses', 32 + 18 - 2 * 3 == 44 and round(100 * hyper) == 9, 'about 9 of 100 cases')
ok('interview: 6 to 0, 9 to 3', p(6, 0) < .05 < p(9, 3))
R = json.load(open(f'{H}/../inputs/arcprize_2026-12-21.json')); v = lambda k, name: next(r for r in R[k]['rows'] if r[0] == name and r[1] == 'Semi_Private')
ok('Gemini 3.1 Pro', v('v1', 'Gemini 3.1 Pro (Preview)')[2] == 98 and v('v3', 'Gemini 3.1 Pro (Preview)')[2] == .42, '0.42%')
ok('28 entries at 98.5', sum(r[2] == 98.5 for r in R['v1']['rows']) == 28 == sum(r[2] == max(x[2] for x in R['v1']['rows']) for r in R['v1']['rows']), '28 entries alike')
a = {r[0].replace(' - Provider Adapter', ''): r[2] for r in R['v3']['rows'] if 'Provider Adapter' in r[0]}; s = {r[0]: r[2] for r in R['v3']['rows'] if 'Provider Adapter' not in r[0]}; gap = {k: a[k] - s[k] for k in a if k in s}
M = lambda n: v('v3', n)[2]
ok('0.51 to 54.8 to 99.95', (M('Claude Opus 4.6 (Max)'), M('GPT-6 Astra (High)'), M('GPT-6 Astra - Provider Adapter (High)')) == (.51, 54.82, 99.95) and round(54.82 - .51, 1) == 54.3 and round(99.95 - 54.8, 2) == 45.15)
ok('o3 at two prices', 33.5 * 80 == 2680 and 33.5 * 600 == 20100 and v('v1', 'o3 (Preview, Low) ¹')[3] == 200, '$201 per puzzle')
ok('ARC-AGI-2: 115 and 114.5 of 120, three entries', round(11500 / 120, 2) == 95.83 and round(11450 / 120, 2) == 95.42 and sum(r[2] == 95.83 for r in R['v2']['rows']) == 3 and v('v2', 'GPT-6.2 Astra (XHigh)')[3] == .4996)
ok('largest gap, and all 78 higher', max(gap, key=gap.get) == 'GPT-6 Astra (Low)' and len(gap) == 78 and min(gap.values()) > 0)
ok('six entries at 100%', sum(x == 100 for x in a.values()) == 6)
ok('best standard score', max(s[k] for k in s if k != 'Tufa Labs') == 86.56)
print(len(bad), 'problems'); sys.exit(bool(bad))
