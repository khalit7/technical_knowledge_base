"""Every number of the lesson that is not in the world's numbers.json, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py         under a minute; writes out/numbers.json, out/blocks.json, parts/20_js_cv_data.js
   ... compute.py grown                                                                              the grown model's last table from four starts, about 2 minutes; writes out/grown.json (needs the course's trained weights)"""
import contextlib, io, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
P = lambda f: os.path.join(HERE, f)

if sys.argv[1:] == ['grown']:
    import torch
    from scipy.optimize import minimize
    sys.path.insert(0, P('../../src/world')); import prepare
    z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz')); E, W1, W2 = (torch.tensor(z[k], dtype=torch.float64) for k in ('E', 'W1', 'W2'))
    heard, came, _ = prepare.load()['train']; pick = np.random.default_rng(0).permutation(len(came))[:20000]
    heard, came = torch.tensor(heard[pick]).long(), torch.tensor(came[pick]).long(); h = torch.relu(E[heard].reshape(len(heard), -1) @ W1.T); alpha = 1e-3; rows = torch.arange(len(came))

    def f(w):                                             # mean loss + alpha/2 x squared length, and its gradient
        W = torch.tensor(w).reshape(2000, 128); lp = torch.log_softmax(h @ W.T, 1); q = lp.exp(); q[rows, came] -= 1
        return (-lp[rows, came].mean() + alpha / 2 * (W * W).sum()).item(), (q.T @ h / len(came) + alpha * W).numpy().ravel()
    out = []; first = None
    for name, w in (('zeros', np.zeros(256000)), ('random, spread 0.2', np.random.default_rng(0).normal(size=256000) * .2), ('random, spread 1', np.random.default_rng(1).normal(size=256000)), ('the trained table', W2.numpy().ravel())):
        r = minimize(f, w, jac=True, method='L-BFGS-B', options=dict(maxiter=2000, maxfun=2500, gtol=1e-7, ftol=1e-13)); first = r.x if first is None else first
        out.append({'start': name, 'first': f(w)[0], 'end': r.fun, 'updates': r.nit, 'length': float(np.linalg.norm(r.x)), 'from_first': float(np.linalg.norm(r.x - first))}); print(out[-1], flush=True)
    json.dump(out, open(P('out/grown.json'), 'w'), indent=1); sys.exit()

world = {k: v['value'] for k, v in json.load(open(P('../../src/world/numbers.json')))['by_hand'].items()}
blocks = {}; space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(P('build_it.py')).read())[1:], 1):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): exec(compile(c, 'build_it.py', 'exec'), space)
    assert not err.getvalue(), err.getvalue()
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}; print(out.getvalue())
json.dump(blocks, open(P('out/blocks.json'), 'w'), indent=1)
one, two, hessian, newton, X, Y = (space[k] for k in ('one_layer', 'two_layers', 'hessian', 'newton', 'X', 'Y')); floor = world['eight.loss_floor']; W0 = np.array([[1, 0], [0, 1], [1, -2]], float); n = {}; fig = {}
assert np.allclose(one(W0)[0], world['eight.loss']) and np.allclose(one(W0)[1], world['eight.gradient'])
probs = lambda W: (lambda e: e / e.sum(1, keepdims=True))(np.exp(np.array([[2., 1], [0, 1]]) @ W.T))


def walk1(seed, k=20000, step=.5):
    W = np.random.default_rng(seed).normal(size=(3, 2)); L = []; S = W.copy()
    for _ in range(k): l, g = one(W); L.append(l); W = W - step * g
    return S, W, L + [one(W)[0]]


def walk2(seed, k=20000, step=.5):
    r = np.random.default_rng(seed); a, b = r.normal(size=(3, 2)), r.normal(size=(3, 3)); L = []
    for _ in range(k): l, g, h = two(a, b); L.append(l); a, b = a - step * g, b - step * h
    return a, b, L + [two(a, b)[0]]


# ---- the puzzle: starts 0 to 4, and all hundred ends of the two-layer model with the units that are on
r1 = [walk1(s) for s in range(100)]; r2 = [walk2(s) for s in range(100)]
n['one_layer'] = [{'start': L[0], 'end': L[-1], 'W': W.round(4).tolist(), 'column_sums': [S.sum(0).round(6).tolist(), W.sum(0).round(6).tolist()], 'q': probs(W).round(4).tolist()} for S, W, L in r1[:5]]
n['one_layer_all'] = {'highest_end': max(L[-1] for _, _, L in r1), 'largest_probability_gap': max(float(abs(probs(W) - [[.25, .25, .5], [.5, .25, .25]]).max()) for _, W, _ in r1), 'start_range': [min(L[0] for *_, L in r1), max(L[0] for *_, L in r1)]}
on = lambda a: [int((x @ a.T > 0).sum()) for x in (np.array([2., 1]), np.array([0., 1]))]
kinds = {}
for a, b, L in r2:
    u = on(a); k = ('both' if min(u) > 0 else 'none' if max(u) == 0 else 'one'); kinds.setdefault(k, []).append(L[-1])
n['two_layers'] = {k: {'count': len(v), 'min': min(v), 'max': max(v)} for k, v in kinds.items()}; n['two_first5'] = [{'start': L[0], 'end': L[-1], 'on': on(a)} for a, b, L in r2[:12]]
worst = -9.; lost = back = ever = 0                                          # runs in which a phrase loses all its units, and in which a lost phrase comes back
for s in range(100):
    r = np.random.default_rng(s); a, b = r.normal(size=(3, 2)), r.normal(size=(3, 3)); was = np.zeros(2, bool); came_back = False
    for _ in range(20000):
        off = np.array(on(a)) == 0; came_back |= bool((was & ~off).any()); was |= off; _, g, h = two(a, b); a, b = a - .5 * g, b - .5 * h
    top = [float((x0 @ a.T).max()) for x0 in ([2., 1.], [0., 1.])]; worst = max([worst] + [v for v in top if v <= 0])
    lost += bool((np.array(on(a)) == 0).any()); back += came_back; ever += bool(was.any())
n['lost_phrases'] = {'ever': ever, 'at_the_end': lost, 'runs_with_a_comeback': back, 'closest_to_on': worst}
slow = {}
for step in (.1, 1.0):
    c = {}
    for s in range(100): e = round(walk2(s, 20000, step)[2][-1], 3); c[e] = c.get(e, 0) + 1
    slow[str(step)] = {str(k): c[k] for k in sorted(c)}
n['two_layers_other_steps'] = slow
n['ln3'] = float(np.log(3)); n['mean_ln3_floor'] = float((np.log(3) + floor) / 2)
fig['one'] = [[float(v) for v in L[:41]] for _, _, L in r1[:5]]; fig['two'] = {str(s): [round(float(v), 5) for v in r2[s][2][:201]] for s in range(12)}
# ---- two weights in a row, and the average of a network and its twin
mids = []; swaps = [(0, 1), (0, 2), (1, 2)]
for a, b, L in r2:
    if L[-1] > floor + 1e-3: continue
    for i, j in swaps:
        p = [0, 1, 2]; p[i], p[j] = j, i; a2, b2 = a[p], b[:, p]; assert abs(two(a2, b2)[0] - L[-1]) < 1e-12; mids.append(two((a + a2) / 2, (b + b2) / 2)[0] - L[-1])
n['twins'] = {'pairs': len(mids), 'higher': int(sum(m > 1e-6 for m in mids)), 'median': float(np.median(mids)), 'max': max(mids), 'min': min(mids)}
a, b, L = r2[1]; best = None
for i, j in swaps:
    p = [0, 1, 2]; p[i], p[j] = j, i; m = two((a + a[p]) / 2, (b + b[:, p]) / 2)[0]
    if best is None or m > best[0]: best = (m, p)
p = best[1]; ts = np.linspace(-.25, 1.25, 61); fig['twin'] = [[float(t), float(two(a + t * (a[p] - a), b + t * (b[:, p] - b))[0])] for t in ts]; n['twin_shown'] = {'swap': p, 'end': L[-1], 'middle': best[0], 'W1': a.round(3).tolist(), 'W2': b.round(3).tolist()}
A, B = W0, r1[4][0]; fig['line'] = [[float(t), float(one(A + t * (B - A))[0])] for t in ts]; n['line_shown'] = {'A': one(A)[0], 'B': one(B)[0], 'middle': one((A + B) / 2)[0], 'chord': (one(A)[0] + one(B)[0]) / 2, 'WB': B.round(3).tolist()}
rng = np.random.default_rng(5); worst = 0; low = 9
for _ in range(2000):
    U, V = rng.normal(size=(2, 3, 2)) * rng.choice([.5, 2, 5]); worst = max(worst, one((U + V) / 2)[0] - (one(U)[0] + one(V)[0]) / 2)
n['chord_test_2000'] = float(worst)
# ---- one example alone: no lowest point
x = np.array([2., 1]); y = np.array([0, 0, 1.]); W = W0.copy(); rows = []
for k in range(10001):
    s = W @ x; q = np.exp(s - s.max()); q /= q.sum()
    if k in (0, 1, 10, 100, 1000, 10000): rows.append([k, float(-np.log(q[2])), float(np.linalg.norm(W))])
    W = W - np.outer(q - y, x)
n['one_example'] = rows
# ---- the price of a limit
f = lambda a, b: (a - 5) ** 2 + 3 * (b - 2) ** 2
def bowl(c): m = max(0, 1.5 * (7 - c)); a, b = 5 - m / 2, 2 - m / 6; return [c, a, b, f(a, b), m]
n['bowl'] = [bowl(c) for c in (1, 2, 3, 3.1, 4, 5, 6, 7, 8)]
R = space['best_within']; err = space['error']; Q = space['best']; w = Q(1.0); n['ridge_1'] = {'w': w.tolist(), 'squared_length': float(w @ w), 'error': float(err(w)), 'gradient': (2 * space['A'].T @ (space['A'] @ w - space['y'])).tolist()}
n['limits'] = [[lim, *R(lim)[0].tolist(), float(err(R(lim)[0])), R(lim)[1]] for lim in (.1, .2, .3, .4, .5, .6, .61, 1.)]
w5 = Q(0.); n['shortened'] = {'w': (w5 * (w @ w / (w5 @ w5)) ** .5).tolist(), 'error': float(err(w5 * (w @ w / (w5 @ w5)) ** .5))}
# ---- Newton
full = []; W = W0.copy()
for k in range(4): full.append(float(one(W)[0])); W = W + np.linalg.solve(hessian(W) + 1e-6 * np.eye(6), -one(W)[1].ravel()).reshape(3, 2)
n['newton_full'] = full; first = {}
for k in range(0, 7):
    W = W0.copy()
    for _ in range(k): W = W - one(W)[1]
    first[k] = [float(v) for v in newton(W, 4 if k else 2, False)[1]]
n['newton_after_updates'] = first; g = one(W0)[1]; H = hessian(W0); c, V = np.linalg.eigh(H); n['curvatures_start'] = c.round(6).tolist(); n['slopes_along'] = (V.T @ g.ravel()).round(6).tolist()
J = np.linalg.solve(H + 1e-6 * np.eye(6), -g.ravel()).reshape(3, 2); n['jump'] = J.round(3).tolist(); n['jump_length'] = float(np.linalg.norm(J)); n['jump_bowl'] = float(one(W0)[0] + (g * J).sum() + .5 * J.ravel() @ H @ J.ravel()); n['jump_real'] = float(one(W0 + J)[0])
fig['jump'] = [[float(t), float(one(W0 + t * J)[0]), float(one(W0)[0] + t * (g * J).sum() + .5 * t * t * J.ravel() @ H @ J.ravel())] for t in np.linspace(0, 1.1, 45)]
sizes = []; W = W0.copy()
for _ in range(4):
    g = one(W)[1].ravel(); J = np.linalg.solve(hessian(W) + 1e-6 * np.eye(6), -g).reshape(3, 2); s = 1.
    while one(W + s * J)[0] > one(W)[0] + 1e-12: s /= 2
    sizes.append(s); W = W + s * J
n['halving_sizes'] = sizes
bad = 0; need = []
for s in range(200):
    W = np.random.default_rng(s).normal(size=(3, 2)); ok = False
    with np.errstate(all='ignore'):
        try: l = newton(W, 20, False)[1]; ok = bool(l[-1] < floor + 1e-6)
        except np.linalg.LinAlgError: pass
    bad += not ok; l = newton(W, 20, True)[1]; need.append(next((k for k, v in enumerate(l) if v < floor + 1e-6), None))
n['newton_200'] = {'full_fails': bad, 'halving_fails': need.count(None), 'halving_updates': [min(need), float(np.median(need)), max(need)] if None not in need else need}
# ---- the race on the eight examples: height above the floor, updates and gradients to 1e-6
gd = []; W = W0.copy()
for _ in range(80): l, g = one(W); gd.append(float(l - floor)); W = W - 1.876 * g
import torch
F = torch.nn.functional; tX, words = torch.tensor(X), torch.tensor(Y).argmax(1); qn = [[0, float(one(W0)[0] - floor)]]
for k in range(1, 15):                                  # one step() of k updates; stop when it ends early by its own tolerance
    T = torch.tensor(W0, requires_grad=True); opt = torch.optim.LBFGS([T], max_iter=k, max_eval=100, line_search_fn='strong_wolfe'); calls = [0]
    def closure(): calls[0] += 1; opt.zero_grad(); v = F.cross_entropy(tX @ T.T, words); v.backward(); return v
    opt.step(closure)
    if opt.state[T]['n_iter'] < k: break
    qn.append([calls[0], float(one(T.detach().numpy())[0] - floor)])
# Fisher information against Gauss-Newton, at lesson 0's weights
S = X @ W0.T; qq = np.exp(S - S.max(1, keepdims=True)); qq /= qq.sum(1, keepdims=True); sq = lambda i, t: (lambda v: np.outer(v, v))(np.outer(qq[i] - t, X[i]).ravel())
gn = sum(np.kron(np.diag(qq[i]) - np.outer(qq[i], qq[i]), np.outer(X[i], X[i])) for i in range(8)) / 8; fi = sum(qq[i, k] * sq(i, np.eye(3)[k]) for i in range(8) for k in range(3)) / 8; em = sum(sq(i, Y[i]) for i in range(8)) / 8
n['fisher'] = {'model_words': float(abs(gn - fi).max()), 'observed_words': float(abs(gn - em).max())}
# Newton's jump on (ab - 1)^2 at (0.1, 0.1): gradient times jump, and the lowest loss on the way
c = .1; Hc = np.array([[2 * c * c, 4 * c * c - 2], [4 * c * c - 2, 2 * c * c]]); gc = 2 * (c * c - 1) * c * np.ones(2); jc = np.linalg.solve(Hc, -gc); lc = lambda t: (np.prod(c + t * jc) - 1) ** 2
n['uphill'] = {'gradient_times_jump': float(gc @ jc), 'start': float(lc(0)), 'halvings': [float(lc(2. ** -k)) for k in range(21)]}
nw = [float(v - floor) for v in newton(W0, 6, True)[1]]; to = lambda s: next(k for k, v in enumerate(s) if v < 1e-6)
n['race'] = {'gd': to(gd), 'lbfgs': to([v for _, v in qn]), 'lbfgs_gradients': qn[to([v for _, v in qn])][0], 'newton': to(nw)}; fig['race'] = {'gd': gd[:41], 'lbfgs': [v for _, v in qn], 'newton': nw}
N = 336384; n['cost'] = {'entries': N * N, 'GB': N * N * 4 / 1e9, 'solve': N ** 3 / 3}
json.dump(n, open(P('out/numbers.json'), 'w'), indent=1); r = lambda o: {k: r(v) for k, v in o.items()} if isinstance(o, dict) else [r(v) for v in o] if isinstance(o, list) else float('%.5g' % o) if isinstance(o, float) else o
open(P('parts/20_js_cv_data.js'), 'w').write('// written by src/compute.py\nwindow.CVD=' + json.dumps(r(fig), separators=(',', ':')) + ';\n')
print(json.dumps({k: v for k, v in n.items()}, indent=None))
