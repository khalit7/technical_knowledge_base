"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits on the page is worked out again, at its printed precision;
2. every "[matrix] gives eigenvalues" claim of the text is worked out with NumPy, and numbers of out/numbers.json must be on the page;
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
eig = lambda M: np.sort(np.linalg.eigvals(np.array(M, float)).real)
P, A = np.array([[.25, .5, .5], [.25, .25, .25], [.5, .25, .25]]), np.array([[.25, .5], [.75, .5]])
S, G = np.array([[2., -2], [-2, 5]]), np.array([[3., 0], [4, 5]])
W = np.array(world['three.W'], float)
# 1, 2: the habit
assert near(P, np.array(world['habit.table'], float).T, 1e-12) and near(P.sum(0), 1, 1e-12)
path = N['habit']['cat']['path']
for q in path[1:5]: has('(' + ', '.join(f'{v:.4f}'.rstrip('0') for v in q) + ')')
has('-0.009375', near(path[3][0] - .4, -.009375, 1e-9)); has('to eleven decimals', abs(N['habit']['cat']['off'][20]) < 5e-12); has('0.417', near((.25 + .5 + .5) / 3, .417))
for v, l in (([.4, .25, .35], 1), ([0, -1, 1], 0), ([1, 0, -1], -.25)): assert near(P @ v, l * np.array(v), 1e-12)
has('0.791', near(np.hypot(.25, .75), .791)); q = np.array([0, 1., 0]); has('(0.375, 0.25, 0.375)', near(P @ (P @ q), [.375, .25, .375], 1e-9)); has('(0.5, 0.25, 0.25)')
# 3, 4: A
assert near(eig(A), [-.25, 1], 1e-9) and near(eig([[7601, 7600], [7600, 7601]]), [1, 15201], 1e-6); has('15201')
V = np.array([[.4, 1], [.6, -1]]); assert near(np.linalg.inv(V), [[1, 1], [.6, -.4]], 1e-9) and near(V @ np.diag([1, -.25]) @ np.linalg.inv(V), A, 1e-9) and near(np.linalg.matrix_power(A, 20), [[.4, .4], [.6, .6]], 1e-11)
J = np.array([[.9, 5], [0, .5]]); far = lambda k: np.hypot(*np.linalg.matrix_power(J, k) @ [0, 1]); has('(5, 0.5)', near(J @ [0, 1], [5, .5])); assert near(J @ [-12.5, 1], [-6.25, .5])
has('from 1 to 5.02, is 7.55 after 3 steps, and only then falls, to 0.06 after 50', near([far(1), far(3), far(50)], [5.02, 7.55, .06], .005) and far(3) == max(far(k) for k in range(200)))
has('0.140625 + 0.25 = 0.390625', near([.375 ** 2 + .25, .390625 ** .5], [.390625, .625], 1e-12)); has('(0.6, -0.25, -0.35) is left', near(np.array([1, 0, 0]) - [.4, .25, .35], [.6, -.25, -.35], 1e-12)); has('leaves (-0.4, 0.75, -0.35)', near(np.array([0, 1, 0]) - [.4, .25, .35], [-.4, .75, -.35], 1e-12))
# 5: power iteration and the big habit
g, big = N['guest'], N['big']; has('6.708', near(g['stretch'], 6.708)); has('2.236', near(g['smallest_stretch'], 2.236)); has(', '.join(f'{a:.1f}' for a in g['angles'][1:]))
off = big['off']['cat']
for i, s in ((0, '0.9994'), (1, '0.61'), (5, '0.022'), (10, '0.0005'), (20, '0.0000003')): has(s, near(off[i], float(s), .5 * 10 ** -len(s.split('.')[1])))
for w, s in (('dog', '0.0007'), ('the', '0.0016'), ('once', '0.0047')): has(s, near(big['off'][w][10], float(s), 5e-5))
has('the factor per word is 0.481', near((off[20] / off[10]) ** .1, .481)); has('size 0.484', near(big['sizes'][1:3], .484)); has('-0.231 ± 0.426i', near(big['second'], [-.231, .426]))
has('0.081 for ".", 0.046 for "the", 0.041 for "and"', [round(v, 3) for _, v in big['top'][:3]] == [.081, .046, .041]); has(str(big['pairs'])); has(str(big['kinds'])); assert big['long_run_is_frequency'] < 5e-16
# 6, 7, 8, 9
assert near(W.T @ W, S, 1e-12) and near(eig(S), [1, 6], 1e-9); has('-0.385 and 1.135', near(N['eigh_on_A'], [-.385, 1.135]))
for M, l in (([[1, 0], [0, 3]], [1, 3]), ([[1, -1], [-1, 1]], [0, 2]), ([[1, 2], [2, 1]], [-1, 3]), ([[2, 3], [3, 2]], [-1, 5]), ([[2.5, 2], [2, 2.5]], [.5, 4.5]), ([[1, 1], [1, 1]], [0, 2]), (G, [3, 5])): assert near(eig(M), l, 1e-9), M
X = np.array([[0, 1], [1, 0], [3, 4], [4, 3]], float); assert near(np.cov(X.T, bias=True), [[2.5, 2], [2, 2.5]], 1e-9) and (X[:, 0] * X[:, 1]).mean() == 6
p, c = N['pca'], N['cut']
for v, s in ((p['part'][0], '7.7%'), (p['sum'][1], '14.7%'), (p['shuffled_two'], '8.4%'), (p['shuffled_first'], '4.3%'), (c['24']['kept'], '87.2%'), (N['old_four']['part'], '97.9%')): has(s, near(100 * v, float(s[:-1]), .5 if '.' not in s else .05))
has('you need 26 of the 32', p['for_90'] == 26); has('0.543', near(p['mean_length'], .543)); has('1.636', near(p['typical_length'], 1.636)); has('0.956', near(p['uncentred_with_mean'], .956)); has('0.913', near(p['ratio'], .913)); has('between 13 and 72 steps, 42 in the middle', p['power_steps_to_1_degree'] == [13, 42, 72])
r = c['24']; med = st.median; row = lambda *v: '\n\n'.join(v)
for name, v in (('PCA, each word counted once', (r['kept'], r['kept_said'], r['loss'])), ('random (middle of 20 draws)', (med(r['random_kept']), med(r['random_kept_said']), med(r['random_loss']))), ('PCA, each word as often as it is said', (r['said_kept_once'], r['said_kept'], r['said_loss'])), ('all 32', (1, 1, c['whole']))): has(row(name, *(f'{100 * x:.1f}%' if x < 1 else '100%' for x in v[:2]), f'{v[2]:.3f}'))
has('the 100 commonest words are 70% of it', near(N['commonest_100'], .7, 5e-3)); has('middle loss at 24 is also 3.566', near(med(r['random_loss_said_mean']), 3.566)); has('give 3.129', near(r['said_loss_plain_mean'], 3.129)); assert max(r['random_loss']) < r['loss']
has('beats both others at every size', *[v['said_loss'] < min(v['loss'], min(v['random_loss'])) for q, v in c.items() if q != 'whole']); has('only while few are kept', *[(c[q]['loss'] < med(c[q]['random_loss'])) == (int(q) < 16) for q in ('2', '8', '16', '24', '30')])
has('Named: 34 words', len(json.loads(re.search(r'"map":(\[\[.*?\]\])', open(os.path.join(H, 'parts/22_js_eg_data.js')).read())[1])) == 34)
# Advanced
t = N['transient']; has('5.10 after 1 step, 7.59 after 3 and still 4.36 after 10; after 50 it is 0.065', near([t['1'], t['3'], t['10'], t['50']], [5.10, 7.59, 4.36, .065], .005)); has('1448', near(N['relu_mask'], 1448, .5))
assert not (np.array([[2, -2], [2, -2]]) @ np.array([[2, -2], [2, -2]])).any()
K = np.linalg.cholesky([[4., 2], [2, 3]]); assert near(K, [[2, 0], [1, 2 ** .5]], 1e-9) and near(np.linalg.cholesky(S), [[2 ** .5, 0], [-2 ** .5, 3 ** .5]], 1e-9); has('(2, -0.414)', near(K @ [1, -1], [2, -.414])); has('0.408', near(6 ** -.5, .408))
C = np.cov(np.array([[2, 1], [-2, -1], [1, 1], [-1, -1]], float).T, bias=True); has('3.427 and 0.073', near(eig(C), [.073, 3.427])); has('(0.851, 0.526)', near(N['old_four']['direction'], [.851, .526]))
has('2 - 12 + 45 = 35', np.array([1, 3]) @ S @ [1, 3] == 35 == 5 + np.array([-1, 2]) @ S @ [-1, 2]); has('here 4/3 and almost 1', near(eig(np.cov(np.array([[0, 1], [1, 0], [3, 4], [4, 3.]]).T)), [2 / 3, 6], 1e-9))
has('hold 0.875 of the variance of the text, up from 0.724', near([r['said_kept'], r['kept_said']], [.875, .724]))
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
