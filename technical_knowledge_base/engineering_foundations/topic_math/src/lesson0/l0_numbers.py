"""Every number of lesson 0 that is not in world/numbers.json, and the figure data of the grown model.
Run (CPU): CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 <python with numpy and scipy> lesson0/l0_numbers.py
Writes lesson0/l0.json and parts/22_js_m0_data.js."""
import json, math, os, sys
import numpy as np
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'world'))
from model import x, W, softmax
world = json.load(open(os.path.join(HERE, '..', 'world', 'numbers.json')))
B, G = world['by_hand'], world['grown']
y = np.array([0., 0., 1.])
loss = lambda W, x=x, w=2: float(-np.log(softmax(W @ x)[w]))
out = {}
q = softmax(W @ x); L0 = loss(W); slopes = np.outer(q - y, x)

# section 2: what one more point is worth, and the naive alternative
out['ratio cat/dog'] = q[0] / q[1]; out['ratio dog/sat'] = q[1] / q[2]
out['e^-1'] = math.exp(-1)
# section 3
out['minus ln of 1, 0.5, 0.1, 0.01'] = [-math.log(v) + 0 for v in (1, .5, .1, .01)]
out['1-q against loss, q = 0.09 and 0.01'] = [[1 - v, -math.log(v)] for v in (.09, .01)]
# section 4: nudge every weight by 0.001, one at a time
h = .001; N = np.zeros((3, 2)); C = np.zeros((3, 2))
for i in range(3):
    for j in range(2):
        P = W.copy(); P[i, j] += h; M = W.copy(); M[i, j] -= h
        N[i, j] = (loss(P) - L0) / h; C[i, j] = (loss(P) - loss(M)) / (2 * h)
out['loss before'] = L0; P = W.copy(); P[2, 1] += h; out['loss, sat dog weight -1.999'] = loss(P); out['its change'] = loss(P) - L0
out['slopes by nudging up'] = N.tolist(); out['slopes by nudging both ways'] = C.tolist(); out['slopes by the shortcut'] = slopes.tolist()
out['largest gap, nudge up'] = float(abs(N - slopes).max())
out['score slopes'] = (q - y).tolist()
z = W @ x; ns = []
for i in range(3):
    zz = z.copy(); zz[i] += h; ns.append((-np.log(softmax(zz)[2]) - L0) / h)
out['score slopes by nudging'] = [float(v) for v in ns]
out['each score raised by 0.001: loss after, change'] = [[L0 + h * float(v), h * float(v)] for v in ns]  # cat, dog, sat
with np.errstate(all='ignore'):  # section 8, part 6: scores (1000, 1, 0) in float32
    big = np.exp(np.array([1000, 1, 0], dtype=np.float32)); pb = big / big.sum(); out['softmax and losses of scores (1000, 1, 0) in float32'] = [[str(v) for v in pb], [str(-np.log(v)) for v in pb]]
# loss against sat's dog weight
def lw(v): P = W.copy(); P[2, 1] = v; return loss(P)
out['loss at sat dog weight -3, -2, -1, 0'] = [lw(v) for v in (-3, -2, -1, 0)]
# section 5: the update
W1 = W - .1 * slopes; z1 = W1 @ x; e1 = np.exp(z1); q1 = softmax(z1)
out['W1'] = W1.tolist(); out['z1'] = z1.tolist(); out['exp z1'] = e1.tolist(); out['sum'] = float(e1.sum()); out['q1'] = q1.tolist(); out['loss1'] = loss(W1)
out['predicted fall, 0.1 x sum of squared slopes'] = .1 * float((slopes ** 2).sum()); out['real fall'] = L0 - loss(W1)
out['each weight alone, fall'] = [[L0 - loss(np.where((np.arange(3)[:, None] == i) & (np.arange(2) == j), W1, W)) for j in range(2)] for i in range(3)]
U, hist, qs = W.copy(), [L0], [q[2]]
for k in range(200):
    U = U - .1 * np.outer(softmax(U @ x) - y, x); hist.append(loss(U)); qs.append(float(softmax(U @ x)[2]))
out['loss after k updates of 0.1'] = {k: hist[k] for k in (0, 1, 2, 3, 4, 5, 10, 20, 50, 100, 200)}
out['q(sat) after k updates'] = {k: float(qs[k]) for k in (0, 1, 2, 3, 4, 5, 10, 20, 100)}
out['one step of size s'] = {s: loss(W - s * slopes) for s in (.1, .3, 1, 2, 5)}
# the same update seen after "dog" alone, x = (0, 1)
d = np.array([0., 1.]); out['after dog: before, after'] = [softmax(W @ d).tolist(), softmax(W1 @ d).tolist()]; out['after dog scores'] = [(W @ d).tolist(), (W1 @ d).tolist()]
# exercise: the true word is dog
yd = np.array([0., 1., 0.]); gd = np.outer(q - yd, x); out['dog true'] = dict(loss=loss(W, w=1), score_slopes=(q - yd).tolist(), slopes=gd.tolist(), loss_after=loss(W - .1 * gd, w=1))
# the same recomputed from the three-decimal numbers a reader sees
r3 = lambda a: np.round(np.asarray(a, float), 3)
R = {}
R['shares'] = (r3(np.exp(z)) / 11.107).tolist()
R['-ln 0.665, 0.245, 0.090'] = [-math.log(v) for v in (.665, .245, .090)]
R['q-y times x'] = (r3(q - y)[:, None] * x).tolist()
R['new W'] = (W - .1 * r3(slopes)).tolist()
R['new z'] = (r3(W1) @ x).tolist(); R['e^'] = np.exp(r3(z1)).tolist(); R['new shares'] = (r3(e1) / round(float(e1.sum()), 3)).tolist(); R['-ln 0.170'] = -math.log(.170); R['nudge'] = (2.406696 - 2.407606) / .001
out['from printed numbers'] = R
# the grown model
out['ln 2000'] = math.log(2000); out['e^-2.950'] = math.exp(-2.950); out['e^-5.404'] = math.exp(-5.404); out['ln 50257'] = math.log(50257)
out['grown mults'] = [128 * 128, 2000 * 128]
# Advanced: is a gain of 0.1 nats seen? sd 0.5, two-sided 5%
pw = lambda n, g=.1, s=.5: float(norm.cdf(g / (s / n ** .5) - 1.959964) + norm.cdf(-g / (s / n ** .5) - 1.959964))
out['power at 100, 196, 197'] = [pw(100), pw(196), pw(197)]; out['95% bar at 100'] = 1.959964 * .5 / 10
out['curvature limit 2/1.855'] = 2 / B['three.curvature_max']['value']
json.dump(out, open(os.path.join(HERE, 'l0.json'), 'w'), indent=1)
pred = G['grown.predictions']['value']
fig = {'little': pred['the little dog']['top'][:6], 'lily': pred['lily was very']['top'][:6], 'losses': [G['grown.held_out_at_start']['value'], G['grown.yardsticks']['value']['single-word frequencies'], G['grown.held_out_loss']['value'][0]], 'repeat': [round(v, 5) for v in hist[:41]]}
open(os.path.join(HERE, '..', 'parts', '22_js_m0_data.js'), 'w').write('// written by src/lesson0/l0_numbers.py from world/numbers.json; do not edit by hand\nwindow.M0D=' + json.dumps(fig, separators=(',', ':')) + ';\n')
print(json.dumps(out, indent=1))
