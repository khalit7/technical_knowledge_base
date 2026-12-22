"""Every number of this lesson that is not in the world's numbers.json. Writes out/numbers.json, out/build_it.txt and parts/22_js_rd_data.js.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py"""
import json, os, subprocess, sys
import numpy as np
from word_table import E, words, place, load, WORLD, HERE
sys.path.insert(0, WORLD)
import model, prepare                                       # noqa: E402

n = {}
f3 = lambda v: round(float(v), 4)
round6 = lambda v: round(float(v), 6)
L = np.linalg.norm(E, axis=1); U = E / L[:, None]
P = place
# ---- pairs of words: dot product, cosine, angle, the 32 products
PAIRS = ['cat dog', 'cat sat', 'dog sat', 'cat hey', 'big small', 'good bad', 'hot cold', 'happy sad', 'mom dad', 'cat cats', 'dog dogs']
n['pairs'] = {}
for p in PAIRS:
    a, b = (P[w] for w in p.split()); t = E[a] * E[b]; c = U[a] @ U[b]
    n['pairs'][p] = {'dot': f3(t.sum()), 'cosine': f3(c), 'degrees': f3(np.degrees(np.arccos(c))), 'products_above_zero': int((t > 0).sum()), 'sum_above': f3(t[t > 0].sum()), 'sum_below': f3(t[t < 0].sum()), 'distance': f3(np.linalg.norm(E[a] - E[b]))}
n['lengths'] = {w: round6(L[P[w]]) for w in ('cat', 'dog', 'sat', 'hey')}
n['length_range'] = {'shortest': [words[L.argmin()], f3(L.min())], 'longest': [words[L.argmax()], f3(L.max())]}
top = lambda s, k: [[words[i], round(float(s[i]), 6)] for i in np.argsort(-s)[:k]]
n['cat_by_dot'], n['cat_by_cosine'] = top(E @ E[P['cat']], 6), top(U @ U[P['cat']], 6)
c = U @ U[P['cat']]; n['closer_to_cat_than_sat'] = int((c > c[P['sat']]).sum()) - 1   # not counting cat itself
# ---- before training, and in the other four runs
S0 = load(key='E_start'); n['cat_dog_before_training'] = f3((S0[P['cat']] @ S0[P['dog']]) / np.linalg.norm(S0[P['cat']]) / np.linalg.norm(S0[P['dog']]))
n['by_seed'] = {}
for s in range(5):
    e = load(f'grown_seed{s}'); e = e / np.linalg.norm(e, axis=1)[:, None]; n['by_seed'][s] = {'cat dog': round(float(e[P['cat']] @ e[P['dog']]), 6), 'cat sat': round(float(e[P['cat']] @ e[P['sat']]), 6)}
# ---- all pairs of different words of the table
iu = np.triu_indices(len(E), 1); c = (U @ U.T)[iu]
n['all_pairs'] = {'pairs': len(c), 'average_cosine': f3(c.mean()), 'share_above_0.8': float((c > .8).mean()), 'share_beyond_0.3': f3((abs(c) > .3).mean())}
# ---- swap a word for another in the held-out text and predict again
Ws = [load(key='W1'), load(key='W2')]; C, Y, _ = prepare.load()['held']; m = (C == P['cat']).any(1); C, Y = C[m], Y[m]
def mean_loss(ctx):
    Z, _ = model.forward(model.embed(E, ctx), Ws); return float(-model.log_softmax(Z)[np.arange(len(Y)), Y].mean())
n['swap'] = {'predictions': int(m.sum()), 'cat': f3(mean_loss(C))}
for w in ('dog', 'mouse', 'sat', 'cats', 'hey', '<rare>'):
    D = C.copy(); D[D == P['cat']] = P[w]; n['swap'][w] = f3(mean_loss(D))
# the same with the other word's list first scaled to cat's length, so that only the direction differs
n['swap_same_length'] = {}
def mean_loss_with(row):
    E2 = E.copy(); E2[P['cat']] = row; Z, _ = model.forward(model.embed(E2, C), Ws); return float(-model.log_softmax(Z)[np.arange(len(Y)), Y].mean())
assert abs(mean_loss_with(E[P['cat']]) - n['swap']['cat']) < 1e-4 and abs(mean_loss_with(E[P['sat']]) - n['swap']['sat']) < 1e-4   # agrees with the plain swap
for w in ('dog', 'mouse', 'sat', 'cats', 'hey', '<rare>'):
    n['swap_same_length'][w] = f3(mean_loss_with(U[P[w]] * L[P['cat']]))
# every other word's list in cat's place, at cat's length: how the loss goes with the cosine
rise = np.array([mean_loss_with(U[i] * L[P['cat']]) for i in range(len(E)) if i != P['cat']]) - mean_loss(C)
cs = np.array([U[i] @ U[P['cat']] for i in range(len(E)) if i != P['cat']]); rk = lambda v: np.argsort(np.argsort(v))
bands = {}
for lo, hi in ((-1, 0), (0, .2), (.2, .4), (.4, .6), (.6, 1)):
    r = rise[(cs >= lo) & (cs < hi)]; bands[f'{lo} to {hi}'] = {'words': len(r), 'average_rise': f3(r.mean()), 'smallest': f3(r.min()), 'largest': f3(r.max())}
n['swap_all_words'] = {'words': len(rise), 'rank_correlation': f3(np.corrcoef(rk(cs), rk(rise))[0, 1]), 'bands': bands}
n['cat_first_three'] = [round6(v) for v in E[P['cat']][:3]]
# ---- what follows each word in the training stories
C, Y, _ = prepare.load()['train']; follow = {}
for w in ('cat', 'dog', 'sat', 'big', 'small', 'hot', 'cold', 'good', 'bad', 'cats'):
    y = Y[C[:, -1] == P[w]]; follow[w] = np.bincount(y, minlength=len(E)) / len(y); n.setdefault('next_word', {})[w] = {'times': len(y), 'top': top(follow[w], 5)}
n['next_word']['overlap'] = {f'{a} {b}': f3(np.minimum(follow[a], follow[b]).sum()) for a, b in (('cat', 'dog'), ('cat', 'sat'), ('big', 'small'), ('hot', 'cold'), ('good', 'bad'), ('cat', 'cats'))}
# ---- random directions (the draw printed on the page), as histograms of 40 bars from -1 to 1
rng = np.random.default_rng(0); H = {}; n['random'] = {}
for d in (3, 32, 768):
    a, b = rng.standard_normal((2, 20_000, d)); c = (a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1)
    n['random'][d] = {'limit': f3(2 / d ** .5), 'share_within_limit': f3((abs(c) < 2 / d ** .5).mean()), 'share_beyond_0.3': f3((abs(c) > .3).mean()), 'largest': f3(abs(c).max())}
    H[d] = np.histogram(c, bins=50, range=(-1, 1))[0].tolist()
# ---- by hand
x = np.array([2., 1.]); n['softmax_doubled'] = model.softmax(np.array([4., 2., 0.])).round(4).tolist(); n['softmax'] = model.softmax(np.array([2., 1., 0.])).round(4).tolist()
# ---- GPT-2 small's token table, measured for the old Linear algebra page (linear_algebra/src/inputs/la_gpt2.py)
g = json.load(open(os.path.join(HERE, '../../linear_algebra/src/inputs/gpt2_la.json')))
n['gpt2'] = {k: g[k] for k in ('emb_words', 'emb_cos', 'emb_rand_cos_mean', 'emb_rand_cos_sd', 'emb_mean_norm_over_avg_norm')}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
W = {k: v['value'] for k, v in json.load(open(os.path.join(WORLD, 'numbers.json')))['grown'].items()}
near = {w: [[words[i], round(float(c), 6)] for i, c in ((i, U[i] @ U[P[w]]) for i in np.argsort(-(U @ U[P[w]]))[1:7])] for w in W['grown.nearest_words']}
assert all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-4 for w in near for a, b in zip(near[w], W['grown.nearest_words'][w]))
D = {'v': {w: E[P[w]].round(3).tolist() for w in ('cat', 'dog', 'sat')}, 'dot': n['cat_by_dot'], 'cos': n['cat_by_cosine'], 'near': near, 'hist': H}
open(os.path.join(HERE, 'parts/22_js_rd_data.js'), 'w').write('// written by src/compute.py from the grown model (seed 0) and a random draw; do not edit by hand\nwindow.VCD=' + json.dumps(D, separators=(',', ':')) + ';\n')
out = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'build_it.py')], capture_output=True, text=True, check=True, cwd=HERE).stdout
open(os.path.join(HERE, 'out/build_it.txt'), 'w').write(out)
print(json.dumps(n)); print(out)
