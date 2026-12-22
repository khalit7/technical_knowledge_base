"""Every number of lesson 20 that is not in the world's numbers.json, and the printed code with its real output.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/compute.py
Writes out/numbers.json, out/blocks.json and parts/22_js_lv_data.js. NumPy and torch, CPU, about two minutes. The gap split on MNIST is not rerun: inputs/vae.json."""
import contextlib, io, json, math, os, re, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../src/world')); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import model as m
N = {}; rng = np.random.default_rng(2026); LN2PI = math.log(2 * math.pi)
lst = lambda a: np.asarray(a, float).tolist()
ln = np.log
gl = lambda x, mean, var: -.5 * (LN2PI + ln(var)) - (x - mean) ** 2 / (2 * var)          # ln of the normal height
gkl = lambda m1, v1, m2, v2: .5 * (math.log(v2 / v1) + (v1 + (m1 - m2) ** 2) / v2 - 1)

# ---- sections 1, 2, 4: one word, two moods (playful, sleepy)
P, T = m.P_MOOD, m.P_WORD_MOOD; joint = P[:, None] * T
N['joint'] = lst(joint); N['words'] = lst(joint.sum(0)); N['two_sats'] = [float(P @ T[:, 2] ** 2), float((P @ T[:, 2]) ** 2)]
N['two_sats_posterior'] = float(P[1] * T[1, 2] ** 2 / (P @ T[:, 2] ** 2))
j = joint[:, 2]; ev = j.sum(); post = j / ev
def bd(s): q = np.array([1 - s, s]); return float(q @ (ln(j) - ln(q)))
N['bound'] = {str(s): bd(s) for s in (.5, .6, .7, .75, .9)}; N['gap'] = {k: float(ln(ev)) - v for k, v in N['bound'].items()}

# ---- sections 3 and 5: EM on the four sessions, with the bound after every half round
S = m.SESSIONS
def lj(w, mix): return ln(mix) + S @ ln(w).T
def total(w, mix): return float(np.logaddexp.reduce(lj(w, mix), axis=1).sum())
def bnd(q, w, mix): return float((q * (lj(w, mix) - ln(q))).sum())
w, mix, q = m.EM_START, np.array([.5, .5]), np.full((4, 2), .5); st = [['start', bnd(q, w, mix), total(w, mix)]]; rounds = []
for r in range(11):
    q = np.exp(lj(w, mix) - np.logaddexp.reduce(lj(w, mix), axis=1)[:, None]); st.append(['guess', bnd(q, w, mix), total(w, mix)]); rounds.append([total(w, mix), lst(q[:, 1]), lst(w), lst(mix)])
    c = q.T @ S; mix = q.mean(0); w = c / c.sum(1, keepdims=True); st.append(['refit', bnd(q, w, mix), total(w, mix)])
    if r == 0: N['refit1'] = {'counts': lst(c), 'tables': lst(w)}
N['climb'] = st; N['rounds'] = rounds
even = np.array([[.25, .25, .5]] * 2); N['stuck'] = {'ln p': total(even, np.array([.5, .5]))}; q = np.full((4, 2), .5); c = q.T @ S; N['stuck']['tables'] = lst(c / c.sum(1, keepdims=True))
u2 = np.array([[.3, .2, .5], [.2, .3, .5]]); g2 = np.exp(lj(u2, np.array([.5, .5])) - np.logaddexp.reduce(lj(u2, np.array([.5, .5])), axis=1)[:, None]); c2 = g2.T @ S; N['stuck']['cat_against_dog'] = [lst(g2), lst(c2 / c2.sum(1, keepdims=True))]   # different tables, same trap
q = np.array([[.1, .9]] * 2 + [[.9, .1]] * 2); w, mix = np.array(rounds[-1][2]), np.array(rounds[-1][3]); dip = [bnd(q, w, mix), total(w, mix)]; c = q.T @ S; w = c / c.sum(1, keepdims=True); N['dip'] = dip + [bnd(q, w, q.mean(0)), total(w, q.mean(0))]   # the final tables, a guess that is not sure enough: a refit lowers the evidence
N['true_tables_ln_p'] = total(T, np.array([.5, .5]))
sw = [m.EM_START[::-1], np.array([.5, .5])]                       # the same start with the names exchanged
for r in range(10): q = np.exp(lj(*sw) - np.logaddexp.reduce(lj(*sw), axis=1)[:, None]); c = q.T @ S; sw = [c / c.sum(1, keepdims=True), q.mean(0)]
N['swapped'] = [lst(sw[0]), total(*sw)]

# ---- section 6: the small Gaussian, z ~ N(0, 1), x | z ~ N(z, 1/4), x = 1.5
X, V = 1.5, .25; f = lambda z, x=X: np.exp(gl(z, 0, 1) + gl(x, z, V)); gr = lambda h: np.arange(-8, 8 + h / 2, h)
c = np.arange(-1, 3.01, .5); N['strips'] = {'z': lst(c), 'prior': lst(np.exp(gl(c, 0, 1))), 'seen': lst(np.exp(gl(X, c, V))), 'product': lst(f(c)), 'sum': float(f(c).sum()), 'area': float(f(c).sum() * .5), 'thin': float(f(gr(.01)).sum() * .01), 'closed': math.exp(gl(X, 0, 1.25))}
N['sum_of_normals'] = [[x, float(f(gr(.01), x).sum() * .01), math.exp(gl(x, 0, 1.25))] for x in (0., 1., 1.5, 3.)]
def A(mean, var, x=X):
    rec = -.5 * (LN2PI + math.log(V)) - ((x - mean) ** 2 + var) / (2 * V); pr = -.5 * LN2PI - (mean ** 2 + var) / 2; en = .5 * (LN2PI + 1 + math.log(var))
    return dict(rec=rec, prior=pr, ent=en, elbo=rec + pr + en, gap=gkl(mean, var, 1.2 * x / 1.5, .2), klp=gkl(mean, var, 0, 1), evidence=float(gl(x, 0, 1.25)))
N['split'] = {s: [float(np.array(g) @ ln(T[:, 2])), float(np.array(g) @ ln(np.array(g) / P))] for s, g in (('prior', [.5, .5]), ('posterior', [.25, .75]), ('0.9', [.1, .9]))}; N['two_draws'] = float(.25 * ln(.25) + .5 * ln(.5) + .25 * ln(.75))
N['A'] = {'q': A(.5, .25), 'mean_right': A(1.2, .25), 'post': A(1.2, .2)}
z = .5 + .5 * rng.standard_normal(1_000_000); o = gl(X, z, V) + gl(z, 0, 1) - gl(z, .5, .25); N['A']['mc'] = [float(o.mean()), float(o.std())]
z = .5 + .5 * np.random.default_rng(0).standard_normal(100); o = gl(X, z, V) + gl(z, 0, 1) - gl(z, .5, .25); N['A']['mc100'] = float(o.mean())
g = np.random.default_rng(20); z = .9 + math.sqrt(.3) * g.standard_normal(1_000_000)          # the Reading tab's poor guess is N(0.9, 0.3); the Advanced tab keeps N(0.5, 0.25), 'q'
N['lesson'] = A(.9, .3) | {'mc': float((gl(X, z, V) + gl(z, 0, 1) - gl(z, .9, .3)).mean())}
N['beta'] = {str(b): [a['rec'] - b * a['klp'] for a in (A(1.2, .2), A(.5, .25))] for b in (0, .5, 1, 2)}
N['best_beta'] = {}
for b in (.5, 2):                                                # the best guess for each beta: precision 4 / b + 1
    v = 1 / (4 / b + 1); mu = v * (4 / b) * X; a = A(mu, v); N['best_beta'][str(b)] = [mu, v, a['rec'] - b * a['klp']]

# ---- section 7 and D1
k1 = lambda mu, var: .5 * (mu ** 2 + var - 1 - math.log(var)); N['kl'] = {'dim1': k1(1, .25), 'dim2': k1(-.5, 4), 'total': k1(1, .25) + k1(-.5, 4), 'guess': k1(.5, .25)}
e = rng.standard_normal((2_000_000, 2)); z = np.array([1, -.5]) + np.array([.5, 2]) * e; d = (gl(z, np.array([1, -.5]), np.array([.25, 4])) - gl(z, 0, 1)).sum(1); N['kl']['mc'] = [float(d.mean()), float(d.std() / math.sqrt(len(d)))]
from torch.distributions import Normal, kl_divergence
N['kl']['torch'] = float(kl_divergence(Normal(torch.tensor([1., -.5]), torch.tensor([.5, 2.])), Normal(0., 1.)).sum())
lean = np.array([[1, .8], [.8, 1]]); N['lean'] = {'eig': lst(np.linalg.eigvalsh(lean)), 'gap': float(-.5 * math.log(np.linalg.det(lean)))}
r = m.rng(7); u = np.array([r() for _ in range(1200)]); nrm = np.sqrt(-2 * ln(1 - u[::2])) * np.cos(2 * math.pi * u[1::2]); CL = nrm.reshape(-1, 2)

# ---- Advanced: importance-weighted bound, with enough repeats (the old page had 2,000)
iw = {}
for K, reps in ((1, 400000), (10, 400000), (100, 4000000), (1000, 400000)):
    out = []
    while sum(map(len, out)) < reps:
        zz = .5 + .5 * rng.standard_normal((min(reps, 4_000_000 // K), K)); l = gl(X, zz, V) + gl(zz, 0, 1) - gl(zz, .5, .25); mx = l.max(1, keepdims=True); out.append(mx[:, 0] + ln(np.exp(l - mx).mean(1)))
    o = np.concatenate(out); iw[str(K)] = [float(o.mean()), float(o.std() / math.sqrt(len(o)))]
N['iwae'] = iw
# how much the 'from draws' column of block 4 wobbles: the reconstruction of 100 draws, and all three terms drawn
N['wobble'] = {}
for k, (mu, v) in {'start': (.9, .3), 'end': (1.2, .2)}.items():
    z = mu + math.sqrt(v) * rng.standard_normal((20000, 100)); r1 = gl(X, z, V); N['wobble'][k] = [float(r1.mean(1).std()), float((r1 + gl(z, 0, 1) - gl(z, mu, v)).mean(1).std())]
# model B: x | z ~ N(z^2, 1/4), x = 2
zg = np.linspace(-6, 6, 24001); dz = zg[1] - zg[0]; lB = gl(2., zg ** 2, V) + gl(zg, 0, 1); evB = math.log(np.exp(lB).sum() * dz); pB = np.exp(lB - evB)
def eB(lq): qq = np.exp(lq); return float((qq * (lB - lq)).sum() * dz)
best = max((eB(gl(zg, mu, sd * sd)), mu, sd) for mu in np.arange(1.2, 1.45, .005) for sd in np.arange(.1, .3, .005))
mixq = np.logaddexp(gl(zg, best[1], best[2] ** 2), gl(zg, -best[1], best[2] ** 2)) - math.log(2)
N['B'] = dict(x=2., s2=.25, logpx=evB, best_elbo=best[0], best_m=float(best[1]), best_sd=float(best[2]), best_gap=evB - best[0], mode=float(zg[np.argmax(pB)]), mixture_gap=evB - eB(mixq))
# the two-valued example of the old page
pj, qh = np.array([.2, .1]), np.array([.5, .5]); N['two'] = [math.log(.3), float(qh @ ln(pj / qh)), float(qh @ ln(qh / (pj / .3)))]
# mean field on ten numbers (Bishop 2006, 10.1.3): the page's JS computes it too (VI.cavi)
dat = np.array([1., 1.15, .86, .55, .77, .5, 1.03, 1.67, .75, .69]); n = 10; xb = dat.mean(); muN = n * xb / 11; aN = 1 + 11 / 2; Et = 1.; h = []
for _ in range(12):
    lam = 11 * Et; M2 = muN ** 2 + 1 / lam; bN = 1 + .5 * ((dat ** 2).sum() - 2 * muN * dat.sum() + n * M2 + M2); Et = aN / bN; h.append([lam, bN, Et])
bp = 1 + .5 * ((dat - xb) ** 2).sum() + n * xb ** 2 / 22; ap = 6.
N['cavi'] = dict(data=lst(dat), mean=float(xb), muN=float(muN), hist=lst(h), var_mu=[1 / h[-1][0], bp / (11 * (ap - 1))], var_tau=[aN / h[-1][1] ** 2, ap / bp ** 2], E_tau=[h[-1][2], ap / bp])
G = json.load(open(os.path.join(HERE, 'inputs/vae.json')))['gap']; N['vae_gap'] = G

# ---- the printed code, run
blocks = {}; space = {}
for i, code in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(code, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': code.strip() + '\n', 'out': out.getvalue()}
from stories import story_counts, words
import kinds
cnt, uns = story_counts('train'), story_counts('held'); com = cnt.sum(0) + .1; com /= com.sum(); runs = []
for seed in range(5):
    g = np.random.default_rng(seed); tb = com * np.exp(.1 * g.standard_normal((2, 2000))); tb /= tb.sum(1, keepdims=True); sh = np.array([.5, .5])
    for _ in range(40): _, gu, tb, sh = space['em_round'](cnt, tb, sh, .1)
    k = int(np.argmin(sh)); o = np.argsort(-np.where(com > 2e-4, tb[k] / com, 0))[:10]; runs.append([float(-space['em_round'](uns, tb, sh)[0] / uns.sum()), float(sh.min()), float((gu.max(1) > .99).mean()), [words[i] for i in o]])
    if seed == 0:
        N['kinds'] = kinds.look(gu.argmax(1) == k)
        N['stories'] = {'per_word': {w: [float(tb[k][words.index(w)] * 1000), float(tb[1 - k][words.index(w)] * 1000)] for w in ('says', 'said', 'is', 'was')}}
N['stories']['runs'] = runs
N['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(N, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1); json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
r4 = lambda v: round(float(v), 4); a = N['A']
VIN = {'A': {'s2': V, 'x': X, 'logpx': r4(a['q']['evidence']), 'post_m': 1.2, 'post_v': .2, 'q': {'m': .5, 'v': .25, 'elbo': r4(a['q']['elbo']), 'iwae': {k: r4(v[0]) for k, v in iw.items()}}},
       'B': {k: r4(N['B'][k]) for k in ('x', 's2', 'logpx', 'best_elbo', 'best_m', 'best_sd', 'best_gap', 'mode')}, 'cavi': {'data': lst(dat)}, 'kl': {'ex': {'mu': [1., -.5], 'sig': [.5, 2.]}}}
LV = {'climb': [[s[0], round(s[1], 4), round(s[2], 4)] for s in st], 'cloud': np.round(CL, 2).tolist()}
open(os.path.join(HERE, 'parts/22_js_lv_data.js'), 'w').write('// Written by compute.py (do not edit): the bound after each half round of EM, 600 standard normal pairs, and the Advanced tab\'s numbers\nwindow.LV=' + json.dumps(LV, separators=(',', ':')) + ';\nwindow.VIN=' + json.dumps(VIN, separators=(',', ':')) + ';\nwindow.VIVAE=' + json.dumps({'gap': G}, separators=(',', ':')) + ';\n')
for k, v in N.items(): print(k, json.dumps(v)[:1300])
print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
