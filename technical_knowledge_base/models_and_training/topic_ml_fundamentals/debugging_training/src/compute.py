"""Every run behind lesson 11's Reading tab, on the course's simulated inbox (and scikit-learn's digits as the guest). CPU, 3 threads.
    python -B compute.py faults onebatch inside rescue axis evalmode leak pairs steps256 shares unknown batch16 bylabel climb equalsteps twiceloss clues deep blocks page   -> out/<name>.json, one per name
32 runs a row: 8 random starts on each of 4 inboxes (6,000 messages, about 4,200 to train on). The network is 6-64-64-1 with ReLU, PyTorch's start,
Adam 0.003, batches of 64, 4 passes, unless a row says otherwise. Losses are PyTorch's (no clipping of probabilities)."""
import copy, json, math, os, sys
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ.setdefault('OMP_NUM_THREADS', '3'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '3')
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../src/world'))
from inbox import make_inbox, split_by_customer
torch.set_num_threads(3)
bce = F.binary_cross_entropy_with_logits
STARTS, BOXES = range(8), range(4)
t32 = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)


class Box:
    """One inbox, split by customer, clues scaled with the training messages' mean and standard deviation."""
    def __init__(s, seed, **k):
        b = s.b = make_inbox(seed=seed, **k); s.tr, s.te = split_by_customer(b, seed=seed); X = s.raw = b['X']; s.mid, s.sd = X[s.tr].mean(0), X[s.tr].std(0)
        Z = (X - s.mid) / s.sd; y = b['urgent']; s.X, s.y, s.Xh, s.yh = t32(Z[s.tr]), t32(y[s.tr]), t32(Z[s.te]), t32(y[s.te]); q = float(s.y.mean()); s.share = q
        s.constant = float(-(s.yh * math.log(q) + (1 - s.yh) * math.log(1 - q)).mean())       # held-out loss of "always the training share"


def net(inputs=6, width=64, out=1, start=0):
    torch.manual_seed(start); return nn.Sequential(nn.Linear(inputs, width), nn.ReLU(), nn.Linear(width, width), nn.ReLU(), nn.Linear(width, out))


def plain_loss(m, x, y): return bce(m(x)[:, 0], y)
def broadcast_loss(m, x, y):                                    # hand-written cross-entropy from scores; (64, 1) against (64,) gives a 64 x 64 table
    z = m(x); return (F.softplus(z) - y * z).mean()
def twice(m, x, y): return bce(torch.sigmoid(m(x)[:, 0]), y)      # sigmoid in the model, and again in the loss
adam = lambda lr: lambda m: torch.optim.Adam(m.parameters(), lr)


def train(m, x, y, opt, loss=plain_loss, passes=4, batch=64, order=False, clear=True, seed=0, each=None):
    o = opt(m); g = torch.Generator().manual_seed(1000 + seed); L = []
    for e in range(passes):
        for i in (torch.arange(len(x)) if order else torch.randperm(len(x), generator=g)).split(batch):
            if clear: o.zero_grad()
            l = loss(m, x[i], y[i]); l.backward(); o.step(); L.append(float(l.detach()))
            if each: each(m, len(L))
    return L


def verdict(m, x, y):
    with torch.no_grad(): z = m(x)[:, 0]
    return float(bce(z, y)), float(((z > 0) == (y > .5)).float().mean()), float((z > 0).float().mean())


def silent(m, x):
    """share of ReLU units that give 0 for every message of x, per hidden layer"""
    r = []
    with torch.no_grad():
        for l in m:
            x = l(x)
            if isinstance(l, nn.ReLU): r.append(float((x.max(0).values <= 0).float().mean()))
    return r


def faults_of(B, s):
    """name -> dict(x, y, opt, and the options of train; make: the network; eval: held-out inputs). Every fault is one change to 'healthy'."""
    rng = np.random.default_rng(100 + s); shuffled = B.y[torch.tensor(rng.permutation(len(B.y)))]; o = torch.argsort(B.y, stable=True); tr, te = B.tr, B.te; raw = lambda i: t32(B.raw[i])
    minute = B.raw.copy(); minute[:, 3] *= 1440
    def bias30():
        m = net(start=s)
        with torch.no_grad(): m[0].bias.fill_(-30.)
        return m
    def stale(m):                                              # the optimiser holds another copy of the network
        return torch.optim.Adam(copy.deepcopy(m).parameters(), 3e-3)
    base = dict(x=B.X, y=B.y, opt=adam(3e-3), make=lambda: net(start=s), xh=B.Xh)
    v = lambda **k: {**base, **k}
    return {'healthy': v(), 'step too large': v(opt=adam(1.)), 'step 0.1': v(opt=adam(.1)), 'step 0.3': v(opt=adam(.3)), 'step too small': v(opt=adam(3e-6)), 'labels shuffled': v(y=shuffled), 'sorted, never shuffled': v(x=B.X[o], y=B.y[o], order=True),
            'gradients never cleared': v(opt=lambda m: torch.optim.SGD(m.parameters(), .1), clear=False), 'the same, cleared': v(opt=lambda m: torch.optim.SGD(m.parameters(), .1)), 'never cleared, Adam': v(clear=False),
            'dead units': v(make=bias30), 'clues not scaled': v(x=raw(tr), xh=raw(te)), 'account age in minutes': v(x=t32(minute[tr]), xh=t32(minute[te])),
            'scores (64, 1), labels (64,)': v(loss=broadcast_loss), 'sigmoid twice': v(loss=twice), 'optimiser holds a copy': v(opt=stale)}


KEEP = ('loss', 'passes', 'batch', 'order', 'clear')
go = lambda m, f, s, **k: train(m, f['x'], f['y'], f['opt'], seed=s, **{q: f[q] for q in KEEP if q in f}, **k)


def summary(v): v = np.array(v, float); return dict(mean=float(v.mean()), sd=float(v.std(ddof=1)), low=float(v.min()), high=float(v.max()), median=float(np.median(v)), n=len(v))


def faults():
    """curves, first loss, end, silent units of every fault, 32 runs each"""
    R = {}
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            for k, f in faults_of(B, s).items():
                m = f['make'](); f0 = float((f.get('loss') or plain_loss)(m, f['x'][:512], f['y'][:512]).detach()); one = float((f.get('loss') or plain_loss)(m, f['x'][torch.randperm(len(f['x']), generator=torch.Generator().manual_seed(s))[:64]], f['y'][torch.randperm(len(f['x']), generator=torch.Generator().manual_seed(s))[:64]]).detach())
                L = go(m, f, s); h = verdict(m, f['xh'], B.yh); tr = verdict(m, f['x'], f['y']); u = silent(m, f['xh'])
                R.setdefault(k, []).append(dict(box=b, start=s, first=f0, first64=one, held=h[0], right=h[1], yes=h[2], train=tr[0], silent=u, constant=B.constant, curve=L))
    out = {}
    for k, r in R.items():
        w = min(len(q['curve']) for q in r); c = np.array([q['curve'][:w] for q in r]); n = c.shape[1] // 6 * 6
        out[k] = {**{q: summary([a[q] for a in r]) for q in ('first', 'first64', 'held', 'right', 'yes', 'train')}, 'silent': np.mean([a['silent'] for a in r], 0).tolist(), 'curve': np.median(c, 0)[:n].reshape(-1, 6).mean(1).tolist(), 'mean_curve': c.mean(0)[:n].reshape(-1, 6).mean(1).tolist(), 'one run': r[0]['curve'], 'gap to constant': summary([a['held'] - a['constant'] for a in r]), 'learned (0.03 below)': int(sum(a['held'] < a['constant'] - .03 for a in r)), 'steps': c.shape[1], 'held each': [a['held'] for a in r]}
    out['_constant'] = [Box(b).constant for b in BOXES]; out['_share'] = [Box(b).share for b in BOXES]; out['_best'] = [float(bce(torch.logit(t32(Box(b).b['p'][Box(b).te])), Box(b).yh)) for b in BOXES]
    return out


def sixteen(y, s):
    """rows of 8 urgent and 8 other messages, the first of a shuffled pass: a constant answer cannot get them right"""
    p = torch.randperm(len(y), generator=torch.Generator().manual_seed(50 + s)); return torch.cat([p[y[p] == 1][:8], p[y[p] == 0][:8]])


def onebatch():
    """300 steps on the same 16 training messages (8 marked urgent, 8 not), with every fault: loss and right of 16"""
    R = {}
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            for k, f in faults_of(B, s).items():
                m = f['make'](); o = f['opt'](m); j = sixteen(f['y'], s); x, y = f['x'][j], f['y'][j]; lf = f.get('loss') or plain_loss; row = {}
                for t in range(1, 301):
                    if f.get('clear', True): o.zero_grad()
                    l = lf(m, x, y); l.backward(); o.step(); row.setdefault('curve', []).append(float(l.detach()))
                    if t in (100, 200, 300): row[t] = (float(lf(m, x, y).detach()), round(verdict(m, x, y)[1] * 16))
                R.setdefault(k, []).append(row)
    return {k: {**{str(t): dict(loss=summary([a[t][0] for a in r]), all16=sum(a[t][1] == 16 for a in r), below05=sum(a[t][0] < .05 for a in r), right=summary([a[t][1] for a in r])) for t in (100, 200, 300)}, 'curve': np.median([a['curve'] for a in r], 0)[::5].tolist(), 'one run': [r[0][100], r[0][200], r[0][300]]} for k, r in R.items()}


def inside():
    """after 1, 10, 53 steps and at the end: slope size, weight size, step size next to weight (root mean squares) per table; silent units"""
    R = {}
    for b in BOXES:
        B = Box(b); probe = B.X[:512]
        for s in STARTS:
            for k, f in faults_of(B, s).items():
                m = f['make'](); w = [m[j].weight for j in (0, 2, 4)]; old = [p.detach().clone() for p in w]; rec = {}; rms = lambda a: float(a.detach().pow(2).mean().sqrt())
                def each(m, t):
                    if t in (1, 10, 50, 100, 200): rec[t] = dict(slope=[rms(p.grad) if p.grad is not None else 0. for p in w], weight=[rms(q) for q in old], ratio=[rms(p - q) / rms(q) for p, q in zip(w, old)], silent=silent(m, f['x'][:512]))
                    for q, p in zip(old, w): q.copy_(p.detach())
                go(m, f, s, each=each); R.setdefault(k, []).append(rec)
    return {k: {str(t): {q: dict(median=np.median([a[t][q] for a in r], 0).tolist(), low=np.min([a[t][q] for a in r], 0).tolist(), high=np.max([a[t][q] for a in r], 0).tolist()) for q in ('slope', 'weight', 'ratio', 'silent')} for t in (1, 10, 50, 100, 200)} for k, r in R.items()}


def rescue():
    """step size 1.0 for 10 or 200 steps, then a repair of the same network: smaller steps for 4 or 16 passes, or the tables scaled back to their starting size"""
    R, W = {}, {}
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            start = [p.detach().clone() for p in net(start=s).parameters()]
            for first in (10, 200):
                m = net(start=s); o = torch.optim.Adam(m.parameters(), 1.); g = torch.Generator().manual_seed(1000 + s); n = 0
                while n < first:
                    for i in torch.randperm(len(B.X), generator=g).split(64):
                        if n == first: break
                        o.zero_grad(); plain_loss(m, B.X[i], B.y[i]).backward(); o.step(); n += 1
                ruined = [p.detach().clone() for p in m.parameters()]
                with torch.no_grad(): mute = float((m[:4](B.X).max(1).values <= 0).float().mean())
                W.setdefault(first, dict(size=[], silent=[], messages=[], moved=[])); w = W[first]
                w['size'].append([float(r.norm() / q.norm()) for r, q in zip(ruined, start) if q.dim() == 2]); w['silent'].append(silent(m, B.X)[1]); w['messages'].append(mute)
                for name, lr, passes in (('0.003, 4 passes', .003, 4), ('0.003, 16 passes', .003, 16), ('0.03, 4 passes', .03, 4), ('0.03, 16 passes', .03, 16), ('scaled back, 0.003, 4 passes', .003, 4)):
                    c = copy.deepcopy(m)
                    if 'scaled' in name:
                        with torch.no_grad():
                            for p, q in zip(c.parameters(), start): p.mul_(q.norm() / p.norm())
                    train(c, B.X, B.y, adam(lr), passes=passes, seed=s); h = verdict(c, B.Xh, B.yh); R.setdefault((first, name), []).append((h[0], h[0] < B.constant - .03, silent(c, B.X)[1], mute))
                    if name == '0.003, 4 passes': w['moved'].append([float((p - q).norm() / q.norm()) for p, q in zip([p.detach() for p in c.parameters()], ruined) if q.dim() == 2])
    return {str(f): dict(size_against_start=np.median(W[f]['size'], 0).tolist(), size_low=np.min(W[f]['size'], 0).tolist(), size_high=np.max(W[f]['size'], 0).tolist(), silent=summary(W[f]['silent']), messages_all_zero=summary(W[f]['messages']), over90=sum(v > .9 for v in W[f]['messages']), moved_in_4_passes=np.median(W[f]['moved'], 0).tolist(),
                         after={n: dict(held=summary([a[0] for a in r]), learned=sum(a[1] for a in r), silent=summary([a[2] for a in r]), all_zero_before_of_failed=sorted(a[3] for a in r if not a[1]), all_zero_before_of_learned=float(np.median([a[3] for a in r if a[1]] or [-1.]))) for (g, n), r in R.items() if g == f}) for f in W}


def climb():
    """why the never-cleared curve turns up (clear from step 110 on), and what a step size of 1.0 does to the sums of layer 2 (after 200 steps)"""
    C, N, R = [], [], []
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            for keep, out in ((False, N), (True, C)):
                m = net(start=s); o = torch.optim.SGD(m.parameters(), .1); g = torch.Generator().manual_seed(1000 + s); L = []; size = {}
                for e in range(4):
                    for i in torch.randperm(len(B.X), generator=g).split(64):
                        if keep and len(L) >= 110: o.zero_grad()
                        l = plain_loss(m, B.X[i], B.y[i]); l.backward(); o.step(); L.append(float(l.detach())); size[len(L)] = float(torch.sqrt(sum(p.grad.pow(2).sum() for p in m.parameters())))
                out.append((verdict(m, B.Xh, B.yh)[0], np.mean(L[100:120]), np.mean(L[-20:]), size[6], size[110], size[250]))
            m = net(start=s); n = [0]; o = torch.optim.Adam(m.parameters(), 1.); g = torch.Generator().manual_seed(1000 + s)
            while n[0] < 200:
                for i in torch.randperm(len(B.X), generator=g).split(64):
                    if n[0] == 200: break
                    o.zero_grad(); plain_loss(m, B.X[i], B.y[i]).backward(); o.step(); n[0] += 1
            with torch.no_grad(): h = m[:2](B.X); z = m[2](h); w = h @ m[2].weight.T.detach()
            R.append((float((z < 0).float().mean()), float(z.median()), float(m[2].bias.median()), float((m[2].bias < 0).float().mean()), float(w.median()), float((w < 0).float().mean()), float((m[2].weight < 0).float().mean())))
    med = lambda r: np.median(np.array(r), 0).tolist(); climbs = lambda r: sum(a[2] > a[1] for a in r)
    return dict(columns='held-out, loss around step 110, loss at the end, length of the stored sum at steps 6, 110, 250', never=med(N), never_mean_held=float(np.mean([a[0] for a in N])), never_climbs=climbs(N), cleared_from_110=med(C), cleared_mean_held=float(np.mean([a[0] for a in C])), cleared_climbs=climbs(C), lower_when_cleared=sum(c[2] < n[2] for c, n in zip(C, N)),
                step1_columns='layer 2 after 200 steps at 1.0: part of sums below 0, middle sum, middle base, part of bases below 0, middle sum without the base, part of those below 0, part of weights below 0', step1=med(R))


def equalsteps():
    """batch 32 against 64 with as many steps (two passes, not four), and the chance of 22 of 32 by luck alone"""
    P = json.load(open(os.path.join(HERE, 'out/pairs.json')))['each']; h, r = np.array(P['healthy']), np.zeros((4, 8))
    for b in BOXES:
        B = Box(b)
        for s in STARTS: m = net(start=s); train(m, B.X, B.y, adam(3e-3), batch=32, passes=2, seed=s); r[b, s] = verdict(m, B.Xh, B.yh)[0]
    return dict(held=summary(r.ravel()), worse=summary((r - h).ravel()), worse_pairs=int((r > h).sum()), by_box=(r - h).mean(1).tolist(), luck22=sum(math.comb(32, k) for k in range(22, 33)) / 2 ** 32)


def twiceloss():
    """sigmoid twice: what the wrong program itself reports on held-out messages, and the correct loss of the same scores"""
    a, c, z0 = [], [], []
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            m = net(start=s); train(m, B.X, B.y, adam(3e-3), loss=twice, seed=s)
            with torch.no_grad(): a.append(float(twice(m, B.Xh, B.yh))); c.append(verdict(m, B.Xh, B.yh)[0]); z0.append(verdict(m, B.Xh, B.yh)[1])
    return dict(own=summary(a), correct=summary(c), right=summary(z0), most_per_message=-math.log(1 - 1 / (1 + math.exp(-1))))


def clues():
    """the leaking network: which clue is it leaning on (shuffle one clue at a time among held-out messages), and why its loss in use is bad"""
    G, U, N = [], [], []
    for b in BOXES:
        B = Box(b); X = t32(np.c_[((B.raw - B.mid) / B.sd), B.b['escalated'].astype(float)]); x, xh = X[B.tr], X[B.te]; use = xh.clone(); use[:, 6] = 0.; u = B.yh == 1
        for s in STARTS:
            m = net(7, start=s); train(m, x, B.y, adam(3e-3), seed=s); a = verdict(m, xh, B.yh)[0]; h = net(start=s); train(h, B.X, B.y, adam(3e-3), seed=s); p = torch.randperm(len(xh), generator=torch.Generator().manual_seed(s)); g = []
            for k in range(7): c = xh.clone(); c[:, k] = c[p, k]; g.append(verdict(m, c, B.yh)[0] - a)
            G.append(g)
            with torch.no_grad(): q, r = torch.sigmoid(m(use)[:, 0]), torch.sigmoid(h(B.Xh)[:, 0])
            U.append([float(q[u].median()), float((q[u] < .05).float().mean()), float(-q[u].log().mean()), float(-(1 - q[~u]).log().mean())]); N.append([float(r[u].median()), float((r[u] < .05).float().mean()), float(-r[u].log().mean()), float(-(1 - r[~u]).log().mean())])
    return dict(loss_added_by_shuffling=np.mean(G, 0).tolist(), smallest_rise_of_leak=float(np.min(np.array(G)[:, 6])), urgent_in_use_median_below05_loss_calmloss=np.mean(U, 0).tolist(), same_without_the_clue=np.mean(N, 0).tolist())


def deep():
    """Part 3's problem: five layers of 100 units, all weights drawn with 0.01; first loss, and does it learn sixteen messages of five kinds?"""
    B = Box(0); r = []
    for s in range(16):
        torch.manual_seed(s); L = []; n = 6
        for _ in range(5): L += [nn.Linear(n, 100), nn.ReLU()]; n = 100
        m = nn.Sequential(*L, nn.Linear(100, 5))
        for q in m:
            if isinstance(q, nn.Linear): nn.init.normal_(q.weight, 0, .01); nn.init.zeros_(q.bias)
        x = B.X[torch.randperm(4000)[:16]]; y = torch.arange(16) % 5; o = torch.optim.Adam(m.parameters(), 3e-3); f = float(F.cross_entropy(m(x), y).detach())
        for _ in range(200): o.zero_grad(); F.cross_entropy(m(x), y).backward(); o.step()
        r.append((f, bool((m(x).argmax(1) == y).all())))
    return dict(first=summary([a[0] for a in r]), all16=sum(a[1] for a in r), of=len(r))


def axis():
    """the guest: scikit-learn's 1,797 handwritten digits, 10 classes; softmax over the classes (dim 1) or, by mistake, over the batch (dim 0)"""
    from sklearn.datasets import load_digits
    d = load_digits(); X = t32(d.data / 16.); Y = torch.tensor(d.target); R = {}
    for s in range(20):
        p = torch.randperm(len(X), generator=torch.Generator().manual_seed(s)); tr, te = p[:1200], p[1200:]
        for bs in (64, 16, 256):
            for dim in (1, 0):
                torch.manual_seed(s); m = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10)); o = torch.optim.Adam(m.parameters(), 3e-3); g = torch.Generator().manual_seed(s); L = []
                for e in range(10):
                    for i in tr[torch.randperm(1200, generator=g)].split(bs):
                        if len(i) < bs: continue
                        z = m(X[i]); l = -torch.log_softmax(z, dim)[torch.arange(len(i)), Y[i]].mean(); o.zero_grad(); l.backward(); o.step(); L.append(float(l.detach()))
                with torch.no_grad(): z = m(X[te]); acc = float((z.argmax(1) == Y[te]).float().mean()); ce = float(F.cross_entropy(z, Y[te]))
                R.setdefault(f'batch {bs}, softmax over {"classes" if dim else "the batch"}', []).append((L[0], np.mean(L[-10:]), acc, ce, L if bs == 64 else None))
    n = lambda r: min(len(a[4]) for a in r)
    return {k: dict(first=summary([a[0] for a in r]), last=summary([a[1] for a in r]), right=summary([a[2] for a in r]), held=summary([a[3] for a in r]), **({'curve': np.median([a[4] for a in r], 0)[::3].tolist()} if r[0][4] else {})) for k, r in R.items()}


def evalmode():
    """BatchNorm and a forgotten eval(): the healthy network with BatchNorm after each sum, judged in eval mode, or in train mode with batches of 2, 8, 64"""
    R = {}
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            torch.manual_seed(s); m = nn.Sequential(nn.Linear(6, 64), nn.BatchNorm1d(64), nn.ReLU(), nn.Linear(64, 64), nn.BatchNorm1d(64), nn.ReLU(), nn.Linear(64, 1)); m.train(); train(m, B.X, B.y, adam(3e-3), seed=s)
            p = torch.randperm(len(B.Xh), generator=torch.Generator().manual_seed(s)); p = p[:len(p) // 64 * 64]; x, y = B.Xh[p], B.yh[p]
            m.eval(); h = verdict(m, x, y); R.setdefault('eval()', []).append(h[:2])
            with torch.no_grad(): one = [float(torch.sigmoid(m(x[:1])))]
            for n in (64, 8, 2):
                c = copy.deepcopy(m); c.train()
                with torch.no_grad(): z = torch.cat([c(x[i:i + n])[:, 0] for i in range(0, len(x), n)])
                R.setdefault(f'train(), batches of {n}', []).append((float(bce(z, y)), float(((z > 0) == (y > .5)).float().mean())))
    return {k: dict(held=summary([a[0] for a in r]), right=summary([a[1] for a in r]), worse=sum(a[0] > e[0] for a, e in zip(r, R['eval()']))) for k, r in R.items()}


def leak():
    """the clue "was escalated" (written after somebody had read the message): tested the same way, and in use, where it is not written yet"""
    R = []
    for b in BOXES:
        B = Box(b); e = B.b['escalated'].astype(float); X = t32(np.c_[((B.raw - B.mid) / B.sd), e]); x, xh = X[B.tr], X[B.te]; use = xh.clone(); use[:, 6] = 0.
        for s in STARTS:
            m = net(7, start=s); train(m, x, B.y, adam(3e-3), seed=s); a, u = verdict(m, xh, B.yh), verdict(m, use, B.yh); h = net(start=s); train(h, B.X, B.y, adam(3e-3), seed=s); c = verdict(h, B.Xh, B.yh)
            R.append((*a[:2], *u[:2], *c[:2]))
    k = ['test loss', 'test right', 'use loss', 'use right', 'without loss', 'without right']; best = [float(((B.b['p'][B.te] > .5) == B.b['urgent'][B.te]).mean()) for B in map(Box, BOXES)]
    return {**{n: summary([r[i] for r in R]) for i, n in enumerate(k)}, 'best possible right': best, 'use worse than without': sum(r[2] > r[4] for r in R)}


def pairs():
    """changes to the healthy run, 32 pairs (same start, same order of batches); and the healthy run against itself with another start"""
    def share_start(m, B):
        with torch.no_grad(): m[4].bias.fill_(math.log(B.share / (1 - B.share)))
        return m
    V = {'healthy': {}, 'step 0.001': dict(lr=1e-3), 'step 0.01': dict(lr=1e-2), 'batch 32': dict(batch=32), 'batch 256': dict(batch=256), '128 units': dict(width=128), '32 units': dict(width=32), 'last base at the share': dict(share=True), 'step 0.01 and batch 32': dict(lr=1e-2, batch=32), 'step 0.01 and batch 256': dict(lr=1e-2, batch=256), 'step 0.001 and batch 256': dict(lr=1e-3, batch=256), 'weight decay 0.01': dict(wd=.01), '8 passes': dict(passes=8), '8 passes, step 0.001': dict(passes=8, lr=1e-3), 'step 0.01, 8 passes': dict(passes=8, lr=1e-2)}
    H = {k: np.zeros((4, 8)) for k in V}
    for b in BOXES:
        B = Box(b)
        for s in STARTS:
            for k, v in V.items():
                m = net(width=v.get('width', 64), start=s); m = share_start(m, B) if v.get('share') else m; train(m, B.X, B.y, lambda m: torch.optim.AdamW(m.parameters(), v.get('lr', 3e-3), weight_decay=v.get('wd', 0.)), batch=v.get('batch', 64), passes=v.get('passes', 4), seed=s); H[k][b, s] = verdict(m, B.Xh, B.yh)[0]
    h = H['healthy']; two = [abs(h[b, i] - h[b, j]) for b in BOXES for i in STARTS for j in range(i)]
    return {'each': {k: v.tolist() for k, v in H.items()}, 'against healthy': {k: dict(held=float(v.mean()), gain=summary((h - v).ravel()), wins=int((v < h).sum()), by_box=(h - v).mean(1).tolist()) for k, v in H.items()}, 'two starts of the healthy run differ by': summary(two), 'sd of starts in a box': float(np.sqrt(h.var(1, ddof=1).mean()))}


def steps256():
    """batches of 256 with as many steps as the healthy run (16 passes instead of 4): is the missing number of steps what batch 256 costs?"""
    P = json.load(open(os.path.join(HERE, 'out/pairs.json')))['each']; r = np.zeros((4, 8))
    for b in BOXES:
        B = Box(b)
        for s in STARTS: m = net(start=s); train(m, B.X, B.y, adam(3e-3), batch=256, passes=16, seed=s); r[b, s] = verdict(m, B.Xh, B.yh)[0]
    return dict(held=summary(r.ravel()), better_than_healthy=int((r < np.array(P['healthy'])).sum()), better_than_4_passes=int((r < np.array(P['batch 256'])).sum()))


def unknown():
    """run B from start to finish: the shape of the loss, the loss of a perfect prediction, and the fixed run"""
    B = Box(0); m = net(start=0); i = torch.arange(64); z = m(B.X[i]); y = B.y[i]; table = F.softplus(z) - y * z; sure = 20 * (2 * y - 1)
    f = lambda z, y: float((F.softplus(z) - y * z).mean()); return dict(shape=list(table.shape), perfect_wrong=f(sure[:, None], y), perfect_right=f(sure, y), urgent=int(y.sum()))


def batch16():
    """sixteen training messages of inbox 0 as the network gets them, turned back into clues, with their labels and shuffled ones"""
    B = Box(0); y2 = faults_of(B, 0)['labels shuffled']['y']; out = {}
    for name, y in (('right', B.y), ('shuffled', y2)):
        j = sixteen(y, 0); out[name] = [[*np.round(B.X[k].numpy() * B.sd + B.mid, 1).tolist(), int(y[k]), int(B.y[k]), float(B.b['p'][B.tr][k])] for k in j.tolist()]
    out['of the messages marked urgent, average chance'] = [float(B.b['p'][B.tr][np.asarray(y) == 1].mean()) for y in (B.y, y2)]; out['scaled mean, sd'] = [B.X.mean(0).tolist(), B.X.std(0).tolist()]; out['raw mean, sd'] = [B.mid.tolist(), B.sd.tolist()]
    return out


def blocks():
    """runs the code printed on the page (build_it.py) block by block, in one namespace, and keeps its output"""
    import contextlib, io, re
    src = open(os.path.join(HERE, 'build_it.py')).read(); ns, out = {}, {}
    for n, code in re.findall(r'# --- (\d+)\n(.*?)(?=# --- |\Z)', src, re.S):
        f = io.StringIO()
        with contextlib.redirect_stdout(f): exec(code, ns)
        out['b' + n] = dict(code=code, out=f.getvalue())
    return out


def shares():
    """loss of "always the share" on each inbox, training and held-out; and how often a single pair of runs with different starts misleads"""
    B = [Box(b) for b in BOXES]; H = lambda q: -(q * math.log(q) + (1 - q) * math.log(1 - q)); P = json.load(open(os.path.join(HERE, 'out/pairs.json')))['each']; out = {}
    for k in ('batch 32', 'step 0.01', 'batch 256', 'step 0.001'):
        w = [P[k][b][i] < P['healthy'][b][j] for b in BOXES for i in STARTS for j in STARTS if i != j]; out[k] = [sum(w), len(w)]
    return dict(share=[b.share for b in B], train=[H(b.share) for b in B], held=[b.constant for b in B], calm=[float((b.yh == 0).float().mean()) for b in B], single_run_says_better=out)


def bylabel():
    """average hours and marks of the messages marked urgent and not, with the right labels and with shuffled ones; the pairs of section 4"""
    B = Box(0); y2 = faults_of(B, 0)['labels shuffled']['y']; r = B.raw[B.tr]; F1 = json.load(open(os.path.join(HERE, 'out/faults.json'))); A, C = F1['gradients never cleared'], F1['the same, cleared']
    return {n: dict(hours=[float(r[np.asarray(y) == v, 1].mean()) for v in (1, 0)], marks=[float(r[np.asarray(y) == v, 2].mean()) for v in (1, 0)], days=[float(r[np.asarray(y) == v, 3].mean()) for v in (1, 0)]) for n, y in (('right', B.y), ('shuffled', y2))} | {'never cleared worse in pairs': int(sum(a > c for a, c in zip(A['held each'], C['held each']))), 'words': B.b.get('clues', '') if isinstance(B.b.get('clues', ''), str) else ''}


def page():
    """writes parts/22_js_dt_data.js from out/*.json"""
    J = {n: json.load(open(os.path.join(HERE, f'out/{n}.json'))) for n in ('faults', 'onebatch', 'pairs')}; r = lambda v: [round(x, 3) if x < 50 else round(x) for x in v]
    names = dict(ok='healthy', shuf='labels shuffled', dead='dead units', big='step too large', small='step too small', sorted='sorted, never shuffled', noz='gradients never cleared', clr='the same, cleared', bc='scores (64, 1), labels (64,)')
    D = dict(curve={k: r(J['faults'][n]['curve']) for k, n in names.items()}, one={k: r(J['onebatch'][n]['curve']) for k, n in names.items() if k in ('ok', 'shuf', 'dead', 'bc')}, pairs={k: [round(x, 4) for b in J['pairs']['each'][n] for x in b] for k, n in (('ok', 'healthy'), ('b32', 'batch 32'))})
    open(os.path.join(HERE, 'parts/22_js_dt_data.js'), 'w').write('// Written by compute.py page from out/*.json; do not edit by hand.\nwindow.DTD=' + json.dumps(D, separators=(',', ':')) + ';\n')


def short(v):
    if isinstance(v, dict): return {str(k): short(u) for k, u in v.items()}
    if isinstance(v, (list, tuple)): return [short(u) for u in v]
    return float(f'{v:.5g}') if isinstance(v, (float, np.floating)) else (int(v) if isinstance(v, np.integer) else v)


if __name__ == '__main__':
    for n in sys.argv[1:]:
        v = globals()[n]()
        if v is None: continue                                 # page writes a part, not a result
        json.dump(short(v), open(os.path.join(HERE, f'out/{n}.json'), 'w'), separators=(',', ':')); print('out/' + n + '.json', os.path.getsize(os.path.join(HERE, f'out/{n}.json')))
