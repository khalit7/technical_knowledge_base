"""Every number of this lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py
   writes out/numbers.json, out/blocks.json and parts/22_js_sg_data.js. Exact where a formula exists; simulations say how many draws."""
import contextlib, io, json, math, os, re, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as m
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
N = {}; lst = lambda a: np.asarray(a, float).round(10).tolist()
z = np.array([2., 1, 0]); q = m.softmax(z); p = np.array([.25, .25, .5]); Y = np.eye(3); NS = (12, 100, 1000, 10000, 100000)
# the page's stream: rng(7) of the world, one number per word
r = m.rng(7); u = np.array([r() for _ in range(300000)]); one = u[:100000]
stack = lambda q, u: np.searchsorted(np.cumsum(q)[:-1], u, side='right')
w = stack(q, one); hit = w == 2; weight = p / q
N['stack'] = {str(n): lst(np.bincount(w[:n], minlength=3) / n) for n in NS}; N['first12'] = w[:12].tolist()
zz = z + [0, 0, .01]; w2 = stack(m.softmax(zz), one); N['nudge'] = {str(n): [int((w[:n] != w2[:n]).sum()), float((w2[:n] == 2).mean() - (w[:n] == 2).mean())] for n in NS}; N['nudge_exact'] = float(m.softmax(zz)[2] - q[2])
noise = -np.log(-np.log(u.reshape(-1, 3))); g = (z + noise).argmax(1); N['gumbel'] = {str(n): lst(np.bincount(g[:n], minlength=3) / n) for n in NS}; N['gumbel_first'] = {'u': lst(u[:9]), 'noise': lst(noise[:3]), 'sum': lst((z + noise)[:3]), 'words': g[:12].tolist()}
R = np.random.default_rng(1); N['normal_noise'] = lst(np.bincount((z + R.standard_normal((4_000_000, 3))).argmax(1), minlength=3) / 4e6)
sd = math.sqrt(q[2] * (1 - q[2])); N['mc'] = {'sd': sd, 'se': {str(n): sd / math.sqrt(n) for n in NS}, 'for_tenth': (sd / (q[2] / 10)) ** 2}
N['is'] = {'weights': lst(weight), 'est': {str(n): float((weight[2] * hit[:n]).mean()) for n in NS}, 'sum12': float(weight[w[:12]].sum()), 'sd': math.sqrt(p[2] ** 2 / q[2] - p[2] ** 2), 'sd_direct': .5, 'ratio': (p[2] ** 2 / q[2] - .25) / .25,
           'rare': {'sd': math.sqrt(.25 / .001 - .25), 'none_in_1000': .999 ** 1000, 'weight': 500.}}
S = Y - q                                                    # slope of ln q(word): one row per drawn word
def est(R_, b=0.):
    e = (np.asarray(R_, float) - b)[:, None] * S; mean = q @ e; var = q @ e ** 2 - mean ** 2
    return {'per_word': lst(e), 'mean': lst(mean), 'var': lst(var), 'sd': lst(np.sqrt(var)), 'total': float(var.sum())}
N['score'] = lst(S); N['sf'] = {'plain': est([0, 0, 1]), 'base': est([0, 0, 1], q[2]), 'ten': est([10, 10, 11]), 'ten_base': est([10, 10, 11], 10 + q[2])}
b = (q[:, None] * S ** 2 * np.array([0, 0, 1.])[:, None]).sum() / (q[:, None] * S ** 2).sum(); N['sf']['best'] = [float(b), est([0, 0, 1], b)['total']]
N['sf']['draws'] = {str(n): lst((hit[:n, None] * S[w[:n]]).mean(0)) for n in NS}
# x^2 with x = mean + noise, mean 1. exact: 30, 18, 4 (Advanced A3 derives them); here a check by 4 million draws
e = R.standard_normal(4_000_000); x = 1 + e; A = {'score': x * x * e, 'base': (x * x - 2) * e, 'path': 2 * x}
N['square'] = {k: [float(v.mean()), float(v.var())] for k, v in A.items()}
edges = np.arange(-20, 30.01, 1.); hist = {k: (np.histogram(v, edges)[0] / len(v)).round(5).tolist() for k, v in A.items()}
dims = {str(d): {'path': 4, 'score': 30 + 22 * (d - 1) + 4 * (d - 1) ** 2, 'base': 18 + 6 * (d - 1)} for d in (1, 10, 100)}; N['dims'] = dims; N['dims_sim'] = {}
for d in (1, 10, 100):
    f, e1 = 0., None
    X = R.standard_normal((200000, d)); sq = ((1 + X) ** 2).sum(1); N['dims_sim'][str(d)] = [float((sq * X[:, 0]).var()), float(((sq - 2 * d) * X[:, 0]).var())]
# pathwise can lose: f = cos(k x), x ~ N(1, 1)
ek = lambda s, k: math.cos(k) * math.exp(-k * k / 2)
k = 10; N['wiggle'] = {'path_var': k * k * (1 - math.cos(2 * k) * math.exp(-2 * k * k)) / 2 - (k * math.sin(k) * math.exp(-k * k / 2)) ** 2, 'path_sim': float((-k * np.sin(k * x)).var()), 'score_sim': float((np.cos(k * x) * e).var())}
# a steep step, sigmoid(50 (x - 1)): the other case where pathwise loses
st = 1 / (1 + np.exp(np.clip(-50 * (x - 1), -700, 700))); a_, b_ = 50 * st * (1 - st), st * e; N['step'] = {'path': [float(a_.mean()), float(a_.var())], 'score': [float(b_.mean()), float(b_.var())], 'zero_share': float((a_ < .01).mean())}
# soft words
G = -np.log(-np.log(R.random((4_000_000, 3))))
def soft(a, T):
    a = a / T; a = np.exp(a - a.max(-1, keepdims=True)); return a / a.sum(-1, keepdims=True)
N['soft'] = {}
for T in (2, 1, .5, .1):
    s = soft(z + G, T); d = s[:, 2:3] * (Y[2] - s) / T
    N['soft'][str(T)] = {'mean_share': float(s[:, 2].mean()), 'slopes': lst(d.mean(0)), 'sd': float(d[:, 2].std()), 'se': float(d[:, 2].std() / 2000), 'draw2': lst(soft((z + noise)[1], T)), 'draw2_slope': float((lambda v: v * (1 - v) / T)(soft((z + noise)[1], T)[2]))}
# chains
H = np.array([[.25, .25, .5], [.5, .25, .25], [.5, .25, .25]]); v = one; cur, walk = 0, []
for t in range(100000): cur = m.draw(H[cur], v[t]); walk.append(cur)
walk = np.array(walk); long = np.array([.4, .25, .35]); N['habit'] = {'first': walk[:12].tolist(), **{str(n): lst(np.bincount(walk[:n], minlength=3) / n) for n in NS}}
cur, met, said = 0, [], []
for t in range(100000):                                      # two numbers per step: which other word, accept or not
    o = [k for k in range(3) if k != cur][0 if u[2 * t] < .5 else 1]; a = min(1., math.exp(z[o] - z[cur])); ok = u[2 * t + 1] < a; said.append([cur, o, a, float(u[2 * t + 1]), bool(ok)]); cur = o if ok else cur; met.append(cur)
met = np.array(met); N['metro'] = {'first': met[:12].tolist(), 'steps': said[:12], **{str(n): lst(np.bincount(met[:n], minlength=3) / n) for n in NS}}
M = np.array([[0 if i == j else .5 * min(1, q[j] / q[i]) for j in range(3)] for i in range(3)]); M += np.diag(1 - M.sum(1))
def cost(M, pi, f):                                          # variance of a long average, against independent draws
    f = np.asarray(f, float) - pi @ f; Z = np.linalg.inv(np.eye(3) - M + np.outer(np.ones(3), pi)); return float((2 * pi @ (f * (Z @ f)) - pi @ f ** 2) / (pi @ f ** 2))
N['metro_table'] = {'M': lst(M), 'q_after_a_step': lst(q @ M), 'flow_cat_dog': [q[0] * M[0, 1], q[1] * M[1, 0]], 'flow_cat_sat': [q[0] * M[0, 2], q[2] * M[2, 0]], 'cost': [cost(M, q, Y[k]) for k in range(3)], 'habit_cost': [cost(H, long, Y[k]) for k in range(3)]}
# Advanced A4, model A of the variational page: z ~ N(0, 1), x = 1.5 seen, x | z ~ N(z, 0.25), q = N(0.5, 0.25), d copies. f = c0 + c1 e + c2 e^2 for one copy, exact
c0, c1, c2 = -2.125 - .5 * math.log(2 * math.pi), 1.75, -.125; ELBO = c0 + c2; mom = [1, 0, 1, 0, 3, 0, 15]
def var_sf(d, b):                                            # variance of (sum of f - b) e_1 / 0.5
    A = np.array([c0 - (b if d == 1 else 0), c1, c2]); ea = lambda p: sum(v * mom[i] for i, v in enumerate(p)); R1 = (d - 1) * ELBO - (b if d > 1 else 0); R2 = (d - 1) * (c1 ** 2 + 2 * c2 ** 2) + R1 ** 2
    return 4 * (ea(np.convolve(np.convolve(A, A), [0, 0, 1])) + 2 * ea(np.convolve(A, [0, 0, 1])) * R1 + R2) - 3.5 ** 2
ez = R.standard_normal((400000, 10)); fz = (c0 + c1 * ez + c2 * ez ** 2).sum(1)
N['vi'] = {'elbo': ELBO, 'path': 6.25, **{str(d): {'score': var_sf(d, 0), 'base': var_sf(d, d * ELBO)} for d in (1, 10, 100)}, 'sim10': [float((fz * ez[:, 0] * 2).var()), float(((fz - 10 * ELBO) * ez[:, 0] * 2).var()), float((fz * ez[:, 0] * 2).mean())]}
N['entropy'] = [float(-(q @ np.log(q))), float(math.sqrt(q @ np.log(q) ** 2 - (q @ np.log(q)) ** 2))]
N['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(N, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D = {'hist': {'edges': edges.tolist(), **hist}, 'soft': {T: {'share': round(v['mean_share'], 4), 'slope': round(v['slopes'][2], 4), 'sd': round(v['sd'], 3)} for T, v in N['soft'].items()}, 'dims': dims, 'vi': {k: [N['vi'][d][k] for d in ('1', '10', '100')] for k in ('score', 'base')}}
open(os.path.join(HERE, 'parts/22_js_sg_data.js'), 'w').write('// Written by compute.py: one-draw slopes of the average square (4 million draws, bins of width 1), soft words by temperature, variances by number of dimensions\nwindow.SG=' + json.dumps(D, separators=(',', ':')) + ';\n')
for k_, v_ in N.items(): print(k_, json.dumps(v_)[:1500])
print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
