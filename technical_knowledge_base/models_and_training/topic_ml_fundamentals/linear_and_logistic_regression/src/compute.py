"""Every number of this lesson that is not in the world's numbers.json, the printed code's real output (build_it.py, block by block) and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B compute.py     (under a minute; writes out/numbers.json, out/blocks.json, parts/22_js_ll_data.js)"""
import contextlib, io, json, os, re, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(HERE, '../../src/world'); sys.path[:0] = [HERE, WORLD]; sys.dont_write_bytecode = True
import numpy as np, sklearn, torch
from sklearn.linear_model import LinearRegression, LogisticRegression
from by_hand import MESSAGES, WHO, X as E8, y as Y8, CORNERS, CORNER_Y
from inbox import CLUES, TOPICS, best_possible, log_loss, make_inbox, split_by_customer, with_products
n = {}; one = lambda M: np.c_[M, np.ones(len(M))]; sig = lambda z: 1 / (1 + np.exp(-z))

# ---- sections 1 and 2: the four times. x in tens of words
x, t = np.array([1., 2, 3, 4]), np.array([24., 22, 54, 60])
def step(u, w, b, eta):
    e = w * u + b - t; return w - eta * 2 * (e * u).mean(), b - eta * 2 * e.mean()
mse = lambda u, w, b: float(((w * u + b - t) ** 2).mean())
n['start'] = {'guess': (10 * x + 12).tolist(), 'mse': mse(x, 10, 12), 'slopes': [2 * float(((10 * x + 12 - t) * x).mean()), 2 * float((10 * x + 12 - t).mean())]}
w, b, path = 10., 12., [[0, 10., 12., mse(x, 10, 12)]]
for i in range(1, 2001):
    w, b = step(x, w, b, .05)
    if i in (1, 2, 5, 10, 20, 50, 100, 200, 300, 500, 1000, 2000): path.append([i, w, b, mse(x, w, b)])
n['descent'] = path
# scaling: the same starting line and target in three units; for each unit the best of 60 step sizes
u = {'words': 10 * x, 'tens of words': x, 'scaled': (x - x.mean()) / x.std()}; s0 = {'words': (1., 12.), 'tens of words': (10., 12.), 'scaled': (10 * x.std(), 37.)}; n['units'] = {}; curves = {}
def count(v, w, b, eta, goal=49.1, most=60000):
    for i in range(1, most):
        w, b = step(v, w, b, eta); L = mse(v, w, b)
        if L < goal: return i
        if L > 1e6: return None
for k, v in u.items():
    H = 2 * one(v).T @ one(v) / 4; lim = 2 / np.linalg.eigvalsh(H)[-1]; got = [(c, f * lim) for f in np.linspace(.05, .995, 60) if (c := count(v, *s0[k], f * lim))]
    c, eta = min(got); w, b = s0[k]; L = [mse(v, w, b)]
    for i in range(6000): w, b = step(v, w, b, eta); L.append(mse(v, w, b))
    sl = 2 * float(((s0[k][0] * v + s0[k][1] - t) * v).mean()), 2 * float((s0[k][0] * v + s0[k][1] - t).mean())
    n['units'][k] = {'largest safe step': float(lim), 'best step': float(eta), 'steps to 49.1': c, 'first slopes': sl, 'clue': v.tolist()}; curves[k] = L
w, b = step(u['scaled'], *s0['scaled'], .5); n['units']['scaled']['one step of 0.5'] = [w, b, mse(u['scaled'], w, b)]

# one long and one short step in words; the same search with only the average subtracted
n['one_step_in_words'] = [[eta, *(p := step(u['words'], 1., 12., eta)), mse(u['words'], *p)] for eta in (.01, .001)]; n['centred'] = {}
for k, v, a in (('words', 10 * x - 25, 1.), ('tens of words', x - 2.5, 10.)):
    lim = 2 / np.linalg.eigvalsh(2 * one(v).T @ one(v) / 4)[-1]; n['centred'][k] = min((c, float(f * lim)) for f in np.linspace(.05, .995, 60) if (c := count(v, a, 37., f * lim)))

# ---- sections 3 to 6: minutes in the inbox
box = make_inbox(seed=0); tr, te = split_by_customer(box, seed=0); words, dam, m = box['X'][:, 0], (box['topic'] == 3) * 1., box['minutes']
rms = lambda f, M: float(np.sqrt(((f.predict(M[te]) - m[te]) ** 2).mean()))
M = np.c_[words, dam]; f = LinearRegression().fit(M[tr], m[tr]); n['two_clues'] = {'w': f.coef_.tolist(), 'b': float(f.intercept_), 'rmse': rms(f, M), 'messages': len(tr), 'held out': len(te), 'sd': M[tr].std(0).tolist(), 'mean': M[tr].mean(0).tolist(), 'per sd': (f.coef_ * M[tr].std(0)).tolist(), 'mean minutes': float(m[tr].mean())}
f = LinearRegression().fit(words[tr, None], m[tr]); n['words_only'] = {'w': f.coef_.tolist(), 'b': float(f.intercept_), 'rmse': rms(f, words[:, None])}
f = LinearRegression().fit(np.c_[words, box['topic'] + 1.][tr], m[tr]); n['topic_as_number'] = {'w': f.coef_.tolist(), 'b': float(f.intercept_), 'rmse': rms(f, np.c_[words, box['topic'] + 1.])}
O = np.eye(5)[box['topic']]; M = np.c_[words, O[:, 1:]]; f = LinearRegression().fit(M[tr], m[tr]); n['one_hot'] = {'w': f.coef_.tolist(), 'b': float(f.intercept_), 'rmse': rms(f, M)}
g = LinearRegression().fit(np.c_[words, O][tr], m[tr]); n['one_hot_all_five'] = {'w': g.coef_.tolist(), 'b': float(g.intercept_), 'same guesses': float(abs(g.predict(np.c_[words, O]) - f.predict(M)).max()), 'rank, columns': [int(np.linalg.matrix_rank(one(np.c_[words, O][tr]))), 7]}
n['noise_rmse'] = float(np.sqrt(((box['minutes_expected'] - m)[te] ** 2).mean()))
n['twins'] = []; n['topics_30'] = []   # topics_30: per inbox the miss with words, plus numbered topic, plus one-hot topic; the two weights of section 3
for s in range(30):
    c = make_inbox(seed=s); i, j = split_by_customer(c, seed=s); W, C, T = c['X'][:, 0], c['characters'], c['minutes']; a = LinearRegression().fit(W[i, None], T[i]); two = LinearRegression().fit(np.c_[W, C][i], T[i]); r = lambda h, Q: float(np.sqrt(((h.predict(Q[j]) - T[j]) ** 2).mean()))
    n['twins'].append([float(a.coef_[0]), *two.coef_.tolist(), float(two.coef_ @ [1, 5.6]), r(a, W[:, None]), r(two, np.c_[W, C]), float(np.corrcoef(W[i], C[i])[0, 1])])
    miss = lambda Q: r(LinearRegression().fit(Q[i], T[i]), Q); t = c['topic']
    n['topics_30'].append([miss(W[:, None]), miss(np.c_[W, t + 1.]), miss(np.c_[W, np.eye(5)[t][:, 1:]]), *LinearRegression().fit(np.c_[W, t == 3][i], T[i]).coef_.tolist()])
q = np.array(n['twins']); n['twins_sd'] = q[:6].std(0, ddof=1).tolist(); n['twins_range_30'] = [q.min(0).tolist(), q.max(0).tolist()]

# ---- sections 7 to 9: urgent or not on the eight messages
c = np.linalg.lstsq(one(E8), Y8)[0]; n['line_on_labels'] = {'w': c.tolist(), 'guesses': dict(zip(WHO, (one(E8) @ c).tolist())), '14 hours, 3 marks': float(c @ [14, 3, 1])}
A = one(E8); th = np.array([.5, 1, -7]); q0 = sig(A @ th); n['update_rows'] = [[WHO[i], *E8[i].tolist(), float(A[i] @ th), float(q0[i]), Y8[i], float(q0[i] - Y8[i]), *((q0[i] - Y8[i]) * E8[i]).tolist()] for i in range(8)]
n['update_sums'] = (A.T @ (q0 - Y8)).tolist(); n['more_updates'] = []
for i in range(0, 200001):
    z = A @ th
    if i in (0, 1, 2, 3, 5, 10, 100, 1000, 10000, 100000, 200000): n['more_updates'].append([i, *th.tolist(), float(log_loss(Y8, sig(z))), int(((z > 0) != Y8).sum())])
    th = th - .2 * A.T @ (sig(z) - Y8) / 8
n['nudge'] = {'Omar z': -2.5, 'loss': float(np.log(1 + np.exp(2.5))), 'loss at -2.499': float(np.log(1 + np.exp(2.499)))}
far = E8.copy(); keep = [i for i in range(8) if WHO[i] != 'Hugo']; th = np.array([.5, 1, -7.]); n['without_hugo'] = []
for i in range(0, 100001):
    if i in (0, 100, 1000, 10000, 100000): n['without_hugo'].append([i, *th.tolist(), float(log_loss(Y8[keep], np.clip(sig(A[keep] @ th), 1e-300, 1)))])
    th = th - .2 * A[keep].T @ (sig(A[keep] @ th) - Y8[keep]) / 7

# ---- section 10: three teams, weights chosen by hand
S = np.array([1., 2, -1]); n['softmax'] = {'e': np.exp(S).tolist(), 'total': float(np.exp(S).sum()), 'q': (np.exp(S) / np.exp(S).sum()).tolist()}

# ---- section 11: the inbox, one line against one line with three made-up clues
X, y, V = box['X'], box['urgent'], with_products(box['X']); new = V[:, 6] > 0; bins = [0, 3, 6, 9, 12, 16, 60]; tab = []
for a, z in zip(bins[:-1], bins[1:]):
    k = (X[:, 1] >= a) & (X[:, 1] < z); tab.append([a, z] + [v for g in (new, ~new) for v in (int((k & g).sum()), float(y[k & g].mean()), float(X[k & g, 1].mean()))])
n['urgent_by_wait'] = {'columns': ['from', 'to', 'new: messages', 'share urgent', 'mean wait', 'regular: messages', 'share urgent', 'mean wait'], 'rows': tab}
def fit(M):
    mu, sd = M[tr].mean(0), M[tr].std(0); h = LogisticRegression(alpha=0, max_iter=5000, tol=1e-9).fit((M[tr] - mu) / sd, y[tr]); q = h.predict_proba((M - mu) / sd)[:, 1]
    return {'per sd': h.coef_[0].tolist(), 'per unit': (h.coef_[0] / sd).tolist(), 'b': float(h.intercept_[0] - (h.coef_[0] * mu / sd).sum()), 'accuracy': float(((q[te] > .5) == y[te]).mean()), 'loss': log_loss(y[te], q[te])}
n['inbox_line'] = fit(X); n['inbox_products'] = fit(V); n['inbox_names'] = CLUES + ['new', 'new x hours', 'new x marks']; n['inbox_urgent'] = float(y.mean()); n['inbox_best'] = best_possible(box['p'][te], y[te])
n['corner_product'] = (CORNERS @ [2, 2] - 4 * CORNERS[:, 0] * CORNERS[:, 1] - 1).tolist(); assert ((np.array(n['corner_product']) > 0) == CORNER_Y).all()
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__, 'scikit-learn': sklearn.__version__}

blocks = {}; space = {}
if os.path.exists(os.path.join(HERE, 'build_it.py')):
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): exec(compile(c, 'build_it.py', 'exec'), space)
        assert not err.getvalue(), err.getvalue(); blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)

r = lambda v, d=3: [r(a, d) for a in v] if isinstance(v, (list, tuple, np.ndarray)) else round(float(v), d); pick = np.random.default_rng(0).permutation(tr)[:260]; k = lambda L: [[i, r(v, 4)] for i, v in enumerate(L) if i in {int(round(10 ** e)) for e in np.linspace(0, 3.77, 90)}]
fig = {'descent': r(path), 'units': {a: k(L) for a, L in curves.items()}, 'minutes': [[int(words[i]), int(dam[i]), r(m[i], 1)] for i in pick], 'twins': [[r(v[1]), r(v[2], 4)] for v in n['twins']], 'wait': r(tab)}
open(os.path.join(HERE, 'parts/22_js_ll_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. Descent on the four times, loss curves in three units, 260 inbox messages, the weights of 30 inboxes, share urgent by hours waited.\nwindow.LLD=' + json.dumps(fig, separators=(',', ':')) + ';\n')
if __name__ == '__main__':
    print(json.dumps({k: v for k, v in n.items()}, indent=None)); [print(k + ':\n' + c['out']) for k, c in blocks.items()]
