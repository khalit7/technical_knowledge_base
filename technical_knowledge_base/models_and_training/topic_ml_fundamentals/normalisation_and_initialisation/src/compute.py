"""Lesson 8: everything the Reading tab measures. Writes out/<name>.json, one file per experiment, and with 'page' the numbers the figures draw (parts/22_js_in_data.js).
   CUDA_VISIBLE_DEVICES="" ~/kb_data/mlf/venv/bin/python -B compute.py sizes sums firststep tanh8 grid deep60 control adam looks failures bends two ties depths smaller sixty again pattern company safety draws lists safety64 alike recover norms late centred divisor course late2 balance divisor2 blocks page      (four processes of one thread each; about 45 minutes)
The networks: 20 hidden layers of 64 units on the six standardised clues of the simulated inbox (../../src/world/inbox.py), 6 passes over the training messages in batches of 64, no weight decay, no schedule.
'plain steps' is torch.optim.SGD without momentum, step size 0.03 (or 0.01); 'adam' is AdamW with step size 0.001 and no decay (the world's recipe).
A run is one random start on one inbox: 8 starts on each of the inboxes 0 to 3, so 32 runs a cell. The same start number gives the same batches to every network."""
import json, os, sys, time
from multiprocessing import Pool
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import numpy as np, torch
from sklearn.preprocessing import StandardScaler
from torch import nn
from exp_inbox import layers, prob, score, train
from inbox import make_inbox, split_by_customer
W = 64; bce = nn.functional.binary_cross_entropy_with_logits; HE = (2 / W) ** .5
SD = {'0.01': lambda n: .01, 'Xavier': lambda n: n ** -.5, 'He': lambda n: (2 / n) ** .5, '1': lambda n: 1.}


def data(s):
    b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); return StandardScaler().fit(X[tr]).transform(X).astype(np.float32), y, tr, te


def start(m, k):                                             # 'default' leaves PyTorch's own start; the others: normal weights with that sd, bases 0
    for l in m.modules() if k != 'default' else []:
        if isinstance(l, nn.Linear): nn.init.normal_(l.weight, 0, SD[k](l.weight.shape[1])); nn.init.zeros_(l.bias)
    return m


class Block(nn.Module):                                      # x + f(x), f = two layers, with or without a LayerNorm in front
    def __init__(self, norm): super().__init__(); self.norm = nn.LayerNorm(W) if norm else nn.Identity(); self.a, self.b = nn.Linear(W, W), nn.Linear(W, W)
    def forward(self, x): return x + self.b(torch.relu(self.a(self.norm(x))))


class Centred(nn.LayerNorm):                                # a LayerNorm that first takes off, for each unit, the average over the messages (of the batch; of the whole set when judged)
    def forward(self, x): return super().forward(x - x.mean(0))


class Shared(nn.LayerNorm):                                 # a LayerNorm with one divisor for all messages; centre=True also takes off each unit's average over the messages
    def __init__(self, n, centre=False): super().__init__(n); self.centre = centre
    def forward(self, x): x = x - x.mean(0) if self.centre else x; x = x - x.mean(1, keepdim=True); return x / (x.pow(2).mean() + self.eps).sqrt() * self.weight + self.bias


class BatchThenMessage(nn.BatchNorm1d):                     # a BatchNorm, and then every message divided by its own size
    def forward(self, x): x = super().forward(x); return x / (x.pow(2).mean(1, keepdim=True) + 1e-5).sqrt()


def net(kind, H=20):
    if kind.startswith('shortcut'): n = 'LayerNorm' in kind; return nn.Sequential(nn.Linear(6, W), *[Block(n) for _ in range(H // 2)], nn.LayerNorm(W) if n else nn.Identity(), nn.Linear(W, 1))
    m = []
    for a in [6] + [W] * (H - 1): m += [nn.Linear(a, W)] + {'plain': [], 'LayerNorm': [nn.LayerNorm(W)], 'centred LayerNorm': [Centred(W)], 'shared divisor': [Shared(W)], 'centred, shared divisor': [Shared(W, True)], 'BatchNorm, then a divisor per message': [BatchThenMessage(W)], 'BatchNorm': [nn.BatchNorm1d(W)]}[kind] + [nn.ReLU()]
    return nn.Sequential(*m, nn.Linear(W, 1))


tables = lambda m: [l for l in m.modules() if isinstance(l, nn.Linear)]
rms = lambda t: t.double().pow(2).mean().sqrt().item()       # the 'size': root of the average square, in float64 so that tiny numbers do not vanish when squared
gmean = lambda v: np.exp(np.mean(np.log(np.array(v)), 0)).tolist()


def one(job):
    kind, st, H, opt, s, r, over = job; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = start(net(kind, H), st); over = over or {}
    if 'last' in over: nn.init.normal_(tables(m)[-1].weight, 0, HE)
    def make(m):
        lr = 1e-3 if opt == 'adam' else float(opt); hid = [p for l in tables(m)[:-1] for p in (l.weight, l.bias)]; ids = {id(p) for p in hid}
        if 'eps' in over: return torch.optim.AdamW(m.parameters(), 1e-3, eps=over['eps'], weight_decay=0.)
        if opt == 'adam' and 'hidden' not in over: return torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.)
        return (torch.optim.AdamW if opt == 'adam' else torch.optim.SGD)([{'params': hid, 'lr': lr * over.get('hidden', 1.)}, {'params': [p for p in m.parameters() if id(p) not in ids], 'lr': lr}], weight_decay=0.)
    train(m, Z[tr], y[tr], over.get('passes', 6), warm=False, opt=make); q = [prob(m, Z[i]) for i in (te, tr)]; ok = all(np.isfinite(v).all() for v in q); share = np.full(len(te), y[tr].mean())
    return job[:6], [*score(y[te], q[0]), score(y[tr], q[1])[1], score(y[te], share)[1], score(y[te], share)[0]] if ok else [None] * 3 + [score(y[te], share)[1], score(y[te], share)[0]]


def runs(cells, H, opt, over=None, starts=range(8)):                          # cells: (network, start)
    J = [(k, st, H, opt, s, r, over) for k, st in cells for s in range(4) for r in starts]
    with Pool(4) as p: R = p.map(one, J, chunksize=2)
    out = {}
    for (k, st, *_, s, r), v in R: out.setdefault(f'{k}, {st}', []).append([s, r] + v)
    return out


def summary(v):
    """Held-out. 'learned': the run ended with a held-out loss at least 0.03 below that of 'always the share of urgent messages' on the same inbox."""
    a = [x for x in v if x[2] is not None]; g = lambda j: float(np.mean([x[j] for x in a])) if a else None
    return {'runs': len(v), 'overflowed': len(v) - len(a), 'learned': sum(x[5] - x[3] >= .03 for x in a), 'right': g(2), 'loss': g(3), 'training loss': g(4), 'loss, sd between runs': float(np.std([x[3] for x in a], ddof=1)) if len(a) > 1 else None, 'loss, median': float(np.median([x[3] for x in a])) if a else None,
            'always the share: loss, right': [float(np.mean([x[5] for x in v])), float(np.mean([x[6] for x in v]))], 'inbox 0 only: right, loss, sd': [float(np.mean([x[2] for x in a if x[0] == 0])), float(np.mean([x[3] for x in a if x[0] == 0])), float(np.std([x[3] for x in a if x[0] == 0], ddof=1))] if sum(x[0] == 0 for x in a) > 1 else None}


KINDS = ['plain', 'LayerNorm', 'BatchNorm', 'shortcut', 'shortcut + LayerNorm']; CELLS = [(k, s) for k in KINDS for s in ('0.01', 'default', 'He')] + [('plain', 'Xavier'), ('plain', '1')]
pack = lambda R: {'cells': {k: summary(v) for k, v in R.items()}, 'runs: inbox, start, right, loss, training loss, share loss, share right': R}
def grid(): return {'plain steps 0.03': pack(runs(CELLS, 20, '0.03')), 'plain steps 0.01': pack(runs(CELLS, 20, '0.01'))}
def adam(): return {'20 layers': pack(runs(CELLS, 20, 'adam')), '60 layers': pack(runs([(k, s) for k in KINDS for s in ('default', 'He')], 60, 'adam'))}
def deep60(): return {'plain steps 0.03': pack(runs([(k, s) for k in KINDS for s in ('default', 'He')], 60, '0.03'))}


def control():
    """Why LayerNorm does not rescue the start 0.01: the same two networks with the steps of the hidden tables divided or multiplied by (He sd / 0.01)^2 = 312.5. The last table starts from He in all four."""
    f = (HE / .01) ** 2; return {'factor': f, **{n: pack(runs([('LayerNorm', st)], 20, '0.03', {'last': 1, 'hidden': h})) for n, st, h in (('0.01', '0.01', 1.), ('0.01, hidden steps divided', '0.01', 1 / f), ('He', 'He', 1.), ('He, hidden steps multiplied', 'He', f))}}


def firststep():
    """The first plain steps of the LayerNorm network: how much layer 10's weights change, and how different 512 messages still are at layer 20. Eight starts on inbox 0, medians."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); out = {}
    for st in ('0.01', 'He'):
        R = []
        for r in range(8):
            torch.manual_seed(100 * r); m = start(net('LayerNorm'), st); nn.init.normal_(tables(m)[-1].weight, 0, HE); L = tables(m)[9]; w0 = L.weight.detach().clone(); o = torch.optim.SGD(m.parameters(), .03); row = []; n = 0
            def look():
                with torch.no_grad():
                    h = X[:512]
                    for l in m[:-1]: h = l(h)
                row.append([rms(L.weight - w0) / rms(w0), rms(h - h.mean(0)), rms(h)])
            look()
            while n < 50:
                for i in torch.randperm(len(X)).split(64):
                    o.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); o.step(); n += 1
                    if n in (1, 10, 50): look()
                    if n == 50: break
            R.append(row)
        out[st] = {'steps': [0, 1, 10, 50], 'columns': ['change of the weights of layer 10, relative', 'spread over messages at layer 20', 'size at layer 20'], 'median': np.median(R, 0).tolist(), 'smallest': np.min(R, 0).tolist(), 'largest': np.max(R, 0).tolist()}
    return out


def sizes():
    """Before training: size of the numbers after each layer, their spread over messages, and the size of the slopes of each table. 512 messages of inbox 0, 8 starts, geometric mean, float64."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); x, t = torch.tensor(Z[tr][:512], dtype=torch.float64), torch.tensor(y[tr][:512], dtype=torch.float64); out = {'size of the clues': rms(x)}
    for k, st in [('plain', s) for s in ('0.01', 'default', 'Xavier', 'He', '1')] + [('LayerNorm', s) for s in ('0.01', 'He')] + [(n, s) for n in ('shortcut', 'shortcut + LayerNorm') for s in ('0.01', 'default', 'He')]:
        A, S, G, B, O = [], [], [], [], []
        for r in range(8):
            torch.manual_seed(r); m = start(net(k), st).double(); h = x; a = []; sp = []; b = []
            for l in m[:-1]:
                h = l(h)
                if isinstance(l, (nn.ReLU, Block)): a.append(rms(h)); sp.append(rms(h - h.mean(0)))
            z = m[-1](h)[:, 0]; loss = bce(z, t); loss.backward(); A.append(a); S.append(sp); G.append([rms(l.weight.grad) for l in tables(m)]); B.append(abs(m[-1].bias.grad.item())); O.append([rms(z), loss.item()])
        out[f'{k}, {st}'] = {'size after each layer (or block)': gmean(A), 'last size, smallest and largest start': [min(a[-1] for a in A), max(a[-1] for a in A)], 'spread over messages': gmean(S), 'slopes of each table': gmean(G), 'slope of the last base': gmean(B), 'score size, first loss (median)': np.median(O, 0).tolist()}
    # how far six passes of plain steps move the plain network that started at 0.01, and what it answers
    out['plain, 0.01, after training'] = []
    for r in range(3):
        torch.manual_seed(100 * r); m = start(net('plain'), '0.01'); w0 = [l.weight.detach().clone() for l in tables(m)]; train(m, Z[tr], y[tr], 6, warm=False, opt=lambda m: torch.optim.SGD(m.parameters(), .03)); q = prob(m, Z[te])
        out['plain, 0.01, after training'].append({'largest change of any weight': max((l.weight - w).abs().max().item() for l, w in zip(tables(m), w0)), 'last base': m[-1].bias.item(), 'largest other base': max(l.bias.abs().max().item() for l in tables(m)[:-1]), 'lowest and highest probability it gives': [float(q.min()), float(q.max())], 'share of urgent in training': float(y[tr].mean())})
    return out


def sums():
    """Section 2: 100,000 sums of n products weight x input, weights normal with sd 0.5, every input 1 or -1 (size 1): size of the sums against 0.5 x root n. And one sum of 64 before and after ReLU (weights sd 1/8)."""
    g = np.random.default_rng(0); N = [1, 2, 4, 9, 16, 25, 36, 49, 64]; X = np.sign(g.normal(size=64)); out = {'n': N, 'size': [float(np.sqrt(((g.normal(0, .5, (100000, n)) @ X[:n]) ** 2).mean())) for n in N], 'by the rule': [.5 * n ** .5 for n in N]}
    z = g.normal(0, 1 / 8, (100000, 64)) @ X; h = np.maximum(z, 0); e = np.linspace(-3, 3, 25); out |= {'edges': e.tolist(), 'before': (np.histogram(z, e)[0] / len(z)).tolist(), 'average square before, after ReLU': [float((z ** 2).mean()), float((h ** 2).mean())], 'share below 0': float((z < 0).mean())}
    return out


def tanh_job(a):
    k, st, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = layers([6] + [32] * 8 + [1], {'tanh': nn.Tanh, 'ReLU': nn.ReLU}[k])
    for l in m if st != 'default' else []:
        if isinstance(l, nn.Linear): (nn.init.xavier_uniform_ if st == 'Xavier' else nn.init.kaiming_normal_)(l.weight); nn.init.zeros_(l.bias)
    h = torch.tensor(Z[tr][:512]); sp = []; hs = []
    with torch.no_grad():
        for l in m[:-1]:
            h = l(h)
            if not isinstance(l, nn.Linear): sp.append(rms(h - h.mean(0)))
    train(m, Z[tr], y[tr], 20, lr=1e-2); h = torch.tensor(Z[tr][:512])
    with torch.no_grad():
        for l in m[:-1]:
            h = l(h)
            if not isinstance(l, nn.Linear): hs.append(rms(h - h.mean(0)))
    return a, score(y[te], prob(m, Z[te])) + score(y[tr], prob(m, Z[tr])), sp, hs


def tanh8():
    """Lesson 7's eight layers of 32 with its recipe (Adam, step size up to 0.01, 20 passes): 8 starts on each of 4 inboxes."""
    J = [(k, st, s, r) for k, st in (('tanh', 'default'), ('tanh', 'Xavier'), ('ReLU', 'default'), ('ReLU', 'He')) for s in range(4) for r in range(8)]
    with Pool(4) as p: R = p.map(tanh_job, J, chunksize=2)
    out = {}
    for n in dict.fromkeys((a[0], a[1]) for a in J):
        v = [x for x in R if x[0][:2] == n]; out[f'{n[0]}, {n[1]}'] = {'right, loss, training right, training loss': np.mean([x[1] for x in v], 0).tolist(), 'loss of each run': [x[1][1] for x in v], 'spread over messages by layer, before training': gmean([x[2] for x in v]), 'after training': np.median([x[3] for x in v], 0).tolist()}
    a, b = (np.array(out[f'tanh, {s}']['loss of each run']) for s in ('default', 'Xavier')); out['Xavier better than default, same inbox and start number'] = int((b < a).sum()); return out


# ---- round 1 (2026-12-22) ----
def sixty(): return {'60 layers, 0.01': pack(runs([(k, '0.01') for k in KINDS], 60, 'adam'))}


def smaller():
    """Condition (c), a step small next to the weights: Adam at 0.001, the steps of the hidden tables made smaller. sqrt(6) = 2.45 is how many times He's weights are larger than PyTorch's."""
    q = 6 ** -.5; j = [('LayerNorm', 'default', 20, q), ('BatchNorm', 'default', 20, q), ('LayerNorm', 'He', 60, .1), ('LayerNorm', 'He', 60, .01), ('BatchNorm', 'He', 60, .1), ('BatchNorm', 'He', 60, .01)]
    out = {f'{k}, {s}, {H} layers, hidden steps x {h:.3g}': pack(runs([(k, s)], H, 'adam', {'hidden': h})) for k, s, H, h in j}
    out['LayerNorm, 0.01, 20 layers, hidden steps x 0.0566, last table He'] = pack(runs([('LayerNorm', '0.01')], 20, 'adam', {'hidden': .01 / HE, 'last': 1})); return out


def depths():
    """Plain ReLU networks of 64: from what depth does the start matter, with plain steps and with Adam?"""
    return {f'{H} layers, {o}': pack(runs([('plain', 'default'), ('plain', 'He')], H, o)) for H in (2, 5, 10, 30, 40) for o in ('0.03', 'adam')}


def ties():
    """Shortcut with and without LayerNorm from PyTorch's start: 24 starts instead of 8 on each inbox."""
    J = [(k, 'default', 20, 'adam', s, r, None) for k in ('shortcut', 'shortcut + LayerNorm') for s in range(4) for r in range(24)]
    with Pool(4) as p: R = dict((j, v[1]) for j, v in p.map(one, J, chunksize=2))
    d = np.array([R[('shortcut + LayerNorm', 'default', 20, 'adam', s, r)] - R[('shortcut', 'default', 20, 'adam', s, r)] for s in range(4) for r in range(24)]); return {'pairs': len(d), 'the norm better': int((d < 0).sum()), 'norm minus none, mean': float(d.mean())}


def two_job(a):
    k, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r)
    m = net('shortcut + LayerNorm') if k.startswith('20') else layers([6] + [int(k.split()[0].split('x')[1])] * 2 + [1]); d = dict(warm=False, opt=lambda m: torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.)) if 'table' in k else dict(lr=1e-2)
    train(m, Z[tr], y[tr], 6 if 'table' in k else 20, **d); return k, score(y[te], prob(m, Z[te]))[1]


def two():
    """Two layers against twenty, each pair with one recipe: the table's (6 passes, Adam 0.001) and lesson 7's (20 passes, step size up to 0.01)."""
    J = [(k, s, r) for k in ('2x32 table', '2x64 table', '2x32 lesson 7', '2x64 lesson 7', '20 shortcut + LayerNorm lesson 7') for s in range(4) for r in range(8)]
    with Pool(4) as p: R = p.map(two_job, J, chunksize=2)
    return {k: float(np.mean([v for q, v in R if q == k])) for k in dict.fromkeys(q for q, _ in R)}


def bend_job(a):
    k, st, o, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = layers([6] + [32] * 8 + [1], {'tanh': nn.Tanh, 'ReLU': nn.ReLU, 'sigmoid': nn.Sigmoid}[k])
    for l in m if st == 'Xavier' else []:
        if isinstance(l, nn.Linear): nn.init.xavier_uniform_(l.weight); nn.init.zeros_(l.bias)
    train(m, Z[tr], y[tr], 20, **(dict(lr=1e-2) if o == 'adam' else dict(lr=float(o), opt=lambda m: torch.optim.SGD(m.parameters(), float(o), momentum=.9)))); return a[:3], score(y[te], prob(m, Z[te]))[1]


def bends():
    """Lesson 7's eight layers of 32: what a larger start (Xavier) gives each bend, and ReLU with plain momentum instead of Adam. 32 runs a cell."""
    J = [(k, st, o, s, r) for k, o in (('sigmoid', 'adam'), ('ReLU', 'adam'), ('ReLU', '0.1'), ('ReLU', '0.03')) for st in ('default', 'Xavier') for s in range(4) for r in range(8)]
    with Pool(4) as p: R = p.map(bend_job, J, chunksize=2)
    return {', '.join(c): float(np.mean([v for q, v in R if q == c])) for c in dict.fromkeys(q for q, _ in R)}


def fail_job(a):
    s, r, passes = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = start(net('plain'), 'He'); x = torch.tensor(Z[tr][:512])
    def look():
        with torch.no_grad(): h = m[:-1](x); return [rms(h), rms(h - h.mean(0)), float((h == 0).all(0).double().mean())]
    b = look(); train(m, Z[tr], y[tr], passes, warm=False, opt=lambda m: torch.optim.SGD(m.parameters(), .03)); q = prob(m, Z[te]); return a, b, look(), score(y[te], q)[1], score(y[te], np.full(len(te), y[tr].mean()))[1], float(np.ptp(q))


def failures():
    """The He runs of section 3 (plain steps): size, difference between messages and share of silent units at layer 20, before and after; and the same runs with 18 passes instead of 6."""
    with Pool(4) as p: R = p.map(fail_job, [(s, r, n) for n in (6, 18) for s in range(4) for r in range(8)])
    return {'columns': '(inbox, start, passes), before [size, difference, silent units], after, loss, share loss, range of probabilities', 'runs': R}


def looks():
    """Before training and in the first steps, 512 messages of inbox 0, 8 starts."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); x = X[:512]; out = {}
    def spread(m):
        h = x; v = []
        with torch.no_grad():
            for l in m[:-1]:
                h = l(h)
                if isinstance(l, (nn.ReLU, nn.Tanh, Block)): v.append([rms(h), rms(h - h.mean(0))])
        return np.array(v)
    # tanh, 64 units, normal Xavier start: size and difference after layers 1, 4, 8, 20
    R = []
    for r in range(8): torch.manual_seed(r); m = start(layers([6] + [64] * 20 + [1], nn.Tanh), 'Xavier'); R.append(spread(m))
    out['tanh 64, Xavier: size, difference by layer'] = np.exp(np.mean(np.log(R), 0)).tolist()
    # 60 layers: size and difference at layer 60; slope over weight by table (batch mode)
    for k in ('plain', 'LayerNorm', 'BatchNorm'):
        S, G = [], []
        for r in range(8):
            torch.manual_seed(r); m = start(net(k, 60), 'He'); S.append(spread(m)[[0, 19, 59]]); m.zero_grad(); bce(m(x)[:, 0], Y[:512]).backward(); G.append([rms(l.weight.grad) / rms(l.weight) for l in tables(m)])
        out[f'60 layers, {k}, He'] = {'size, difference at layers 1, 20, 60': gmean(S), 'slope over weight by table': gmean(G), 'slope over weight, layer 2, each start': [g[1] for g in G], 'last': [g[-1] for g in G]}
    # the first steps: relative change of layer 10's weights, difference at layer 20, share of layer 10's average square in one pattern (its largest singular direction)
    for o in ('plain', 'adam'):
        for st in ('0.01', 'default', 'He'):
            R = []
            for r in range(8):
                torch.manual_seed(100 * r); m = start(net('LayerNorm'), st)
                if o == 'plain': nn.init.normal_(tables(m)[-1].weight, 0, HE)
                L = tables(m)[9]; w0 = L.weight.detach().clone(); opt = torch.optim.SGD(m.parameters(), .03) if o == 'plain' else torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.); row = []; n = 0
                def look(): q = torch.linalg.svdvals(L.weight.detach().double()); d = torch.linalg.svdvals((L.weight - w0).detach().double()); v = spread(m); row.append([rms(L.weight - w0) / rms(w0), v[19, 1], float(q[0] ** 2 / (q ** 2).sum()), float(d[0] ** 2 / max((d ** 2).sum(), 1e-300)), v[9, 1]])
                look()
                for i in torch.randperm(len(X)).split(64):
                    opt.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); opt.step(); n += 1
                    if n in (1, 10, 50): look()
                    if n == 50: break
                R.append(row)
            out[f'first steps, {o}, {st}'] = {'steps': [0, 1, 10, 50], 'columns': ['change of layer 10, relative', 'difference at layer 20', 'one pattern, share of layer 10', 'one pattern, share of the change', 'difference at layer 10'], 'median': np.median(R, 0).tolist()}
    # the loss of the shortcut network from He at 60 layers, from the scores (the world's log_loss cuts probabilities at 1e-12)
    v = []
    for s in range(4):
        Z, y, tr, te = data(s)
        for r in range(2):
            torch.manual_seed(s + 100 * r); m = start(net('shortcut', 60), 'He'); train(m, Z[tr], y[tr], 6, warm=False, opt=lambda m: torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.)); m.eval()
            with torch.no_grad(): v.append(bce(m(torch.tensor(Z[te]))[:, 0], torch.tensor(y[te], dtype=torch.float32)).item())
    out['shortcut, He, 60 layers: loss from the scores, 8 runs'] = v; return out


# ---- round 2 (2026-12-22) ----
def again():
    """How firm are the counts of 'smaller steps' (each cell again with 8 fresh starts), LayerNorm from the other starts at 60 layers, and is the default start with plain steps impossible or only slow (5 layers)?"""
    q = 6 ** -.5; f = .01 / HE; out = {}
    for s, H, h, st in [('He', 60, .1, range(8, 16)), ('He', 60, .1, range(16, 24)), ('He', 60, .01, range(8, 16)), ('He', 60, .01, range(16, 24)), ('default', 20, q, range(8, 16)), ('default', 60, q, range(8)), ('default', 60, .1 * q, range(8)), ('default', 60, .01 * q, range(8)), ('0.01', 60, .1 * f, range(8)), ('0.01', 60, .01 * f, range(8))]:
        out[f'LayerNorm, {s}, {H} layers, Adam, hidden steps x {h:.3g}, starts {st.start} to {st.stop - 1}'] = pack(runs([('LayerNorm', s)], H, 'adam', {'hidden': h}, st))
    for o, n in (('0.03', 40), ('0.3', 6)): out[f'plain, 5 layers, step {o}, {n} passes'] = pack(runs([('plain', 'default')], 5, o, {'passes': n}))
    return out


def safety():
    """Why does Adam's help for PyTorch's start end between 20 and 30 plain ReLU layers? Adam divides by (usual size of the slope + 1e-8). The slopes of the hidden tables at the first batch, and the same runs with 1e-20 instead."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); X, Y = torch.tensor(Z[tr][:512], dtype=torch.float64), torch.tensor(y[tr][:512], dtype=torch.float64); out = {'slopes of the hidden tables, geometric mean': {}}
    for H in (10, 20, 30, 40):
        v = []
        for r in range(8): torch.manual_seed(r); m = net('plain', H).double(); bce(m(X)[:, 0], Y).backward(); v.append(gmean([[rms(l.weight.grad)] for l in tables(m)[:-1]])[0])
        out['slopes of the hidden tables, geometric mean'][str(H)] = float(np.exp(np.mean(np.log(v))))
    for H in (20, 30, 40, 60): out[f'{H} layers, safety number 1e-20'] = pack(runs([('plain', 'default')], H, 'adam', {'eps': 1e-20}))
    return out


def pattern():
    """Is the one pattern the cause? One plain step of the 20-layer LayerNorm network. Then keep of every hidden table's change (bases left alone): all of it; only its largest pattern (singular direction); all but that pattern; a random change of the same size. Difference between 512 messages at layer 20, 8 starts on each of inboxes 0 and 1, medians."""
    torch.set_num_threads(4); out = {}
    for st in ('0.01', 'He'):
        R, S, Q = [], [], []
        for s in (0, 1):
            Z, y, tr, te = data(s); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32)
            for r in range(8):
                torch.manual_seed(100 * r); m = start(net('LayerNorm'), st); nn.init.normal_(tables(m)[-1].weight, 0, HE); T = tables(m)[:-1]; w0 = [l.weight.detach().clone() for l in T]; row = []
                def spread():
                    with torch.no_grad():
                        h = X[:512]
                        for l in m[:-1]: h = l(h)
                    return rms(h - h.mean(0))
                row.append(spread()); i = torch.randperm(len(X))[:64]; bce(m(X[i])[:, 0], Y[i]).backward()
                D = [-.03 * l.weight.grad for l in T]; one_ = []; Q.append(rms(D[9]) / rms(w0[9]))
                for d in D: u, v, w = torch.linalg.svd(d, full_matrices=False); one_.append(v[0] * u[:, :1] @ w[:1])
                S.append(float((one_[9] ** 2).sum() / (D[9] ** 2).sum())); g = torch.Generator().manual_seed(r); N = [torch.randn(d.shape, generator=g) for d in D]
                for C in (D, one_, [d - e for d, e in zip(D, one_)], [n * rms(d) / rms(n) for n, d in zip(N, D)]):
                    with torch.no_grad():
                        for l, w, c in zip(T, w0, C): l.weight.copy_(w + c)
                    row.append(spread())
                R.append(row)
        out[st] = {'change of layer 10, relative (median)': float(np.median(Q)), 'columns': ['before', 'whole step', 'its one pattern', 'the step without it', 'random change of equal size'], 'median': np.median(R, 0).tolist(), 'smallest': np.min(R, 0).tolist(), 'largest': np.max(R, 0).tolist(), 'one pattern, share of the change of layer 10 (median, smallest)': [float(np.median(S)), float(np.min(S))]}
    return out


def company():
    """BatchNorm, He's start, untrained: the same 32 messages in two batches of 64 with other company. Change of the last hidden layer's numbers over the difference between the messages. Two unrelated lists would give root 2 = 1.41. 8 starts, geometric mean."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); X = torch.tensor(Z[tr]); out = {}
    for H in (5, 10, 20, 60):
        v = []
        for r in range(8):
            torch.manual_seed(r); m = start(net('BatchNorm', H), 'He')
            with torch.no_grad(): a, b = (m[:-1](torch.cat([X[:32], X[c:c + 32]]))[:32] for c in (100, 200))
            v.append(rms(a - b) / rms(a - a.mean(0)))
        out[f'{H} layers'] = float(np.exp(np.mean(np.log(v))))
    return out


# ---- round 3 (2026-12-22) ----
def draws():
    """The rule keeps the average square over many draws; how large is a typical draw? 1,000 random starts from He, 512 messages of inbox 0: size after ten shortcut blocks, and after twenty plain layers."""
    torch.set_num_threads(4); Z, y, tr, te = data(0); x = torch.tensor(Z[tr][:512]); out = {'size of the clues': rms(x)}
    for k in ('shortcut', 'plain'):
        v = []
        for r in range(1000):
            torch.manual_seed(5000 + r); m = start(net(k), 'He')
            with torch.no_grad(): v.append(rms(m[:-1](x)))
        v = np.array(v); out[k] = {'root of the average square': float(np.sqrt((v ** 2).mean())), 'median': float(np.median(v)), '5 and 95 in 100': np.percentile(v, [5, 95]).tolist()}
    return out


def lists():
    """Why is one step nearly one pattern? The change of a table is the sum over messages of (slope arriving at each unit) x (the list coming in). LayerNorm network, first batch of 64: share of the summed squares in the largest pattern, for the change, the lists and the slopes; the likeness (cosine) of the lists; and the change again with random lists, or random slopes, of the same size. 16 starts, medians."""
    torch.set_num_threads(4); out = {}
    top = lambda a: float((lambda q: q[0] ** 2 / (q ** 2).sum())(torch.linalg.svdvals(a.double())))
    for st in ('0.01', 'He'):
        R = {k: [] for k in (2, 5, 10, 15, 20)}
        for s in (0, 1):
            Z, y, tr, te = data(s); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32)
            for r in range(8):
                torch.manual_seed(100 * r); m = start(net('LayerNorm'), st); nn.init.normal_(tables(m)[-1].weight, 0, HE); T = tables(m); A, B = {}, {}
                for k in R:
                    T[k - 1].register_forward_hook(lambda l, i, o, k=k: A.__setitem__(k, i[0].detach())); T[k - 1].register_full_backward_hook(lambda l, gi, go, k=k: B.__setitem__(k, go[0].detach()))
                i = torch.randperm(len(X))[:64]; bce(m(X[i])[:, 0], Y[i]).backward(); g = torch.Generator().manual_seed(r)
                for k in R:
                    a, b = A[k], B[k]; u = a / a.norm(dim=1, keepdim=True).clamp_min(1e-30); c = (u @ u.T); n = len(a); rnd = lambda t: torch.randn(t.shape, generator=g) * t.norm(dim=1, keepdim=True) / t.shape[1] ** .5
                    R[k].append([top(b.T @ a), top(a), top(b), float((c.sum() - c.trace()) / (n * n - n)), top(b.T @ rnd(a)), top(rnd(b).T @ a), rms(a - a.mean(0)) / rms(a)])
        out[st] = {'columns': ['share of one pattern: change', 'lists', 'slopes', 'likeness of the lists (cosine)', 'change with random lists', 'change with random slopes', 'difference over size of the lists']} | {str(k): np.median(v, 0).tolist() for k, v in R.items()}
    # the test of pattern() with 100 fresh draws: does a random change of the same size do anything?
    Z, y, tr, te = data(0); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); v = []
    for r in range(100):
        torch.manual_seed(9000 + r); m = start(net('LayerNorm'), '0.01'); nn.init.normal_(tables(m)[-1].weight, 0, HE); T = tables(m)[:-1]; w0 = [l.weight.detach().clone() for l in T]
        def spread():
            with torch.no_grad(): h = m[:-1](X[:512]); return rms(h - h.mean(0))
        row = [spread()]; i = torch.randperm(len(X))[:64]; bce(m(X[i])[:, 0], Y[i]).backward(); D = [-.03 * l.weight.grad for l in T]; O = []
        for d in D: a, b, c = torch.linalg.svd(d, full_matrices=False); O.append(b[0] * a[:, :1] @ c[:1])
        for C in (D, O, [d - e for d, e in zip(D, O)], [torch.randn(d.shape) * rms(d) for d in D]):
            with torch.no_grad():
                for l, w, c in zip(T, w0, C): l.weight.copy_(w + c)
            row.append(spread())
        v.append(row)
    out['from 0.01, 100 draws: before, all, one pattern, the rest, random'] = np.median(v, 0).tolist(); return out


def one64(a):
    s, r = a; torch.set_num_threads(1); torch.set_default_dtype(torch.float64); Z, y, tr, te = data(s); Z = Z.astype(np.float64); torch.manual_seed(s + 100 * r); m = net('plain', 60); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float64); o = torch.optim.AdamW(m.parameters(), 1e-3, eps=1e-40, weight_decay=0.)
    for _ in range(6):
        for i in torch.randperm(len(X)).split(64): o.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); o.step()
    with torch.no_grad(): q = torch.sigmoid(m(torch.tensor(Z[te]))[:, 0]).numpy()
    return score(y[te], q)[1], score(y[te], np.full(len(te), y[tr].mean()))[1]


def safety64():
    """Sixty plain layers from PyTorch's start, Adam in 64-bit numbers with safety number 1e-40."""
    with Pool(4) as p: R = p.map(one64, [(s, r) for s in range(4) for r in range(8)])
    return {'learned': sum(b - a >= .03 for a, b in R), 'loss': float(np.mean([a for a, _ in R])), 'runs': R}


# ---- round 4 (2026-12-22) ----
def alike():
    """Why do messages come closer layer by layer, although the norm keeps the size? 512 random lists of 64 numbers (normal, unrelated) through random tables, each followed by a LayerNorm and a bend: average likeness (cosine) of two lists after 0, 1, 2, 5, 10, 20 layers. 16 draws, mean."""
    torch.set_num_threads(4); out = {'layers': [0, 1, 2, 5, 10, 20]}
    def cos(a): u = a / a.norm(dim=1, keepdim=True); c = u @ u.T; n = len(a); return float((c.sum() - c.trace()) / (n * n - n))
    for n, bend in (('ReLU', torch.relu), ('tanh', torch.tanh), ('no bend', lambda x: x), ('ReLU, average of the list taken off', lambda x: torch.relu(x) - torch.relu(x).mean(1, keepdim=True)), ('ReLU, average over the messages taken off', lambda x: torch.relu(x) - torch.relu(x).mean(0))):
        R = []
        for r in range(16):
            torch.manual_seed(r); h = torch.randn(512, W); v = [cos(h)]
            for k in range(1, 21):
                h = bend(nn.functional.layer_norm(h @ torch.randn(W, W), (W,)))
                if k in (1, 2, 5, 10, 20): v.append(cos(h))
            R.append(v)
        out[n] = np.mean(R, 0).tolist()
    return out


def rec_job(a):
    k, st, o, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = start(net(k), st); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); mk = lambda m: torch.optim.SGD(m.parameters(), .03) if o == 'plain' else torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.)
    def look():
        m.train(); m.zero_grad(); h = X[:512]
        for l in m[:-1]: h = l(h)
        bce(m(X[:512])[:, 0], Y[:512]).backward(); g = [rms(l.weight.grad) for l in tables(m)]; w = [rms(l.weight) for l in tables(m)]; m.zero_grad(); return [rms(h - h.mean(0)), g[0], gmean([[x + 1e-300] for x in g[:-1]])[0], w[9]]
    b = look(); opt = mk(m); v = []
    for e in range(6):
        for i in torch.randperm(len(X)).split(64): opt.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); opt.step()
        v.append(look())
    return a[:3], b, v


def recover():
    """LayerNorm, twenty layers: does the difference between messages come back during the six passes? Before, and after each pass: difference at layer 20, slope of the first table, of all hidden tables, size of layer 10's weights. 32 runs, medians."""
    J = [('LayerNorm', st, o, s, r) for st, o in (('0.01', 'plain'), ('0.01', 'adam'), ('He', 'plain'), ('He', 'adam')) for s in range(4) for r in range(8)]
    with Pool(4) as p: R = p.map(rec_job, J, chunksize=2)
    return {'columns': ['difference at layer 20', 'slope, first table', 'slope, hidden tables', 'size of the weights, layer 10']} | {f'{st}, {o}': {'before': np.median([b for a, b, v in R if a[1:] == (st, o)], 0).tolist(), 'after each pass': np.median([v for a, b, v in R if a[1:] == (st, o)], 0).tolist(), 'largest difference at the end': max(v[-1][0] for a, b, v in R if a[1:] == (st, o))} for st, o in (('0.01', 'plain'), ('0.01', 'adam'), ('He', 'plain'), ('He', 'adam'))}


def norms():
    """Why does BatchNorm survive the start 0.01 where LayerNorm does not? The first steps of both, plain and Adam: difference between 512 messages at layers 10 and 20; likeness of the lists that enter layers 10 and 20 (first batch); one pattern's share of the change of these tables; relative change of layer 10. 32 starts, medians."""
    torch.set_num_threads(4); out = {'columns': ['difference, layer 10', 'layer 20', 'likeness of the lists into layer 10', 'into 20', 'one pattern in the change, layer 10', 'layer 20', 'change of layer 10, relative']}
    def look(m, X, w0):
        h = X[:512]; d = []
        with torch.no_grad():
            for l in m[:-1]:
                a = h; h = l(h)
                if isinstance(l, nn.ReLU): d.append(rms(h - h.mean(0)))
        T = tables(m); L = []; h = X[:512]
        with torch.no_grad():
            for l in m[:-1]:
                if isinstance(l, nn.Linear): u = h / h.norm(dim=1, keepdim=True).clamp_min(1e-30); c = u @ u.T; L.append(float((c.sum() - c.trace()) / (512 * 511)))
                h = l(h)
        P = []
        for k in (9, 19): q = torch.linalg.svdvals((T[k].weight.detach() - w0[k]).double()); P.append(float(q[0] ** 2 / (q ** 2).sum().clamp_min(1e-300)))
        return [d[9], d[19], L[9], L[19], *P, rms(T[9].weight.detach() - w0[9]) / rms(w0[9])]
    for k in ('LayerNorm', 'BatchNorm', 'centred LayerNorm'):
        for o in ('plain', 'adam'):
            R = []
            for s in range(4):
                Z, y, tr, te = data(s); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32)
                for r in range(8):
                    torch.manual_seed(s + 100 * r); m = start(net(k), '0.01'); w0 = [l.weight.detach().clone() for l in tables(m)]; opt = torch.optim.SGD(m.parameters(), .03) if o == 'plain' else torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.); v = [look(m, X, w0)]; n = 0
                    if o == 'plain': nn.init.normal_(tables(m)[-1].weight, 0, HE)
                    for i in torch.randperm(len(X)).split(64):
                        opt.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); opt.step(); n += 1
                        if n in (1, 10, 50): v.append(look(m, X, w0))
                        if n == 50: break
                    R.append(v)
            out[f'{k}, {o}'] = {'steps': [0, 1, 10, 50], 'median': np.median(R, 0).tolist()}
    return out


def centred():
    """The test of the reason: LayerNorm from 0.01 again, with only BatchNorm's subtraction put in front (each unit's average over the messages)."""
    C = [('centred LayerNorm', '0.01'), ('centred LayerNorm', 'He')]; return {'20 layers, Adam': pack(runs(C, 20, 'adam')), '20 layers, plain steps': pack(runs(C, 20, '0.03'))}


def late():
    """The shortcut network from He, Adam: is it only slow? Six passes and twenty."""
    return {f'{n} passes': pack(runs([('shortcut', 'He')], 20, 'adam', {'passes': n})) for n in (6, 20, 60)}


# ---- round 5 (2026-12-22) ----
def divisor():
    """Which part of the norm loses the messages? LayerNorm with one divisor for all messages; the same after BatchNorm's subtraction; BatchNorm with a divisor per message after it. Twenty layers, 32 runs a cell. And LayerNorm from the default with the hidden steps 10 times smaller."""
    C = [(k, s) for k in ('shared divisor', 'centred LayerNorm', 'centred, shared divisor', 'BatchNorm, then a divisor per message') for s in ('0.01', 'default', 'He')]
    return {'Adam': pack(runs(C, 20, 'adam')), 'plain steps': pack(runs([(k, '0.01') for k in ('shared divisor', 'BatchNorm, then a divisor per message')], 20, '0.03')), 'LayerNorm, steps 10 times smaller, Adam': pack(runs([('LayerNorm', 'default')], 20, 'adam', {'hidden': .1})), 'shared divisor, fresh starts, Adam': pack(runs([('shared divisor', s) for s in ('0.01', 'default')], 20, 'adam', None, range(8, 16)))}


def course_job(a):
    k, st, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); torch.manual_seed(s + 100 * r); m = start(net(k), st); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); opt = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.); v = []; n = 0
    w0 = [l.weight.detach().clone() for l in tables(m)]
    def look():
        with torch.no_grad(): h = m[:-1](X[:512])
        return [rms(h - h.mean(0)), rms(h), rms(tables(m)[9].weight.detach() - w0[9]) / rms(w0[9])]
    v.append(look())
    for e in range(6):
        for i in torch.randperm(len(X)).split(64):
            opt.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); opt.step(); n += 1
            if n in (1, 10, 100, 200, 350): v.append(look())
    return a[:2], v, n


def course():
    """From PyTorch's default with Adam: difference and size at layer 20 and the relative change of layer 10 after 0, 1, 10, 100, 200, 350 steps. 32 runs, medians."""
    K = ('plain', 'LayerNorm', 'shared divisor'); 
    with Pool(4) as p: R = p.map(course_job, [(k, 'default', s, r) for k in K for s in range(4) for r in range(8)], chunksize=2)
    return {'steps': [0, 1, 10, 100, 200, 350], 'columns': ['difference', 'size', 'change of layer 10'], 'steps in six passes': R[0][2]} | {k: np.median([v for a, v, n in R if a[0] == k], 0).tolist() for k in K}


def late2():
    """The shortcut network from He again with fresh starts, 20 and 60 passes; and the scores and the first loss over 1,000 draws."""
    out = {f'{n} passes, starts {st.start} to {st.stop - 1}': pack(runs([('shortcut', 'He')], 20, 'adam', {'passes': n}, st)) for n in (20, 60) for st in (range(8, 16), range(16, 24))}
    torch.set_num_threads(4); Z, y, tr, te = data(0); x, t = torch.tensor(Z[tr][:512]), torch.tensor(y[tr][:512], dtype=torch.float32); v = []
    for r in range(1000):
        torch.manual_seed(5000 + r); m = start(net('shortcut'), 'He')
        with torch.no_grad(): z = m(x)[:, 0]; v.append([rms(z), bce(z, t).item()])
    v = np.array(v); out['1,000 draws: scores, first loss'] = {'root of the average square, average': [float(np.sqrt((v[:, 0] ** 2).mean())), float(v[:, 1].mean())], 'median': np.median(v, 0).tolist(), '5 and 95 in 100': np.percentile(v, [5, 95], 0).tolist()}; return out


def balance_job(a):
    """LayerNorm network from 0.01: the pulls of urgent and not urgent messages, over ALL training messages, after so many steps. 'last table He': only the twenty hidden tables start from 0.01, as in control and firststep."""
    opt, st, s, r = a; torch.set_num_threads(1); Z, y, tr, te = data(s); X, Y = torch.tensor(Z[tr]), torch.tensor(y[tr], dtype=torch.float32); torch.manual_seed(s + 100 * r); m = start(net('LayerNorm'), st.split(',')[0]); L = tables(m)
    if 'last' in st: nn.init.normal_(L[-1].weight, 0, HE)
    w9 = L[9].weight.detach().clone(); lr = 0. if opt == 'adam' else float(opt)
    o = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=0.) if opt == 'adam' else torch.optim.SGD(m.parameters(), float(opt)); out = []; n = 0
    def look():
        m.zero_grad(); h = m[:-1](X); z = m[-1](h)[:, 0]; bce(z, Y).backward(); g = (torch.sigmoid(z) - Y).detach().double(); h = h.detach().double(); u = Y == 1; N = len(Y)
        gu, gn = (g[u, None] * h[u]).sum(0) / N, (g[~u, None] * h[~u]).sum(0) / N          # the pull on the last table, urgent and not urgent apart
        out.append([Y.mean().item(), torch.sigmoid(z).mean().item(), torch.sigmoid(z).std().item(), (g[u].sum() / N).item(), (g[~u].sum() / N).item(), g.mean().item(), rms(gu), rms(gn), rms(gu + gn), rms(L[-2].weight.grad), rms(h - h.mean(0)), rms(h), rms(L[0].weight.grad), rms(L[9].weight - w9) / rms(w9), rms(L[9].weight.grad) * lr / rms(L[9].weight)])
    look()
    while n < 390:
        for i in torch.randperm(len(X)).split(64):
            o.zero_grad(); bce(m(X[i])[:, 0], Y[i]).backward(); o.step(); n += 1
            if n in (1, 2, 3, 5, 10, 100, 390): look()
            if n == 390: break
    return a, out


def balance():
    names = ['share of urgent', 'probability given, average', 'probability given, sd over messages', 'pull of the urgent on the last base', 'pull of the not urgent on it', 'their sum: slope of the last base', 'pull of the urgent on the last table (size)', 'pull of the not urgent on it (size)', 'size of their sum: slope of the last table', 'slope of the table before it (size)', 'difference at layer 20', 'size at layer 20', 'slope of the first table (size)', 'change of layer 10 since the start, relative', 'a plain step next to the weights of layer 10']
    J = [(opt, st, s, r) for opt in ('0.03', 'adam') for st in ('0.01, last table He', '0.01', 'He') for s in range(4) for r in range(8)]; R = {}
    with Pool(4) as p:
        for (opt, st, *_), v in p.imap_unordered(balance_job, J): R.setdefault(f'{opt}, {st}', []).append(v)
    return {'steps': [0, 1, 2, 3, 5, 10, 100, 390], **{k: {n: np.median(np.array(v)[:, :, j], 0).tolist() for j, n in enumerate(names)} | {'sum over pull on the last base, largest of 32 after 100 and 390': np.abs(np.array(v)[:, 6:, 5] / np.array(v)[:, 6:, 4]).max(0).tolist(), 'runs': len(v)} for k, v in R.items()}}


def divisor2():
    """The plain-step half of divisor() in section 5's network: the last table starts from He, so that the first step is the large one."""
    return {'plain steps, last table He': pack(runs([('shared divisor', '0.01'), ('LayerNorm', '0.01')], 20, '0.03', {'last': 1}))}


def blocks():
    """Runs build_it.py block by block and keeps its real output for the page."""
    import contextlib, io, re
    torch.set_num_threads(4); space, out = {}, {}
    for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
        t = io.StringIO()
        with contextlib.redirect_stdout(t): exec(compile(c, 'build_it.py', 'exec'), space)
        out[f'b{i}'] = {'code': c, 'out': t.getvalue()}; print(t.getvalue())
    json.dump(out, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)


def page():
    J = {n: json.load(open(os.path.join(HERE, f'out/{n}.json'))) for n in ('sizes', 'sums', 'tanh8', 'adam', 'sixty')}; six = J['sixty']['60 layers, 0.01']; J['adam']['60 layers']['cells'].update(six['cells']); J['adam']['60 layers']['runs: inbox, start, right, loss, training loss, share loss, share right'].update(six['runs: inbox, start, right, loss, training loss, share loss, share right']); sig = lambda v, d=4: [None if x is None else float(f'{x:.{d}g}') for x in v]; K = 'runs: inbox, start, right, loss, training loss, share loss, share right'
    D = {'size': {k.split(', ')[1]: sig(v['size after each layer (or block)']) for k, v in J['sizes'].items() if k.startswith('plain, ') and 'after' not in k}, 'ln': {k.split(', ')[1]: sig(v['size after each layer (or block)']) for k, v in J['sizes'].items() if k.startswith('LayerNorm, ')}, 'res': {k: sig(v['size after each layer (or block)']) for k, v in J['sizes'].items() if k.startswith('shortcut')},
         'n': J['sums']['n'], 'sums': sig(J['sums']['size']), 'edges': J['sums']['edges'], 'before': sig(J['sums']['before']), 'def': {'He, difference': sig(J['sizes']['plain, He']['spread over messages']), 'default, size': sig(J['sizes']['plain, default']['size after each layer (or block)']), 'default, difference': sig(J['sizes']['plain, default']['spread over messages'])},
         'dots': {str(H): {k: sig([x[3] for x in v]) for k, v in J['adam'][f'{H} layers'][K].items()} for H in (20, 60)}, 'learned': {str(H): {k: v['learned'] for k, v in J['adam'][f'{H} layers']['cells'].items()} for H in (20, 60)}, 'share': J['adam']['20 layers']['cells']['plain, He']['always the share: loss, right'][0]}
    open(os.path.join(HERE, 'parts/22_js_in_data.js'), 'w').write('// Written by compute.py page from out/*.json; do not edit by hand.\nwindow.IND=' + json.dumps(D, separators=(',', ':')) + ';\n'); return None


if __name__ == '__main__':
    for n in sys.argv[1:]:
        t = time.time(); v = globals()[n]()
        if v is not None: v['torch'] = torch.__version__; json.dump(v, open(os.path.join(HERE, f'out/{n}.json'), 'w'), indent=1)
        print(n, f'{time.time() - t:.0f} s', flush=True)
