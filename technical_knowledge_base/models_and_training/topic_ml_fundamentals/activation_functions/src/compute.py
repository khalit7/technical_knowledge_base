"""Every number of this lesson's Reading tab that is not in the world's numbers.json, the printed code's real output (build_it.py, block by block) and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B compute.py      (a few minutes; writes out/numbers.json, out/blocks.json, parts/22_js_nn_data.js)"""
import contextlib, io, json, os, re, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.join(HERE, '../../src/world')]
import numpy as np, torch
from scipy.optimize import differential_evolution
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from torch import nn
from exp_inbox import layers, ms, prob, score, train
from inbox import make_inbox, split_by_customer, with_products
n = {}; relu = lambda v: np.maximum(0, v); sig = lambda v: 1 / (1 + np.exp(-v)); bce = nn.functional.binary_cross_entropy_with_logits
silu = lambda v: v * sig(v)

# ---- section 2: three units and hours waited
u = lambda x: 4 - relu(x) + relu(x - 5) + relu(x - 12)
n['three_units'] = {str(v): float(u(v)) for v in (0, 2, 5, 8, 12, 14, 20)}; n['three_units_no_bend'] = {str(v): 4 - v + (v - 5) + (v - 12) for v in (2, 8, 14)}
# the curve to copy: all 6,000 messages of inbox 0, each with its wait replaced by the same number of hours; the average true probability of "urgent"
b = make_inbox(seed=0); X = b['X']; new = X[:, 3] < 30; H = np.linspace(0, 24, 97)
curve = np.array([sig(np.where(new, -7 + .35 * w + X[:, 2] + .01 * X[:, 4], .5 - .8 * w + .01 * X[:, 4])).mean() for w in H]); assert abs(sig(np.where(new, -7 + .35 * X[:, 1] + X[:, 2] + .01 * X[:, 4], .5 - .8 * X[:, 1] + .01 * X[:, 4])) - b['p']).max() < 1e-6
n['curve'] = [[float(w), float(c)] for w, c in zip(H, curve)]; n['copies'] = {}
def copy(at):     # least squares for the base and the outgoing weights when the units bend at these waits
    A = np.c_[np.ones_like(H), *[relu(H - a) for a in at]]; c = np.linalg.lstsq(A, curve, rcond=None)[0]; return c, A @ c
for k in (1, 2, 3, 4, 8):
    f = lambda a: ((copy([0, *np.sort(a)])[1] - curve) ** 2).mean()
    at = [0.] if k == 1 else [0., *np.sort(differential_evolution(f, [(.2, 23)] * (k - 1), seed=0, tol=1e-9, maxiter=2000, popsize=20).x).tolist()]
    c, g = copy(at); n['copies'][str(k)] = {'bends at': at, 'base, weights': c.tolist(), 'largest gap': float(abs(g - curve).max()), 'values': g.tolist()}

# ---- section 4: the four cases from random starts. The world's recipe (exp_inbox.py, small) with 4,000 starts per width in one batch, and the starts sorted by how many units are on for at least one case
C = torch.tensor([[0, 0], [0, 1], [1, 0], [1, 1.]]); t = torch.tensor([0, 1, 1, 0.]); n['starts'] = {}
K = 4000     # starts per width: with 200 the shares were off by up to 7 points
def runs(w, steps):
    torch.manual_seed(w); W1 = torch.randn(K, w, 2).requires_grad_(); b1 = torch.zeros(K, w, requires_grad=True); W2 = torch.randn(K, w).requires_grad_(); b2 = torch.zeros(K, requires_grad=True)
    hid = lambda: torch.relu(torch.einsum('nwi,ei->new', W1, C) + b1[:, None]); on = (hid() > 0).any(1).sum(1); o = torch.optim.Adam([W1, b1, W2, b2], .03); log = []
    for _ in range(steps):
        z = (hid() * W2[:, None]).sum(-1) + b2[:, None]; L = bce(z, t.expand(K, 4), reduction='none').mean(1); log.append(L.detach().numpy().copy()); o.zero_grad(); L.sum().backward(); o.step()
    return ((z > 0) == (t > 0)).all(1), on, np.array(log), ((z > 0) == (t > 0)).sum(1), (hid() > 0).any(1).sum(1), [v.detach() for v in (W1, b1, W2, b2)], z.detach()
for w in (2, 3, 4, 8):
    ok, on, log, right, end, par, z = runs(w, 1500); long = runs(w, 10000)[0]
    n['starts'][str(w)] = {'solved': float(ok.float().mean()), 'solved after 10,000 steps': float(long.float().mean()), 'by units on at the start [starts, solved]': {str(k): [int((on == k).sum()), int(ok[on == k].sum())] for k in range(w + 1) if (on == k).any()}, 'final losses of the others': {f'{v:.2f}': int(c) for v, c in zip(*np.unique(log[-1][~ok.numpy()].round(2), return_counts=True))}, 'right, of the others': {str(k): int((right[~ok] == k).sum()) for k in range(5)}, 'failed': int((~ok).sum()), 'failed with every unit on somewhere at the start': int((~ok & (on == w)).sum()), 'failed with every unit on somewhere at the end': int((~ok & (end == w)).sum()), 'final losses of those': {f'{v:.2f}': int(c) for v, c in zip(*np.unique(log[-1][(~ok & (end == w)).numpy()].round(2), return_counts=True))}}
    if w in (2, 8): n['starts'][str(w)]['curves'] = log[::15, :12].T.round(3).tolist()

# ---- sections 3, 4 and 6: the inbox. The recipe of the world's width_and_bends table, same four seeds; the line and "always the share" on the same messages, SiLU, and deeper networks
R, G = {}, {}
for s in range(4):
    b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); Z = StandardScaler().fit(X[tr]).transform(X); add = lambda k, q: R.setdefault(k, []).append(score(y[te], q))
    add('line', LogisticRegression(alpha=1e-4, max_iter=3000).fit(Z[tr], y[tr]).predict_proba(Z[te])[:, 1]); add('always the share', np.full(len(te), y[tr].mean()))
    XP = with_products(X); ZP = StandardScaler().fit(XP[tr]).transform(XP); add('line, made-up clues', LogisticRegression(alpha=1e-4, max_iter=3000).fit(ZP[tr], y[tr]).predict_proba(ZP[te])[:, 1]); add('best possible', b['p'][te])
    torch.manual_seed(s); Z7 = np.c_[Z, ZP[:, 6]]; m = layers([7, 32, 32, 1], nn.ReLU); train(m, Z7[tr], y[tr], 20, lr=1e-2); add('two layers, ReLU, told who is new', prob(m, Z7[te]))   # with_products adds new, new x hours, new x marks after the six clues
    for k, d, a in [('two layers, no bend', 2, nn.Identity), ('two layers, ReLU', 2, nn.ReLU), ('two layers, SiLU', 2, nn.SiLU)] + [(f'{e} layers, {k}', e, a) for e in (8,) for k, a in (('sigmoid', nn.Sigmoid), ('tanh', nn.Tanh), ('ReLU', nn.ReLU))]:
        torch.manual_seed(s); m = layers([6] + [32] * d + [1], a)
        if d == 8:
            bce(m(torch.tensor(Z[tr][:64], dtype=torch.float32))[:, 0], torch.tensor(y[tr][:64], dtype=torch.float32)).backward(); T = [l.weight.grad.abs().mean().item() for l in m if isinstance(l, nn.Linear)]; m.zero_grad(); G.setdefault(k, []).append([T[0], T[-2], T[-1]])
        train(m, Z[tr], y[tr], 20, lr=1e-2); add(k, prob(m, Z[te])); d == 8 and R.setdefault(k + ', training messages', []).append(score(y[tr], prob(m, Z[tr])))
        if k == 'two layers, no bend':
            A, B, D = [l for l in m if isinstance(l, nn.Linear)]; w = (D.weight @ B.weight @ A.weight)[0]; c = (D.weight @ (B.weight @ A.bias + B.bias) + D.bias)[0]; q = torch.tensor(Z[te], dtype=torch.float32); n.setdefault('no_bend_is_a_line', []).append(float((m(q)[:, 0] - q @ w - c).abs().max().detach()))
n['inbox'] = {k: ms(v) for k, v in R.items()}; n['inbox, seed by seed'] = {k: [list(map(float, x)) for x in v] for k, v in R.items() if k.startswith('8')}; n['first_gradients'] = {k: {'seeds': v, 'last hidden over first, median': float(np.median([r[1] / r[0] for r in v]))} for k, v in G.items()}
n['weights'] = {'line': 7, 'two layers of 32': 6 * 32 + 32 + 32 * 32 + 32 + 32 + 1}

# ---- section 5: the tent, once, twice, three times
tent = lambda v: 2 * relu(v) - 4 * relu(v - .5); g = np.linspace(0, 1, 9); n['tent'] = {'x': g.tolist(), '1': tent(g).tolist(), '2': tent(tent(g)).tolist(), '3': tent(tent(tent(g))).tolist()}
fine = np.linspace(0, 1, 2 ** 14 + 1)
for k in (1, 2, 3, 10):
    v = fine
    for _ in range(k): v = tent(v)
    n['tent'][f'pieces after {k}'] = int((np.abs(np.diff(np.sign(np.diff(v)))) > 0).sum() + 1)

# ---- section 6: one unit per layer, weight 1, base 0, input 2
rows, v, p = [], 2., 1.
for k in range(4): o = sig(v); p *= o * (1 - o); rows.append([v, o, o * (1 - o), p]); v = o
n['chain'] = rows; chain = lambda v: sig(sig(sig(sig(v)))); n['chain_nudge'] = float((chain(2.001) - chain(1.999)) / .002); n['sigmoid at 2'] = [float(sig(2.)), float(sig(2.001)), float(sig(2.001) - sig(2.))]; n['tanh'] = {str(v): [float(np.tanh(v)), 1 - float(np.tanh(v)) ** 2] for v in (0, 1, 2, 3)}

# ---- section 7: one unit, two messages, one step
x, a, w0, b0 = np.array([1., 3]), np.array([2., 1]), .5, .5; on = (w0 * x + b0 > 0); gw, gb = float((a * on * x).mean()), float((a * on).mean()); n['one_step'] = {'slopes': [gw, gb], **{str(e): {'w, b': [w0 - e * gw, b0 - e * gb], 'sums': ((w0 - e * gw) * x + b0 - e * gb).tolist()} for e in (.1, 1.)}}
gelu = lambda v: float(torch.nn.functional.gelu(torch.tensor(float(v), dtype=torch.float64))); n['smooth'] = {str(v): [float(relu(v)), float(silu(np.float64(v))), gelu(v)] for v in (-4, -3, -1, 0, 1, 3, 4)}

# ---- section 8: one gated unit, the four cases
r, l = np.array([0, 0, 1, 1.]), np.array([0, 1, 0, 1.]); gate, val = 1 - 2 * r, 2 * l - 1; n['gated_unit'] = {'gate sum': gate.tolist(), 'silu': silu(gate).tolist(), 'value': val.tolist(), 'product': (silu(gate) * val).tolist()}; n['sigmoid_at_1'] = float(sig(1.))
n['versions'] = {'torch': torch.__version__, 'numpy': np.__version__}

blocks, space = {}, {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
n['stuck starts of build_it'] = {}      # what the first two stuck networks of the printed program say in the four cases, and what each unit gives there
for s in (0, 1): m, L = space['learn'](2, s); n['stuck starts of build_it'][str(s)] = {'loss': L, 'probabilities': torch.sigmoid(m(C))[:, 0].tolist(), 'units': m[1](m[0](C)).tolist(), 'weights': [m[0].weight.tolist(), m[0].bias.tolist(), m[2].weight.tolist(), m[2].bias.tolist()]}
torch.manual_seed(0); n['first_draws'] = {}
for s in range(5): torch.manual_seed(s); m = nn.Sequential(nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 1)); [nn.init.normal_(k.weight) for k in (m[0], m[2])]; n['first_draws'][str(s)] = [m[0].weight.tolist(), m[2].weight.tolist()]
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
q = lambda v, d=4: [q(a, d) for a in v] if isinstance(v, (list, np.ndarray)) else round(float(v), d)
fig = {'H': q(H), 'curve': q(curve), 'copies': {k: {'at': q(v['bends at'], 2), 'c': q(v['base, weights'], 5), 'gap': q(v['largest gap'])} for k, v in n['copies'].items()}, 'runs2': n['starts']['2']['curves'], 'runs8': n['starts']['8']['curves']}
open(os.path.join(HERE, 'parts/22_js_nn_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. The curve of section 2 with its copies; loss curves of 12 starts with 2 and with 8 units.\nwindow.NND=' + json.dumps(fig, separators=(',', ':')) + ';\n')
if __name__ == '__main__':
    print(json.dumps({k: v for k, v in n.items() if k not in ('curve',)}, default=str)[:9000]); [print(k + ':\n' + c['out']) for k, c in blocks.items()]
