"""Every number of this lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py
   writes out/numbers.json, out/blocks.json and parts/22_js_ml_data.js"""
import contextlib, io, json, math, os, re, sys
import numpy as np
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
WORLD = os.path.join(HERE, '../../src/world'); sys.path.insert(0, WORLD)
import model as m, grown
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n, ln = {}, math.log
soft = lambda z: m.softmax(np.array(z, float))
p = np.array([.25, .25, .5]); q0 = soft([2, 1, 0]); words = [0, 1, 2, 2]
xent = lambda p, q: float(-(p * np.log(q)).sum())
n['four'] = {k: {'products': np.cumprod(q[words]).tolist(), 'total': float(-np.log(q[words]).sum()), 'average': float(-np.log(q[words]).mean())} for k, q in (('model', q0), ('honest', p), ('even', np.ones(3) / 3))}
# one knob: s for sat, the rest split evenly
n['knob'] = {str(s): {'likelihood': ((1 - s) / 2) ** 2 * s ** 2, 'loss': -(.5 * ln((1 - s) / 2) + .5 * ln(s)), 'linear': 1 - (.5 * (1 - s) / 2 + .5 * s)} for s in (.1, .2, .4, .5, .6, .8, .9)}
z = np.array([2., 1, 0]); n['descent'] = []
for k in range(21):
    q = soft(z); n['descent'].append({'q': q.tolist(), 'slope': (q - p).tolist(), 'loss': xent(p, q)}); z = z - (q - p)
ten = np.array([.3, .1, .6]); n['ten'] = {'own_loss': xent(ten, ten), 'habit_loss': xent(p, ten), 'honest_on_ten': xent(ten, p)}
n['brier'] = {k: float(sum(p[i] * ((q - np.eye(3)[i]) ** 2).sum() for i in range(3))) for k, q in (('honest', p), ('sat', np.array([0, 0, 1.])), ('model', q0))}
n['moved'] = {k: xent(p, np.array(q)) for k, q in (('a', (.24, .25, .51)), ('b', (.25, .24, .51)), ('c', (.26, .25, .49)))}
# the stopwatch: 1, 2, 3 words took 2, 3, 7 seconds
x, y = np.array([1., 2, 3]), np.array([2., 3, 7]); c = .5 * ln(2 * math.pi)
half = lambda w: float(((y - w * x) ** 2).sum() / 2)
n['watch'] = {f'{w:.3f}': {'errors': (y - w * x).tolist(), 'squares': 2 * half(w), 'half': half(w), 'nll': half(w) + 3 * c, 'densities': (np.exp(-(y - w * x) ** 2 / 2) / math.sqrt(2 * math.pi)).tolist()} for w in (1, 1.5, 2, 29 / 14)}
n['watch_constant'] = 3 * c
n['prior'] = {'none': 29 / 14, 'one': 29 / 15, 'half_sd': 29 / 18, 'ten_times': 290 / 141, 'at_none': [half(29 / 14), (29 / 14) ** 2 / 2], 'at_one': [half(29 / 15), (29 / 15) ** 2 / 2]}
sg = lambda t: 1 / (1 + math.exp(-t))
n['sigmoid'] = {'q': sg(-5), 'ln_slope': sg(-5) - 1, 'sq_slope': 2 * (sg(-5) - 1) * sg(-5) * (1 - sg(-5)), 'sq_loss': (sg(-5) - 1) ** 2, 'ln_loss': -ln(sg(-5))}
n['spam'] = [-ln(.8), -ln(.2)]
n['laplace'] = {'squares': {str(v): sum((t - v) ** 2 for t in (1, 2, 9)) for v in (2, 4)}, 'sizes': {str(v): sum(abs(t - v) for t in (1, 2, 9)) for v in (2, 4)}}


def groups(half, T):
    claim, ok, loss = [], [], 0.
    for z, came in grown.batches(half):
        a = z / T; q = np.exp(a - a.max(1, keepdims=True)); q /= q.sum(1, keepdims=True)
        loss -= float(np.log(q[np.arange(len(came)), came]).sum(dtype=float)); claim.append(q.max(1)); ok.append(q.argmax(1) == came)
    claim, ok = np.concatenate(claim), np.concatenate(ok); b = np.minimum((claim * 10).astype(int), 9)
    g = [[int((b == k).sum()), float(claim[b == k].mean()), float(ok[b == k].mean())] for k in range(10)]
    return {'words': len(ok), 'loss': loss / len(ok), 'claimed': float(claim.mean()), 'right': float(ok.mean()), 'gap': sum(v[0] * abs(v[1] - v[2]) for v in g) / len(ok), 'groups': g}


T = space['T']; n['fit'] = {'T': T, 'one_over_07': 1 / .7, 'together': .7 * T, 'stories': [len(set(grown.story[h])) for h in (grown.fit_half, grown.report_half)]}
R = {'over': groups(grown.report_half, .7), 'fixed': groups(grown.report_half, .7 * T), 'original': groups(grown.report_half, 1.)}
grid = [.8, .9, 1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2]; curve = [[t, groups(grown.fit_half, .7 * t)['loss']] for t in sorted(grid + [T])]
n['grown'] = R; n['curve'] = curve; n['fit_words'] = len(grown.fit_half)
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
r4 = lambda v: [[g[0], round(g[1], 4), round(g[2], 4)] for g in v['groups']]
D = {'descent': [[round(v, 6) for v in d['q']] for d in n['descent'][:11]], 'loss': [round(d['loss'], 4) for d in n['descent'][:11]], 'over': r4(R['over']), 'fixed': r4(R['fixed']), 'curve': [[round(a, 4), round(b, 4)] for a, b in curve], 'T': round(T, 4)}
open(os.path.join(HERE, 'parts/22_js_ml_data.js'), 'w').write('// Written by compute.py: the descent on four words, the reliability groups of the report half, the loss of the fit half against T\nwindow.ML=' + json.dumps(D, separators=(',', ':')) + ';\n')
print(json.dumps({k: v for k, v in n.items() if k != 'descent'})); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
