"""Every number of the lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py       (about 2 minutes)
   writes out/numbers.json, out/blocks.json and parts/22_js_ts_data.js"""
import collections, contextlib, io, json, math, os, re, sys
import numpy as np
import torch, scipy
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD); torch.set_num_threads(4)
import grown
J = json.load(open(os.path.join(WORLD, 'numbers.json'))); W0 = {k: v['value'] for t in ('by_hand', 'grown') for k, v in J[t].items()}
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n = {}; F = float; tc = lambda k: F(stats.t.ppf(.975, k - 1)); rg = np.random.default_rng(17); fl = lambda a, d=4: [round(F(v), d) for v in a]
Zs = F(stats.norm.ppf(.975) + stats.norm.ppf(.8))
# the three-word world: losses per context and word, the habit's joint probabilities
X = np.array([[2, 1], [0, 1.]]); lo = lambda W: np.array([np.log(np.exp(W @ x).sum()) - W @ x for x in X])
M, R = lo(np.array([[1, 0], [0, 1], [1, -2.]])), lo(np.array(W0['rival.W'], float)); P = np.array([[.25, .25, .5], [.5, .25, .25]]) / 2; g = M - R
mu = F((P * g).sum()); sd = F((P * (g - mu) ** 2).sum() ** .5); assert abs(mu - W0['rival.gain']) < 1e-9 and abs(sd - W0['rival.gain_sd']) < 1e-9
V = lambda L: F((P * (L - (P * L).sum()) ** 2).sum())
n['truth'] = {'model_losses': M.tolist(), 'rival_losses': R.tolist(), 'gains': g.tolist(), 'model_mean': F((P * M).sum()), 'rival_mean': F((P * R).sum()), 'gain': mu, 'sd_gain': sd, 'var_gain': sd ** 2, 'var_model': V(M), 'var_rival': V(R), 'var_sum': V(M) + V(R), 'sd_unpaired': (V(M) + V(R)) ** .5, 'covariance': F((P * M * R).sum() - (P * M).sum() * (P * R).sum())}
# the twenty words
q = np.array(W0['rival.sample']); a, b = M[q[:, 0], q[:, 1]], R[q[:, 0], q[:, 1]]; d = a - b; t20 = tc(20); se = F(d.std(ddof=1) / 20 ** .5)
one = lambda x: {'mean': F(x.mean()), 's': F(x.std(ddof=1)), 'low': F(x.mean() - t20 * x.std(ddof=1) / 20 ** .5), 'high': F(x.mean() + t20 * x.std(ddof=1) / 20 ** .5)}
w = stats.ttest_ind(a, b, equal_var=False); wi = w.confidence_interval()
cls = [(int(((q[:, 0] == c) & ((q[:, 1] == 2) == s)).sum()), F(g[c, 2 if s else 0])) for c in (0, 1) for s in (False, True)]
S20 = F(d.sum()); ways = far = right = 0; gap = 9.; dist = {}; bin_ = lambda v: (1 if v >= 0 else -1) * (math.floor(abs(v) / (S20 / 20 / 6) + 1e-7) + 1)     # bins ±1, ±2, ...: a sixth of the gain wide, so bins 7 and up are as far as ours
import itertools
for k in itertools.product(*[range(m + 1) for m, _ in cls]):                 # k of each kind keep their sign: exact, 2^20 patterns in 9 x 4 x 7 x 4 classes
    c = math.prod(math.comb(m, j) for (m, _), j in zip(cls, k)); s = sum((2 * j - m) * v for (m, v), j in zip(cls, k)); ways += c; gap = min([gap] + [x for x in (abs(abs(s) - S20),) if x > 1e-9])
    far += c * (abs(s) >= S20 - 1e-9); right += c * (s >= S20 - 1e-9); i = bin_(s / 20); dist[i] = dist.get(i, 0) + c
assert ways == 2 ** 20 and gap > 1e-4 and sum(v for k, v in dist.items() if abs(k) > 6) == far
sg = np.random.default_rng(17).choice([-1, 1], (1000, 20)); av = (sg * d).mean(1)
n['twenty'] = {'model': one(a), 'rival': one(b), 'gain': one(d), 'se': se, 'half': t20 * se, 'multiplier': t20, 't': F(d.mean() / se), 'p_t': F(2 * stats.t.sf(d.mean() / se, 19)), 'classes': cls, 'sum': S20, 'patterns': ways, 'as_far': far, 'p_flip': far / ways, 'p_one_side': right / ways, 'unpaired': {'se': F((a.var(ddof=1) / 20 + b.var(ddof=1) / 20) ** .5), 'df': F(w.df), 'multiplier': F(stats.t.ppf(.975, w.df)), 'half': F((wi.high - wi.low) / 2), 'low': F(wi.low), 'high': F(wi.high), 'p': F(w.pvalue)},
               'rounds': av[:10].tolist(), 'flipped_first': int((sg[0] < 0).sum()), 'far_of_ten': int((abs(av[:10]) >= d.mean() - 1e-9).sum()), 'far_of_1000': int((abs(av) >= d.mean() - 1e-9).sum())}
# power, by simulation with the paired t-test (200,000 tests each)
pf, gf = P.ravel(), g.ravel(); edges = np.arange(-6, 10.01, .25); H = {}; n['power'] = {}
def tstat(x): return x.mean(-1) / np.maximum(x.std(-1, ddof=1) / x.shape[-1] ** .5, 1e-9)
for k in (10, 20, 24, 40):
    x = gf[rg.choice(6, p=pf, size=(200000, k))]; t = tstat(x); hit = t > tc(k); f = tstat(x * rg.choice([-1, 1], x.shape)); z = tstat(x - mu)
    n['power'][str(k)] = {'multiplier': tc(k), 'found': F(hit.mean()), 'wrong_side': F((t < -tc(k)).mean()), 'gain_when_found': F(x.mean(1)[hit].mean()), 'false_alarm_flipped': F((abs(f) > tc(k)).mean()), 'false_alarm_same_shape': F((abs(z) > tc(k)).mean())}
    H[k] = fl(np.histogram(np.clip(t, -5.99, 9.99), edges)[0] / 200000, 5); H[f'null{k}'] = fl(np.histogram(np.clip(f, -5.99, 9.99), edges)[0] / 200000, 5)
x = gf[rg.choice(6, p=pf, size=(4000, 20))] - mu; sg_ = rg.choice([-1., 1], size=(2000, 20)); o = abs(x.sum(1)); n['flip_false_alarm_same_shape'] = F(np.mean([(abs(sg_ @ v) >= k - 1e-9).mean() <= .05 for v, k in zip(x, o)]))     # gains with the rival's lopsided shape but an average of 0
u1, u2 = M.ravel()[rg.choice(6, p=pf, size=(50000, 135))], R.ravel()[rg.choice(6, p=pf, size=(50000, 135))]
n['power']['unpaired_135'] = F((stats.ttest_ind(u1, u2, axis=1, equal_var=False).pvalue < .05).mean())
n['needed'] = {'more_90': F(stats.norm.ppf(.975) + stats.norm.ppf(.9)), 'z80': F(stats.norm.ppf(.8)), 'sum': Zs, 'paired': (Zs * sd / mu) ** 2, 'unpaired': (Zs * n['truth']['sd_unpaired'] / mu) ** 2, 'sentences': (Zs * .5 / .1) ** 2, 'power_100_sentences': F(stats.norm.cdf(2 - 1.959964)), 'bonferroni_line': F(stats.norm.ppf(1 - .00125)), 'bonferroni_words_factor': F(((stats.norm.ppf(1 - .00125) + stats.norm.ppf(.8)) / Zs) ** 2)}
# the grown pair, seed 0
G, Q, S = grown.model, grown.rival, grown.story; D = G - Q; N = len(D); ns = int(S.max()) + 1; c0 = np.bincount(S)
def cl(x, keep=None):
    s = S if keep is None else S[keep]; x = x if keep is None else x[keep]; s = np.unique(s, return_inverse=True)[1]; e = np.bincount(s, x - x.mean()); k = len(e); return F(x.mean()), F(math.sqrt((e ** 2).sum() * k / (k - 1)) / len(x))
def row(x, keep, k): m, s = cl(x, keep); return {'mean': m, 'by_word': F(x[keep].std(ddof=1) / keep.sum() ** .5), 'by_story': s, 'half': tc(k) * s, 'low': m - tc(k) * s, 'high': m + tc(k) * s, 't': m / s, 'p': F(2 * stats.t.sf(abs(m / s), k - 1))}
f20 = S < 20; al = S >= 0
n['first20'] = {'words': int(f20.sum()), 'model': row(G, f20, 20), 'rival': row(Q, f20, 20), 'gain': row(D, f20, 20), 'better_stories': int((np.bincount(S[f20], D[f20]) > 0).sum())}
n['all'] = {'words': N, 'stories': ns, 'sd_gain': F(D.std(ddof=1)), 'sd_unpaired': F((G.var(ddof=1) + Q.var(ddof=1)) ** .5), 'model': row(G, al, ns), 'rival': row(Q, al, ns), 'gain': row(D, al, ns), 'better_words': F((D > 0).mean())}
A = n['all']; A['ratio_gain'] = A['gain']['by_story'] / A['gain']['by_word']; A['ratio_loss'] = A['model']['by_story'] / A['model']['by_word']
A['words_needed'] = (Zs * A['sd_gain'] / A['gain']['mean']) ** 2; A['words_needed_unpaired'] = (Zs * A['sd_unpaired'] / A['gain']['mean']) ** 2; A['stories_needed'] = (Zs * A['gain']['by_story'] / A['gain']['mean']) ** 2 * ns; A['stories_needed_unpaired'] = Zs ** 2 * (A['model']['by_story'] ** 2 + A['rival']['by_story'] ** 2) / A['gain']['mean'] ** 2 * ns
A['story_sd'] = {k: A[k]['by_story'] * ns ** .5 for k in ('gain', 'model', 'rival')}
T = np.bincount(S, D); A['story_sd']['plain'] = F((T / c0).std(ddof=1))
def cs(t, c): m = t.sum(-1) / c.sum(-1); e = t - m[..., None] * c; k = t.shape[-1]; return m, np.sqrt((e ** 2).sum(-1) * k / (k - 1)) / c.sum(-1)
ix = np.arange(109 * 20).reshape(109, 20); m, s = cs(T[ix], c0[ix]); Lm, Ls = cs(np.bincount(S, G)[ix], c0[ix]); Rm, Rs = cs(np.bincount(S, Q)[ix], c0[ix])
i32 = np.array([rg.choice(ns, 32, replace=False) for _ in range(20000)]); m3, s3 = cs(T[i32], c0[i32]); i20 = np.array([rg.choice(ns, 20, replace=False) for _ in range(20000)]); m2, s2 = cs(T[i20] * rg.choice([-1, 1], i20.shape), c0[i20])
n['sets'] = {'how_many': 109, 'found': int((m / s > t20).sum()), 'below_zero': int((m < 0).sum()), 'significantly_below': int((m + t20 * s < 0).sum()), 'found_unpaired': int((abs(Lm - Rm) / np.sqrt(Ls ** 2 + Rs ** 2) > t20).sum()), 'found_32_stories': F((m3 / s3 > tc(32)).mean()), 'false_alarm_20_stories': F((abs(m2 / s2) > t20).mean()), 'smallest': F(m.min()), 'largest': F(m.max())}
# twenty equal rivals, 400 words each: real gains with a random sign
rg = np.random.default_rng(17)
def equal(shape): return D[rg.integers(0, N, shape)] * rg.choice([-1., 1.], shape)
big = np.random.default_rng(17); keep3 = []
for _ in range(3):
    x = D[big.integers(0, N, (20, 400))] * big.choice([-1., 1.], (20, 400)); keep3.append([fl(x.mean(1)), fl(tc(400) * x.std(1, ddof=1) / 20)])
best, any5, bon = [], [], []
for _ in range(20):
    x = equal((500, 20, 400)); mm = x.mean(2); t = mm / (x.std(2, ddof=1) / 20); best += mm.max(1).tolist(); any5 += (abs(t) > tc(400)).any(1).tolist(); bon += (abs(t) > stats.t.ppf(1 - .00125, 399)).any(1).tolist()
n['many'] = {'rounds': 10000, 'one_minus': 1 - .95 ** 20, 'at_least_one': F(np.mean(any5)), 'bonferroni': F(np.mean(bon)), 'best': F(np.mean(best)), 'best_against_real_gain': F(np.mean(best)) / A['gain']['mean'], 'shown': [int((abs(np.array(r[0])) > np.array(r[1])).sum()) for r in keep3], 'shown_best': [max(r[0]) for r in keep3], 'shown_calls': [[m for m, h in zip(*r) if abs(m) > h] for r in keep3]}
hb = np.histogram(best, np.arange(0, .1801, .01))[0] / 10000
# peeking: one equal rival, up to 2,000 words, 20,000 runs
rg = np.random.default_rng(17); hits = {k: [] for k in (1, 2, 5, 10, 20)}; k = np.arange(1, 2001)
for r in range(10):
    x = equal((2000, 2000)); mean = x.cumsum(1) / k; var = ((x * x).cumsum(1) - k * mean ** 2) / np.maximum(k - 1, 1); t = mean / np.sqrt(var / k + 1e-300)
    if r == 0: paths = t[:20, 199::200]
    for h in hits: hits[h] += (abs(t[:, np.arange(2000 // h, 2001, 2000 // h) - 1]) > 1.96).any(1).tolist()
n['peek'] = {'rates': {str(h): F(np.mean(v)) for h, v in hits.items()}, 'independent_ten': 1 - .95 ** 10, 'shown_crossing': int((abs(paths) > 1.96).any(1).sum()), 'shown_at_end': int((abs(paths[:, -1]) > 1.96).sum())}
# right or wrong
ra, rb = grown.model_right, grown.rival_right
def mc(keep):
    x, y = ra[keep], rb[keep]; o, p = int((y & ~x).sum()), int((x & ~y).sum()); return {'both': int((x & y).sum()), 'only_rival': o, 'only_model': p, 'neither': int((~x & ~y).sum()), 'gain': F(y.mean() - x.mean()), 'acc_model': F(x.mean()), 'acc_rival': F(y.mean()), 'root': (o + p) ** .5, 'z': (o - p) / (o + p) ** .5, 'p': F(stats.binomtest(o, o + p).pvalue), 'by_story': cl(rb.astype(float) - ra, keep)[1], 'by_word': F((rb[keep] * 1. - ra[keep]).std(ddof=1) / keep.sum() ** .5)}
n['right'] = {'first20': mc(f20), 'all': mc(al)}
# the table of runs
L5 = [grown.losses(f'grown_seed{i}') for i in range(5)]; R5 = [grown.losses(f'rival_seed{i}') for i in range(5)]
n['pairs_of_seeds'] = [[i, j, *cl(L5[i] - L5[j])] for i in range(5) for j in range(i + 1, 5)]; n['pairs_beyond'] = int(sum(abs(m / s) > 1.96 for _, _, m, s in n['pairs_of_seeds']))
n['table'] = {k: {'loss': F(v.mean()), 'gain': cl(G - v)[0], 'half': 1.96 * cl(G - v)[1], 'p': F(2 * stats.norm.sf(abs(cl(G - v)[0] / cl(G - v)[1])))} for k, v in (('A', L5[4]), ('B', L5[3]), ('hidden', R5[0]))}
v1, v2 = np.array([v.mean() for v in L5]), np.array([v.mean() for v in R5]); se5 = F((v1.var(ddof=1) / 5 + v2.var(ddof=1) / 5) ** .5); wl = stats.ttest_ind(v1, v2, equal_var=False)
n['five'] = {'model': v1.tolist(), 'rival': v2.tolist(), 'mean_model': F(v1.mean()), 'mean_rival': F(v2.mean()), 'sd_model': F(v1.std(ddof=1)), 'sd_rival': F(v2.std(ddof=1)), 'gain': F(v1.mean() - v2.mean()), 'se': se5, 'multiplier_8': F(stats.t.ppf(.975, 8)), 'half': F(stats.t.ppf(.975, 8)) * se5, 'welch_df': F(wl.df), 'welch_half': F((wl.confidence_interval().high - wl.confidence_interval().low) / 2), 'two_runs': 2 ** .5 * F(v1.std(ddof=1)), 'perplexity': [math.exp(v1.mean()), math.exp(v2.mean())], 'story_error_of_average_gain': cl(sum(L5) / 5 - sum(R5) / 5)[1]}
sd_ = v1 - v2; n['five']['half_paired_by_seed'] = F(stats.t.ppf(.975, 4) * sd_.std(ddof=1) / 5 ** .5); n['five']['corr_by_seed'] = F(np.corrcoef(v1, v2)[0, 1])
n['twenty']['wilcoxon_p'] = F(stats.wilcoxon(np.round(d, 9)).pvalue); n['needed']['power_100_t'] = F(stats.nct.sf(stats.t.ppf(.975, 99), 99, 2)); n['needed']['power_10_z'] = F(stats.norm.sf(1.959964 - .5 * 10 ** .5) + stats.norm.cdf(-1.959964 - .5 * 10 ** .5))
sd2_ = (v1.var(ddof=1) + v2.var(ddof=1)) ** .5; tp = lambda k, g: F(stats.nct.sf(stats.t.ppf(.975, 2 * k - 2), 2 * k - 2, g / (sd2_ / k ** .5)))
n['seeds'] = {'sd_of_difference': F(sd2_), 'formula': (Zs * F(sd2_) / .0029) ** 2, 't_needed': next(k for k in range(2, 99) if tp(k, .0029) >= .8), 't_two_wide': tp(2, n['five']['gain'])}
# the combined problem: after "cat dog cat", the three-word model, the even guess and the habit
p = np.array([.25, .25, .5]); h = -np.log(p); e = math.log(3); m1 = M[0] - e; m2 = e - h; vr = lambda x: F(p @ (x - p @ x) ** 2) ** .5
n['problem'] = {'gains': m1.tolist(), 'model': F(p @ M[0]), 'even': e, 'habit': F(p @ h), 'gain1': F(p @ m1), 'sd1': vr(m1), 'n1': (Zs * vr(m1) / F(p @ m1)) ** 2, 'gain2': F(p @ m2), 'sd2': vr(m2), 'n2': (Zs * vr(m2) / F(p @ m2)) ** 2}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__, 'scipy': scipy.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D_ = {'c': q[:, 0].tolist(), 'w': q[:, 1].tolist(), 'a': fl(a), 'b': fl(b), 'g': fl(d), 'sign': sg[0].tolist(), 'rounds': fl(av[:10], 5), 'thousand': {str(k): v for k, v in sorted(collections.Counter(bin_(v) for v in av).items())}, 'dist': {str(k): round(v / 2 ** 20, 6) for k, v in sorted(dist.items())}, 'tw': n['twenty'], 'H': H, 'tc': {str(k): tc(k) for k in (10, 20, 24, 40)}, 'pw': {k: v['found'] for k, v in n['power'].items() if isinstance(v, dict)},
      'f20': n['first20'], 'sets': [fl(m), fl(t20 * s)], 'many': keep3, 'best': fl(hb, 5), 'paths': [fl(r, 3) for r in paths], 'peek': n['peek']['rates'], 'right': n['right']['first20'], 'table': n['table'], 'five': n['five']}
open(os.path.join(HERE, 'parts/22_js_ts_data.js'), 'w').write('// Written by compute.py: the twenty words, sign flips, power simulations, 109 test sets, equal rivals, looks, right or wrong, the table of runs\nwindow.TSD=' + json.dumps(D_, separators=(',', ':')) + ';\n')
n['pairs_of_seeds'] = len(n['pairs_of_seeds']); print(json.dumps(n, indent=0)); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
