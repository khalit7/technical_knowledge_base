"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the page is worked out again, at its printed precision;
2. numbers of the world's numbers.json, out/numbers.json and out/wine.json are formatted and must be on the page;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-'))
load = lambda f: json.load(open(os.path.join(H, f))); world = load('../../src/world/numbers.json'); W = {k: v['value'] for k, v in world['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json'); G = load('out/wine.json')
bad = 0; done = dict(chains=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'; expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷]|/|%| billion)', line):
        if line[:m.start()].rstrip()[-1:] in ('×', '÷', '+', '-', '/'): continue
        if m.group(1).count('(') != m.group(1).count(')'): continue
        v = eval(m.group(1).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.002 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def has(*ss):
    for s in ss:
        done['numbers'] += 1
        if s not in page: fail('NOT ON PAGE', s)


near = lambda a, b, tol=1e-9: np.allclose(a, b, atol=tol, rtol=0)
# sections 1, 2 and 6: the four times
assert W['times.w'] == 14 and W['times.b'] == 5 and near([W['times.mse'], W['times.mean_only_mse']], [49, 294]) and str(W['times.r2']) == '5/6' and near(W['times.XtX'], [[30, 10], [10, 4]]) and near(W['times.Xty'], [470, 160])
assert N['start']['mse'] == 78 and near(N['start']['slopes'], [-25, -6])
for i, w, b, L in N['descent']:
    if i in (1, 10, 100): on(w, 2); on(b, 2 if i > 1 else 1); on(L, 2)
    if i == 1000: assert round(w, 2) == 14 and round(b, 2) == 5 and round(L, 2) == 49
x, y = np.array([1, 2, 3, 4.]), np.array([24, 22, 54, 60.]); assert ((y - 12 * x - 12) ** 2).mean() == 58
u = N['units']; assert [u[k]['steps to 49.1'] for k in u] == [4990, 65, 1] and near([u[k]['first slopes'] for k in ('words', 'tens of words')], [[-250, -6], [-25, -6]]) and round(u['scaled']['first slopes'][0], 1) == -8.9
s = (x - 2.5) / x.std(); sw, sb, sl = u['scaled']['one step of 0.5']; e0 = 10 * x + 12 - y; assert near(10 * x.std() * s + 37, 10 * x + 12) and near([2 * (e0 * s).mean(), 2 * e0.mean()], [2 * (10 * x.std() - sw), -6]); assert [2 * (v ** 2).mean().round(9) for v in (10 * x, x, s)] == [1500, 15, 2] and round(sw, 2) == round(1.4 * 11.18, 2) == 15.65 and round(2 / 1500, 4) == .0013; on(10 * x.std(), 2); on(sw - 10 * x.std(), 2); on(2 * (sw - 10 * x.std()), 2); assert near([sb, sl], [40, 49]) and round(sw, 2) == 15.65 and near(sw * s + 40, 14 * x + 5); has('4990', '15.65', '11.18'); assert round(u['words']['best step'], 5) == .00133 and round(u['tens of words']['best step'], 3) == .115 and round(u['scaled']['best step'], 2) == .48
o = N['one_step_in_words']; assert near([o[0][1:3], o[1][1:3]], [[3.5, 12.06], [1.25, 12.006]]); on(o[0][3]); on(o[1][3], 1); has('12.06', '12.006'); assert N['centred']['words'][0] == 143 and round(N['centred']['words'][1], 4) == .0078 and N['centred']['tens of words'][0] == 2
# sections 3 to 5: minutes in the inbox
t = N['two_clues']; assert t['messages'] == 4160 and t['held out'] == 1840; has(f"{t['w'][0]:.2f} × words + {t['w'][1]:.1f} × damaged + {t['b']:.1f}"); on(t['sd'][0], 2); on(t['sd'][1], 3); on(t['per sd'][0], 1); on(t['per sd'][1], 1)
for v in (N['words_only']['rmse'], N['topic_as_number']['rmse'], N['one_hot']['rmse'], N['noise_rmse']): on(v, 2)
for v in N['one_hot']['w'][1:] + [N['one_hot']['b']]: on(v, 1)
assert N['one_hot_all_five']['same guesses'] < 1e-9 and N['one_hot_all_five']['rank, columns'] == [6, 7] and round(N['one_hot']['w'][0], 2) == 1.37
for r in N['twins'][:6]: on(r[0], 2); on(r[1], 2); on(r[2], 3); on(round(r[1], 2) + 5.6 * round(r[2], 3), 2)
assert max(abs(r[4] - r[5]) for r in N['twins']) < .05; assert round(N['words_only']['rmse'], 2) - round(N['one_hot']['rmse'], 2) - 1.41 < 1e-9 and round(round(N['words_only']['rmse'], 2) - round(N['noise_rmse'], 2), 2) == 1.42
lo, hi = N['twins_range_30']; [on(v, 2) for v in (lo[0], hi[0], lo[1], hi[1])]; assert abs(N['twins'][0][4] - 16.8) < .05 and abs(N['twins'][0][5] - 16.8) < .05 and sum(r[2] < 0 for r in N['twins'][:6]) == 4
t30 = np.array(N['topics_30']); gain = t30[:, :1] - t30[:, 1:3]; assert gain[:, 0].max() <= .105 and round(gain[:, 0].max(), 2) == .10; on(gain[:, 1].min(), 2); on(gain[:, 1].max(), 2)
[on(v, d) for k, d in ((3, 2), (4, 1)) for v in (t30[:, k].min(), t30[:, k].max())]
# sections 7 and 8: the eight messages
X, Y = np.array(W['eight.X'], float), np.array(W['eight.y'], float); sig = lambda z: 1 / (1 + np.exp(-z)); q = sig(X @ [1, 2] - 8); assert near(q, W['model.q'], 6e-4)
for v in q: on(v, 3)
for z in (1, 2, 3): on(np.exp(z), 2)
g = N['line_on_labels']; [on(abs(v), 3) for v in g['w']]; on(g['guesses']['Nadia'], 2); on(g['guesses']['Tom'], 2); on(g['14 hours, 3 marks'], 2); on(np.exp(2), 2); assert round(sig(2) - sig(1), 3) == .150 and round(sig(3) - sig(2), 3) == .072
on(W['model.loss'], 3); [on(-np.log(p), 3) for p in (q[1], 1 - q[7])]
for r in N['update_rows']: [on(v, 3) for v in (r[4], r[6], r[7] if r[7] else 1.888, r[8] if r[8] else .556)]
for v in N['update_sums']: on(v, 3); on(v / 8, 3)
on(N['nudge']['loss'], 6); on(N['nudge']['loss at -2.499'], 6); T = {r[0]: r for r in N['more_updates']}; assert [T[k][5] for k in (0, 1, 10, 100, 100000)] == [3, 1, 2, 2, 2] and near(T[100000][1:4], T[200000][1:4])
for k in (0, 1, 10, 100, 100000): on(T[k][4], 3)
for v in T[1][1:4] + T[100000][1:4]: on(v, 3)
hug = lambda w, b, i: float(-np.log(sig(X[i] @ w + b)) if Y[i] else -np.log(1 - sig(X[i] @ w + b)))
on(hug(T[1][1:3], T[1][3], 7), 3); on(hug(T[100000][1:3], T[100000][3], 1), 3); on(hug(T[100000][1:3], T[100000][3], 7), 3)
for i in (2, 4): on(hug(T[1][1:3], T[1][3], i), 3); on(hug(T[100000][1:3], T[100000][3], i), 3)
worse = [i for i in range(8) if hug(T[100000][1:3], T[100000][3], i) > hug(T[1][1:3], T[1][3], i)]; assert worse == [1, 4]   # Omar and Rosa
for i, z0 in enumerate((-.5, -2.5, -1.5, -5, -4, -5.5, -4.5, -2)): assert X[i] @ [.5, 1] - 7 == z0
for k in (0, 1, 100000):
    for i in (1, 7, 2, 4): on(hug(np.array(T[k][1:3]), T[k][3], i), 3)
for r in N['without_hugo'][1:]: [on(v, 3) for v in r[1:4]]; on(r[1], 2); on(r[4], 4)
js = open(os.path.join(H, 'parts/23_js_ll_figs.js')).read()
for k in (1, 10, 100, 100000):
    if not all(f'{v:.7f}'.rstrip('0').replace('0.', '.', 1) in js for v in map(abs, T[k][1:4])): fail('FIGURE 8 DIFFERS', k, T[k][1:4])
# scikit-learn's objective: the SUM of the losses + half the squared weights (alpha 1), minimised here by Newton's method
A8 = np.c_[X, np.ones(8)]; R = np.diag([1, 1, 0.]); v = np.zeros(3)
for _ in range(100): p8 = sig(A8 @ v); v = v - np.linalg.solve((A8.T * (p8 * (1 - p8))) @ A8 + R, A8.T @ (p8 - Y) + R @ v)
for k in v: on(k, 3)
# sections 9 to 11
assert W['model.counts'] is not None; z = X @ [1, 2] - 8; assert ((z > 0) & (Y == 1)).sum() == 3 and ((z > 0) & (Y == 0)).sum() == 1 and ((z > 2.5) & (Y == 1)).sum() == 2 and ((z > 2.5) & (Y == 0)).sum() == 0; on(sig(2.5), 3)
assert (np.array([[-1, 2, -1], [2, 0, -1], [-1, 0, 3]]) @ [1, 1, 0]).tolist() == [1, 2, -1]; m = N['softmax']; on(m['total'], 3); [on(v, 3) for v in m['e'] + m['q']]; assert near(np.exp(3) / (np.exp(3) + np.exp(2)), sig(1)); assert N['corner_product'] == [-1, 1, 1, -1]
M = world['measured']['table']['models']; rows = ('always "not urgent"', 'logistic regression', 'line with three made-up clues', 'best possible')
for k in rows: has(f"{100 * M[k]['mean'][0]:.1f}%"); on(M[k]['mean'][1], 3); assert .0065 <= M[k]['sd'][0] <= .0135 and .0135 <= M[k]['sd'][1] <= .0195
p = N['inbox_products']['per unit']; on(p[1], 2); on(p[7], 2); on(p[1], 3); on(p[7], 3); assert round(p[1] + p[7], 2) == .35
for r in N['urgent_by_wait']['rows']: has(f'{100 * r[3]:.0f}%')
has('42%', '10%', '0.4%'); assert [round(r[6], 3) for r in N['urgent_by_wait']['rows']] == [.422, .096, .004, 0, 0, 0]
# Advanced
on(100 * .75, 0); on(100 * .9, 0); on(100 * 27 / 28, 1); [has(f'{100 * v:.2f}%') for v in (G['shared']['raw'][0], G['shared']['standardised'][0], G['separate']['raw'][0])]; on(G['shared']['raw'][1], 2); on(G['separate']['raw'][1], 3); on(G['shared']['standardised'][1], 4); on(G['condition']['minmax']); on(G['condition']['standardised']); assert round(G['condition']['raw'] / 1e8, 1) == 1.6
assert round(896 * 151936 / 1e6) == 136 and round(8 * 4096 * 151936 / 1e9, 1) == 5.0 and round(8 * 4096 * 151936 * 4 / 1e9, 1) == 19.9
for v in N['versions'].values(): has(v.split('+')[0])
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
