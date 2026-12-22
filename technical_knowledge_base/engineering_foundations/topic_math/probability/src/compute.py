"""Every number of this lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py
   writes out/numbers.json, out/blocks.json and parts/22_js_pz_data.js"""
import contextlib, io, json, math, os, re, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as m, grown
W0 = {k: v['value'] for k, v in json.load(open(os.path.join(WORLD, 'numbers.json')))['by_hand'].items()}
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n = {}
Phi = lambda x: .5 * (1 + math.erf(x / 2 ** .5))
q = m.softmax(np.array([2., 1, 0])); L = -np.log(q); p = np.array([.25, .25, .5])
mu = float(p @ L); var = float(p @ (L - mu) ** 2)
n['loss'] = {'values': L.tolist(), 'mean': mu, 'deviations': (L - mu).tolist(), 'variance': var, 'sd': var ** .5, 'two_words': 2 * var, 'same_twice': 4 * var,
             'own_bet_mean': float(q @ L), 'own_bet_sd': float((q @ L ** 2 - (q @ L) ** 2) ** .5)}
# the stream of figures 1 and 3: seed 5 of the world's generator, the same in world.js
r = m.rng(5); w = np.array([m.draw(p.tolist(), r()) for _ in range(10000)])
N = (1, 10, 100, 1000, 10000)
n['stream'] = {'first_ten': ' '.join(['cat', 'dog', 'sat'][k] for k in w[:10]), 'counts': {k: np.bincount(w[:k], minlength=3).tolist() for k in N}, 'mean_loss': {k: float(L[w[:k]].mean()) for k in N}}
M = np.array([[3/8, 3/8, 1/4], [1/8, 1/8, 3/4]]); assert np.allclose(M.mean(0), p)
bayes = lambda a, hit, false: a * hit / (a * hit + (1 - a) * false)
n['bayes'] = {'half': bayes(.5, .75, .25), 'tenth': bayes(.1, .75, .25), 'filter': bayes(.01, .95, .05)}
# the normal curve and the 64,000 starting numbers
S = grown.start.ravel(); h = lambda x: math.exp(-x * x / 2 / .0004) / (.02 * math.sqrt(2 * math.pi))
edges = np.round(np.arange(-.08, .0801, .01), 3); cnt = [int(((S >= a) & (S < a + .01)).sum()) for a in edges[:-1]]
xs = [.011, .013, .015, .017, .019]
n['start'] = {'how_many': S.size, 'mean': float(S.mean()), 'sd': float(S.std()), 'in_01_02': int(((S >= .01) & (S < .02)).sum()), 'bars': cnt, 'outside_bars': int(S.size - sum(cnt)), 'height_bar_01_02': cnt[9] / S.size / .01,
              'strip_heights': [h(x) for x in xs], 'strip_area': sum(map(h, xs)) * .002, 'strip_areas': [h(x) * .002 for x in xs], 'one_strip': h(.015) * .01, 'exact_area': Phi(1) - Phi(.5), 'peak': h(0), 'within': [float((abs(S) < .02 * k).mean()) for k in (1, 2, 3)]}
n['normal_within'] = [2 * Phi(k) - 1 for k in (1, 2, 3)]; n['normal_heights'] = {'0': 1 / math.sqrt(2 * math.pi), '1': math.exp(-.5) / math.sqrt(2 * math.pi), '2': math.exp(-2) / math.sqrt(2 * math.pi)}
# the average loss of k words after the same phrase: exact chances (each loss is 0.408 + 0, 1 or 2)
n['averages'] = {}
for k in (1, 2, 4, 30):
    c = np.array([1.])
    for _ in range(k): c = np.convolve(c, p)
    x = L[0] + np.arange(len(c)) / k; s = (var / k) ** .5
    n['averages'][k] = {'x': [round(float(v), 4) for v in x], 'p': [float('%.6g' % v) for v in c], 'sd': s, 'mean': float(c @ x), 'within1': float(c[abs(x - mu) < s].sum()), 'within2': float(c[abs(x - mu) < 2 * s].sum())}
# not everything is normal: the grown model's losses
G = np.load(os.path.join(os.path.expanduser('~/kb_data/math/world'), 'data/losses_grown_seed0.npy')); a, b = float(G.mean()), float(G.std())
gc = [int(((G >= t) & (G < t + .5)).sum()) for t in np.arange(0, 18, .5)]
n['held_losses'] = {'how_many': len(G), 'mean': a, 'sd': b, 'min': float(G.min()), 'max': float(G.max()), 'above_3sd': float((G > a + 3 * b).mean()), 'limit': a + 3 * b, 'normal_above_3sd': 1 - Phi(3), 'normal_below_0': Phi(-a / b), 'bars': gc, 'ratio': float((G > a + 3 * b).mean()) / (1 - Phi(3))}
# two clouds: two columns of the starting table; the scores of cat and dog at 600 held-out places
words = json.load(open(os.path.join(WORLD, 'runs/vocab.json'))); rg = np.random.default_rng(0); pick = np.sort(rg.choice(len(grown.came), 20000, replace=False))
Z = grown.scores(grown.contexts[pick])[:, [words.index('cat'), words.index('dog')]]; few = Z[rg.choice(20000, 600, replace=False)]; A = grown.start[:600, :2]
cor = lambda v: float(np.corrcoef(v.T)[0, 1])
n['clouds'] = {'start_correlation': cor(grown.start[:, :2]), 'score_correlation': cor(Z), 'score_mean': Z.mean(0).tolist(), 'score_sd': Z.std(0).tolist(), 'within1': [float((abs(Z[:, j] - Z[:, j].mean()) < Z[:, j].std()).mean()) for j in (0, 1)]}
f = (grown.favourite >= .6) & (grown.favourite < .7); n['pooled'] = {'words': int(f.sum()), 'claimed': float(grown.favourite[f].mean()), 'came_true': float(grown.came_true[f].mean())}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D = {'start': cnt, 'avg': {k: {'x': v['x'], 'p': v['p'], 'sd': round(v['sd'], 6)} for k, v in n['averages'].items()}, 'losses': [round(v / len(G), 5) for v in gc], 'lossMean': round(a, 4), 'lossSd': round(b, 4), 'round': (A * 1000).round().astype(int).ravel().tolist(), 'lean': few.round(1).ravel().tolist()}
open(os.path.join(HERE, 'parts/22_js_pz_data.js'), 'w').write('// Written by compute.py: bars of the 64,000 starting numbers, exact chances of average losses, bars of the held-out losses, two clouds (round: thousandths)\nwindow.PZ=' + json.dumps(D, separators=(',', ':')) + ';\n')
n2 = json.loads(json.dumps(n)); [v.pop(k) for v in n2['averages'].values() for k in ('x', 'p')]
print(json.dumps(n2)); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
