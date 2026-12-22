"""Every chain of arithmetic in the lesson's own text, the numbers against out/*.json, the claims, and the printed code rerun.
usage (repo root): CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B <page>/src/check_numbers.py"""
import contextlib, glob, html, io, json, os, re, sys
import numpy as np, warnings
warnings.simplefilter('ignore')
H = os.path.dirname(os.path.abspath(__file__)); load = lambda f: json.load(open(os.path.join(H, f))); N, B, GR = load('out/numbers.json'), load('out/blocks.json'), load('out/grown.json'); done = bad = 0
raw = open(os.path.join(H, '../index.html')).read(); raw = raw[raw.index('id="t-read"'):raw.index('id="t-more"')]
src = ''.join(open(f).read() for f in sorted(glob.glob(os.path.join(H, 'parts/20_read_*.html')))); txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', src.replace('$', '')))).replace('−', '-')


def fail(*a):
    global bad; bad += 1; print('FAIL', *a)


def has(s, ok=True):
    global done; done += 1
    if s not in txt: fail('not on the page:', s)
    if not ok: fail('wrong:', s)


near = lambda a, b, t=5.5e-4: bool(np.all(np.abs(np.asarray(a, float) - np.asarray(b, float)) <= t))
# 1. chains a op b = c = d made of plain numbers: every side within its own rounding
def val(s): return eval(re.sub(r'(?<=\d),(?=\d{3})', '', s).replace('²', '**2').replace('³', '**3').replace('×', '*').replace('÷', '/').strip())
seen = 0                                                # a run of digits, signs and brackets that holds an equals sign
for m in re.finditer(r'(?<![\w.²)|])[(\d-][\d.,²³ ×÷+/()=-]*=[\d.,²³ ×÷+/()=-]*\d(?![\w²])', txt):
    if re.search(r'[a-zμ²½¼¾] ?[+×÷/-] ?$|[=,½¼¾n] ?$', txt[max(0, m.start() - 4):m.start()]) or re.match(r' ?[a-z]\b| billion', txt[m.end():]): continue
    sides = []
    for x in re.split('=', m.group(0)):
        try: sides.append((val(x), x))
        except Exception: sides.append(None)
    for u, v in zip(sides, sides[1:]):
        if u is None or v is None or not all(isinstance(q[0], (int, float)) for q in (u, v)): continue
        seen += 1; d = max(len((re.findall(r'\.(\d+)', q[1]) or [''])[-1]) if '.' in q[1] else 0 for q in (v,)); slack = .51 * 10 ** -d + 2.5e-3 * max(1, abs(u[0])) * ('.' in u[1])
        if abs(u[0] - v[0]) > slack: fail('chain', m.group(0), u[0], v[0])
print(seen, 'chains')
# 2. numbers and claims
o, t = N['one_layer'], N['two_first5']; r = lambda v: f'{v:.3f}'
for lab, L in (('before', [r(x['start']) for x in o]), ('after', [r(x['end']) for x in o])): has(lab + ' ' + ' '.join(L))
for lab, L in (('before', [r(x['start']) for x in t[:5]]), ('after', [r(x['end']) for x in t[:5]])): has(lab + ' ' + ' '.join(L))
k = N['two_layers']; has('1.040 for 40 people, at 1.069 for 48 and at 1.099 for 12', [k[x]['count'] for x in ('both', 'one', 'none')] == [40, 48, 12] and near([k['both']['max'], k['one']['max'], k['none']['max']], [1.0397, 1.0692, 1.0986], 1e-4)); has('ended at 1.040 a hundred times', N['one_layer_all']['highest_end'] < 1.03973)
s = N['two_layers_other_steps']; has('step 0.1 they are 42, 48 and 10, with step 1 they are 27, 55 and 18', list(s['0.1'].values()) == [42, 48, 10] and list(s['1.0'].values()) == [27, 55, 18]); has('60 of 100')
has('It happened in 10 of these 60 runs, and still', [N['lost_phrases'][k] for k in ('ever', 'at_the_end', 'runs_with_a_comeback')] == [60, 60, 10]); has('The other two are local minima', N['lost_phrases']['closest_to_on'] < 0); w = N['twins']; has('worse than both in all 120, typically by 0.054 and at most by 1.18', w['pairs'] == w['higher'] == 120 and near([w['median'], w['max']], [.054, 1.18], .005))
l = N['line_shown']; has('Halfway the loss is 2.052 and the chord 2.379', near([l['middle'], l['chord']], [2.052, 2.379])); has('Halfway it is 1.096', near(N['twin_shown']['middle'], 1.096))
W = [np.array(x['W']) for x in o]; has('-0.270 0.077 0.423', near(W[0][:, 0], [-.270, .077, .423])); has('0.181 0.527 0.874', near(W[1][:, 0], [.181, .527, .874])); has('larger by 0.45', near(W[1][:, 0] - W[0][:, 0], .45, 1e-3)); assert all(near(*x['column_sums'], 1e-6) for x in o)
e = N['one_example']; has('2.408 0.0112 0.0061 0.0012 0.0001', near([x[1] for x in e[:5]], [2.408, .0112, .0061, .0012, .0001], 5e-4)); has('2.65 3.24 3.36 3.76 4.36', near([x[2] for x in e[:5]], [2.65, 3.24, 3.36, 3.76, 4.36], 6e-3)); assert N['chord_test_2000'] <= 1e-9
has('between 7.6 and 155', near([GR[0]['first'], GR[2]['first']], [7.6, 155], .4)); has('came to 3.4354', near([g['end'] for g in GR], 3.4354, 1e-6)); has('one part in 100,000', max(g['from_first'] / g['length'] for g in GR) < 1.1e-5)
has('½ × 0.693 + ½ × 1.386 = 1.040', near(.5 * np.log(2) + .5 * np.log(4), 1.0397));
has('to 0.75, and the formula gives the price -1.5', near([(7 - 8) * 1.5, .75 * (7 - 8) ** 2], [-1.5, .75])); u_ = N['uphill']; has('It goes uphill, and no halving helps')
has('-0.102 for each weight', u_['gradient_times_jump'] > 0 and min(u_['halvings']) > u_['start']); assert N['fisher']['model_words'] < 1e-12 and near(N['fisher']['observed_words'], .67, .005)
q = np.array([.6652, .2447, .0900]); d = np.array([1., 0, 0]); has('0.075 + 0.108 + 0.040 = 0.223', near(q * (d - q[0]) ** 2, [.075, .108, .040]) and near(q[0] * (1 - q[0]), .223))
f = lambda a, b: (a - 5) ** 2 + 3 * (b - 2) ** 2; g = lambda a, b: np.array([2 * (a - 5), 6 * (b - 2)]); assert [f(1, 2), f(3, 0), f(2, 1)] == [16, 16, 12] and [list(g(*p)) for p in ((1, 2), (3, 0), (2, 1))] == [[-8, 0], [-4, -12], [-6, -6]]
has('(2.14, 0.86). Its loss is 8.16 + 3.92 = 12.08', near([4 * (15 / 7 - 5) ** 2 / 4, 3 * (6 / 7 - 2) ** 2, f(15 / 7, 6 / 7)], [8.16, 3.92, 12.08], .006)); b = {x[0]: x[1:] for x in N['bowl']}
has('(0.5, 0.5) (2, 1) (3.5, 1.5) (5, 2)', near([b[c][:2] for c in (1, 3, 5, 7)], [[.5, .5], [2, 1], [3.5, 1.5], [5, 2]])); has('27 12 3 0', near([b[c][2] for c in (1, 3, 5, 7)], [27, 12, 3, 0])); has('9 6 3 0', near([b[c][3] for c in (1, 3, 5, 7)], [9, 6, 3, 0]))
has('μ = 5.85, a = 2.075 and b = 1.025', near(b[3.1][0:2] + b[3.1][3:], [2.075, 1.025, 5.85])); has('It fell by 0.592', near(12 - b[3.1][2], .5925)); has('so μ = 4.5', near(b[4], [2.75, 1.25, 6.75, 4.5])); has('Exactly: 5.88', near(.75 * 2.8 ** 2, 5.88, 1e-9))
x = N['ridge_1']; has('used: 0.543² + 0.371² = 0.295 + 0.138 = 0.433', near(x['w'] + [x['squared_length']], [.543, .371, .433])); L = {v[0]: v[1:] for v in N['limits']}; has('(0.384, 0.230), at a price of 4.23', near(L[.2][:2] + L[.2][3:], [.384, .230, 4.230])); has('The free answer (0.6, 0.5)', L[1.0][3] == 0)
n = N['newton_after_updates']; has('1.628 2.173 3.119 over 1,000 flies off', near(n['0'], [1.628, 2.173, 3.119])); has('1.267 1.199 1.041 1.040 1.040', near(n['1'], [1.267, 1.199, 1.041, 1.040, 1.040])); has('only 0.001 above the lowest loss after two jumps', near(n['1'][2] - 1.0397208, .001, 5e-5)); assert (near(n['1'][3] - 1.0397207708, 7e-7, 6e-8))
has('curvature 0.972 0.304 0.145 0.01976 0 (twice)', near(N['curvatures_start'][::-1], [.972, .304, .145, .01976, 0, 0], 5e-4)); has('slope 0.274 0.610 0.203 0.08795 0', near(np.abs(N['slopes_along'][::-1]), [.274, .610, .203, .08795, 0, 0], 5e-4)); has('jump 0.28 2.01 1.40 4.45 0', near(np.abs(np.array(N['slopes_along'][2:]) / N['curvatures_start'][2:]), [4.45, 1.40, 2.01, .28], .005)); assert (near([N['jump_bowl'], N['jump_real']], [.639, 2.173])); has('1.628, 1.134, 1.045, 1.040', N['halving_sizes'] == [.5, 1, 1, 1])
z = N['newton_200']; has('Of 200 random starts, 45 arrived within 20 full jumps, and all 200 with halving', z['full_fails'] == 155 and z['halving_fails'] == 0 and [z['halving_updates'][0], z['halving_updates'][2]] == [2, 10])
c = N['cost']; has('113 billion entries, 453 GB', near([c['entries'] / 1e9, c['GB']], [113, 453], .5)); has('1.3 × 10¹⁶', near(c['solve'] / 1e16, 1.3, .05))
v = N['race']; has('1.876 32 32', v['gd'] == 32); has('(PyTorch) 10 11', v['lbfgs'] == 10 and v['lbfgs_gradients'] == 11); has('halving 4 4', v['newton'] == 4); A = load('numbers.json')['iterations_to_1e-6']; has('needs 109 updates, L-BFGS 21, Newton 7', [A[i] for i in ('gd_armijo', 'lbfgs', 'newton')] == [109, 21, 7])
M = np.array([[2., 1], [0, 1], [1, 0]]); y = np.array([1.8, .4, .4]); u = np.zeros(2)          # the optional exercise
for _ in range(200):
    u = u - .05 * 2 * M.T @ (M @ u - y)
    if u @ u > .4: u = u * (.4 / (u @ u)) ** .5
has('After 200 updates w is (0.526, 0.351)', near(u, [.526, .351]))
E_ = lambda w: ((M @ np.array(w) - y) ** 2).sum(); p1 = np.linalg.solve(M.T @ M + np.eye(2), M.T @ y); has('ours, (0.543, 0.371) 0.1388 0.4327 0.571', near([E_(p1), p1 @ p1], [.1388, .4327], 5.1e-5) and near(E_(p1) + p1 @ p1, .5714, 5e-5)); has('(0.5, 0.4) 0.1700 0.4100 0.580', near([E_([.5, .4]), .41], [.17, .41], 1e-9))
for w in ((.3, .9), (-1., 2.)): assert near((M.T @ (M @ np.array(w) - y)), [5 * w[0] + 2 * w[1] - 4.0, 2 * w[0] + 2 * w[1] - 2.2], 1e-9)
has('= 5w₁ + 2w₂ - 4.0'); has('= 2w₁ + 2w₂ - 2.2')
Hb = np.array([[4., -4], [-4, 10]]); at = np.array([3., -1]); has('(16, -22) = (4, 2) + (12, -24)', near(Hb @ at, [16, -22], 1e-9) and near(Hb @ [2, 1], [4, 2], 1e-9) and near(Hb @ [1, -2], [12, -24], 1e-9)); has('0.08795 ÷ 0.01976 = 4.45'); assert near(np.linalg.solve(Hb, -Hb @ at), -at, 1e-9)
Hs = np.array([[.02, -1.96], [-1.96, .02]]); g_ = np.array([-.198, -.198]); has('a c above 1.94. Then all curvatures are positive', near(np.linalg.eigvalsh(Hs), [-1.94, 1.98], 1e-9) and near(Hs @ [1, 1], [-1.94, -1.94], 1e-9) and near(Hs @ [1, -1], [1.98, -1.98], 1e-9) and np.linalg.solve(Hs + 2 * np.eye(2), -g_) @ g_ < 0)
# 3. the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, code in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(code, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (code.strip(), out.getvalue().strip('\n')):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
X, Y, W = space['X'], space['Y'], np.array([[1, 0], [0, 1], [1, -2]], float); flown = []        # full jumps from lesson 0's weights, the loss computed from the scores so that it cannot overflow
for _ in range(5):
    z = X @ W.T; top = z.max(1, keepdims=True); flown.append(float((np.log(np.exp(z - top).sum(1)) + top[:, 0] - (z * Y).sum(1)).mean()))
    W = W + np.linalg.solve(space['hessian'](W) + 1e-6 * np.eye(6), -space['one_layer'](W)[1].ravel()).reshape(3, 2)
has('3.119 over 1,000 flies off', flown[3] > 1000 and flown[4] > 100 * flown[3])
with np.errstate(all='ignore'): v = space['newton'](np.array([[1, 0], [0, 1], [1, -2]], float), 4, False)[1]
has('would print inf from jump 3 on', np.isfinite(v[2]) and np.isinf(v[3:]).all())
print(done, 'numbers and claims, problems', bad); sys.exit(1 if bad else 0)
