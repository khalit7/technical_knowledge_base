"""Every number of lesson 5 that is neither in the world's numbers.json nor printed by build_it.py. Writes out/numbers.json. CPU, float64.
Run: CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python src/compute.py"""
import json, math, os, sys
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import grown
from model import forward, backward, update, losses, softmax, one_hot
WN = json.load(open(os.path.join(HERE, '../../src/world/numbers.json')))['by_hand']
X, Y = np.array([[2., 1.]]), 2
W1, W2 = (np.array(WN[f'two.{k}']['value'], float) for k in ('W1', 'W2'))
out = {}
L = lambda A, B: float(losses(X, [A, B], [Y])[0])
z = np.array([2., 1., 0.]); q = softmax(z[None])[0]; gz = q - one_hot(Y, 3); h = np.array([1., 1., 0.]); on = np.array([1., 1., 0.]); x = X[0]

# the opening: lesson 4's rule used on the first table, and the truth by two-sided nudges
out['wrong_rule_W1'] = np.outer(gz, x).tolist()
def nudged(T, d=1e-5):
    g = np.zeros_like(T)
    for p in np.ndindex(T.shape):
        old = T[p]; T[p] = old + d; u = L(W1, W2); T[p] = old - d; v = L(W1, W2); T[p] = old; g[p] = (u - v) / (2 * d)
    return g
out['nudged_W1'], out['nudged_W2'] = nudged(W1).tolist(), nudged(W2).tolist()
A = W1.copy(); A[0, 0] += .001; out['nudge_first_weight_0_001'] = {'loss': L(A, W2), 'change': L(A, W2) - L(W1, W2), 'slope': (L(A, W2) - L(W1, W2)) / .001}

# the two roads of the first weight
out['road_cat'], out['road_sat'] = gz[0] * 2 * 1 * 2, gz[2] * -1 * 1 * 2
out['road_sum'] = out['road_cat'] + out['road_sat']
out['h1_parts'] = (W2[:, 0] * gz).tolist()

u, v = (float(losses(h[None] + np.array([[d, 0, 0]]), [W2], [Y])[0]) for d in (1e-5, -1e-5)); out['nudged_h1'] = (u - v) / 2e-5

# without relu, unit 3 lets its -1 through
out['scores_without_relu'] = (W2 @ W1 @ x).tolist()

# the cost, in multiply-adds
two = {'forward': 6 + 9, 'backward_weights_only': 9 + 9 + 6, 'backward_with_x': 9 + 9 + 6 + 6, 'nudging_one_sided': 15 * 15}
f = 128 * 128 + 2000 * 128
g = {'forward': f, 'backward': 2 * f, 'both': 3 * f, 'weights': 336384, 'nudging_one_sided': 336384 * f}
g['predictions_ratio'] = g['nudging_one_sided'] / g['both']
out['cost'] = {'two': two, 'grown': g}
n = 128  # the grown model's batch: numbers kept for the backward pass
out['kept'] = {'x': n * 128, 'on': n * 128, 'h': n * 128, 'q': n * 2000, 'total': n * (3 * 128 + 2000), 'weights': 336384}
hh, _ = grown.predict(); out['grown_units_on'] = int((hh > 0).sum())

# the eight bugs, each really run
bug = {}
def train(step, k=5, kill_first=False):
    P = [W1.copy(), W2.copy()]; t = [L(*P)]
    for _ in range(k):
        gr, _ = backward(X, P, one_hot([Y], 3))
        if kill_first: gr[0] = gr[0] * 0
        P = update(P, gr, step); t.append(L(*P))
    return t
bug['1_wrong_sign'], bug['1_right'] = train(-.1), train(.1)
gh = W2.T @ gz; bh = W2 @ gz; bug['2_h'], bug['2_h_right'] = bh.tolist(), gh.tolist(); bug['2_W1'] = np.outer(bh * on, x).tolist()
with np.errstate(all='ignore'):
    e = np.exp(np.array([1000., 999., 0.])); bug['3_softmax'] = [str(v) for v in e / e.sum()]
    # the two-layer model with a second table that gives those scores (plain softmax): loss, slopes, one update, next loss, for each word that may come; and PyTorch
    sm, big, bug['3_came'] = lambda s: np.exp(s) / np.exp(s).sum(), np.array([[1000., 0, 0], [0, 999., 0], [-1., 1., 0]]), []
    for came in range(3):
        a0 = W1 @ x; h0 = a0 * (a0 > 0); z0 = big @ h0; q0 = sm(z0); s0 = q0 - np.eye(3)[came]
        A1, B1 = W1 - .1 * np.outer((big.T @ s0) * (a0 > 0), x), big - .1 * np.outer(s0, h0); a1 = A1 @ x
        tt = torch.tensor(z0, requires_grad=True); lt = -torch.log(tt.exp()[came] / tt.exp().sum()); lt.backward()
        bug['3_came'].append({'scores': z0.tolist(), 'loss': str(-np.log(q0[came])), 'slopes': [str(v) for v in s0], 'nan_weights': int(np.isnan(A1).sum() + np.isnan(B1).sum()), 'next_loss': str(-np.log(sm(B1 @ (a1 * (a1 > 0)))[came])),
            'pytorch_loss': str(lt.item()), 'pytorch_slopes': [str(v) for v in tt.grad.tolist()], 'cross_entropy': F.cross_entropy(torch.tensor(z0), torch.tensor(came)).item()})
t, p = np.array([3, -.5, 2, 7]), np.array([2.5, 0, 2, 8]); mse = lambda v: float(((v - t) ** 2).mean())
bug['8_first_row'], bug['8_squares'], bug['8_sum'] = (p[0] - t).tolist(), ((p[:, None] - t) ** 2).tolist(), float(((p[:, None] - t) ** 2).sum())
bug['5_sat'] = float(softmax(q[None])[0][Y])
bug['4_loss'], bug['4_wrong'], bug['4_right'] = mse(p), (2 * (p - t)).tolist(), (2 * (p - t) / 4).tolist()
tz = torch.tensor(z, requires_grad=True); l = F.cross_entropy(torch.softmax(tz, 0), torch.tensor(Y)); l.backward()
bug['5_loss'], bug['5_grad'], bug['5_floor_3'], bug['5_floor_2000'] = l.item(), tz.grad.tolist(), math.log(1 + 2 / math.e), math.log(1 + 1999 / math.e)
bug['6_detached'] = train(.1, kill_first=True)
w1, w2 = torch.tensor(W1, requires_grad=True), torch.tensor(W2, requires_grad=True)
F.cross_entropy(w2 @ torch.relu(w1 @ torch.tensor(x)).detach(), torch.tensor(Y)).backward(); bug['6_W1_grad_is_none'] = w1.grad is None
w1, w2, s = torch.tensor(W1, requires_grad=True), torch.tensor(W2, requires_grad=True), []
for _ in range(3): F.cross_entropy(w2 @ torch.relu(w1 @ torch.tensor(x)), torch.tensor(Y)).backward(); s.append(w1.grad[0, 0].item())
bug['7_not_cleared'] = s
bug['8_loss'], bug['8_right'], bug['8_perfect'] = float(((p[:, None] - t) ** 2).mean()), mse(p), float(((t[:, None] - t) ** 2).mean())
out['bugs'] = bug

# the engine with "=" in place of "+=", and the engine passing slopes on too early
src = open(os.path.join(HERE, 'build_it.py')).read().split('# --- 3')[0].split('# --- 1')[1]
def engine(old, new):
    import io, contextlib
    assert old in src; ns = {}
    with contextlib.redirect_stdout(io.StringIO()): exec(src.replace(old, new), ns)
    return {k: [[w.slope for w in r] for r in ns[k]] for k in ('W1', 'W2')}
out['engine_right'] = engine('u.slope += v.slope * s', 'u.slope += v.slope * s')
out['engine_overwrites'] = engine('u.slope += v.slope * s', 'u.slope = v.slope * s')
out['engine_wrong_order'] = engine('for v in reversed(order):', 'for v in order:')

body = open(os.path.join(HERE, 'build_it.py')).read().split('# --- 2')[0].split('# --- 1\n')[1]
out['engine_lines'] = sum(1 for l in body.split('\n') if l.strip())

# a text that uses one word twice: does each use's part really add up?
V = grown.VOCAB; H = [V.index(w) for w in ['very', ',', 'very', 'happy']]; came = V.index('.')
gE, _, _ = grown.pytorch_slopes(H, came)
E = grown.E; k = (H[0], int(np.abs(gE[H[0]]).argmax())); old = E[k]; E[k] = old + 1e-5; u = grown.loss(H, came); E[k] = old - 1e-5; d = grown.loss(H, came); E[k] = old
xx = torch.tensor(E[H].reshape(-1), requires_grad=True)
F.cross_entropy(torch.tensor(grown.W2) @ torch.relu(torch.tensor(grown.W1) @ xx), torch.tensor(came)).backward(); parts = xx.grad.reshape(4, 32)[[0, 2], k[1]].tolist()
out['repeated_word'] = {'text': 'very , very happy', 'came': '.', 'place': k, 'first_use': parts[0], 'second_use': parts[1], 'pytorch': float(gE[k]), 'nudged': float((u - d) / 2e-5)}

# roads from one weight of the first table to the loss, in a model of ten tables with 100 units each
out['roads_ten_tables'] = 100 ** 9

# the Advanced table of other boxes, each rule against PyTorch
chk = {}
def grad(f, *v):
    ts = [torch.tensor(a, dtype=torch.float64, requires_grad=True) for a in v]; f(*ts).backward(); return [t.grad.tolist() for t in ts]
c = torch.tensor([.665, .245, -.910], dtype=torch.float64)
chk['minus'] = grad(lambda a, b: a - b, 5., 2.); chk['divide'] = grad(lambda a, b: a / b, 6., 2.)
chk['sum'] = grad(lambda v: 3 * v.sum(), [2., 1., 0.]); chk['mean'] = grad(lambda v: 3 * v.mean(), [2., 1., 0.])
chk['max'] = grad(lambda v: 3 * v.max(), [2., 1., 0.]); chk['max_tie'] = grad(lambda v: 3 * v.max(), [2., 2., 0.]); chk['pick'] = grad(lambda v: 3 * v[1], [2., 1., 0.])
chk['pick_twice'] = grad(lambda v: (v[torch.tensor([1, 1, 0])] * c).sum(), [2., 1., 0.])
chk['repeat'] = grad(lambda b: (b.expand(3) * c).sum(), [4.]); chk['sort'] = grad(lambda v: (v.sort().values * c).sum(), [2., 0., 1.])
chk['reshape'] = grad(lambda v: (v.reshape(3, 1) * c[:, None]).sum(), [2., 1., 0.]); chk['round'] = grad(lambda v: 3 * v.round(), 1.4)
out['boxes'] = chk
json.dump(out, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1); print(json.dumps(out, indent=0).replace('\n', ' '))
