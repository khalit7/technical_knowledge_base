"""Every number of the lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py       (about 3 minutes)
   writes out/numbers.json, out/blocks.json and parts/22_js_er_data.js"""
import contextlib, io, json, math, os, re, sys
import numpy as np
import torch, scipy
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as m, grown
J = json.load(open(os.path.join(WORLD, 'numbers.json'))); W0 = {k: v['value'] for t in ('by_hand', 'grown') for k, v in J[t].items()}
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n = {}
L = -np.log(m.softmax(np.array([2., 1, 0]))); p = np.array([.25, .25, .5]); mu = float(p @ L); sd = float((p @ (L - mu) ** 2) ** .5)
G, S = grown.loss, grown.story; vocab = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))
# 1. the pile: the first sentence of held-out story 1, and all held-out losses
i0 = np.where(S == 1)[0][:13]; g = G[i0]; o = np.argsort(g, kind='stable')
n['sentence'] = {'words': [vocab[k] for k in grown.words[i0]], 'losses': [round(float(v), 2) for v in g], 'sorted': [round(float(v), 2) for v in g[o]], 'mean': float(g.mean()), 'mean_of_printed': float(np.mean(np.round(g, 2))), 'median': float(np.median(g)), 'sum_of_printed': float(np.round(g, 2).sum()), 'q25': float(np.quantile(g, .25)), 'q75': float(np.quantile(g, .75))}
Q = (.05, .1, .25, .5, .75, .9, .95, .99)
n['pile'] = {'how_many': len(G), 'mean': float(G.mean()), 'sd': float(G.std(ddof=1)), 'quantiles': {str(q): float(np.quantile(G, q)) for q in Q}, 'above_mean': float((G > G.mean()).mean()), 'largest': float(G.max()), 'below_0.1': float((G < .1).mean()),
             'mean_without_top_1_percent': float(np.sort(G)[:int(len(G) * .99)].mean()), 'median_without_top_1_percent': float(np.median(np.sort(G)[:int(len(G) * .99)])), 'share_of_total_top_10_percent': float(np.sort(G)[-len(G) // 10:].sum() / G.sum())}
bars = [int(((G >= t) & (G < t + .5)).sum()) for t in np.arange(0, 14, .5)]
# 2, 5. the stream: tests of 16 words, seed 28 of the world's generator, the same in world.js; test A is the first, test B the second
r = m.rng(28); w = np.array([m.draw(p.tolist(), r()) for _ in range(1600)]).reshape(100, 16); T = L[w]; t15 = float(stats.t.ppf(.975, 15))
M, s = T.mean(1), T.std(1, ddof=1); lo, hi = M - t15 * s / 4, M + t15 * s / 4; ok = (lo <= mu) & (mu <= hi)
gap = np.array([1.])
for _ in range(16): gap = np.convolve(gap, p)
far = np.convolve(gap, gap[::-1]); k = abs(np.arange(len(far)) - 32)
n['tests'] = {'A': {'counts': np.bincount(w[0], minlength=3).tolist(), 'mean': float(M[0]), 's': float(s[0]), 'se': float(s[0] / 4), 'low': float(lo[0]), 'high': float(hi[0])}, 'B': {'counts': np.bincount(w[1], minlength=3).tolist(), 'mean': float(M[1]), 's': float(s[1]), 'se': float(s[1] / 4), 'low': float(lo[1]), 'high': float(hi[1])},
              'gap': float(M[0] - M[1]), 'chance_of_such_a_gap': float(far[k >= 5].sum()),  'sd_of_gap': sd / 4 * 2 ** .5, 'min': float(M.min()), 'max': float(M.max()), 'mean_of_100': float(M.mean()), 'sd_of_100': float(M.std(ddof=1)), 't15': t15, 'caught': {str(c): int(ok[:c].sum()) for c in (1, 2, 10, 100)}, 'misses': (np.where(~ok)[0] + 1).tolist(), 'miss_above': int((lo > mu).sum()), 'miss_below': int((hi < mu).sum())}


def cover(size, mult):                                      # exact: every possible set of counts
    tot = 0.
    for a in range(size + 1):
        for b in range(size + 1 - a):
            c = size - a - b; x = np.repeat(L, [a, b, c]); pr = math.exp(math.lgamma(size + 1) - math.lgamma(a + 1) - math.lgamma(b + 1) - math.lgamma(c + 1) + (a + b) * math.log(.25) + c * math.log(.5))
            tot += pr * (abs(x.mean() - mu) <= mult * x.std(ddof=1) / math.sqrt(size) + 1e-12)
    return float(tot)


n['coverage'] = {str(v): {'t': float(stats.t.ppf(.975, v - 1)), 'with_t': cover(v, stats.t.ppf(.975, v - 1)), 'with_1.96': cover(v, 1.96)} for v in (4, 16, 64)}
n['t'] = {str(v): float(stats.t.ppf(.975, v - 1)) for v in (3, 5, 16, 30, 100, 1000)}
cc = np.array([1.]); pr2 = []
for _ in range(16): cc = np.convolve(cc, p)
xs = L[0] + np.arange(33) / 16; n['within_1.96'] = {'16': float(cc[abs(xs - mu) <= 1.96 * sd / 4].sum())}
n['se'] = {str(v): sd / v ** .5 for v in (1, 2, 4, 16, 64, 100, 256, 1000, 10000)}; n['half_width'] = {str(v): 1.96 * sd / v ** .5 for v in (16, 100, 1000, 10000)}
n['words_for_second_decimal'] = (1.96 * sd / .005) ** 2
# 4. pairs of losses, exactly
tab = {}
for a in range(3):
    for b in range(3): tab[abs(a - b)] = tab.get(abs(a - b), 0) + float(p[a] * p[b])
n['pairs'] = {'chance_of_gap': tab, 'mean_sum_of_squares': sum(v * q * q / 2 for q, v in tab.items()), 'example': {'own': 2., 'truth': float((L[0] - mu) ** 2 + (L[2] - mu) ** 2)}}
# 6. the bootstrap: test A's average; the median and the largest of 400 words of the grown model, against 20,000 fresh tests
rg = np.random.default_rng(7); A = np.sort(T[0]); pl = np.random.default_rng(22).integers(0, 16, (4000, 16)); bm = A[pl].mean(1)
n['boot_A'] = {'first': [{'left_out': int(16 - len(set(q.tolist()))), 'mean': float(A[q].mean()), 'counts': np.bincount(np.round(A[q] - L[0]).astype(int), minlength=3).tolist(), 'places': np.bincount(q, minlength=16).tolist()} for q in pl[:6]], 'sd': float(bm.std()), 'formula': float(s[0] / 4), 'true': sd / 4, 'divide_by_n': float(A.std() / 4), 'q': np.quantile(bm, [.025, .975]).tolist(), 'mean': float(bm.mean())}
x = np.random.default_rng(1).choice(G, 400); fresh = rg.choice(G, (20000, 400)); res = x[rg.integers(0, 400, (20000, 400))]; n['boot_400'] = {}
H = {}
for nm, f, a, b, st in (('median', np.median, 1.8, 3.2, .05), ('largest', np.max, 7., 22., .5)):
    ft, fb = f(fresh, axis=1), f(res, axis=1); n['boot_400'][nm] = {'sample': float(f(x)), 'truth': float(f(G)), 'boot_sd': float(fb.std()), 'true_sd': float(ft.std()), 'q': np.quantile(fb, [.025, .975]).tolist()}
    e = np.arange(a, b + st / 2, st); H[nm] = {'from': a, 'step': st, 'boot': [round(v, 5) for v in (np.histogram(fb, e)[0] / 20000).tolist()], 'true': [round(v, 5) for v in (np.histogram(ft, e)[0] / 20000).tolist()]}
    n['boot_400'][nm]['outside_figure'] = [float(((fb < a) | (fb > b)).mean()), float(((ft < a) | (ft > b)).mean())]
n['boot_400']['largest']['share_equal_to_sample'] = float((res.max(1) == x.max()).mean()); n['boot_400']['chance_a_point_is_in'] = 1 - (1 - 1 / 400) ** 400
n['boot_400']['fresh_larger'] = float((fresh.max(1) > x.max()).mean()); n['boot_400']['how_often_median_interval_catches'] = None
tm = float(np.median(G)); hit = 0
for _ in range(2000):
    y = rg.choice(G, 400); bq = np.quantile(np.median(y[rg.integers(0, 400, (1000, 400))], axis=1), [.025, .975]); hit += bq[0] <= tm <= bq[1]
n['boot_400']['how_often_median_interval_catches'] = hit / 2000
# 7. stories
N = len(G); d = G - G.mean(); tot = np.bincount(S, d); ns = len(tot); cnt = np.bincount(S); se_w = float(G.std(ddof=1) / N ** .5); se_s = float(math.sqrt((tot ** 2).sum() * ns / (ns - 1)) / N)
sm = np.bincount(S, G) / cnt; sh = np.bincount(S, rg.permutation(G)) / cnt; e = np.arange(1.6, 4.41, .1)
n['stories'] = {'how_many': ns, 'words_each': float(cnt.mean()), 'by_word': se_w, 'by_story': se_s, 'ratio': se_s / se_w, 'words_worth': N * (se_w / se_s) ** 2, 'sd_of_story_averages': float(sm.std(ddof=1)), 'shuffled': float(sh.std(ddof=1)), 'half_by_word': 1.96 * se_w, 'half_by_story': 1.96 * se_s, 'low': float(G.mean() - 1.96 * se_s), 'high': float(G.mean() + 1.96 * se_s),
                'stories_for_second_decimal': (1.96 * se_s / .005) ** 2 * ns, 'above_4.4_or_below_1.6': int(((sm > 4.4) | (sm < 1.6)).sum()), 'easiest': float(sm.min()), 'hardest': float(sm.max())}
n['stories'].update({'squares_by_word': float((d ** 2).sum()), 'squares_by_story': float((tot ** 2).sum()), 'shortcut': float(sm.std(ddof=1) / ns ** .5)})
# 8. seeds
V = np.array(W0['grown.held_out_loss']); v5 = float(V.std(ddof=1))
n['seeds'] = {'losses': V.tolist(), 'mean': float(V.mean()), 'sd': v5, 'se': v5 / 5 ** .5, 'half': float(stats.t.ppf(.975, 4)) * v5 / 5 ** .5, 'sd_range': {str(k): [math.sqrt((k - 1) / stats.chi2.ppf(.975, k - 1)), math.sqrt((k - 1) / stats.chi2.ppf(.025, k - 1))] for k in (3, 5, 10)}, 'both': (v5 ** 2 + se_s ** 2) ** .5,
              'by_story_each_seed': []}
for q in range(5):
    z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), f'data/losses_grown_seed{q}.npy')).astype(float); n['seeds']['by_story_each_seed'].append(float(math.sqrt((np.bincount(S, z - z.mean()) ** 2).sum() * ns / (ns - 1)) / N))
# 9. batches: sat's dog weight on the eight examples; the whole gradient of the grown model
one = np.array(W0['eight.example_gradients_sat_dog']); n['batch'] = {'one': one.tolist(), 'mean': float(one.mean()), 'sd': float(one.std()), 'se': {str(k): float(one.std() / k ** .5) for k in (2, 8, 32)}}
HB = {}
for k in (2, 8, 32):
    b = rg.choice(one, (40000, k)).mean(1); n['batch'][f'wrong_way_{k}'] = float((b > 0).mean()); HB[k] = [round(v, 5) for v in (np.histogram(b, np.arange(-1, .1501, .05))[0] / 40000).tolist()]
import prepare
z = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'ckpt/grown_seed0.npz')); P = {k: torch.tensor(z[k], dtype=torch.float32, requires_grad=True) for k in ('E', 'W1', 'W2')}; torch.set_num_threads(4)
C, Y, _ = prepare.load()['held']; C, Y = torch.tensor(C, dtype=torch.long), torch.tensor(Y, dtype=torch.long)


def grad(ix):
    h = torch.relu(P['E'][C[ix]].flatten(1) @ P['W1'].T) @ P['W2'].T
    return torch.cat([q.flatten() for q in torch.autograd.grad(torch.nn.functional.cross_entropy(h, Y[ix]), list(P.values()))])


full = sum(grad(ix) * len(ix) for ix in torch.arange(N).split(20000)) / N; tg = torch.Generator().manual_seed(0); n['grown_batch'] = {'length_of_whole_gradient': float(full.norm()), 'weights': len(full)}
for k, reps in ((32, 400), (128, 400), (512, 400), (2048, 200)):
    n['grown_batch'][str(k)] = float(np.sqrt(np.mean([float(((grad(torch.randint(0, N, (k,), generator=tg)) - full) ** 2).sum()) for _ in range(reps)])))
bn = 32 * (n['grown_batch']['32'] / n['grown_batch']['length_of_whole_gradient']) ** 2; n['noise_scale'] = {'batch': bn, 'useful': {str(b): 1 / (1 + bn / b) for b in (32, 128)}, 'four_times': {str(b): (1 + bn / b) / (1 + bn / (4 * b)) for b in (32, 2048, 48000, 480000)}}     # McCandlish et al. 2018, eq. 2.7
# Advanced: correlation of two columns, moving average, a line on log axes
five = [n['grown_batch'][str(k)] for k in (32, 128, 512, 2048)]; n['loglog'] = {'slope': float(np.polyfit(np.log([32, 128, 512, 2048]), np.log(five), 1)[0])}
R0 = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'data/losses_rival_seed0.npy')).astype(float)
n['correlation'] = {'model_and_rival': float(np.corrcoef(G, R0)[0, 1]), 'next_word': float(np.corrcoef(G[:-1][S[:-1] == S[1:]], G[1:][S[:-1] == S[1:]])[0, 1])}
v = 0.; em = []
for k, y in enumerate([2.408, 1.408, 2.408, 0.408], 1): v = .9 * v + .1 * y; em.append([k, y, v, v / (1 - .9 ** k)])
n['ema'] = em; n['log'] = {'e_to_mean': math.exp(G.mean()), 'mean_probability': float(np.exp(-G).mean()), 'median_probability': float(math.exp(-np.median(G)))}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__, 'scipy': scipy.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
f4 = lambda a: [round(float(v), 4) for v in a]
D = {'sent': n['sentence'], 'bars': [round(b / N, 6) for b in bars], 'mean': round(float(G.mean()), 4), 'med': round(float(np.median(G)), 4), 'q90': round(float(np.quantile(G, .9)), 4), 't15': t15,
     'boot': {'first': n['boot_A']['first'], 'x': f4(L[0] + np.arange(33) / 16), 'p': [round(v, 5) for v in (np.bincount(np.round((bm - L[0]) * 16).astype(int), minlength=33) / 4000).tolist()], 'sd': round(float(bm.std()), 4)}, 'H': H,
     'st': {'from': 1.6, 'step': .1, 'real': [round(v, 5) for v in (np.histogram(sm, e)[0] / ns).tolist()], 'mixed': [round(v, 5) for v in (np.histogram(sh, e)[0] / ns).tolist()]},
     'seeds': [round(v, 5) for v in V.tolist()], 'seedSd': v5, 'seStory': se_s, 'one': one.tolist(), 'HB': HB}
open(os.path.join(HERE, 'parts/22_js_er_data.js'), 'w').write('// Written by compute.py: a sentence and its losses, bars of the held-out losses, resamples of test A, bootstrap against truth for 400 words, story averages, seeds, batch slopes\nwindow.ER=' + json.dumps(D, separators=(',', ':')) + ';\n')
print(json.dumps(n, indent=0)); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
