"""Every number of this lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py     (about a minute; writes out/numbers.json and out/blocks.json)"""
import contextlib, io, json, os, re, sys
from fractions import Fraction as Q
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
W0 = {k: v['value'] for k, v in json.load(open(os.path.join(HERE, '../../src/world/numbers.json')))['by_hand'].items()}

blocks = {}; spaces = {}
for key, f in (('p', 'puzzle.py'), ('r', 'ranks.py'), ('b', 'build_it.py')):
    space = spaces[key] = {}
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, f)).read())[1:], 1):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            exec(compile(c, f, 'exec'), space)
        assert not err.getvalue(), err.getvalue()
        blocks[f'{key}{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)


def solve2(A, r):                                           # two equations in exact fractions
    (a, b), (c, d) = A; k = a * d - b * c
    return [Q(d * r[0] - b * r[1]) / k, Q(a * r[1] - c * r[0]) / k]


def fit(X, y, alpha=0):
    c = list(zip(*X)); dot = lambda u, v: sum(p * q for p, q in zip(u, v))
    A = [[dot(c[0], c[0]) + alpha, dot(c[0], c[1])], [dot(c[1], c[0]), dot(c[1], c[1]) + alpha]]; r = [dot(c[0], y), dot(c[1], y)]
    w = solve2(A, r); p = [dot(row, w) for row in X]; e = [t - q for t, q in zip(y, p)]
    return {'A': [[float(v) for v in q] for q in A], 'r': [float(v) for v in r], 'w': [float(v) for v in w], 'point': [float(v) for v in p], 'error': [float(v) for v in e],
            'squares': float(dot(e, e)), 'length': float(dot(e, e)) ** .5, 'perpendicular': [float(dot(k, e)) for k in c]}


n = {}
W = [[1, 0], [0, 1], [1, -2]]; X = [[2, 1], [0, 1], [1, 0]]; L = [[50, 50], [50, 51], [51, 50]]
n['wish'] = fit(W, [0, 0, 1]); n['wish_check'] = fit(W, [1, 1, 1]); n['times'] = fit(X, [Q(9, 5), Q(2, 5), Q(2, 5)])
assert np.allclose(n['wish']['point'], W0['rank.want_sat_only']) and np.allclose(n['wish']['w'], W0['rank.want_sat_only_x']) and np.allclose(n['wish']['error'], W0['rank.want_sat_only_error'])
n['long'] = {str(a): fit(L, [50, 52, 49], a) for a in (0, 1, 9, 99, 15201)}; n['long_true'] = fit(L, [50, Q(101, 2), Q(101, 2)]); n['long_other_way'] = fit(L, [50, 49, 52])
n['line'] = fit([[1, 0], [1, 1], [1, 2]], [1, 2, 2]); n['line_ridge'] = fit([[1, 0], [1, 1], [1, 2]], [1, 2, 2], 1)
P = np.array([[1., 0], [1, 1], [1, 2]]); q, r = np.linalg.qr(P); q, r = q * np.sign(np.diag(r)), (r.T * np.sign(np.diag(r))).T
n['qr'] = {'Q': q.tolist(), 'R': r.tolist(), 'Qty': (q.T @ [1, 2, 2]).tolist(), 'eigenvalues': np.linalg.eigvalsh(P.T @ P)[::-1].tolist(), 'condition': [float(np.linalg.cond(P)), float(np.linalg.cond(P.T @ P)), float(np.linalg.cond(P.T @ P + np.eye(2)))]}
Wf = np.array(W, float); n['projection_matrix_times_6'] = (6 * Wf @ np.linalg.inv(Wf.T @ Wf) @ Wf.T).round(9).tolist()

s = np.linalg.svd(spaces['r']['scores'], compute_uv=False)
n['scores'] = {'strengths': [float(f'{v:.4g}') for v in s[:260]], 's128': float(s[127]), 's129': float(s[128]), 'tolerance': float(s[0] * 2000 * np.finfo(np.float32).eps)}
import grown
for k in ('E', 'W1', 'W2'):
    v = np.linalg.svd(getattr(grown, k), compute_uv=False); n['table_' + k] = {'rank': int(np.linalg.matrix_rank(getattr(grown, k).astype(np.float32))), 'largest': float(v[0]), 'smallest': float(v[-1])}
n['W1_strengths'] = [float(f'{v:.4g}') for v in np.linalg.svd(grown.W1, compute_uv=False)]
lp = spaces['r']['scores'].astype(float); lp = lp - lp.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); n['log_probability_rank'] = int(np.linalg.matrix_rank(lp.astype(np.float32)))
z = np.array(W0['three.grad_W']); n['update_rank'] = int(np.linalg.matrix_rank(z))

# thirty draws of few examples: how weak the weakest direction is, how long the weights are, how far off on new places
b = spaces['b']; D, S, new = b['X'], b['scores'][:, b['dog']], b['new']; truth = b['grown_model'](new)[:, b['dog']]; n['few'] = {}
for m in (140, 1000, 100000):
    rows = []
    for seed in range(30 if m < 100000 else 1):
        i = np.random.default_rng(seed).permutation(100000)[:m]; A, y = D[i], S[i]; row = [np.linalg.eigvalsh(A.T @ A)[0]]
        for alpha in (0, 10):
            w = b['fit'](A, y, alpha); row += [np.linalg.norm(w), np.sqrt(((new @ w - truth) ** 2).mean())]
        rows.append(row)
    n['few'][m] = dict(zip(('weakest', 'length', 'miss', 'length_10', 'miss_10'), np.median(rows, 0).tolist())); n['few'][m]['miss_range'] = [float(np.min(rows, 0)[2]), float(np.max(rows, 0)[2])]; n['few'][m]['miss_10_range'] = [float(np.min(rows, 0)[4]), float(np.max(rows, 0)[4])]
# is the misfit needed? the same 140 rows with a target that is exactly linear (the copy's scores), no ridge; and alpha chosen on one half of the new places, judged on the other
line = D @ b['copy'][:, b['dog']]; got = []; best = []; grid = (0, 1, 10, 100, 1000)
for seed in range(30):
    i = np.random.default_rng(seed).permutation(100000)[:140]; got.append(np.sqrt(((new @ b['fit'](D[i], line[i]) - truth) ** 2).mean()))
    e = np.array([(new @ b['fit'](D[i], S[i], a) - truth) ** 2 for a in grid]); h = np.random.default_rng(100 + seed).permutation(len(new)); k = len(h) // 2
    a = int(np.argmin(e[:, h[:k]].mean(1))); assert a == int(np.argmin(e[:, h[k:]].mean(1))); best.append(grid[a])
n['few']['linear_target_miss_range'] = [float(min(got)), float(max(got))]; n['few']['alpha_chosen_on_half'] = sorted(set(best))
n['nearly_rank_1'] = np.linalg.svd([[1, 2], [2, 4.001]], compute_uv=False).tolist()
n['copy'] = {'dog_length': float(np.linalg.norm(b['copy'][:, b['dog']])), 'multiply_adds_model': 128 * 128 + 2000 * 128, 'dog_mean': float(truth.mean())}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
# the figures' data
json.dump({'scores': n['scores']['strengths'], 'W1': n['W1_strengths'], 'tol': round(n['scores']['tolerance'], 3)}, open(os.path.join(HERE, 'out/fig.json'), 'w'), separators=(',', ':'))
open(os.path.join(HERE, 'parts/22_js_rk_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. Strengths (singular values) of 1,000 x 2,000 scores of the grown model, the first 260, and of its first matrix.\nwindow.RKD=' + open(os.path.join(HERE, 'out/fig.json')).read() + ';\n')
os.remove(os.path.join(HERE, 'out/fig.json'))
print(json.dumps({k: v for k, v in n.items() if 'strengths' not in k and k != 'scores'}, indent=0)); print({k: v for k, v in n['scores'].items() if k != 'strengths'}); print('\n'.join(k + ':\n' + c['out'] for k, c in blocks.items()))
