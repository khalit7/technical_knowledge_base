"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits on the page is worked out again, at its printed precision;
2. numbers and matrices of the world's numbers.json and of out/numbers.json are formatted and must be on the page;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here)."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np
from fractions import Fraction
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
page = re.sub(r'[ \u00a0]+', ' ', plain).replace('−', '-').replace('½', '0.5').replace('−', '-')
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


W = np.array(world['three.W'], float); frac = lambda v: str(Fraction(v).limit_denominator(12)); fv = lambda v: '(' + ', '.join(frac(x) for x in v) + ')'
wish, wish2, t, L = N['wish'], N['wish_check'], N['times'], N['long']
assert np.allclose(wish['point'], world['rank.want_sat_only']) and np.allclose(wish['error'], world['rank.want_sat_only_error']) and np.allclose(wish['w'], world['rank.want_sat_only_x'])
for r in (wish, wish2): has(fv(r['point'])); has(fv(r['error']))
has(fv(wish['w'])); on(wish['length'], 3); on(t['squares'], 2); on(.36, 2); assert abs(.6 ** 2 - .36) < 1e-9 and abs(sum((np.array([1.8, .4, .4]) - np.array([[2, 1], [0, 1], [1, 0]]) @ [.4, .4]) ** 2) - .36) < 1e-9
for M in (W, [[2, 1], [0, 1], [1, 0]], t['A'], [[1, 2], [2, 4]], [[1, 2, 3], [2, 4, 6], [1, 0, 1]], N['projection_matrix_times_6'], N['line']['A'], [[1, 0], [1, 1], [1, 2]], N['line_ridge']['A']): mat(M)
assert wish['A'] == [[2, -2], [-2, 5]] and wish['r'] == [1, -2] and wish2['r'] == [2, -1] and np.allclose(t['r'], [4, 2.2]) and np.allclose(t['w'], [.6, .5])
assert L['0']['A'] == [[7601, 7600], [7600, 7601]] and L['0']['r'] == [7599, 7602] and np.allclose(L['0']['w'], [-1, 2]) and np.allclose(N['long_true']['w'], [.5, .5]) and np.allclose(N['long_other_way']['w'], [2, -1])
for a in ('9', '99', '15201'): has(vec(L[a]['w'], 3))
for a, (d, k) in {'9': ('-0.3', '0.999'), '99': ('-0.03', '0.994'), '15201': ('-0.0002', '0.5')}.items():
    w = L[a]['w']; assert abs(w[0] - w[1] - float(d)) < 6 * 10. ** -(len(d.split('.')[1]) + 1) and abs(sum(w) - float(k)) < 6e-4; has(d); has(k)
for v in N['line']['point'] + N['line']['w'] + N['qr']['Qty'] + N['qr']['eigenvalues']: on(v, 1 if v == .5 else 3)
for v in N['qr']['condition']: on(v, 2)
s = N['scores']; on(s['s128'], 1); has(f"{s['s129']:.5f}"); on(s['tolerance'], 2); on(N['table_W1']['largest'], 1); on(N['table_W1']['smallest'], 3); assert [N['table_' + k]['rank'] for k in ('E', 'W1', 'W2')] == [32, 128, 128] and N['log_probability_rank'] == 129 and N['update_rank'] == 1
f = N['few']; on(f['140']['miss'], 2); on(f['140']['miss_10'], 2); on(f['1000']['miss'], 2); on(f['1000']['miss_10'], 2); on(f['140']['weakest'], 3); on(f['1000']['weakest'], 1)
for v in f['140']['miss_range'] + f['140']['miss_10_range']: on(v, 2)
o = B['b2']['out'].split(); [has(v) for v in o[-4:]]; rows = [l.split() for l in B['b3']['out'].splitlines()]; has('misses new places by ' + rows[0][-1]); has('miss falls to ' + rows[2][-1])
v = np.linalg.lstsq(np.array([[2., 1, 2], [0, 1, 0], [1, 0, 1]]), [1.8, .4, .4])[0]; assert np.allclose(v, [.3, .5, .3])
try: np.linalg.solve(np.array([[5., 2, 5], [2, 2, 2], [5, 2, 5]]), [4, 2.2, 4]); fail('the doubled column was solved')
except np.linalg.LinAlgError as e: has(str(e))
r = N['nearly_rank_1']; on(r[0], 4); on(r[1], 4); assert np.linalg.matrix_rank([[1, 2], [2, 4.001]]) == 2 and np.linalg.matrix_rank([[1, 2], [2, 4.001]], tol=.01) == 1
assert f['alpha_chosen_on_half'] == [10] and all(round(v, 2) == 1.31 for v in f['linear_target_miss_range']) and round(3 / 15201, 4) == .0002 and N['long_true']['r'] == [7600.5, 7600.5]
assert 100 ** 2 + 101 ** 2 + 101 ** 2 == 30402 == 2 * 15201
l7 = np.linalg.svd([[50, 50], [50, 51], [51, 50]], compute_uv=False); assert np.allclose(l7, [15201 ** .5, 1]); on(l7[0], 1); A = np.array([[1, 2], [2, 4.001]]); on(.001 / 5 ** .5, 5)
on(5 ** .5, 2); on(.5 ** .5, 2); on(N['copy']['dog_length'], 2); has('16.17'); assert '16.17' in B['b3']['out']
A = np.array([[1, 2], [2, 4.001]]); assert np.allclose(A @ [1, 2], [5, 10.002]) and np.allclose(A @ [2, -1], [0, -.001])
assert 768 * 8 * 2 == 12288 and 768 * 768 == 589824 and 7601 + 7600 == 15201 and np.linalg.matrix_rank([[1, 2, 3], [2, 4, 6], [1, 0, 1]]) == 2
# the printed code
text = html.unescape(re.sub(r'<[^>]+>', '', raw))
for key, f in (('p', 'puzzle.py'), ('r', 'ranks.py'), ('b', 'build_it.py')):
    space = {}
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, f)).read())[1:], 1):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): exec(compile(c, f, 'exec'), space)
        if out.getvalue() != B[f'{key}{i}']['out']: fail('OUTPUT CHANGED', key, i)
        for part in (c.strip(), out.getvalue().strip()):
            if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', key, i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
