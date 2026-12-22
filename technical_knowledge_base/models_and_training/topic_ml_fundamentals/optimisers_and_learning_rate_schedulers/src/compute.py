"""Lesson 9: everything the Reading tab measures. Writes out/<name>.json, one file per experiment; 'page' writes the numbers that the figures draw (parts/22_js_op_data.js).
   CUDA_VISIBLE_DEVICES="" ~/kb_data/mlf/venv/bin/python -B compute.py hand slopes sweep patience schedules long warmup first rare round1 muon batch curves blocks page      (three processes of one thread each)
The network: lesson 7's eight hidden layers of 32 ReLU units on the six standardised clues of the simulated inbox (../../src/world/inbox.py), PyTorch's default start or He's, batches of 64, no weight decay unless named.
A run is one random start on one inbox: 8 starts on each of the inboxes 0 to 3, so 32 runs a cell. The same start number gives the same weights and the same batches to every optimiser.
The messages of an inbox are split by customer into training, validation (a fifth of the training customers) and held-out. Step sizes are chosen on the validation loss, averaged over the 32 runs; the held-out loss is what is reported."""
import json, math, os, sys, time
from multiprocessing import Pool
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import numpy as np, torch
from torch import nn
from inbox import make_inbox, split_by_customer
bce = nn.functional.binary_cross_entropy_with_logits; rms = lambda t: float((t.detach().double() ** 2).mean() ** .5); gmean = lambda a: np.exp(np.log(np.array(a)).mean(0)).tolist()
_D = {}


def data(s):
    """(training X, y), (validation X, y), (held-out X, y), share of urgent messages in the training part. Clues standardised with the training part."""
    if s not in _D:
        b = make_inbox(seed=s); X, y = b['X'], b['urgent'].astype(np.float32); tr, te = split_by_customer(b, seed=s); c = b['customer'][tr]; u = np.unique(c); v = np.random.default_rng(1000 + s).choice(u, len(u) // 5, replace=False)
        va, tr = tr[np.isin(c, v)], tr[~np.isin(c, v)]; m, d = X[tr].mean(0), X[tr].std(0); T = lambda i: (torch.tensor(((X[i] - m) / d).astype(np.float32)), torch.tensor(y[i])); _D[s] = T(tr), T(va), T(te), float(y[tr].mean())
    return _D[s]


def net(H=8, w=32, start='default', norm=False):
    m = []
    for a in [6] + [w] * (H - 1): m += [nn.Linear(a, w)] + ([nn.LayerNorm(w)] if norm else []) + [nn.ReLU()]
    m = nn.Sequential(*m, nn.Linear(w, 1))
    if start == 'He':
        for l in m:
            if isinstance(l, nn.Linear): nn.init.kaiming_normal_(l.weight, nonlinearity='relu'); nn.init.zeros_(l.bias)
    return m


tables = lambda m: [l for l in m if isinstance(l, nn.Linear)]
OPT = {'plain': lambda p, lr: torch.optim.SGD(p, lr), 'momentum': lambda p, lr: torch.optim.SGD(p, lr, momentum=.9), 'RMSprop': lambda p, lr: torch.optim.RMSprop(p, lr), 'Adam': lambda p, lr: torch.optim.Adam(p, lr), 'AdamW': lambda p, lr: torch.optim.AdamW(p, lr, weight_decay=.01)}


class Both(torch.optim.Optimizer):
    """The seven inner tables (32 x 32) at step size mlr with Muon (or, muon=False, with a second AdamW), AdamW at step size lr on the first and last table and all bases; decay 0.01 for both, Muon's other settings PyTorch's defaults"""
    def __init__(self, m, lr, mlr, muon=True):
        T = tables(m); inner = [l.weight for l in T[1:-1]]; ids = {id(p) for p in inner}; self.two = [(torch.optim.Muon if muon else torch.optim.AdamW)(inner, lr=mlr, weight_decay=.01), torch.optim.AdamW([p for p in m.parameters() if id(p) not in ids], lr=lr, weight_decay=.01)]
        super().__init__(list(m.parameters()), {})
    def step(self, closure=None): [o.step() for o in self.two]


def shape(kind, N, w):
    """the schedule as a factor on the step size, for update t = 0 to N - 1; w is the length of the warmup in updates"""
    up = lambda t: min(1., (t + 1) / max(1, w)); cos = lambda t: .5 * (1 + math.cos(math.pi * (t - w) / max(1, N - w))) if t >= w else 1.
    return {'constant': lambda t: 1., 'cosine': lambda t: .5 * (1 + math.cos(math.pi * t / N)), 'linear': lambda t: 1 - t / N, 'warmup': up, 'warmup + cosine': lambda t: up(t) * cos(t)}[kind]


def loss(m, D):
    m.eval()
    with torch.no_grad(): z = m(D[0])[:, 0].double()
    m.train(); return float(bce(z, D[1].double())) if torch.isfinite(z).all() else math.inf


def one(j):
    """j: a dict with opt, lr, sched, start, H, w, passes, batch, warm (updates), s (inbox), r (start number), curve"""
    torch.set_num_threads(1); g = dict(sched='constant', start='default', H=8, w=32, passes=4, batch=64, warm=None, curve=0, norm=False, only=None, mlr=None) | j; TR, VA, TE, share = data(g['s']); torch.manual_seed(g['s'] + 100 * g['r'])
    m = net(g['H'], g['w'], g['start'], g['norm']); o = Both(m, g['lr'], g['mlr'], g['opt'] == 'Muon') if g['mlr'] else OPT[g['opt']]([p for i, l in enumerate(tables(m), 1) if g['only'] is None or i in g['only'] for p in l.parameters()] if g['only'] is not None else m.parameters(), g['lr']); n = len(TR[0]); per = -(-n // g['batch']); N = g['passes'] * per; S = None if g['mlr'] else torch.optim.lr_scheduler.LambdaLR(o, shape(g['sched'], N, N // 10 if g['warm'] is None else g['warm'])); C = []; t = 0
    if g['curve']: C.append([0, loss(m, TR), loss(m, TE)])
    for e in range(g['passes']):
        for i in torch.randperm(n).split(g['batch']):
            o.zero_grad(); l = bce(m(TR[0][i])[:, 0], TR[1][i]); l.backward(); o.step(); S and S.step(); t += 1
            if g['curve'] and t % g['curve'] == 0: C.append([t, loss(m, TR), loss(m, TE)])
        if not math.isfinite(float(l.detach())): break
    sh = torch.full((len(TE[1]),), math.log(share / (1 - share)), dtype=torch.float64); out = [loss(m, TR), loss(m, VA), loss(m, TE), float(bce(sh, TE[1].double()))]
    return j, out, C


def grid(cells, starts=8, boxes=4, first=0):
    J = [dict(c, s=s, r=r) for c in cells for s in range(first, first + boxes) for r in range(starts)]
    with Pool(3) as p: R = p.map(one, J, chunksize=4)
    k = starts * boxes; return [[x for x in R[i * k:(i + 1) * k]] for i in range(len(cells))]


def summ(v):
    """runs in the order inbox, start. learned: held-out loss at least 0.03 below that of 'always the share of urgent messages'. blown up: not a number, or a held-out loss above 2."""
    a = np.array([x[1] for x in v]); ok = np.isfinite(a).all(1) & (a[:, 2] < 2); mean = lambda c: float(a[:, c].mean()) if ok.all() else None
    return {'runs': len(a), 'blown up': int((~ok).sum()), 'learned': int((ok & (a[:, 3] - a[:, 2] >= .03)).sum()), 'training': mean(0), 'validation': mean(1), 'held-out': mean(2), 'sd': float(a[:, 2].std(ddof=1)) if ok.all() else None, 'median': float(np.median(a[:, 2])) if np.isfinite(np.median(a[:, 2])) else None, 'share': float(a[:, 3].mean()), 'held-out of each run': [None if not np.isfinite(x) else round(float(x), 5) for x in a[:, 2]]}


LRS = {'plain': (.01, .03, .1, .3, 1., 3., 10.), 'momentum': (.001, .003, .01, .03, .1, .3, 1., 3.), 'RMSprop': (.00003, .0001, .0003, .001, .003, .01, .03, .1), 'Adam': (.00003, .0001, .0003, .001, .003, .01, .03, .1), 'AdamW': (.00003, .0001, .0003, .001, .003, .01, .03, .1)}


def sweeps(opts, **k):
    cells = [dict(opt=o, lr=lr, **k) for o in opts for lr in LRS[o]]; R = grid(cells); out = {}
    for c, v in zip(cells, R): out.setdefault(c['opt'], {})[str(c['lr'])] = summ(v)
    for o in opts: ok = {a: b['validation'] for a, b in out[o].items() if b['validation'] is not None}; out[o]['best'] = min(ok, key=ok.get)
    return out


def pairs(a, b):
    """a and b: held-out losses of the same 32 runs under two recipes. Mean of a - b, how often a is lower, and the standard error over the four inboxes."""
    d = np.array(a['held-out of each run']) - np.array(b['held-out of each run']); q = d.reshape(4, -1).mean(1); return {'mean difference': float(d.mean()), 'lower in': int((d < 0).sum()), 'of': len(d), 'by inbox': q.tolist()}


def sweep():
    out = {}
    for st in ('default', 'He'):
        out[st] = sweeps(list(LRS), start=st); b = {o: out[st][o][out[st][o]['best']] for o in LRS}; out[st]['pairs'] = {o: pairs(b['Adam'], b[o]) for o in LRS if o != 'Adam'}
    return out


def schedules():
    """Adam and momentum, default start (momentum: He's), at every step size, with four schedules; 4 passes"""
    return {f'{o}, {st}': {k: sweeps([o], start=st, sched=k)[o] for k in ('constant', 'cosine', 'linear', 'warmup', 'warmup + cosine')} for o, st in (('Adam', 'default'), ('Adam', 'He'), ('momentum', 'He'))}


def long():
    """the same with 20 passes, constant against decayed"""
    return {f'{o}, {st}': {k: sweeps([o], start=st, sched=k, passes=20)[o] for k in ('constant', 'cosine', 'warmup + cosine')} for o, st in (('Adam', 'default'), ('momentum', 'He'))}


def slopes():
    """Before the first step: size (root of the average square) of the slopes of each table and of each layer's bases, 512 messages of inbox 0, geometric mean over 8 starts. And, at the best step sizes of the sweep, how far one update of each optimiser moves each table's weights."""
    torch.set_num_threads(4); TR = data(0)[0]; X, Y = TR[0][:512], TR[1][:512]; out = {}
    for name, k in {'8 x 32, default': dict(), '8 x 32, He': dict(start='He'), '2 x 32, default': dict(H=2), '20 x 64, default': dict(H=20, w=64), '20 x 64, He': dict(H=20, w=64, start='He')}.items():
        G, B, W, st = [], [], [], {'plain 0.1': [], 'Adam 0.01': []}
        for r in range(8):
            for o, lr in (('plain', .1), ('Adam', .01)):
                torch.manual_seed(100 * r); m = net(**k); T = tables(m); w0 = [l.weight.detach().clone() for l in T]; opt = OPT[o](m.parameters(), lr); bce(m(X)[:, 0], Y).backward()
                if o == 'plain': G.append([rms(l.weight.grad) for l in T]); B.append([rms(l.bias.grad) for l in T]); W.append([rms(l.weight) for l in T])
                opt.step(); st[f'{o} {lr}'].append([rms(l.weight - a) for l, a in zip(T, w0)])
        out[name] = {'slopes': gmean(G), 'slopes of the bases': gmean(B), 'weights': gmean(W), 'largest over smallest slope size': max(gmean(G)) / min(gmean(G)), 'first update moves a weight by': {a: gmean(b) for a, b in st.items()}}
    return out


def patience():
    """Does plain gradient descent only need more time from the default start? 40 passes at three step sizes; Adam's twin with 4."""
    cells = [dict(opt='plain', lr=l, passes=40) for l in (.1, .3, 1.)] + [dict(opt='momentum', lr=l, passes=40) for l in (.03, .1)]; R = grid(cells, starts=4); return {f"{c['opt']} {c['lr']}, 40 passes": summ(v) for c, v in zip(cells, R)}


def warmup():
    """Constant step size against a linear ramp over the first updates, for a network and step sizes where the first steps hurt (LayerNorm, PyTorch's default start) and for the puzzle's network. 4 passes, about 210 updates, 32 runs a cell."""
    out = {}
    for name, k in {'8 x 32, default': dict(), '8 x 32, LayerNorm, default': dict(norm=True), '20 x 64, default': dict(H=20, w=64)}.items():
        cells = [dict(opt='Adam', lr=lr, sched='warmup', warm=w, **k) for lr in (.001, .003, .01, .03) for w in (0, 20, 50, 100)]; R = grid(cells); out[name] = {}
        for c, v in zip(cells, R): out[name].setdefault(str(c['lr']), {})[str(c['warm'])] = summ(v)
    return out


def first():
    """What Adam's first updates do. (1) The puzzle's network, one update: how far the weights with a slope other than 0 move (median), and what share has slope 0. (2) The LayerNorm network at 0.01, with and without a ramp of 100 updates, after each of the first 20 updates, on 512 messages: how far table 4 has moved (as a share of its size), how different the messages are at layer 8, the loss; medians of 8 starts."""
    torch.set_num_threads(4); TR = data(0)[0]; X, Y = TR[0][:512], TR[1][:512]; out = {}
    for o, lr in (('plain', .1), ('Adam', .01)):
        A = []
        for r in range(8):
            torch.manual_seed(100 * r); m = net(); w0 = [l.weight.detach().clone() for l in tables(m)]; opt = OPT[o](m.parameters(), lr); bce(m(X)[:, 0], Y).backward(); opt.step()
            A.append([[float((l.weight - w).abs()[l.weight.grad != 0].median()), float((l.weight.grad == 0).float().mean())] for l, w in zip(tables(m), w0)])
        A = np.array(A); out[f'{o} {lr}'] = {'median move of the weights with a slope': np.median(A[:, :, 0], 0).tolist(), 'share with slope 0': A[:, :, 1].mean(0).tolist()}
    for w in (0, 100):
        B = []
        for r in range(8):
            torch.manual_seed(100 * r); m = net(norm=True); opt = OPT['Adam'](m.parameters(), .01); S = torch.optim.lr_scheduler.LambdaLR(opt, shape('warmup', 212, w)); row = []; it = iter(torch.randperm(len(TR[0])).split(64)); L = tables(m)[3]; w0 = L.weight.detach().clone()
            for t in range(20):
                i = next(it); opt.zero_grad(); bce(m(TR[0][i])[:, 0], TR[1][i]).backward(); opt.step(); S.step()
                with torch.no_grad():
                    h = X
                    for l in m[:-1]: h = l(h)
                    row.append([rms(L.weight - w0) / rms(w0), rms(h - h.mean(0)), float(bce(m(X)[:, 0], Y))])
            B.append(row)
        out[f'LayerNorm, ramp {w}: change of table 4, difference between messages at layer 8, loss'] = np.median(B, 0).tolist()
    return out


def rare():
    """A clue that is nearly always 0 against one that is always on. The clue: 'waited more than 45 hours', 1 or 0. Logistic regression on it and a base, both weights at 0: slope of each, averaged over the training messages of each inbox."""
    out = []
    for s in range(4):
        b = make_inbox(seed=s); tr, _ = split_by_customer(b, seed=s); on = (b['X'][tr][:, 0] > 45).astype(float); y = b['urgent'][tr]; e = .5 - y; out.append({'share on': float(on.mean()), 'slope of its weight': float((e * on).mean()), 'slope of the base': float(e.mean())})
    return {'clue': 'waited more than 45 hours', 'inboxes': out}


def curves():
    """Training loss after every 10 updates: Adam at five step sizes (puzzle's network, 4 passes), and constant against decayed over 20 passes. Means over the 32 runs."""
    C = {f'Adam {lr}, 4 passes': dict(opt='Adam', lr=lr, curve=10) for lr in (.0001, .001, .01, .03, .1)} | {f'{o} {lr}, {k}, 20 passes': dict(opt=o, lr=lr, sched=k, passes=20, curve=20, start=st) for o, lr, st in (('Adam', .01, 'default'), ('Adam', .003, 'default')) for k in ('constant', 'cosine')}
    R = grid(list(C.values())); out = {}
    for n, v in zip(C, R):
        k = min(len(x[2]) for x in v); out[n] = {'updates': [c[0] for c in v[0][2][:k]], 'training loss': np.mean([[c[1] for c in x[2][:k]] for x in v], 0).tolist(), 'held-out loss': np.mean([[c[2] for c in x[2][:k]] for x in v], 0).tolist(), 'one run (inbox 0, start 0)': [c[1] for c in v[0][2][:k]]}
    return out


def follow(j):
    """one run, looked at from inside (512 training messages). j as in one(); at: the updates to look at. For each: difference between messages at the last hidden layer (after ReLU), the spread of the scores, and how far one update moved each table (median over the weights that moved, and the share that did not)"""
    torch.set_num_threads(1); g = dict(start='default', norm=False, warm=0, passes=4) | j; TR, VA, TE, share = data(g['s']); torch.manual_seed(g['s'] + 100 * g['r']); m = net(start=g['start'], norm=g['norm']); o = OPT[g['opt']](m.parameters(), g['lr']); n = len(TR[0]); N = g['passes'] * -(-n // 64)
    S = torch.optim.lr_scheduler.LambdaLR(o, shape('warmup', N, g['warm'])); X = TR[0][:512]; R = {}; P = []; t = 0
    def look():
        with torch.no_grad(): h = m[:-1](X); z = m[-1](h)[:, 0]; return [rms(h - h.mean(0)), float(z.std()), float(torch.sigmoid(z).mean())]
    R[0] = look()
    for e in range(g['passes']):
        for i in torch.randperm(n).split(64):
            t += 1; w0 = [l.weight.detach().clone() for l in tables(m)] if t in g['at'] else None
            o.zero_grad(); bce(m(TR[0][i])[:, 0], TR[1][i]).backward(); o.step(); S.step(); P.append(look()[2] if t > N - 50 else 0)
            if w0: gz = [l.weight.grad != 0 for l in tables(m)]; d = [(l.weight.detach() - w).abs() for l, w in zip(tables(m), w0)]; R[t] = look() + [[float(x[x > 0].median()) if (x > 0).any() else 0. for x in d], [float((x == 0).float().mean()) for x in d], [float(x[k].median()) if k.any() else None for x, k in zip(d, gz)], [float((~k).float().mean()) for k in gz]]
    R['end'] = look(); h = loss(m, TE); return j, R, float(bce(torch.full((len(TE[1]),), math.log(share / (1 - share)), dtype=torch.float64), TE[1].double())) - h >= .03, float(np.std(P[-50:]))


def round1():
    """Runs added after review round 1. (1) Adam on some tables only, the others stay as they started; (2) plain steps with more passes; (3) four inboxes that no other number of the lesson uses (4 to 7); (4) runs looked at from inside: Adam's pace later in the run, the LayerNorm network with and without warmup to the end, plain steps that are too large."""
    out = {}; name = lambda c: ', '.join(f'{k} {v}' for k, v in c.items())
    cells = [dict(opt='Adam', lr=.01, only=o) for o in ([1, 2, 3, 4], [4, 5, 6, 7, 8], [5, 6, 7, 8, 9], [9])] + [dict(opt='plain', lr=1., passes=p) for p in (10, 20)]
    for c, v in zip(cells, grid(cells)): out[name(c)] = summ(v)
    cells = [dict(opt=o, lr=l, start='He') for o in ('Adam', 'momentum') for l in LRS[o]] + [dict(opt='Adam', lr=.01, norm=True, sched='warmup', warm=w) for w in (0, 100)] + [dict(opt='Adam', lr=.001, norm=True)]; F = {}; B = {}
    for c, v in zip(cells, grid(cells, first=4)): F[name(c)] = x = summ(v); B.setdefault(c['opt'] + str(c.get('norm', '')), {})[name(c)] = x['validation'] if x['validation'] is not None else 9.
    k, l = (min(B[o], key=B[o].get) for o in ('Adam', 'momentum')); F['best of each, on validation'] = [k, l]; F['Adam against momentum'] = pairs(F[k], F[l]); out['inboxes 4 to 7'] = F
    with Pool(3) as p:
        for n, c in {'pace': dict(opt='Adam', lr=.01, at=(1, 10, 100, 200)), 'LayerNorm, warmup 0': dict(opt='Adam', lr=.01, norm=True, at=(1, 10, 20, 44, 100, 150, 200)), 'LayerNorm, warmup 100': dict(opt='Adam', lr=.01, norm=True, warm=100, at=(1, 10, 20, 44, 100, 150, 200)), 'plain 3': dict(opt='plain', lr=3., at=(200,)), 'plain 10': dict(opt='plain', lr=10., at=(200,))}.items():
            V = p.map(follow, [dict(c, s=s, r=r) for s in range(4) for r in range(8)]); q = {'learned': sum(v[2] for v in V), 'how much the average answer jumps, last 50 updates (median)': float(np.median([v[3] for v in V])), 'spread of the scores at the end, each run': [v[1]['end'][1] for v in V]}
            for t in V[0][1]:
                if t != 'end' and t: q[f'move per table, update {t}'] = np.median([v[1][t][3] for v in V], 0).tolist(); q[f'share that did not move, update {t}'] = np.mean([v[1][t][4] for v in V], 0).tolist(); q[f'move of the weights with a slope, update {t}'] = [float(np.median([x for x in c if x is not None])) if any(x is not None for x in c) else None for c in zip(*[v[1][t][5] for v in V])]; q[f'share with slope 0, update {t}'] = np.mean([v[1][t][6] for v in V], 0).tolist()
                q[f'difference, {t}'] = {a: float(np.median([v[1][t][0] for v in V if v[2] in b])) if any(v[2] in b for v in V) else None for a, b in (('all', (True, False)), ('learned', (True,)), ('failed', (False,)))}
            out[n] = q
    return out


def muon():
    """Muon in the puzzle's network after an equal search: Muon on the inner tables and AdamW on the rest, against AdamW with two step sizes, one for the same inner tables and one for the rest. Both starts, constant step sizes, 4 passes, the same 21 pairs of step sizes for each; the best pair is chosen on the validation messages of inboxes 0 to 3 and judged on the held-out messages of eight fresh inboxes, 4 to 11 (64 pairs of runs)."""
    out = {}
    for st in ('default', 'He'):
        out[st] = {}; V = {}
        for o in ('Muon', 'AdamW'):
            cells = [dict(opt=o, mlr=a, lr=b, start=st) for a in (.0003, .001, .003, .01, .03, .1, .3) for b in (.003, .01, .03)]; R = [summ(v) for v in grid(cells)]; ok = [k for k in range(len(R)) if R[k]['validation'] is not None]; b = min(ok, key=lambda k: R[k]['validation'])
            V[o] = summ(grid([cells[b]], boxes=8, first=4)[0]); out[st][o] = {'best pair (inner tables, the rest)': [cells[b]['mlr'], cells[b]['lr']], 'validation of the 21': [x['validation'] for x in R], 'held-out, inboxes 4 to 11': V[o]['held-out'], 'learned of 64': V[o]['learned']}
        d = np.array(V['Muon']['held-out of each run']) - np.array(V['AdamW']['held-out of each run']); out[st]['Muon against AdamW'] = {'mean difference': float(d.mean()), 'lower in': int((d < 0).sum()), 'of': len(d), 'by inbox': d.reshape(8, -1).mean(1).tolist()}
    return out


def batch():
    """Noise of the slope, and Adam's best step size, for four batch sizes. Noise: 200 random batches against the slope over all training messages; the network from PyTorch's start, after one pass with Adam 0.003 (from He's until 2026-12-22). Same 4 passes for every batch size, so a larger batch means fewer updates."""
    torch.set_num_threads(4); TR = data(0)[0]; torch.manual_seed(0); m = net(); o = OPT['Adam'](m.parameters(), .003)
    for i in torch.randperm(len(TR[0])).split(64): o.zero_grad(); bce(m(TR[0][i])[:, 0], TR[1][i]).backward(); o.step()
    def g(i): m.zero_grad(); bce(m(TR[0][i])[:, 0], TR[1][i]).backward(); return torch.cat([p.grad.flatten() for p in m.parameters()]).double()
    full = g(torch.arange(len(TR[0]))); G = np.random.default_rng(0); out = {'length of the full slope': float(full.norm()), 'noise': {}}
    for b in (16, 64, 256, 1024): out['noise'][str(b)] = float(np.mean([float((g(torch.tensor(G.integers(0, len(TR[0]), b))) - full).norm() ** 2) for _ in range(200)]) ** .5)
    for st, op in (('default', 'Adam'), ('He', 'momentum'), ('He', 'Adam')):
        for b in (16, 64, 256, 1024): out[f'{op}, {st}, batch {b}'] = sweeps([op], start=st, batch=b)[op]
    return out



def hand():
    """The arithmetic of the lesson. Two weights, both at 0, both wanting 2, slopes w - 2 and 0.01 (w - 2); Adam's steps; a weight that sleeps; the four messages of section 6."""
    def plain(lr, c, n):
        P = [0.]
        for _ in range(n): P.append(P[-1] - lr * c * (P[-1] - 2))
        return P
    out = {'plain': {str(lr): [plain(lr, c, 8) for c in (1, .01)] for lr in (.5, 1.9, 2.1, 50)}}
    def steps(lr, c):
        w = 0.; k = 0
        while abs(w - 2) > .02 and k < 10 ** 5 and abs(w) < 1e6: w -= lr * c * (w - 2); k += 1
        return k if abs(w - 2) <= .02 else None
    out['steps until within 1%'] = {str(lr): [steps(lr, 1), steps(lr, .01)] for lr in (.5, 1.9, 2.1, 50)}
    def heavy(lr, c, n=4000):
        w = u = 0.; last = 0
        for k in range(1, n + 1):
            u = .9 * u + c * (w - 2); w -= lr * u
            if abs(w) > 1e6: return None
            if abs(w - 2) > .02: last = k
        return last + 1 if last < n else None
    out['momentum (sum), steps until within 1% for good'] = {f'{lr:.2f}': [heavy(lr, 1), heavy(lr, .01)] for lr in [.05, .5] + [round(.1 * i, 2) for i in range(6, 40)]}
    def wake(n):
        w = m = v = 0.; R = []
        for t in range(1, 3001 + n): x = float(t >= 3000); m = .9 * m + .1 * x; v = .999 * v + .001 * x; R.append((m / (1 - .9 ** t)) / ((v / (1 - .999 ** t)) ** .5 + 1e-8))
        return R[2999:]
    out['wakes at 3000 and the slope stays'] = wake(40)
    def adam(f, n, lr=.5):
        w = m = v = 0.; R = []
        for t in range(1, n + 1):
            g = f(w, t); m = .9 * m + .1 * g; v = .999 * v + .001 * g * g; M = m / (1 - .9 ** t); V = v / (1 - .999 ** t); d = -lr * M / (V ** .5 + 1e-8); w += d; R.append([g, m, v, M, V, V ** .5, d, w])
        return R
    out['Adam a'] = adam(lambda w, t: w - 2, 40); out['Adam b'] = adam(lambda w, t: .01 * (w - 2), 40); out['Adam, slopes 2, -2, 2'] = adam(lambda w, t: [2, -2, 2][t - 1], 3)
    out['wakes at 3000: first move over the step size'] = -adam(lambda w, t: float(t == 3000), 3000, 1.)[-1][6]
    r = np.random.default_rng(9); T = np.array([1., 2, 3, 6]); out['order'] = [float(x) for _ in range(15) for x in r.permutation(T)]; big = T[r.integers(0, 4, 200000)]; out['wobble'] = {}
    for s in (.5, .05):
        w = 3.; W = []
        for t in big: w -= s * (w - t); W.append(w)
        out['wobble'][str(s)] = float(np.std(W[1000:]))
    return out


def blocks():
    import contextlib, io, re, warnings
    src = open(os.path.join(HERE, 'build_it.py')).read(); out = {}; torch.set_num_threads(4)
    for k, c in re.findall(r'^# --- (\d+)\n(.*?)(?=^# --- |\Z)', src, flags=re.S | re.M):
        b = io.StringIO()
        with contextlib.redirect_stdout(b), warnings.catch_warnings(record=True) as W: warnings.simplefilter('always'); exec(compile(c, 'block ' + k, 'exec'), {})
        out[k] = {'code': c, 'out': b.getvalue(), 'warnings': [str(w.message)[:200] for w in W]}
    json.dump(out, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); print(*(v['out'] + str(v['warnings']) for v in out.values()), sep='\n')


def page():
    """the comparisons in pairs, and what the figures draw"""
    L = lambda n: json.load(open(os.path.join(HERE, f'out/{n}.json'))); S, H, G, W, C, SC = map(L, ('sweep', 'hand', 'slopes', 'warmup', 'curves', 'schedules')); LG = L('long'); BA = L('batch'); out = {'schedules, 4 passes': {}, 'schedules, 20 passes': {}}
    for key, D in (('schedules, 4 passes', SC), ('schedules, 20 passes', LG)):
        for n, v in D.items():
            if n == 'torch': continue
            c = v['constant'][v['constant']['best']]
            for k, x in v.items(): b = x[x['best']]; out[key][f'{n}, {k}'] = {'best step size': x['best'], 'training': b['training'], 'held-out': b['held-out'], 'sd': b['sd'], 'against constant': pairs(b, c)}
    out['updates in 4 passes'] = [4 * -(-len(data(s)[0][0]) // 64) for s in range(4)]; out['updates by batch size, inbox 0'] = {b: 4 * -(-len(data(0)[0][0]) // b) for b in (16, 64, 256, 1024)}; out['training messages'] = [len(data(s)[0][0]) for s in range(4)]
    json.dump(out, open(os.path.join(HERE, 'out/page.json'), 'w'), indent=1); r = lambda a, n=4: [None if x is None else float(f'{x:.{n}g}') for x in a]
    cur = {st: {o: [[float(lr), x['held-out'] if x['blown up'] == 0 else None, x['blown up'], x['learned']] for lr, x in S[st][o].items() if lr != 'best'] for o in LRS} for st in ('default', 'He')}
    js = {'sweep': cur, 'slopes': {k: r(G['8 x 32, ' + k]['slopes']) for k in ('default', 'He')}, 'loss': {k: [C[k]['updates'], r(C[k]['training loss'])] for k in C if k != 'torch'}, 'order': H['order'], 'share': S['default']['plain']['0.1']['share'],
          'noise': BA['noise']}
    open(os.path.join(HERE, 'parts/22_js_op_data.js'), 'w').write('// written by src/compute.py page: do not edit\nwindow.OPD=' + json.dumps(js, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    for n in sys.argv[1:]:
        t = time.time(); r = globals()[n]()
        if r is not None: r['torch'] = torch.__version__; json.dump(r, open(os.path.join(HERE, f'out/{n}.json'), 'w'), indent=1)
        print(n, round(time.time() - t), 's', flush=True)
