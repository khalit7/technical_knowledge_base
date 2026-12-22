"""Every number of this lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py     (about two minutes; writes out/numbers.json, out/blocks.json and parts/22_js_eg_data.js)"""
import contextlib, io, json, os, re, sys
from fractions import Fraction as Q
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
W0 = {k: v['value'] for k, v in json.load(open(os.path.join(HERE, '../../src/world/numbers.json')))['by_hand'].items()}

blocks = {}; space = {}
for key, f in (('s', 'steps.py'), ('b', 'build_it.py')):
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, f)).read())[1:], 1):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            exec(compile(c, f, 'exec'), space)
        assert not err.getvalue(), err.getvalue()
        blocks[f'{key}{i}'] = {'code': c, 'out': out.getvalue()}
        if key == 'b' and i == 2: big, often = space['big'], space['often']
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n = {}

# ---- the habit, in exact fractions
q4, h = Q(1, 4), Q(1, 2)
P = [[q4, h, h], [q4, q4, q4], [h, q4, q4]]
mul = lambda M, v: [sum(a * b for a, b in zip(r, v)) for r in M]
long_run, dies, flips = [Q(2, 5), Q(1, 4), Q(7, 20)], [0, -1, 1], [1, 0, -1]
assert mul(P, long_run) == long_run and mul(P, dies) == [0, 0, 0] and mul(P, flips) == [-q4, 0, q4]
assert np.allclose(P, np.array(W0['habit.table']).T.astype(float)) and np.allclose([float(v) for v in long_run], W0['habit.long_run'])
starts = {'cat': [1, 0, 0], 'dog': [0, 1, 0], 'sat': [0, 0, 1]}; n['habit'] = {}
for w, s in starts.items():
    b = s[0] - long_run[0]; a = long_run[1] - s[1]          # amounts of (1, 0, -1) and (0, -1, 1)
    assert [r + a * d + b * f for r, d, f in zip(long_run, dies, flips)] == s
    path = [s]
    for _ in range(20): path.append(mul(P, path[-1]))
    for t in range(1, 21): assert path[t] == [r + b * (-q4) ** t * f for r, f in zip(long_run, flips)]
    off = [float(sum(abs(x - r) for x, r in zip(p, long_run)) / 2) for p in path]
    n['habit'][w] = {'dies': float(a), 'flips': float(b), 'path': [[float(x) for x in p] for p in path[:6]], 'off': off}
assert np.allclose(n['habit']['cat']['path'][:5], W0['habit.after_cat'])

# ---- cat or another word: 2 x 2
A = [[q4, h], [3 * q4, h]]
assert mul(A, [Q(2, 5), Q(3, 5)]) == [Q(2, 5), Q(3, 5)] and mul(A, [1, -1]) == [-q4, q4]
V, Vi = [[Q(2, 5), 1], [Q(3, 5), -1]], [[1, 1], [Q(3, 5), Q(-2, 5)]]
mm = lambda X, Y: [[sum(a * b for a, b in zip(r, c)) for c in zip(*Y)] for r in X]
assert mm(V, Vi) == [[1, 0], [0, 1]]
for k in range(1, 6):
    p = mm(mm(V, [[1, 0], [0, (-q4) ** k]]), Vi); m = A
    for _ in range(k - 1): m = mm(A, m)
    assert p == m; n[f'A_power_{k}'] = [[float(x) for x in r] for r in p]
n['trace_det'] = [float(A[0][0] + A[1][1]), float(A[0][0] * A[1][1] - A[0][1] * A[1][0])]

# ---- symmetric
S = np.array([[2., -2], [-2, 5]]); n['S'] = {'values': np.linalg.eigvalsh(S).tolist(), 'angle': float(np.degrees(np.arctan2(1, 2)))}
n['eigh_on_A'] = np.linalg.eigvalsh(np.array(A, float)).tolist(); n['saddle'] = np.linalg.eigvalsh([[1., 2], [2, 1]]).tolist()
n['sum_of_two'] = np.linalg.eigvalsh([[1., -1], [-1, 1]]).tolist()

# ---- the guest [(3, 0), (4, 5)]
G = np.array([[3., 0], [4, 5]]); v = np.array([1., 1]); n['guest'] = {'angles': [], 'values': np.sort(np.linalg.eigvals(G).real).tolist(), 'stretch': float(np.linalg.norm(G, 2)), 'smallest_stretch': float(np.linalg.norm(G, -2))}
for _ in range(8): n['guest']['angles'].append(float(np.degrees(np.arctan2(v[0], v[1])))); v = G @ v; v /= np.linalg.norm(v)

# ---- eigenvalues below 1 are no guarantee
T = np.array([[.9, 5], [0, .5]]); n['transient'] = {str(k): float(np.linalg.norm(np.linalg.matrix_power(T, k), 2)) for k in (1, 3, 10, 20, 50)}
M = 2 * np.array([[1., -1], [1, -1]]); assert np.allclose(M @ M, 0); g = np.array([1., 1])
for _ in range(10): g = (np.diag([1., 0]) @ M).T @ g
n['relu_mask'] = float(np.linalg.norm(g))

# ---- the 2,000-word habit
f = np.bincount(space['came'], minlength=2000) / len(space['came']); n['big'] = {'pairs': len(space['came']), 'kinds': int((space['counts'] > 0).sum()), 'long_run_is_frequency': float(abs(big @ f - f).max())}
w = np.linalg.eigvals(big); w = w[np.argsort(-abs(w))]; n['big'].update(sizes=abs(w[:5]).tolist(), second=[w[1].real, abs(w[1].imag)], off={})
for s in ('cat', 'dog', 'once', 'the'):
    q = np.zeros(2000); q[space['words'].index(s)] = 1; row = []
    for t in range(21): row.append(float(abs(q - f).sum() / 2)); q = big @ q
    n['big']['off'][s] = row
n['big']['top'] = [[space['words'][i], float(f[i])] for i in np.argsort(-f)[:5]]
off = n['big']['off']; n['big']['late_ratio'] = {s: (off[s][20] / off[s][10]) ** .1 for s in off}
v = np.random.default_rng(0).normal(size=2000)               # power iteration on it
for t in range(1, 200):
    v = big @ v; v /= np.linalg.norm(v)
    if abs(v @ f) / np.linalg.norm(f) > 1 - .5e-6: n['big']['power_steps'] = t; break

# ---- covariance: four phrases, then the grown model's word vectors
D = np.array([[0., 1], [1, 0], [3, 4], [4, 3]]); X = D - D.mean(0); C = X.T @ X / 4; l, U = np.linalg.eigh(C)
n['phrases'] = {'mean': D.mean(0).tolist(), 'C': C.tolist(), 'values': l[::-1].tolist(), 'part': float(l[1] / l.sum())}
O = np.array([[2., 1], [-2, -1], [1, 1], [-1, -1]]); l, U = np.linalg.eigh(O.T @ O / 4); n['old_four'] = {'values': l[::-1].tolist(), 'direction': abs(U[:, 1]).tolist(), 'part': float(l[1] / l.sum())}
E, words, C, V, values = space['E'], space['words'], space['C'], space['V'], space['values']; X = E - E.mean(0)
part = values / values.sum(); n['pca'] = {'part': part.tolist(), 'sum': np.cumsum(part).tolist(), 'for_90': int((np.cumsum(part) < .9).sum() + 1), 'total': float(values.sum()), 'mean_length': float(np.linalg.norm(E.mean(0))), 'typical_length': float(np.median(np.linalg.norm(E, axis=1)))}
r = np.random.default_rng(0); sh = [np.linalg.eigvalsh(np.cov(np.stack([r.permutation(X[:, j]) for j in range(32)], 1).T, bias=True))[::-1][:2] / values.sum() for _ in range(20)]; n['pca']['shuffled_first'] = float(np.mean(sh, 0)[0]); n['pca']['shuffled_two'] = float(np.mean(sh, 0).sum())
l2, V2 = np.linalg.eigh(E.T @ E / len(E)); m = E.mean(0) / np.linalg.norm(E.mean(0)); n['pca']['uncentred_with_mean'] = float(abs(V2[:, -1] @ m)); n['pca']['uncentred_with_first'] = float(abs(V2[:, -1] @ V[:, 0]))
assert np.allclose(np.cov(E.T, bias=True), C) and np.allclose(np.cov(E.T) * 1999 / 2000, C)
steps = []
for seed in range(20):                                        # power iteration on the covariance: slow, because the first two are close
    v = np.random.default_rng(seed).normal(size=32)
    for t in range(1, 5000):
        v = C @ v; v /= np.linalg.norm(v)
        if np.degrees(np.arccos(min(1, abs(v @ V[:, 0])))) < 1: break
    steps.append(t)
n['pca']['power_steps_to_1_degree'] = [int(min(steps)), float(np.median(steps)), int(max(steps))]; n['pca']['ratio'] = float(values[1] / values[0])
# is a direction with much variance an important one? cut the word vectors to k directions and measure the loss
from grown import W1, W2, places, loss
heard, came = places('held', 50_000); run = lambda T: float(loss(np.maximum(T[heard].reshape(-1, 128) @ W1.T, 0) @ W2.T, came))
mean = E.mean(0); keep = lambda B, m=mean: run(m + (E - m) @ B @ B.T); n['cut'] = {'whole': run(E)}
m2 = f @ E; X2 = E - m2; V2 = np.linalg.eigh(space['C_said'])[1][:, ::-1]; held = lambda B, w, X: float(w @ ((X @ B) ** 2).sum(1) / (w @ (X ** 2).sum(1))); one = np.full(2000, 1 / 2000)   # each word counted as often as it is said
assert np.allclose(f, space['often']); n['commonest_100'] = float(np.sort(f)[-100:].sum())
for k in (2, 8, 16, 24, 30):
    c = {'kept': float(part[:k].sum()), 'loss': keep(V[:, :k]), 'random_kept': [], 'random_loss': [], 'random_loss_said_mean': [], 'random_kept_said': []}
    c.update(kept_said=held(V[:, :k], f, X2), said_loss=keep(V2[:, :k], m2), said_loss_plain_mean=keep(V2[:, :k]), said_kept=held(V2[:, :k], f, X2), said_kept_once=held(V2[:, :k], one, X))
    for seed in range(20):
        B = np.linalg.qr(np.random.default_rng(seed).normal(size=(32, 32)))[0][:, :k]; c['random_kept'].append(float(((X @ B) ** 2).sum() / (X ** 2).sum())); c['random_loss'].append(keep(B)); c['random_loss_said_mean'].append(keep(B, m2)); c['random_kept_said'].append(held(B, f, X2))
    c['last_loss'] = keep(V[:, -k:]); n['cut'][k] = c
# lesson 7's fit with 140 places: its smallest factor, over the same 30 draws
Xt = E[places('train', 100_000)[0]].reshape(-1, 128); n['few_smallest'] = float(np.median([np.linalg.eigvalsh(Xt[i].T @ Xt[i])[0] for i in (np.random.default_rng(s).permutation(100_000)[:140] for s in range(30))]))
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)

# ---- the figures' data
show = 'cat dog bird sat ran jumped said told asked good important honest red blue happy sad mom grandma sun hair park knocked poured put picked made let gave give he she little sleep one'.split()
Y = X @ V[:, :2]; fig = {'map': [[w] + Y[words.index(w)].round(3).tolist() for w in show], 'cloud': Y[::4].round(2).tolist(), 'off': {'small': n['habit']['cat']['off'][:13], 'big': off['cat'][:21]}, 'part': part.round(4).tolist()}
open(os.path.join(HERE, 'parts/22_js_eg_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. off: distance from the long run after 0, 1, 2 ... words; map and cloud: word vectors along the first two principal directions.\nwindow.EGD=' + json.dumps(fig, separators=(',', ':'), ensure_ascii=False) + ';\n')
print(json.dumps({k: v for k, v in n.items() if k not in ('pca',)}, indent=None)[:7000]); print({k: v for k, v in n['pca'].items() if k not in ('part', 'sum')}, n['pca']['sum'][1]); print('\n'.join(k + ':\n' + c['out'] for k, c in blocks.items()))
