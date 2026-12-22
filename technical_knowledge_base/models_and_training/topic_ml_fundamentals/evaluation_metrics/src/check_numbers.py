"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the page is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be in the Reading tab;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, os, re, sys, warnings
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
s = open(os.path.join(H, '../index.html')).read(); raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', s[s.index('id="t-read"'):s.index('id="t-adv"')], flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'))
load = lambda f: json.load(open(os.path.join(H, f))); world = load('../../src/world/numbers.json'); N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(*-?\d+(?:\.\d+)?\)*'; expr = rf'{num}(?: [×÷+-] {num})+'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|/|%)', line):
        if line[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/', '√') or m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; t = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(t) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', t)


c = N['counts']; assert c['held out'] == 1821 and c['urgent'] == 332
for k in ('silent', 'plain', 'better', 'better at 0.1'):
    for v in c[k]: on(v)
    on((c[k][0] + c[k][3]) / 1821, 3)
for v in N['cost'][:5] + [N['silent'], N['all'], N['chosen'], N['cost01_2']]: on(v + 1e-6)
for v in N['auc'] + N['ap'] + [N['rare_ap'], N['rare_auc'], N['loss'], N['loss2'], N['acc'], *N['range']['f1'], N['top'][1][1]]: on(v, 3)
assert N['cost'][3] == min(N['cost']) and sum(v == .1 for v in N['cheapest of T by inbox']) == 7 and N['cheapest of T by inbox'].count(.05) == 1 and N['cost'][3] < .51 * N['cost'][0]
assert abs(N['auc2'] - N['auc'][1]) < 1e-12 and N['acc'] == N['acc2'] and [round(v, 2) for v in N['range']['chosen_t']] == [.06, .17] and round(N['held']) == 1778 and round(N['share'], 2) == .18
f, r = N['full_counts'], N['rare_counts']; on(f[0], 1); on(f[1], 1); on(r[0], 1); assert f[1] == r[1] and abs(f[0] / 10 - r[0]) < 1e-9; share = (r[0] + r[2]) / sum(r); assert round(share, 2) == .02
on(f[0] / (f[0] + f[1]), 2); on(r[0] / (r[0] + r[1]), 2); on(f[0] / (f[0] + f[2]), 2); on(f[1] / (f[1] + f[3]), 3)
assert round(100 * N['top'][0][0]) in (77, 78) and round(100 * N['top'][1][0]) == 99 and round(f[0] + f[2]) == 317
for g in N['groups']:
    for v in (g[3], g[4], g[6], g[7]): on(v, 2)
e = np.array([5, -11, 7, -1, 374.]); t = np.array([24, 22, 54, 60, 435.]); on(abs(e).mean(), 1); on((e ** 2).mean() ** .5, 1); assert (e ** 2).sum() == 140072 and t.mean() == 119 and round(1 - (e ** 2).sum() / ((t - 119) ** 2).sum(), 2) == -.11 and round(79.6 / 6) == 13 and round((e ** 2).mean() ** .5 / 7) == 24 and round(7 / 6, 1) == 1.2
assert ((t - 119) ** 2).sum() == 125996
sg = lambda z: 1 / (1 + np.exp(-z)); on(sg(2.5), 3); on(sg(1), 2); on(sg(2), 2); on(1 / np.log2(11), 3); on(1 / np.log2(3), 3); on(5 / 45, 3)
lab = load('inputs/recompute.json')['sst2']['rare']['lr']; on(lab['prec'], 3); on(lab['rec'], 3); on(28 / 36, 3); on(28 / 45, 3)
adv = html.unescape(re.sub(r'<[^>]+>', '', s[s.index('id="t-adv"'):])); d = load('inputs/sst2_scores.json'); y = np.array([int(v) for v in d['y']]); p = np.array(d['p']['lr'], float); b = np.minimum((p * 10).astype(int), 9)
assert '0.15, 0.25 and 0.86' in adv and '0.08, 0.13 and 0.96' in adv and [(round(p[b == k].mean(), 2), round(y[b == k].mean(), 2)) for k in (1, 2, 8)] == [(.15, .08), (.25, .13), (.86, .96)]
gl = load('inputs/recompute.json')['glass']; assert round(sum(gl['per_class_f1']) / 5, 3) == .679 and round(gl['weighted']['f'] * 214 / 197, 3) == .679 and round(gl['macro']['f'], 3) == .566
v = [np.cumsum(np.isin(np.arange(8), c)) / np.arange(1, 9) for c in __import__('itertools').combinations(range(8), 3)]; assert np.allclose(np.mean(v, 0), 3 / 8)      # a random order: 3/8 on average, wherever you stop
assert round(np.trapezoid([1, 1, 1, 2 / 3, 3 / 4], [0, 1 / 3, 2 / 3, 2 / 3, 1]), 3) == .903 and '0.903' in adv
env = {}
for k in ('b1', 'b2'):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), warnings.catch_warnings(): warnings.simplefilter('ignore'); exec(B[k]['code'], env)
    if out.getvalue() != B[k]['out']: fail('OUTPUT DIFFERS', k)
    for which in ('code', 'out'):
        m = re.search(rf'<pre [^>]*data-{which}="{k}">(.*?)</pre>', s, re.S); done['numbers'] += 1
        if html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).rstrip() != B[k][which].rstrip(): fail('PAGE DIFFERS', k, which)
print(done, 'problems', bad); sys.exit(bool(bad))
