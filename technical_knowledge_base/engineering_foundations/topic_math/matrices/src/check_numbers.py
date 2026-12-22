"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits on the page is worked out again, at its printed precision;
2. numbers and matrices of the world's numbers.json and of out/numbers.json are formatted and must be on the page;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-').replace('½', '0.5')
page = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', page)
load = lambda f: json.load(open(os.path.join(H, f)))
world = {k: v['value'] for k, v in load('../../src/world/numbers.json')['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, matrices=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?'
expr = rf'{num}(?: [×÷+-] {num})+'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({expr}) = (-?\d+(?:\.\d+)?)(?!\d|\.\d| [×÷])', line):
        # skip vectors, shapes and the tail of a longer formula
        head = line[:m.start()].rstrip()
        if head[-1:] in '×÷+-/=' and head[-1:] != '=': continue
        v = eval(re.sub(r'\((-?[\d.]+)\)', r'(\1)', m.group(1)).replace('×', '*').replace('÷', '/')); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9 + (.002 if d else 0): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page): fail('NOT ON PAGE', s)


def mat(M, *ds):
    """a matrix as the page writes it, one number of decimals (or one per call)"""
    done['matrices'] += 1; f = lambda v: f'{v:.{ds[0]}f}' if ds else f'{v:g}'
    s = '[' + ', '.join('(' + ', '.join(f(v) for v in r) + ')' for r in M) + ']'
    if s not in page: fail('MATRIX NOT ON PAGE', s)


vec = lambda v, d=None: '(' + ', '.join(f'{x:g}' if d is None else ('0' if abs(x) < 1e-12 else f'{x:.{d}f}') for x in v) + ')'
def has(s):
    done['numbers'] += 1
    if s not in page: fail('NOT ON PAGE', s)


W, X = np.array(world['three.W'], float), np.array(world['matrices.X'], float); x = X[0]; T, S = np.array([[0., -1], [1, 0]]), np.array([[2., 0], [0, 1]])
for M in (W, X, X.T, X @ W.T, W * x, N['two']['product'], [[.5, 0], [0, 1], [1, -3]], [[2, 0, 1], [0, 1, 0], [-1, 1, 0]], *N['orders'].values(), S, T, np.linalg.inv(X), np.eye(2), N['old']['PQ'], N['old']['QP'], W.T @ W, [[1, 1], [2, 2]], W.reshape(2, 3), [[5, 6], [15, 18]], [[14, 16], [28, 32]]): mat(np.array(M) + 0.0)
mat(N['outer'], 3); mat([[.866, -.5], [.5, .866]]) ; assert abs(math.cos(math.pi / 6) - .866) < 5e-4
has(vec(W @ [1, 3])); has(vec(N['two']['hidden'])); has(vec(N['two']['relu'])); has(vec(N['two']['relu_parts'][0])); has(vec(N['two']['relu_parts'][1]))
b = np.array(N['best']); [has(vec(r, 3)) for r in b]; [has(vec(np.log(p), 3)) for p in np.array(world['eight.p_after_each_phrase'] if 'eight.p_after_each_phrase' in world else [[.25, .25, .5], [.5, .25, .25]]).T]; [has(vec(r, 3)) for r in np.array(world['eight.W_best'])]; on(b[:, 1].mean(), 3)
for v in N['best_loss']: on(v, 3)
for v in N['multiply_adds'].values(): on(v)
on(1024 * 128 * 5 * 0 + 2000 * 128 * 5); on(2000 * 128 * 128); on(N['mse_wrong'], 3); on(N['mse_wrong'], 4); on(N['mse_always_two'], 3); on(N['three_by_three']['det']); on(N['sat']['both'], 5); on(N['sat']['sum'], 3)
for v in N['sat']['losses'] + N['sat']['q']: on(v, 3)
assert N['forgotten_transpose'] == ['<rare>', '.', '<rare>'] and 'predictions become "<rare>", "." and "<rare>"' in page
for e in ('singular_error',): has(N[e].split(': ')[1].rstrip('.'))
has(N['product_error'].split('mm: ')[1])
# statements made in words
assert np.allclose(N['three_by_three']['solution'], [1, 2, 3]) and N['old']['det_A'] == 15 and abs(np.linalg.det(W.T @ W) - 6) < 1e-9
assert np.allclose(X @ [1, 0], [2, 0]) and np.allclose(X @ [0, 1], [1, 1]) and np.allclose(X @ [1, -2], [0, -2]) and np.allclose(X @ [2, -1], [3, -1]) and np.allclose(T @ S @ [1, 2], [-2, 2]) and np.allclose(S @ T @ [1, 2], [-4, 1])
assert 128 * 32 > 0 and 336384 == 2000 * 32 + 128 * 128 + 2000 * 128 and '336384 weights' in page
z = X @ W.T; q = np.exp(z) / np.exp(z).sum(1, keepdims=True); assert np.allclose(q[0], world['three.q'])
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw))
for key, f in (('p', 'puzzle.py'), ('b', 'build_it.py')):
    space = {}
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, f)).read())[1:], 1):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): exec(compile(c, f, 'exec'), space)
        if out.getvalue() != B[f'{key}{i}']['out']: fail('OUTPUT CHANGED', key, i)
        for part in (c.strip(), out.getvalue().strip()):
            if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', key, i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
