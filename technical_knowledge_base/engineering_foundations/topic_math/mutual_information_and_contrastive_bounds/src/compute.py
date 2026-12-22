"""Every number of this lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py    (about two minutes)
   writes out/numbers.json, out/blocks.json and parts/22_js_mi_data.js. (recompute.py and check_js.mjs are the Advanced tab's.)"""
import contextlib, io, itertools, json, math, os, re, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
ln, L2, n = math.log, math.log(2), {}
H = lambda p: -sum(v * math.log2(v) for v in p if v > 0)
# the toddler's table
J = np.array([[1, 1, 2], [2, 1, 1]]) / 8; a, b = J.sum(1), J.sum(0); R = J / np.outer(a, b)
n['table'] = {'H_next': H(b), 'H_next_given': [H(r / r.sum()) for r in J], 'H_before': H(a), 'H_before_given': [H(c / c.sum()) for c in J.T], 'left_back': float(sum(w * H(c / c.sum()) for w, c in zip(b, J.T))),
              'H_pair': H(J.ravel()), 'I_bits': float((J * np.log2(R)).sum()), 'I': float((J * np.log(R)).sum()), 'ratio': R.tolist(), 'terms_bits': (J * np.log2(R)).tolist()}
n['snow'] = {'H_late': H([.1, .9]), 'H_late_no_snow': H([5 / 90, 85 / 90]), 'left': .1 * 1 + .9 * H([5 / 90, 85 / 90])}
n['square'] = {'H_Y': H([1 / 3, 2 / 3]), 'H_X': math.log2(3)}
n['whisper'] = {'H1': H([.1, .9]), 'I1': 1 - H([.1, .9]), 'wrong2': .18, 'H2': H([.18, .82]), 'I2': 1 - H([.18, .82])}
w, n['whisper']['more'] = .1, []                                              # further children in the row
for k in range(1, 11): n['whisper']['more'].append([k, w, 1 - H([w, 1 - w])]); w = w * .9 + (1 - w) * .1
# the game on the toddler, exactly: every heard word, partner, and count of the other candidates' words
def game(N):
    tot = 0.
    for x, y in itertools.product(range(2), range(3)):
        for i in range(N):
            for j in range(N - i):
                k = N - 1 - i - j; pr = math.comb(N - 1, i) * math.comb(N - 1 - i, j) * b[0] ** i * b[1] ** j * b[2] ** k
                tot -= J[x, y] * pr * ln(R[x, y] / (i * R[x, 0] + j * R[x, 1] + k * R[x, 2] + R[x, y]))
    return float(tot)
n['game'] = {str(N): [ln(N), game(N), ln(N) - game(N)] for N in (2, 4, 8, 16, 32, 64)}
def list_alone(N):                                                             # what the list without the partner's place tells about the word before, in nats
    tot = 0.
    for i in range(N + 1):
        for j in range(N + 1 - i):
            k = N - i - j; pr = math.comb(N, i) * math.comb(N - i, j) * b[0] ** i * b[1] ** j * b[2] ** k; f = [(i * R[x, 0] + j * R[x, 1] + k * R[x, 2]) / N for x in (0, 1)]
            tot += pr * sum(.5 * v * ln(v) for v in f)
    return float(tot)
n['list_alone'] = {str(N): list_alone(N) for N in (2, 4, 8, 16, 32, 64)}
assert all(abs(n['list_alone'][k] + v[2] - n['table']['I']) < 1e-12 for k, v in n['game'].items())   # list alone + saving = the mutual information
n['six_lists'] = {}                                                            # N = 2, order ignored: how often after cat and after dog, in 32nds, and what the list adds, in nats
for i, j in itertools.combinations_with_replacement(range(3), 2):
    f = [sum(J[x, u] / a[x] * b[v] for u, v in {(i, j), (j, i)}) for x in (0, 1)]; m = sum(f) / 2
    n['six_lists'][f'{i}{j}'] = [32 * f[0], 32 * f[1], float(sum(.5 * v * ln(v / m) for v in f))]
n['split'] = {}                                                                # N = 2: surprise at the shuffled list, at the place once the list is known, at both; without and with the word before
P = [{((y, s) if k == 0 else (s, y), k, y): J[x, y] / a[x] * b[s] / 2 for y, s, k in itertools.product(range(3), range(3), (0, 1))} for x in (0, 1)]
def pair_rule(q):
    f = lambda v: float(-sum(z * ln(z) for z in v)); L = {}
    for (l, k, y), v in q.items(): L[l] = L.get(l, 0) + v
    return [f(L.values()), f(q.values()) - f(L.values()), f(q.values())]
n['split']['without'] = pair_rule({z: (P[0][z] + P[1][z]) / 2 for z in P[0]}); n['split']['with'] = [(u + v) / 2 for u, v in zip(pair_rule(P[0]), pair_rule(P[1]))]
n['games2'] = [[i, j, float(J[0, i] / a[0] * b[j]), float(R[0, i] / (R[0, i] + R[0, j])), float(-ln(R[0, i] / (R[0, i] + R[0, j])))] for i in range(3) for j in range(3)]   # heard cat: partner, other, how often, probability given to the partner, loss
assert abs(sum(g[2] * g[4] for g in n['games2']) - game(2)) < 1e-12           # after dog the same with cat and sat swapped
# two sensors with the best scorer: 200 runs (60 for 1,024) of 2,048 heard readings each
rng, c = np.random.default_rng(1), math.sqrt(1 - .99999 ** 2); n['sensor'] = {'narrower': 1 / c, 'noise': c, 'I': ln(1 / c), 'runs': {}}
for N in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
    e = []
    for _ in range(200 if N < 1000 else 60):
        B = 2048 // N; x = rng.standard_normal((B, N)); y = .99999 * x + c * rng.standard_normal((B, N))
        f = -(y[:, None] - .99999 * x[:, :, None]) ** 2 / (2 * c * c) + y[:, None] ** 2 / 2; m = f.max(2)
        e.append((np.einsum('bii->bi', f) - m - np.log(np.exp(f - m[..., None]).sum(2)) + ln(N)).mean())
    n['sensor']['runs'][str(N)] = [ln(N), float(np.mean(e)), float(np.std(e, ddof=1)), len(e)]
rng = np.random.default_rng(6); n['sensor']['more'] = {}                       # 224 candidates (200 runs of 9 batches) and 4,096 (200 runs of one batch)
for N, runs, B in ((224, 200, 9), (4096, 200, 1)):
    e = []
    for _ in range(runs * B):
        x = rng.standard_normal(N); y = .99999 * x + c * rng.standard_normal(N); f = -(y[None] - .99999 * x[:, None]) ** 2 / (2 * c * c) + y[None] ** 2 / 2; m = f.max(1)
        e.append((np.diag(f) - m - np.log(np.exp(f - m[:, None]).sum(1)) + ln(N)).mean())
    n['sensor']['more'][str(N)] = [ln(N), float(np.mean(e)), float(np.std(e, ddof=1) / len(e) ** .5)]
n['sensor']['near'] = {}                                                       # share of games in which a stranger lies within 3 small standard deviations of the first reading
for N in (16, 224):
    x = rng.standard_normal((4000, N)); y = .99999 * x + c * rng.standard_normal((4000, N)); n['sensor']['near'][str(N)] = float((np.abs(y[:, 1:] - x[:, :1]) < 3 * c).any(1).mean())
# counting: two coins, two throws, all 16 cases exactly; two ten-sided dice and the toddler's table by simulation
def plug(t): t = t / t.sum(); q = t.sum(1, keepdims=True) * t.sum(0, keepdims=True); k = t > 0; return float((t[k] * np.log(t[k] / q[k])).sum())
def tab(x, y, m, k): return np.bincount(np.asarray(x) * k + np.asarray(y), minlength=m * k).reshape(m, k).astype(float)
n['coins'] = [plug(tab(s[:2], s[2:], 2, 2)) / L2 for s in itertools.product((0, 1), repeat=4)]
rng = np.random.default_rng(2); n['dice'], n['twenty'] = {}, {}
for N in (20, 50, 100, 200, 500, 1000, 5000, 10000):
    v = [plug(tab(rng.integers(0, 10, N), rng.integers(0, 10, N), 10, 10)) for _ in range(1000)]; n['dice'][str(N)] = [float(np.mean(v)), min(v), max(v), 81 / 2 / N]
for N in (20, 100, 1000):
    real = [plug(t.reshape(2, 3)) / L2 for t in rng.multinomial(N, J.ravel(), 20000).astype(float)]; ind = [plug(t.reshape(2, 3)) / L2 for t in rng.multinomial(N, np.outer(a, b).ravel(), 20000).astype(float)]
    n['twenty'][str(N)] = [float(np.mean(real)), float(np.mean(ind))]
N = 20; lf = [math.lgamma(i + 1) for i in range(N + 1)]; xl = [0.] + [i * math.log2(i) for i in range(1, N + 1)]; n['twenty_exact'] = []   # all 53,130 tables of 20 moments
for P in (J, np.outer(a, b)):
    lp = np.log(P.ravel()); tot = 0.
    for k in itertools.product(range(N + 1), repeat=5):
        if sum(k) > N: continue
        k = k + (N - sum(k),); u, v, w, x, y, z = k
        tot += math.exp(lf[N] + sum(i * l - lf[i] for i, l in zip(k, lp))) * (sum(xl[i] for i in k) - xl[u + v + w] - xl[x + y + z] - xl[u + x] - xl[v + y] - xl[w + z] + xl[N]) / N
    n['twenty_exact'].append(float(tot))
rng = np.random.default_rng(4); v = [plug(tab(rng.integers(0, 100, 5000), rng.integers(0, 100, 5000), 100, 100)) for _ in range(200)]; n['features'] = [float(np.mean(v)), min(v), max(v)]
rng = np.random.default_rng(3); show = {}
for N in (100, 1000, 10000): t = tab(rng.integers(0, 10, N), rng.integers(0, 10, N), 10, 10); show[str(N)] = [t.astype(int).tolist(), round(plug(t), 4)]
n['shown_throws'] = {k: v[1] for k, v in show.items()}; n['shown_100'] = [int(np.min(show['100'][0])), int(np.max(show['100'][0])), int((np.array(show['100'][0]) == 0).sum())]
# the stories
W = json.load(open(os.path.join(HERE, '../../src/world/numbers.json'))); y = W['grown']['grown.yardsticks']['value']; s = [y['single-word frequencies'], y['last word only, counts']]
n['stories'] = {'common': s[0], 'last': s[1], 'saved': s[0] - s[1], 'saved_bits': (s[0] - s[1]) / L2}
from stories import pairs
for w in ('held', 'train'):
    p, q = pairs(w); n['stories'][w] = [len(p), space['counted'](p, q)] + [space['counted'](p, np.random.default_rng(5 + r).permutation(q)) for r in range(5)]
p, q = pairs('train'); r = np.random.default_rng(8); kinds = lambda a, b: np.bincount(a * 2000 + b, minlength=4000000)
n['stories']['parts'] = {}                                                     # random parts of the larger set, three each, counted
for m in (1000000, 2000000): n['stories']['parts'][str(m)] = [float(space['counted'](p[k], q[k])) for k in (r.permutation(len(p))[:m] for _ in range(3))]
h = len(p) // 2; n['stories']['halves'] = [float(space['counted'](p[:h], q[:h])), float(space['counted'](p[h:], q[h:]))]   # contiguous halves, for comparison
n['stories']['kinds'] = {}                                                     # how many different pairs, and the share of them seen once or twice
for name, t in (('real', kinds(p, q)), ('shuffled', kinds(p, r.permutation(q)))): n['stories']['kinds'][name] = [int((t > 0).sum()), float((t[t > 0] <= 2).mean())]
u = r.multinomial(20, np.outer([.5, .5], [.375, .25, .375]).ravel(), 200000).reshape(-1, 2, 3) / 20   # sets of 20 moments without a link, the toddler's totals
with np.errstate(all='ignore'): v = np.nansum(u * np.log2(u / (u.sum(2, keepdims=True) * u.sum(1, keepdims=True))), axis=(1, 2))
n['twenty_unlinked'] = [float(v.mean()), float((v >= .1485).mean()), float((v >= .1495).mean())]
n['clip'] = [ln(32768), math.log2(32768)]; n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D = {'game': {k: [round(x, 5) for x in v] for k, v in n['game'].items()}, 'games2': [[g[0], g[1], round(g[2], 6), round(g[4], 6)] for g in n['games2']], 'sensor': [[int(k), round(v[1], 4)] for k, v in n['sensor']['runs'].items()], 'dice': show, 'diceAvg': [[int(k), round(v[0], 4)] for k, v in n['dice'].items()], 'whisper': [[k, round(v, 5)] for k, _, v in n['whisper']['more']]}
open(os.path.join(HERE, 'parts/22_js_mi_data.js'), 'w').write('// Written by compute.py: the exact game on the toddler, the two sensors, counted dice, the whispered bit\nwindow.MI=' + json.dumps(D, separators=(',', ':')) + ';\n')
print(json.dumps(n, indent=0)[:9000]); print('\n'.join(k + ':\n' + b_['out'] for k, b_ in blocks.items()))
