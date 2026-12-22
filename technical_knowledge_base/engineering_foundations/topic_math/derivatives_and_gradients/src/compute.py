"""Every number of the lesson that is not in the world's numbers.json: out/numbers.json, and parts/22_js_dg_data.js for the figures.
Run inside src/:  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B compute.py"""
import json, math, os, sys
import numpy as np, sympy as sp, torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import model as M, prepare
import grown as G
N = {}
ln, e = math.log, math.exp
one = lambda f, w, d: (f(w + d) - f(w)) / d
two = lambda f, w, d: (f(w + d) - f(w - d)) / (2 * d)

# 1 the slope of w^2 at 3
N['square'] = {str(d): one(lambda w: w * w, 3, d) for d in (1, .1, .01, .001)}
# 2 each rule: formula at w = 2 (checked by sympy) and a nudge of 0.001
w = sp.symbols('w', positive=True); rules = {}
for k, f in {'constant': sp.Integer(5), 'multiple': 3 * w**2, 'sum': w**2 + 5 * w, 'power': w**3, 'reciprocal': 1 / w, 'root': sp.sqrt(w), 'product': (w + 1) * (w + 4), 'exp': sp.exp(w), 'ln': sp.log(w), 'chain': (3 * w - 1)**2}.items():
    g = sp.lambdify(w, f); rules[k] = {'derivative': str(sp.diff(f, w)), 'at_2': float(sp.diff(f, w).subs(w, 2)), 'nudged': float(one(g, 2., .001))}
N['rules'] = rules
# 3 the factor in front of b^w: (b^d - 1) / d
N['factor'] = {b: {str(d): (v**d - 1) / d for d in (.1, .01, .001)} for b, v in (('2', 2.), ('e', math.e), ('10', 10.))}
# 5 the bowl a^2 + 3 b^2 at (1, 1): slope facing each direction, and a real step of 0.01
bowl = lambda a, b: a * a + 3 * b * b
N['bowl'] = {}
for k, u in {'east': (1, 0), 'north': (0, 1), 'north_east': (1, 1), 'gradient': (2, 6), 'level': (3, -1), 'against': (-2, -6)}.items():
    u = np.array(u) / np.hypot(*u); N['bowl'][k] = {'move': (u * .01).tolist(), 'slope': float(2 * u[0] + 6 * u[1]), 'real_change_of_0.01': bowl(1 + .01 * u[0], 1 + .01 * u[1]) - 4}
# 6 raise each score by 0.001
z = M.W @ M.x; loss_z = lambda z: float(np.log(np.exp(z).sum()) - z[2]); N['score_nudge'] = []
for i in range(3):
    zz = z.copy(); zz[i] += .001; N['score_nudge'].append({'power_change': float(np.exp(zz).sum() - np.exp(z).sum()), 'loss_change': loss_z(zz) - loss_z(z), 'slope': (loss_z(zz) - loss_z(z)) / .001})
q, y = M.softmax(z), np.array([0, 0, 1.])
b2 = lambda z: float(-np.log(2.**z[2] / (2.**z).sum())); q2 = 2.**z / (2.**z).sum()
N['base_two'] = {'q': q2.tolist(), 'slopes': [two(lambda v, i=i: b2(z + v * np.eye(3)[i]), 0., 1e-5) for i in range(3)], 'q_minus_y': (q2 - y).tolist()}
# 7 predicted and real change of the loss for one update of the three-word model
g = np.outer(q - y, M.x); N['length_squared'] = float((g * g).sum()); L0 = float(M.losses(M.x, [M.W], [2])[0])
N['steps'] = [{'step': s, 'promised': s * N['length_squared'], 'real': L0 - float(M.losses(M.x, [M.W - s * g], [2])[0])} for s in (.001, .01, .1, .3, 1.)]
# 8 error of a one-sided and a two-sided nudge, sat's dog weight
def lw(v, t=np.float64):
    W = M.W.astype(t); W[2, 1] += t(v); s = W @ M.x.astype(t); return np.log(np.exp(s).sum()) - s[2]
exact = float(g[2, 1]); D = [10.**-k for k in np.arange(1, 13.01, .5)]
N['exact'] = exact
N['error'] = [[d, abs((lw(d) - lw(0.)) / d - exact), abs((lw(d) - lw(-d)) / (2 * d) - exact)] for d in D]
f32 = [[d, abs(float(lw(d, np.float32) - lw(-d, np.float32)) / (2 * d) - exact)] for d in D]; N['float32'] = f32
N['float32_best'] = min(f32, key=lambda r: r[1])
# 9 kinks: what PyTorch returns, and how often a relu input is exactly 0 in the grown model
def slope(f, v):
    t = torch.tensor(v, requires_grad=True); f(t).backward(); return t.grad.tolist()
N['kinks'] = {'relu(0)': slope(torch.relu, 0.), 'abs(0)': slope(torch.abs, 0.), 'max of (1, 1), whole list': slope(torch.max, [1., 1.]), 'max of (1, 1), along a dimension': slope(lambda t: t.max(0).values, [1., 1.]), 'round(1)': slope(torch.round, 1.),
              'sqrt(0)': str(slope(torch.sqrt, 0.)), 'relu nudged at 0': [one(lambda v: max(v, 0), 0, .001), two(lambda v: max(v, 0), 0, .001)]}
C, Y, S = prepare.load()['held']; X = G.E[C[:50000]].reshape(50000, -1); B = X @ G.W1.T
N['relu_inputs'] = {'looked_at': int(B.size), 'exactly_zero': int((B == 0).sum()), 'off': float((B <= 0).mean())}
B32 = X.astype(np.float32) @ G.W1.T.astype(np.float32); N['relu_inputs']['exactly_zero_in_32_bits'] = int((B32 == 0).sum())
gs = G.pytorch_slopes(); N['grown'] = {'loss': float(G.loss()), 'q_top': [[G.VOCAB[i], float(G.predict()[1][i])] for i in np.argsort(-G.predict()[1])[:3]], 'units_on': int((G.predict()[0] > 0).sum()), 'slopes_not_zero': [int((a != 0).sum()) for a in gs], 'weights': [a.size for a in gs]}
# Advanced: other losses, by autograd, against their formulas
def auto(f, *v):
    t = torch.tensor(v, dtype=torch.float64, requires_grad=True); l = f(t if len(v) > 1 else t[0]); l.backward(); return float(l.detach()), t.grad.tolist()
sg = lambda v: 1 / (1 + e(-v)); T = lambda v: torch.tensor(v, dtype=torch.float64)
N['adv'] = {'half_squared': auto(lambda z: .5 * (z - 1)**2, 1.5), 'squared': auto(lambda z: (z - 1)**2, 1.5), 'bce(-6, 1)': auto(lambda z: F.binary_cross_entropy_with_logits(z, T(1.)), -6.), 'bce(2, 1)': auto(lambda z: F.binary_cross_entropy_with_logits(z, T(1.)), 2.),
            'poisson': auto(lambda z: z.exp() - 3 * z + ln(6), ln(2)), 'softmax(2, 1, 0.1), class 1': auto(lambda z: F.cross_entropy(z[None], torch.tensor([0])), 2., 1., .1), 'soft target': auto(lambda z: F.cross_entropy(z[None], T([[.9, .05, .05]])), 2., 1., 0.),
            'squared_on_sigmoid': auto(lambda z: (torch.sigmoid(z) - 1)**2, -6.), 'half_squared_on_sigmoid': auto(lambda z: .5 * (torch.sigmoid(z) - 1)**2, -6.), 'sigmoid(-6)': sg(-6), 'sigmoid(2)': sg(2), 'sigmoid slope at 0, 2': [sg(0) * (1 - sg(0)), sg(2) * (1 - sg(2))],
            'fit': np.linalg.solve([[3., 6.], [6., 14.]], [8., 19.]).tolist(), 'steepest_scores': (-(q - y) / np.linalg.norm(q - y)).tolist(), 'length_scores': float(np.linalg.norm(q - y)), 'raise_sat_score_by_0.1': [L0 - .1 * (1 - q[2]), loss_z(z + np.array([0, 0, .1]))]}
N['adv']['ratio'] = [N['adv']['bce(-6, 1)'][1][0] / N['adv'][k][1][0] for k in ('squared_on_sigmoid', 'half_squared_on_sigmoid')]
json.dump(N, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
open(os.path.join(HERE, 'parts/22_js_dg_data.js'), 'w').write('// written by src/compute.py; do not edit by hand: the error of nudged slopes for sat\'s dog weight, [nudge, one-sided, two-sided]\nwindow.DGD=' + json.dumps({'error': [[float(f'{a:.3e}') for a in r] for r in N['error']]}, separators=(',', ':')) + ';\n')
print(json.dumps(N, indent=0)[:9000])
