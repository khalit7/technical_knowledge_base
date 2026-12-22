"""Every number of this lesson that is not in the world's numbers.json, the figures' data, and the printed code's real output, block by block.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py
   writes out/numbers.json, out/blocks.json and parts/22_js_xe_data.js. (recompute.py and check_js.mjs are the Advanced tab's.)"""
import contextlib, io, itertools, json, math, os, re, sys, warnings
import numpy as np
import torch
from scipy import integrate, optimize
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import grown
warnings.filterwarnings('ignore', message='reduction: .mean. divides')
blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
n, L2 = {}, math.log(2)
soft = lambda z: np.exp(np.array(z, float)) / np.exp(np.array(z, float)).sum()
H = lambda p: float(-sum(v * math.log(v) for v in p if v > 0)); X = lambda p, q: float(-(np.array(p) * np.log(q)).sum()); KL = lambda p, q: X(p, q) - H(p)
p, dog, q = np.array([.25, .25, .5]), np.array([.5, .25, .25]), soft([2, 1, 0])
n['habit'] = {'surprise_bits': (-np.log2(p)).tolist(), 'H': H(p), 'H_bits': H(p) / L2, 'even_bits': math.log2(3)}
n['model'] = {'surprise': (-np.log(q)).tolist(), 'surprise_bits': (-np.log2(q)).tolist(), 'X': X(p, q), 'X_bits': X(p, q) / L2, 'KL': KL(p, q), 'KL_bits': KL(p, q) / L2, 'KL_rev': KL(q, p), 'terms': (p * np.log(p / q)).tolist(), 'extra': np.log(p / q).tolist(), 'ratio': (q / p).tolist()}
n['wrong_questions'] = {'X_bits': X(p, dog) / L2, 'KL_bits': KL(p, dog) / L2}
# the best yes-or-no trees for 1, 2, 3, 4 words at a time when the truth is q (Huffman): questions per word
def huffman(w):
    w = [(v, [i]) for i, v in enumerate(w)]; ln = [0] * len(w)
    while len(w) > 1:
        w.sort(key=lambda t: t[0]); a, b = w[0], w[1]
        for i in a[1] + b[1]: ln[i] += 1
        w = w[2:] + [(a[0] + b[0], a[1] + b[1])]
    return ln
n['blocks'] = {k: float(sum(math.prod(c) * l for c, l in zip(itertools.product(q, repeat=k), huffman([math.prod(c) for c in itertools.product(q, repeat=k)])))) / k for k in (1, 2, 4)}
n['H_q_bits'] = H(q) / L2
# training on the habit: lesson 13's descent
z = np.array([2., 1, 0]); n['descent'] = []
for k in range(21):
    r = soft(z); n['descent'].append([H(p), KL(p, r)]); z = z - (r - p)
# two toddlers with four words
a, b = np.array([1 / 2, 1 / 4, 1 / 8, 1 / 8]), np.array([1 / 8, 1 / 2, 1 / 4, 1 / 8])
n['four'] = {'forward': (a * np.log2(a / b)).tolist(), 'reverse': (b * np.log2(b / a)).tolist()}
# two humps
mix = lambda x: .5 * norm.pdf(x, -2, .6) + .5 * norm.pdf(x, 2, .6)
gx = np.linspace(-14, 14, 280001)
def klc(f, g): return float(integrate.simpson(f * np.log(f / np.maximum(g, 1e-300)), x=gx))
fw, m = (0., math.sqrt(4.36)), np.maximum(mix(gx), 1e-300)
rv = optimize.minimize(lambda t: klc(norm.pdf(gx, t[0], math.exp(t[1])) + 1e-300, m), [1.5, -.5], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-12}).x; rv = (float(rv[0]), math.exp(rv[1]))
area = lambda t: float(norm.cdf(.5, *t) - norm.cdf(-.5, *t))
n['humps'] = {k: {'mu': t[0], 'sd': t[1], 'forward': klc(m, norm.pdf(gx, *t) + 1e-300), 'reverse': klc(norm.pdf(gx, *t) + 1e-300, m), 'valley': area(t)} for k, t in (('forward', fw), ('reverse', rv))}
# thin strips, 0.01 wide, under the narrow bell: density of the model, of the truth, their ratio and its ln; the average ln over the bell is its reverse KL
n['strips'] = {str(x): [float(norm.pdf(x, *rv)), float(mix(x)), float(norm.pdf(x, *rv) / mix(x)), float(math.log(norm.pdf(x, *rv) / mix(x)))] for x in (1, 2, 3)}
sx = np.arange(-8, 8, .01) + .005; n['strips']['sum_0.01'] = float((norm.pdf(sx, *rv) * .01 * np.log(norm.pdf(sx, *rv) / mix(sx))).sum())
n['humps']['valley_truth'] = .5 * area((-2, .6)) + .5 * area((2, .6)); n['humps']['far_hump'] = [float(math.log(.5 * norm.pdf(-2, -2, .6) / norm.pdf(-2, *rv)))]
g = grown; V = g.vocab; ix = {w: i for i, w in enumerate(V)}
# the grown model: perplexity with a smaller vocabulary (same model, the other words merged into <rare>), and single predictions
for K in (100, 10):
    top = [i for i in range(len(V)) if i != 1][:K]; keep = np.zeros(len(V), bool); keep[top] = True; tot = 0.; hit = 0
    for s, c in g.batches():
        e = np.exp(s - s.max(1, keepdims=True)); e /= e.sum(1, keepdims=True); k = keep[c]; hit += int((~k).sum())
        tot += float(-np.log(e[np.arange(len(c)), c][k]).sum(dtype=float)) + float(-np.log(e[~k][:, ~keep].sum(1)).sum(dtype=float))
    n[f'merged_{K}'] = {'loss': tot / len(g.came), 'perplexity': math.exp(tot / len(g.came)), 'merged_share': hit / len(g.came), 'top': [V[i] for i in top[:10]]}
# a guesser that knows only how common each word is: its loss on the held-out words and its own entropy
tr = np.bincount(np.asarray(g._p.load()['train'][1]), minlength=len(V)) + 1.; tr /= tr.sum(); n['common_words'] = {'loss': float(-np.log(tr[g.came]).mean()), 'own_entropy': H(tr)}
n['rare_share'] = float((g.came == 1).mean())
def one(text):
    r = soft(g.scores(np.array([[ix[w] for w in text.split()]]))[0].astype(float)); o = np.argsort(-r)[:3]; return {'H': H(r), 'H_bits': H(r) / L2, 'as_many': math.exp(H(r)), 'top': [[V[i], float(r[i])] for i in o]}
n['contexts'] = {t: one(t) for t in ('once upon a time', '. once upon a', 'there was a little', 'she was very happy', 'and they went to', 'the cat and the', 'he wanted to play', 'big smile on his', 'lived happily ever after', 'they all lived happily', 'lily and her mom')}
W = json.load(open(os.path.join(HERE, '../../src/world/numbers.json'))); n['yard'] = {k: [v, math.exp(v)] for k, v in W['grown']['grown.yardsticks']['value'].items()}
M = json.load(open(os.path.join(HERE, 'inputs/measured.json'))); R = {}
for t in ('en', 'fr', 'code'):
    size = {'en': 'darwin_ch3.txt', 'fr': 'hugo_fr.txt', 'code': 'sqlite_util_c.txt'}[t]; by = os.path.getsize(os.path.join(HERE, 'inputs', size))
    R[t] = {'bytes': by, **{k.split('/')[-1]: {'tokens': v['n_tokens'], 'nats': v['total_nats'], 'bits': v['total_nats'] / L2, 'loss': v['total_nats'] / v['n_tokens'], 'ppl': math.exp(v['total_nats'] / v['n_tokens']), 'bpb': v['total_nats'] / L2 / by} for k, v in M['texts'][t]['models'].items()}}
n['real'] = R; n['compress'] = {k: v['prefix_bpb'][-1] for k, v in M['compressors'].items()}
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D = {'descent': [[round(v, 5) for v in n['descent'][k]] for k in (0, 1, 2, 5, 10)], 'rev': [round(v, 4) for v in rv], 'fwd': [0, round(fw[1], 4)], 'yard': {k: round(v[1], 1) for k, v in n['yard'].items()}, 'real': {t: {k: [round(v['ppl'], 2), round(v['bpb'], 3)] for k, v in R[t].items() if k != 'bytes'} for t in R}, 'comp': {k: round(v, 3) for k, v in n['compress'].items()}}
open(os.path.join(HERE, 'parts/22_js_xe_data.js'), 'w').write('// Written by compute.py: floor and mistake during training, the two one-hump fits, yardsticks, measured models and compressors\nwindow.XE=' + json.dumps(D, separators=(',', ':')) + ';\n')
print(json.dumps({k: v for k, v in n.items() if k not in ('real',)}, indent=0)); print('\n'.join(k + ':\n' + b['out'] for k, b in blocks.items()))
