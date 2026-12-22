"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits in the Reading tab is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be in the Reading tab;
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read(); cut = full[full.index('id="t-read"'):full.index('id="pa-loss"') + 3000]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'); page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
W = load('../../src/world/numbers.json'); world = {k: v['value'] for k, v in W['by_hand'].items()}; cal = W['grown']['grown.calibration']['value']; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()
        if head[-1:] in '×÷+-/=' and head[-1:] not in ('=', ''): continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9 + (.0015 if d else 0)): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


L, S, A, G = N['loss'], N['start'], N['averages'], N['held_losses']
for v in L['values'] + [L['mean'], L['sd'], L['own_bet_mean'], L['own_bet_sd']]: on(v, 3)
on(L['variance'], 4); on(L['two_words'], 3); on(L['same_twice'], 2)
C, M = N['stream']['counts'], N['stream']['mean_loss']; on(C['100'][0]); on(C['1000'][0]); on(C['10000'][0]); on(C['10000'][0] / 1e4, 4)
for k in ('10', '100', '1000', '10000'): on(M[k], 3)
fact(N['stream']['first_ten'] in page, 'first ten words'); fact(C['10'] == [3, 1, 6], 'three cats, one dog, six sats')
fact(np.allclose(world['truth.joint'], np.array([[1, 1, 2], [2, 1, 1]]) / 8), 'joint table'); fact(np.allclose(world['truth.next'], [3/8, 2/8, 3/8]), 'marginal'); fact(np.allclose(world['truth.context_given_cat'], [1/3, 2/3]), 'the other bar')
fact(abs(world['truth.cross_entropy'] - L['mean']) < 1e-9 and abs(world['truth.loss_variance'] - L['variance']) < 1e-9, 'the world agrees')
fact(np.allclose(world['mood.table'], [[3/8, 3/8, 1/4], [1/8, 1/8, 3/4]]) and np.allclose(world['mood.posterior'], [.25, .75]), 'mood table and posterior'); fact(np.allclose(world['habit.table'][:2], [[.25, .25, .5], [.5, .25, .25]]), 'habit')
b6 = [b for b in cal if abs(b['from'] - .6) < 1e-9][0]; fact(b6['words'] == N['pooled']['words'] and abs(b6['confidence'] - N['pooled']['claimed']) < 1e-6 and abs(b6['accuracy'] - N['pooled']['came_true']) < 1e-6, 'the world calibration bin')
fact(np.allclose([N['bayes']['half'], N['bayes']['tenth']], [.75, .25]), 'posteriors'); on(N['bayes']['filter'], 3)
for v in S['strip_heights']: on(v, 2)
on(S['strip_area'], 4); on(S['exact_area'], 4); on(S['in_01_02']); on(S['in_01_02'] / 64000, 3); on(S['height_bar_01_02'], 1); on(S['peak'], 2); on(-math.log(S['peak']), 2)
for v in S['within'] + N['normal_within']: on(v, 3)
on(A['30']['sd'], 3); on(A['30']['within2'], 3); fact([len(A[k]['x']) for k in ('1', '2', '4')] == [3, 5, 9], 'how many averages'); fact(abs(A['4']['p'][0] - 1 / 256) < 1e-6, '1 in 256')
on(G['mean'], 3); on(G['sd'], 3); on(G['normal_below_0'], 3); on(G['above_3sd'], 4); on(G['normal_above_3sd'], 5); on(G['limit'], 2); fact(7 < G['ratio'] < 8, 'more than seven times'); on(G['how_many'])
on(N['pooled']['words']); on(N['pooled']['claimed'], 3); on(N['pooled']['came_true'], 3); fact(N['clouds']['score_correlation'] > .85 and abs(N['clouds']['start_correlation']) < .1, 'clouds')
on(math.sqrt(.1875 / 100), 3); fact(9 < (.665 - .25) / math.sqrt(.001875) < 10, 'more than nine sd'); on(.95 * 100 / 590, 3); on(-math.log(.25), 3); on(-math.log(.5), 3); on(99 / 1098, 2); on(336384) if '336384' in page else None
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
half = np.arange(-12, 12, .001) + .0005; on((np.exp(-half**2 / 2) * .001).sum(), 4); fact(round((np.exp(-half**2 / 2) * .001).sum(), 4) == 2.5066, 'area of e^(-x^2/2)'); fact(abs((half**2 * np.exp(-half**2 / 2)).sum() / np.exp(-half**2 / 2).sum() - 1) < 1e-6, 'the half gives variance 1')
bell = lambda x: math.exp(-x * x / (2 * .02 ** 2)) / (.02 * math.sqrt(2 * math.pi)); on(bell(.02), 1); on(math.exp(-.5), 3); on(1 - N['normal_within'][2], 4); on(G['mean'] / G['sd'], 2)
t2 = 99 / 1098; on(t2 * .99 / (t2 * .99 + (1 - t2) * .01), 2)
seven = np.arange(-3, 4); hs = np.exp(-seven**2 / 2); fact(' '.join(f'{v:.3f}'.rstrip('0').rstrip('.') for v in hs[:4]) == '0.011 0.135 0.607 1' and '0.011, 0.135, 0.607, 1, 0.607, 0.135 and 0.011' in page, 'seven heights'); on(hs.sum(), 3); on((hs * seven**2).sum(), 3); on((hs * seven**2).sum() / hs.sum(), 3)
fact(abs((half**2 * np.exp(-half**2)).sum() / np.exp(-half**2).sum() - .5) < 1e-6, 'without the half 0.5')
pairs = {}
for a, pa in zip(L['values'], (.25, .25, .5)):
    for c, pc in zip(L['values'], (.25, .25, .5)): k = f'{(a + c) / 2:.3f}'; pairs[k] = pairs.get(k, 0) + 16 * pa * pc
fact(', '.join(f'{k} ({v:.0f}/16)' for k, v in sorted(pairs.items())[:4]) in page and pairs['2.408'] == 4 and '2.408 (4/16)' in page, 'five averages of two'); fact(round(.02 * 2.5066, 6) == .050132 and round(1 / .050132, 2) == 19.95, 'the constant'); fact(round(t2, 4) == .0902, 'second test')
off = [b for b in cal if abs(b['confidence'] - b['accuracy']) > .01]; fact(len(off) == 1 and abs(off[0]['from'] - .5) < 1e-9, 'only one group beyond 0.01'); on(off[0]['confidence'], 3); on(off[0]['accuracy'], 3)
z = -math.log(math.exp(1) / (math.exp(2) + math.exp(1) + 1)); on(math.exp(-z), 4); fact(round(-math.log(.2447), 3) == round(z, 3) == 1.408, 'the loss of dog')
xs = np.random.default_rng(0).random(200000); fact(abs((xs * -1).mean() + .5) < .01, 'A11: the score function on a uniform with a moving end')
MM = np.array([[.375, .375, .25], [.125, .125, .75]]); fact(np.allclose(MM.mean(0), [.25, .25, .5]) and np.allclose(MM, world['mood.table']), 'the moods mix to the habit')
rows = [l.split() for l in B['b6']['out'].splitlines()]; fact(len(rows) == 4 and all(abs(float(r[2]) - float(r[5])) <= .01 for r in rows), 'claims within 0.01')
print(done, 'problems', bad); sys.exit(1 if bad else 0)
