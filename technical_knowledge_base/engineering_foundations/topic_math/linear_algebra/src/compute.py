"""Every number of this lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py     (about a minute; writes out/numbers.json, out/blocks.json and parts/22_js_sv_data.js)"""
import contextlib, io, json, os, re, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(HERE)
blocks = {}; space = {}
for key, f in (('s', 'steps.py'), ('b', 'build_it.py')):
    for i, c in enumerate(re.split(r'# --- \d+\n', open(f).read())[1:], 1):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): exec(compile(c, f, 'exec'), space)
        assert not err.getvalue(), err.getvalue()
        blocks[f'{key}{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open('out/blocks.json', 'w'), indent=1)
n = {}; sv = lambda M: np.linalg.svd(M, compute_uv=False)
from grown import E, W1, W2, loss, words
h, came = space['h'], space['came']; x = space['x']
last = lambda T: float(loss(h @ T.T, came)); first = lambda T: float(loss(np.maximum(x @ T.T, 0) @ W2.T, came))
KS = (128, 127, 126, 124, 120, 116, 112, 104, 96, 80, 64, 48, 32, 16, 8, 4, 1)

# ---- the grown model's tables: spectra, and what cutting them costs
r = np.random.default_rng(0)
for name, M, f in (('W2', W2, last), ('W1', W1, first), ('E', E, None)):
    U, s, Vt = np.linalg.svd(M, full_matrices=False); c = np.cumsum(s ** 2) / (s ** 2).sum()
    n[name] = {'shape': M.shape, 's': s.tolist(), 'fro': float(np.linalg.norm(M)), 'typical': float(np.linalg.norm(M) / M.shape[1] ** .5), 'condition': float(s[0] / s[-1]), 'for': {q: int(np.searchsorted(c, q) + 1) for q in (.5, .9, .99)}, 'share': c.tolist()}
    n[name]['random_for_90'] = int(np.searchsorted(np.cumsum((q := sv(r.normal(size=M.shape))) ** 2) / (q ** 2).sum(), .9) + 1)
    if f: n[name]['cut'] = {k: f((U[:, :k] * s[:k]) @ Vt[:k]) for k in KS}
n['uncut'] = last(W2); n['places'] = len(came)
# ---- other ways to throw numbers away from W2 (Advanced)
said = np.bincount(__import__('prepare').load()['train'][1], minlength=2000); said = said / said.sum(); root = np.sqrt(said)[:, None] + 1e-6
Uf, sf, Vf = np.linalg.svd(W2 * root, full_matrices=False); Z = h @ W2.T; V = np.linalg.eigh(Z.T @ Z)[1][:, ::-1]; n['other'] = {}
for k in (112, 96, 64, 32):
    Q = [np.linalg.qr(np.random.default_rng(seed).normal(size=(128, 128)))[0][:, :k] for seed in range(5)]
    n['other'][k] = {'rows_by_use': last((Uf[:, :k] * sf[:k]) @ Vf[:k] / root), 'by_scores': last(V[:, :k] @ (V[:, :k].T @ W2)), 'random': [last(W2 @ q @ q.T) for q in Q]}
size = np.sort(abs(W2).ravel()); n['zero_smallest'] = {q: last(np.where(abs(W2) < size[int(q * len(size))], 0, W2)) for q in (.1, .2, .25, .3, .35, .4, .5, .8)}
n['share_of_smallest_weights'] = {q: float((size[:int(q * len(size))] ** 2).sum() / (size ** 2).sum()) for q in (.2, .3, .5)}; n['share_of_weakest_directions'] = {j: float(1 - n['W2']['share'][127 - j]) for j in (26, 64)}
n['e_minus_loss'] = {k: float(np.exp(n['uncut'] - n['W2']['cut'][k])) for k in (112, 96, 64)}

# ---- a stack of 20 random tables of width 128 with relu: how long is the gradient when it arrives?
width, depth = 128, 20; n['stack'] = {}
for spread in (.45, 1., 2 ** .5, 2.):
    g_len, tops, bound, on, upd = [], [], [], [], []
    for seed in range(20):
        r = np.random.default_rng(seed); Ws = [r.normal(size=(width, width)) * spread / width ** .5 for _ in range(depth)]
        a, open_, into = r.normal(size=width), [], []
        for W in Ws: into.append(np.linalg.norm(a)); z = W @ a; open_.append(z > 0); a = np.maximum(z, 0)
        g = r.normal(size=width); g /= np.linalg.norm(g); path, size = [1.], []
        for W, m, i in zip(Ws[::-1], open_[::-1], into[::-1]): size.append(float(np.linalg.norm(g * m) * i)); g = W.T @ (g * m); path.append(float(np.linalg.norm(g)))
        g_len.append(path); upd.append([size[-1] / into[0], size[0] / into[0]]); t = [sv(W)[0] for W in Ws]; tops.append(t); bound.append(float(np.prod(t))); on.append(np.mean(open_))
        if spread == .45: assert max(t) < 1
    e = np.array(g_len)[:, -1]
    n['stack'][f'{spread:.3g}'] = {'largest': float(np.mean(tops)), 'largest_range': [float(np.min(tops)), float(np.max(tops))], 'bound': float(np.median(bound)), 'median': float(np.median(e)), 'range': [float(e.min()), float(e.max())], 'typical_guess': float((spread / 2 ** .5) ** depth), 'open': float(np.mean(on)), 'weight_slopes_first_last': np.median(upd, 0).tolist(), 'path': np.median(g_len, 0).tolist()}

# 1,000 more stacks with the typical stretch 1: the forecast is for the root of the average square, and the median lies below it
e = []
for seed in range(1000, 2000):
    r = np.random.default_rng(seed); Ws = [r.normal(size=(width, width)) / width ** .5 for _ in range(depth)]; a, open_ = r.normal(size=width), []
    for W in Ws: z = W @ a; open_.append(z > 0); a = np.maximum(z, 0)
    g = r.normal(size=width); g /= np.linalg.norm(g)
    for W, m in zip(Ws[::-1], open_[::-1]): g = W.T @ (g * m)
    e.append(np.linalg.norm(g))
n['stack_1000'] = {'median': float(np.median(e)), 'root_of_average_square': float(np.mean(np.square(e)) ** .5)}

# ---- the badly conditioned guest, three long phrases, and a polynomial in 32 bits
B = np.array([[1, 1], [1, 1.001]]); U, s, Vt = np.linalg.svd(B); a, b = np.linalg.solve(B, [2, 2.001]), np.linalg.solve(B, [2, 2.002])
nudge = U.T @ [0, .001]; n['guest'] = {'s': s.tolist(), 'condition': float(s[0] / s[1]), 'solutions': [a.tolist(), b.tolist()], 'nudge_parts': nudge.tolist(), 'answer_parts': (nudge / s).tolist(), 'relative_in': float(.001 / np.hypot(2, 2.001)), 'amplified': float(np.hypot(*(b - a)) / np.hypot(*a) / (.001 / np.hypot(2, 2.001)))}
# least squares with a leftover error: how much can a tiny relative change of X (Frobenius norm) grow? (derivative by differences)
X = np.array([[50, 50], [50, 51], [51, 50]], float); w = np.array([.6, .5]); p = X @ w; off = np.linalg.svd(X)[0][:, 2]; n['leftover'] = {}
for t in (0, .1, 1):
    y, J = p + t * np.linalg.norm(p) * off, []
    for i in range(6):
        d = np.zeros(6); d[i] = 1e-5; d = d.reshape(3, 2); J.append((np.linalg.lstsq(X + d, y)[0] - np.linalg.lstsq(X - d, y)[0]) / 2e-5)
    n['leftover'][t] = float(sv(np.array(J))[0] * sv(X)[0] / np.linalg.norm(w))
f = np.float32; n['phrases'] = {}
for N in (50, 500, 1000, 3000, 5000):
    X = np.array([[N, N], [N, N + 1], [N + 1, N]], f); y = (X.astype(float) @ [.6, .5]).astype(f); s = sv(X.astype(float))
    try: w = np.linalg.solve(X.T @ X, X.T @ y).tolist()
    except np.linalg.LinAlgError: w = 'singular'
    n['phrases'][N] = {'s': s.tolist(), 'condition': float(s[0] / s[1]), 'normal': w, 'lstsq': np.linalg.lstsq(X, y)[0].tolist(), 'torch': torch.linalg.lstsq(torch.tensor(X), torch.tensor(y)).solution.tolist()}
t = np.linspace(0, 1, 50); X = np.vander(t, 7, increasing=True); w = np.array([1, -2, 3, -4, 5, -6, 7.]); X32, y32 = X.astype(f), (X @ w).astype(f); q, r_ = np.linalg.qr(X32); rel = lambda v: float(np.linalg.norm(v - w) / np.linalg.norm(w))
n['polynomial'] = {'condition': float(np.linalg.cond(X)), 'normal': rel(np.linalg.solve(X32.T @ X32, X32.T @ y32)), 'normal_torch': rel(torch.linalg.solve(torch.tensor(X32).T @ torch.tensor(X32), torch.tensor(X32).T @ torch.tensor(y32)).numpy()), 'qr': rel(np.linalg.solve(r_, q.T @ y32)), 'normal_64': rel(np.linalg.solve(X.T @ X, X.T @ (X @ w)))}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open('out/numbers.json', 'w'), indent=1)
fig = {'W2': np.round(n['W2']['s'], 2).tolist(), 'W1': np.round(n['W1']['s'], 3).tolist(), 'cut2': [[k, round(v, 3)] for k, v in n['W2']['cut'].items()][::-1], 'cut1': [[k, round(v, 3)] for k, v in n['W1']['cut'].items()][::-1], 'uncut': round(n['uncut'], 3), 'stack': {k: v['path'] for k, v in n['stack'].items()}}
open('parts/22_js_sv_data.js', 'w').write('// written by src/compute.py; do not edit by hand. W2, W1: singular values of the grown model\'s tables; cut2, cut1: [directions kept, loss]; stack: length of the gradient after 0, 1, 2 ... tables, middle of 20 runs.\nwindow.SVD9=' + json.dumps(fig, separators=(',', ':')) + ';\n')
show = {k: v for k, v in n.items() if k not in ('W2', 'W1', 'E')}
for v in show['stack'].values(): v.pop('path')
print(json.dumps(show, indent=None)); print({k: {a: b for a, b in n[k].items() if a not in ('s', 'share')} for k in ('W2', 'W1', 'E')}); print('\n'.join(k + ':\n' + c['out'] for k, c in blocks.items()))
