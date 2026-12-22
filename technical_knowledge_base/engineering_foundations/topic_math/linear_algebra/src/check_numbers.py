"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits on the page is worked out again, at its printed precision;
2. the matrices of the text are worked out again with NumPy, and numbers of out/numbers.json (and of the GPT-2 run, numbers.json) must be on the page;
3. the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, os, re, statistics as st, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-')
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
world = {k: v['value'] for k, v in load('../../src/world/numbers.json')['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'
expr = rf'\(?{num}(?: [×÷+-] {num})+\)?(?: [×÷+-] {num})*'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(%?)(?!\d|\.\d| [×÷])', line):
        head = line[:m.start()].rstrip()                     # skip vectors, shapes and the tail of a longer formula
        if head[-1:] in '×÷+-/λ':
            continue
        try: v = eval(m.group(1).replace('×', '*').replace('÷', '/'))
        except SyntaxError: continue
        if m.group(3): v *= 100
        d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.002 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)


def has(s, *ok):
    """s is on the page, and every condition behind it holds"""
    done['numbers'] += 1
    if s not in page: fail('NOT ON PAGE', s)
    if not all(ok): fail('NOT TRUE', s)


near = lambda a, b, tol=5e-4: np.allclose(a, b, atol=tol, rtol=0)
sv = lambda M: np.linalg.svd(np.array(M, float), compute_uv=False)
W, G, B2 = np.array(world['three.W'], float), np.array([[3., 0], [4, 5]]), np.array([[1, 1], [1, 1.001]])
r5, r6, r30 = 5 ** .5, 6 ** .5, 30 ** .5
v1, v2, u1, u2 = np.array([-1, 2]) / r5, np.array([2, 1]) / r5, np.array([-1, 2, -5]) / r30, np.array([2, 1, 0]) / r5
# 1, 2: the hand work
assert near(W @ v1, r6 * u1, 1e-12) and near(W @ v2, u2, 1e-12) and near(sv(W), [r6, 1], 1e-12) and near(sv(W), world['svd.singular_values'] if 'svd.singular_values' in world else [r6, 1], 1e-3) and near(W.T @ W, [[2, -2], [-2, 5]], 1e-12)
assert near(np.linalg.eigvalsh(G.T @ G), [5, 45], 1e-9) and near(G.T @ G, [[25, 20], [20, 25]], 1e-12) and near(sv(G), [6.708, 2.236])
has('2.449 × 0.894 = 2.191', near(r6 * 2 / r5, 2.191)); has('(-0.183, 0.365, -0.913)', near(u1, [-.183, .365, -.913])); has('(-0.4, 0.8, -2) + (0.4, 0.2, 0) = (0, 1, -2)', near(r6 * u1 * v1[1], [-.4, .8, -2], 1e-9), near(u2 * v2[1], [.4, .2, 0], 1e-9))
has('-0.447 of v', near(v1[0], -.447)); assert near(np.degrees(np.arctan2(3, 1)), 71.57, .005)
# 3: the cut
S1, S2 = r6 * np.outer(u1, v1), np.outer(u2, v2); assert near(S1, [[.2, -.4], [-.4, .8], [1, -2]], 1e-12) and near(S2, [[.8, .4], [.4, .2], [0, 0]], 1e-12) and near(S1 + S2, W, 1e-12)
has('of length 0.447', near(np.linalg.norm(S2 @ [0, 1]), .447)); has('off by √2 = 1.414', near(sv(W - np.array([[0, 0], [0, 1], [0, -2]]))[0], 2 ** .5, 1e-9)); has('ln 3 = 1.099', near(np.log(3), 1.099), near(S1 @ [2, 1], 0, 1e-12)); has('2.408', near(np.log(np.exp([2, 1, 0]).sum()), 2.408))
# 4: norms
has('√7 = 2.646', near(np.linalg.norm(W), 2.646)); has('√3.5 = 1.871', near(3.5 ** .5, 1.871)); has('at 116.6°', near(np.degrees(np.arctan2(2, -1)), 116.6, .05)); has('at 26.6°', near(np.degrees(np.arctan2(1, 2)), 26.6, .05)); t = np.linspace(0, 2 * np.pi, 3601)[:-1]; assert near((np.linalg.norm(W @ np.array([np.cos(t), np.sin(t)]), axis=0) ** 2).mean(), 3.5, 1e-9)
# 5: the grown model
w2, w1 = N['W2'], N['W1']; has('from 14.5 down to 0.011', near(w1['s'][0], 14.5, .05), near(w1['s'][-1], .011)); has('largest singular value is 40.1, its smallest 5.1', near(w2['s'][0], 40.1, .05), near(w2['s'][-1], 5.1, .05)); has('17152', near(w2['fro'] ** 2, 17152, .5))
has('86 of 128', w2['for']['0.9'] == 86); has('random numbers and counted: 109', w2['random_for_90'] == 109); has('50 of them hold 90%', w1['for']['0.9'] == 50); has('49699 places', N['places'] == 49699); base = round(N['uncut'], 3); has('2.959', base == 2.959)
for k in (120, 112, 96, 64, 32, 8):
    l = round(w2['cut'][str(k)], 3); p = 100 * k * 2128 / 256000; has('\n\n'.join([str(k), str(k * 2128), f'{p:.1f}%' if k == 120 else f'{p:.0f}%', f"{100 * w2['share'][k - 1]:.1f}%", f'{l:.3f}', f'{l - base:.3f}']))
has('it adds 0.072 to the loss (the last table: 0.270)', near(w1['cut']['64'] - N['uncut'], .072)); k4 = N['stack_1000']; has('the median is 0.00080, the root of the average square 0.00095', near(k4['median'], .0008, 5e-6), near(k4['root_of_average_square'], .00095, 5e-6)); has('0.0003535 × 4002 = 1.41', near(.001 / np.hypot(2, 2.001) * np.linalg.cond([[1, 1], [1, 1.001]]), 1.41, .005)); p5 = np.array([[50, 50], [50, 51], [51, 50.]]); has('15202 ÷ 2 = 7601', near(np.linalg.cond(p5.T @ p5 + np.eye(2)), 7601, .01), near(np.linalg.cond(p5 / 100), np.linalg.cond(p5), 1e-6)); has('2.449 × 2.449 = 6', near(2.449 ** 2, 6, .01)); has('0.046 instead of 0.078', near(N['other']['96']['rows_by_use'] - N['uncut'], .046)); zs = lambda q: N['zero_smallest'][q] - N['uncut']; has('gone, the loss rises by 0.007. With 35% it is 0.013', near(zs('0.3'), .007), near(zs('0.35'), .013, 6e-4)); has('hold only 1.2% of', near(N['share_of_smallest_weights']['0.3'], .0123), near(1 - w2['share'][127 - 38], .085, .001)); has('1% less', near(np.exp(-.01), .99)); has('it rises by 0.044', near(N['zero_smallest']['0.5'] - N['uncut'], .044)); has('-0.270 = 0.76', near(np.exp(-.27), .76, .005)); has('8 × 2128 = 17024')
# 6: gradients
q = np.exp([2, 1, 0]); q /= q.sum(); g = q - [0, 0, 1]; has('(0.665, 0.245, -0.910), of length 1.153', near(g, [.665, .245, -.910]), near(np.linalg.norm(g), 1.153)); has('(-0.245, 2.065)', near(W.T @ g, [-.245, 2.065])); has('of length 2.079: 1.80 times', near(np.linalg.norm(W.T @ g), 2.079), near(np.linalg.norm(W.T @ g) / np.linalg.norm(g), 1.80, .005)); has('0.00000095', near(.5 ** 20, 9.5e-7, 5e-9))
for key, row in (('0.45', '0.45\n\n0.88\n\n0.087\n\n0.00000000011\n\n0.00000000009'), ('1', '1\n\n1.97\n\n747000\n\n0.00098\n\n0.0008'), ('1.41', '2.78\n\n770 million\n\n1\n\n0.80'), ('2', '2\n\n3.93\n\n780 billion\n\n1024\n\n822')):
    s = N['stack'][key]; x = [float(v.replace(' million', 'e6').replace(' billion', 'e9')) for v in row.split('\n\n')][-4:]; has(row, abs(s['largest'] - x[0]) < .006, abs(s['bound'] / x[1] - 1) < .01, abs(s['typical_guess'] / x[2] - 1) < .03, abs(s['median'] / x[3] - 1) < .025, abs(s['weight_slopes_first_last'][0] / s['weight_slopes_first_last'][1] - 1) < .1)
assert N['stack']['0.45']['largest_range'][1] < 1 and 200 < N['stack']['2']['weight_slopes_first_last'][0] / N['stack']['1.41']['weight_slopes_first_last'][0] < 1000 and .5 < np.prod([1 - 1 / k ** 2 for k in range(2, 5000)]) < .5002; assert 2.5 < 7 + np.log10(abs(N['phrases']['5000']['lstsq'][0] / .6 - 1)) < 3.5; has('50% measured', all(near(s['open'], .5, .005) for s in N['stack'].values())); has('0.00098', near(.5 ** 10, .00098, 5e-6)); M = np.array([[2, -2], [2, -2]]); assert not (M @ M).any() and near(sv(M), [4, 0], 1e-9) and (M @ [1, -1] == 4).all()
# 7: conditioning
gu = N['guest']; has('4002', near(gu['condition'], 4002, .5)); has('2.0005 and 0.0004999', near(gu['s'][0], 2.0005, 5e-5), near(gu['s'][1], .0004999, 5e-8)); assert near(gu['solutions'], [[1, 1], [0, 2]], 1e-9) and near(np.abs(gu['nudge_parts']), .000707, 5e-7) and near(np.abs(gu['answer_parts']), [.00035, 1.414], 5e-4); has('about 2830', near(gu['amplified'], 2829, .5)); assert near(B2 @ [-1, 1], [0, .001], 1e-12)
X = np.array([[5000, 5000], [5000, 5001], [5001, 5000]]); assert (X.T @ X == [[75010001, 75010000], [75010000, 75010001]]).all() and np.spacing(np.float32(75e6)) == 8 and np.float32(75010001) == 75010000; ph = N['phrases']; has('75010001'); has('150020001', near(ph['5000']['condition'] ** 2, 150020001, 1)); has('12248', near(ph['5000']['condition'], 12248, .5)); has('0.60005, 0.49995', near(ph['5000']['lstsq'], [.60005, .49995], 5e-6), ph['5000']['normal'] == 'singular')
has('(0.55, 0.55) instead', near(ph['1000']['normal'], .55, 1e-6)); has('(0.59999, 0.50001)', near(ph['1000']['lstsq'], [.59999, .50001], 6e-6)); has('6 million', near(ph['1000']['condition'] ** 2 / 1e6, 6, .01)); has('123.3 and XᵀX has 15201', near(ph['50']['condition'], 123.3, .05), near(ph['50']['condition'] ** 2, 15201, .5)); has('about 400 times as large', near(N['stack']['2']['weight_slopes_first_last'][0], 400, 10))
MA, NA = np.array([[2, -2], [2, -2]]), np.array([[2, 2], [-2, -2]]); assert not (MA @ MA).any() and not (NA @ NA).any() and (MA @ [1, -1] == 4).all() and (NA @ [4, 4] == [16, -16]).all() and (MA @ [16, -16] == 64).all(); has('1 ÷ √3 = 0.58'); has('= 0.088', near(128 ** -.5, .088))
lo = N['leftover']; has('Exact fit: 123.', near(lo['0'], 123.3, .05)); has('about 1500.', near(lo['0.1'], 1500, 50)); has('about 15000', near(lo['1'], 15000, 200))
assert 2 ** 26 < 75e6 < 2 ** 27 and 2 ** 26 / 2 ** 23 == 8 and near((2 / 128) ** .5, .125) and near(16 / 128 ** .5, 1.414) and near(np.linalg.svd(B2)[0], [[-.707, -.707], [-.707, .707]], 1e-3) and near(W.T @ W @ [-1, 2], [-6, 12]) and near(W.T @ W @ [2, 1], [2, 1]) and near(np.linalg.det([v1, v2]), -1)
# recap problem
X, y = np.array([[1, 0], [0, 1], [1, 1.]]), np.array([1, 0, 2.]); w = np.linalg.lstsq(X, y)[0]; assert near(w, [4 / 3, 1 / 3], 1e-9) and near(y - X @ w, [-1 / 3, -1 / 3, 1 / 3], 1e-9) and near(sv(X), [3 ** .5, 1], 1e-9); v = np.array([1, 1]) / 2 ** .5; assert near(np.outer(X @ v, v), [[.5, .5], [.5, .5], [1, 1]], 1e-9)
# Advanced
o = N['other']; med = st.median
for name, f in (('every word\'s row alike', lambda k: w2['cut'][k]), ('how often its word is said', lambda k: o[k]['rows_by_use']), ('of the scores themselves', lambda k: o[k]['by_scores']), ('random (middle of 5 draws)', lambda k: med(o[k]['random']))): has(name + '\n\n' + '\n\n'.join(f"{f(k) + 1e-9:.3f}" for k in ('112', '96', '64', '32')))
z = N['zero_smallest']; has('20% gone the loss is 2.961, with 30% 2.966, with 50% 3.003, with 80% 3.303', near([z['0.2'], z['0.3'], z['0.5'], z['0.8']], [2.961, 2.966, 3.003, 3.303])); po = N['polynomial']; has('19756', near(po['condition'], 19756, .5)); has('0.00002', near(po['qr'], .00002, 5e-6)); has('0.31 to 1.01', near(po['normal_torch'], .31, .005), near(po['normal'], .87, .005)); has('390 million', near(po['condition'] ** 2 / 1e6, 390, .5))
P = np.array([[5, 2, 1], [2, 2, -2]]) / 6; assert near(P @ W, np.eye(2), 1e-12) and near(P, np.linalg.pinv(W), 1e-12) and near(sv(G).sum(), 8.944); has('8.944'); assert near(sv([[1, 1], [0, 1]]), [1.618, .618])
x = G / np.linalg.norm(G); seq = []
for _ in range(6): x = 1.5 * x - .5 * x @ x.T @ x; seq.append(sv(x)[1])
has('0.459, 0.640, 0.829, 0.958, 0.997, 1.000', near(seq, [.459, .640, .829, .958, .997, 1.0])); assert near(x, [[.894, -.447], [.447, .894]], 6e-4)
old = load('numbers.json'); lr = old['lr_err_fro']; has('Error 1.862 (48%)', near(lr[1], 1.862)); has('Error 1.501 (38%)', near(lr[2], 1.501)); has('85.2% of the squares', near(old['lr_keep_pct'][2], 85.2, .05)); gp = old['gpt2']; assert gp['head0_qk_rank'] == 64 and gp['lora'][0]['median_top1_pct'] == 97 and gp['lora'][1]['median_top1_pct'] == 81
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw))
for key, f in (('s', 'steps.py'), ('b', 'build_it.py')):
    if key == 's': space = {}
    for i, code in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, f)).read())[1:], 1):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): exec(compile(code, f, 'exec'), space)
        if out.getvalue() != B[f'{key}{i}']['out']: fail('OUTPUT CHANGED', key, i)
        for part in (code.strip(), out.getvalue().strip('\n')):
            if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', key, i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
