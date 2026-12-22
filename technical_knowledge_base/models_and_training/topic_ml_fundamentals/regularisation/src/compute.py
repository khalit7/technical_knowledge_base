"""Lesson 10: everything the Reading tab measures on the simulated inbox. Writes out/<name>.json, one file per experiment.
   CUDA_VISIBLE_DEVICES="" ~/kb_data/mlf/venv/bin/python -B compute.py runs choose forget augment ...      (three processes of one thread each)
One draw = a new shop: an inbox of 3,000 (../../src/world/inbox.py, seed 400 + draw), 300 of its messages marked, and a random start. 30 draws.
Of the 300, 60 (all messages of some customers) are the validation set and 240 the training set. The held-out messages are another inbox of 8,000 (seed 901).
The network: six standardised clues, two hidden layers of 440 ReLU units, one score (197,561 numbers). AdamW, step size 0.001, batches of 64, 60 passes, weight decay 0 unless named.
The same draw gives every method the same messages, the same start and the same batches, so methods are compared in pairs. Losses come from the scores in double precision: nothing is clipped."""
import json, math, os, sys, time
from multiprocessing import Pool
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ['OMP_NUM_THREADS'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(HERE, '../../src/world'))
import numpy as np, torch
from torch import nn
from inbox import make_inbox, best_possible
bce = nn.functional.binary_cross_entropy_with_logits
DRAWS, PASSES = 30, 60
SHOPS = [6, 0, 1]                                    # the three shops of the figure on early stopping
SHOP = 6                                             # the shop whose single messages the page shows: its losses at passes 14 and 60 are nearest to the means of the 30
DECAY = [.01, .1, .3, 1, 3, 10, 30, 100]; DROP = [.1, .2, .3, .5, .7, .8, .9]
_D = {}


def shop(s):
    """clues, labels and three index lists: training (240), validation (60), and all 3,000. The 300 are fit + val. big: the held-out inbox"""
    if s not in _D:
        b = make_inbox(3000, seed=400 + s); r = np.random.default_rng([10, s]); i = r.permutation(3000)[:300]; c = b['customer'][i]; val = []
        for u in r.permutation(np.unique(c)):
            k = np.flatnonzero(c == u)
            if len(val) + len(k) <= 60: val += list(k)
        assert len(val) == 60; m = np.zeros(300, bool); m[val] = True; _D[s] = b, i[~m], i[m]
    if 'big' not in _D: _D['big'] = make_inbox(8000, seed=901)
    return _D[s] + (_D['big'],)


def tensors(s, idx):
    """standardised with the messages trained on; returns a function rows of clues -> tensor"""
    b, _, _, big = shop(s); m, d = b['X'][idx].mean(0), b['X'][idx].std(0); return lambda X: torch.tensor((X - m) / d, dtype=torch.float32)


def net(drop=0., wide=440, deep=2):
    m = []
    for a in [6] + [wide] * (deep - 1): m += [nn.Linear(a, wide), nn.ReLU()] + ([nn.Dropout(drop)] if drop else [])
    return nn.Sequential(*m, nn.Linear(wide, 1))


def scores(m, X, mode='eval'):
    getattr(m, mode)()
    with torch.no_grad(): return m(X)[:, 0].double()


def judge(z, y): return [float(bce(z, y)), float(((z > 0) == (y > .5)).double().mean())]


def one(j):
    """j: draw s, part ('fit' = 240 messages with the 60 as validation, 'all' = the 300, 'ten' = the 3,000, 'tenfit' = about 2,400 of the 3,000, whole customers, with the other 600 as validation), decay, drop, wide, passes, curve (score after every pass), at (judge only after these passes), lr, without (clues held at their mean, which deletes them), swap (clues mixed among messages, see augment), jitter"""
    torch.set_num_threads(1); g = dict(part='fit', decay=0., drop=0., wide=440, passes=PASSES, curve=1, swap=(), rate=0., jitter=0., keep=0, batch=64, lr=1e-3, without=(), at=()) | j; s = g['s']; b, fit, val, big = shop(s)
    if g['part'] == 'tenfit': r = np.random.default_rng([11, s]); h = np.isin(b['customer'], (u := r.permutation(np.unique(b['customer'])))[:len(u) // 5]); fit, val = np.flatnonzero(~h), np.flatnonzero(h)
    idx = {'fit': fit, 'tenfit': fit, 'all': np.r_[fit, val], 'ten': np.arange(3000)}[g['part']]; f0 = tensors(s, idx); f = lambda X: f0(X) * torch.tensor([0. if c in g['without'] else 1. for c in range(6)]); D = lambda bx, i: (f(bx['X'][i]), torch.tensor(bx['urgent'][i], dtype=torch.float64)); TR, VA, TE = D(b, idx), D(b, val), D(big, np.arange(8000))
    torch.manual_seed(1000 + s); m = net(g['drop'], g['wide']); o = torch.optim.AdamW(m.parameters(), lr=g['lr'], weight_decay=g['decay']); R = torch.Generator().manual_seed(s); A = torch.Generator().manual_seed(77 + s); C = []; y = TR[1].float()
    for e in range(g['passes']):
        m.train(); X = TR[0]
        if g['rate']:
            X = X.clone()
            for c in g['swap']: h = torch.rand(len(X), generator=A) < g['rate']; X[h, c] = TR[0][torch.randint(len(X), (int(h.sum()),), generator=A), c]
        if g['jitter']: X = X + g['jitter'] * torch.randn(X.shape, generator=A)
        for i in torch.randperm(len(y), generator=R).split(g['batch']): o.zero_grad(); bce(m(X[i])[:, 0], y[i]).backward(); o.step()
        if e + 1 in g['at'] or (g['curve'] and not g['at']) or e == g['passes'] - 1: C.append(judge(scores(m, TR[0]), TR[1]) + judge(scores(m, VA[0]), VA[1]) + judge(scores(m, TE[0]), TE[1]))
    z = scores(m, TE[0]); W = [l.weight for l in m if isinstance(l, nn.Linear)]
    extra = dict(size=[float((w.detach() ** 2).mean() ** .5) for w in W], score=float(z.abs().mean()), sure_wrong=float((((z > 0) != (TE[1] > .5)) & (torch.sigmoid(z.abs()) > .99)).double().mean()))
    if g['keep']: extra['z'] = z.tolist()
    return dict(j=j, C=C, **extra)


def grid(cells, draws=DRAWS):
    J = [dict(c, s=s) for c in cells for s in range(draws)]
    with Pool(3) as p: R = p.map(one, J, chunksize=2)
    return [R[k * draws:(k + 1) * draws] for k in range(len(cells))]


def save(n, d): json.dump(d, open(os.path.join(HERE, 'out', n + '.json'), 'w'))
def load(n): return json.load(open(os.path.join(HERE, 'out', n + '.json')))
RAW = os.path.expanduser('~/kb_data/mlf/review_work/l10/run/')
def raw(n, d=None):
    if d is None: return json.load(open(RAW + n + '.json'))
    json.dump(d, open(RAW + n + '.json', 'w'))


def runs():
    """every strength of decay and dropout, trained on the 240 and on all 300; ten times the messages; a small network"""
    cells = [dict(part=p, **k) for p in ('fit', 'all') for k in [{}] + [dict(decay=d) for d in DECAY] + [dict(drop=d) for d in DROP]] + [dict(part='ten'), dict(part='all', wide=8), dict(part='fit', wide=8)]
    raw('runs', [[c, r] for c, r in zip(cells, grid(cells))])


def more():
    """two brakes together; clues mixed among messages (length and earlier messages, which the rule ignores; account age, which it needs); small random changes of every clue"""
    cells = [dict(part=p, **k) for p in ('fit', 'all') for k in [dict(decay=a, drop=d) for a in (1, 3, 10) for d in (.3, .5, .7)] + [dict(swap=(0, 5), rate=r) for r in (.25, .5, 1.)] + [dict(swap=(3,), rate=r) for r in (.25, .5)] + [dict(jitter=a) for a in (.1, .2, .3, .5, .8)] + [dict(swap=(0, 5), rate=1., drop=d) for d in (.5, .7)]]
    raw('more', [[c, r] for c, r in zip(cells, grid(cells))])


def _other(s):
    """trees (rounds chosen on the 60, then trained again on the 300) and a line; and the network with all scores divided by one number T, fitted on the 60"""
    import lightgbm as lgb, warnings; warnings.filterwarnings('ignore'); from sklearn.linear_model import LogisticRegression; from scipy.optimize import minimize_scalar
    torch.set_num_threads(1); b, fit, val, big = shop(s); y = b['urgent']; Y = torch.tensor(big['urgent'], dtype=torch.float64); logit = lambda q: torch.tensor(np.log(q) - np.log1p(-q)); T = lambda n: lgb.LGBMClassifier(n_estimators=n, learning_rate=.05, num_leaves=8, min_child_samples=10, verbose=-1, n_jobs=1, deterministic=True, force_row_wise=True)
    m = T(300).fit(b['X'][fit], y[fit]); L = [float(bce(logit(m.predict_proba(b['X'][val], num_iteration=k)[:, 1]), torch.tensor(y[val], dtype=torch.float64))) for k in range(5, 301, 5)]; n = 5 * (int(np.argmin(L)) + 1); a = np.r_[fit, val]; out = {'trees': judge(logit(T(n).fit(b['X'][a], y[a]).predict_proba(big['X'])[:, 1]), Y) + [n], 'trees, 60 rounds': judge(logit(T(60).fit(b['X'][a], y[a]).predict_proba(big['X'])[:, 1]), Y)}
    f = tensors(s, a); q = LogisticRegression(C=1e4, max_iter=5000).fit(f(b['X'][a]).numpy(), y[a]).predict_proba(f(big['X']).numpy())[:, 1]; out['line'] = judge(logit(q.astype(float)), Y); z = torch.full((8000,), float(np.log(y[a].mean() / (1 - y[a].mean()))), dtype=torch.float64); out['always the share'] = judge(z, Y) + [float(y[a].mean())]
    f = tensors(s, fit); torch.manual_seed(1000 + s); n_ = net(); o = torch.optim.AdamW(n_.parameters(), lr=1e-3, weight_decay=0.); R = torch.Generator().manual_seed(s); X, t = f(b['X'][fit]), torch.tensor(y[fit], dtype=torch.float32)
    for e in range(PASSES):
        for i in torch.randperm(240, generator=R).split(64): o.zero_grad(); bce(n_(X[i])[:, 0], t[i]).backward(); o.step()
    zv, zt = scores(n_, f(b['X'][val])), scores(n_, f(big['X'])); best = lambda z, y: float(np.exp(minimize_scalar(lambda u: float(bce(z / np.exp(u), y)), bounds=(-2, 5), method='bounded').x)); Tv, To = best(zv, torch.tensor(y[val], dtype=torch.float64)), best(zt, Y)
    out['divided'] = [judge(zt, Y)[0], judge(zt / Tv, Y)[0], judge(zt / To, Y)[0], Tv, To]; return out


def other():
    with Pool(3) as p: save('other', p.map(_other, range(DRAWS)))


def _track(s):
    """the network without any brake on the 300: after every pass the price of right and wrong answers and the usual size of a score; for one shop every held-out score. Also the messages whose label is the unlikely one, how many of them are fitted. And the network with half of the units dropped, judged in eval and in train mode"""
    torch.set_num_threads(1); b, fit, val, big = shop(s); a = np.r_[fit, val]; f = tensors(s, a); X, t, V, Y = f(b['X'][a]), torch.tensor(b['urgent'][a], dtype=torch.float32), f(big['X']), torch.tensor(big['urgent'], dtype=torch.float64); out = {}
    for d in (0., .5):
        torch.manual_seed(1000 + s); m = net(d); o = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0.); R = torch.Generator().manual_seed(s); P, Z = [], []; P.append([float((w.detach() ** 2).mean() ** .5) for w in ((m[0].weight, m[2].weight, m[4].weight) if not d else ())] + [0.] * 10)
        for e in range(PASSES):
            m.train()
            for i in torch.randperm(300, generator=R).split(64): o.zero_grad(); bce(m(X[i])[:, 0], t[i]).backward(); o.step()
            if not d:
                z = scores(m, V); l = bce(z, Y, reduction='none'); ok = (z > 0) == (Y > .5); zt = scores(m, X); P.append([float((w.detach() ** 2).mean() ** .5) for w in (m[0].weight, m[2].weight, m[4].weight)] + [float(ok.double().mean()), float(l[ok].mean()), float(l[~ok].mean()), float(z.abs().median()), float(zt.abs().median()), float(z.abs()[~ok].median())])
                odd = torch.tensor((b['p'][a] > .5) != (b['urgent'][a] > .5)); fit_ = (zt > 0) == (t > .5); P[-1] += [float(odd.sum()), float(fit_[odd].double().mean()), float(fit_[~odd].double().mean()), float(z.abs().mean())]
                if s == SHOP: Z.append([round(v, 4) for v in z.tolist()])
        if not d: out['passes'], out['z'] = P, Z
        else:
            torch.manual_seed(5); again = [scores(m, V, 'train') for _ in range(5)]; out['forgot'] = [judge(scores(m, V), Y), judge(again[0], Y)]; ev = torch.sigmoid(scores(m, V))
            if s == SHOP: out['five'] = [[round(float(torch.sigmoid(z[k])), 4) for z in again] + [round(float(ev[k]), 4)] for k in range(200)]
    return out


def track():
    with Pool(3) as p: raw('track', p.map(_track, range(DRAWS)))


def ten():
    """ten times the messages, with weight decay; 'tenfit' keeps a fifth of the customers for choosing"""
    cells = [dict(part='tenfit')] + [dict(part=p, decay=d) for p in ('tenfit', 'ten') for d in (1, 3, 10)]; raw('ten', [[c, r] for c, r in zip(cells, grid(cells))])


def choose():
    """for every draw and method the strength with the lowest loss on the 60 (last pass), then the network trained on all 300 with it. Writes out/results.json"""
    from collections import Counter
    key = lambda c: json.dumps({k: v for k, v in c.items() if k != 'part'}, sort_keys=True); G = {}
    for n in ('runs', 'more', 'ten', 'round1', 'tengrid'):
        for c, r in raw(n): G[c['part'], key(c)] = (np.array([x['C'] for x in r]), r)
    end = lambda k, p='all': G[p, key(k)][0][:, -1, 4:6]; no = end({}); ix = np.arange(DRAWS); D, P = [dict(decay=d) for d in DECAY], [dict(drop=d) for d in DROP + [.95]]; B = [dict(decay=a, drop=d) for a in (1, 3, 10) for d in (.3, .5, .7)]; S = [dict(swap=(0, 5), rate=r) for r in (.05, .1, .25, .4, .5, .6, .75, 1.)]; J = [dict(jitter=a) for a in (.1, .2, .3, .5, .8)]
    def pick(L):
        v = np.array([G['fit', key(k)][0][:, -1, 2] for k in L]).argmin(0); return [L[i] for i in v], np.array([end(L[i])[s] for s, i in enumerate(v)]), np.array([end(L[i], 'fit')[s] for s, i in enumerate(v)])
    f = G['fit', key({})][0]; n = G['all', key({})][0]; stop = f[:, :, 2].argmin(1); M = {'nothing': no}
    for name, L in (('decay', D), ('drop', P), ('both', B), ('swap', S), ('jitter', J)): M[name] = pick(L if name == 'both' else [{}] + L)[1]
    o = load('other'); M['stop'] = f[ix, stop][:, 4:6]; M['stop, again on 300'] = n[ix, stop][:, 4:6]; M['small, as the others'] = end(dict(wide=8)); SM = [(l, p) for l in (1e-3, 3e-3, 1e-2) for p in range(3)]; sg = lambda q: np.array([G[q, key(dict(wide=8, lr=l, passes=600, at=(60, 200, 600)))][0][:, p] for l, p in SM]); sv = sg('fit')[:, :, 2].argmin(0); M['small'] = sg('all')[sv, ix][:, 4:6]; M['trees'] = np.array([x['trees'][:2] for x in o]); M['line'] = np.array([x['line'] for x in o]); M['ten'] = end({}, 'ten'); M['share'] = np.array([x['always the share'][:2] for x in o])
    for d in (1, 3, 10): M[f'ten, decay {d}'] = end(dict(decay=d), 'ten')
    t = G['tenfit', key({})][0]; M['ten, stop'] = t[ix, t[:, :, 2].argmin(1)][:, 4:6]; T3 = [{}] + D; v = np.array([G['tenfit', key(k)][0][:, -1, 2] for k in T3]).argmin(0); M['ten, decay'] = np.array([end(T3[i], 'ten')[s] for s, i in enumerate(v)])
    M['fixed pass 14 (hindsight)'] = n[:, 13, 4:6]; M['divided'] = np.array([x[1:3] for x in load('odd')['divided']]); M['clues deleted'] = end(dict(without=(0, 5))); M['swap all'] = end(dict(swap=(0, 5), rate=1.)); M['nothing on 240'] = f[:, -1, 4:6]
    CT = [T3[i].get('decay', 0) for i in v]; M['swap age .25'], M['swap age .5'] = end(dict(swap=(3,), rate=.25)), end(dict(swap=(3,), rate=.5)); M['swap 1, drop .5'] = end(dict(swap=(0, 5), rate=1., drop=.5))
    row = lambda a: dict(loss=float(a[:, 0].mean()), sd=float(a[:, 0].std(ddof=1)), acc=float(a[:, 1].mean()), beats=int((a[:, 0] < no[:, 0]).sum()), each=[round(float(v), 4) for v in a[:, 0]])
    out = dict(methods={k: row(v) for k, v in M.items()}, chosen={k: sorted(json.dumps(c) for c in pick(L if k == 'both' else [{}] + L)[0]) for k, L in (('decay', D), ('drop', P), ('both', B), ('swap', S), ('jitter', J))}, on240={k: float(pick([{}] + L)[2][:, 0].mean()) for k, L in (('decay', D), ('drop', P))}, pairs={}, stop=(stop + 1).tolist(), curve=dict(train=n[:, :, 0].mean(0).round(4).tolist(), held=n[:, :, 4].mean(0).round(4).tolist(), train_acc=n[:, :, 1].mean(0).round(4).tolist(), acc=n[:, :, 5].mean(0).round(4).tolist()))
    out['chosen']['ten, decay'] = sorted(CT); out['chosen']['small'] = sorted([SM[i][0], (60, 200, 600)[SM[i][1]]] for i in sv); out['steps'] = {n: row(G[p, key(k)][0][:, -1, 4:6]) for n, p, k in (('300, decay 1, 600 passes', 'all', dict(decay=1, passes=600, curve=0)), ('3000, decay 1, 6 passes', 'ten', dict(decay=1, passes=6, curve=0)), ('3000, decay 10, 6 passes', 'ten', dict(decay=10, passes=6, curve=0)))}; out['two brakes'] = {f'{a} and {d}': int((end(dict(decay=a, drop=d))[:, 0] < end(dict(decay=a))[:, 0]).sum()) for a in (1, 3, 10) for d in (.3, .5, .7)}; h = lambda k, p='ten': G[p, key(k)][0][:, -1, 4]; out['3000, 6 passes: 1 < 10'] = int((h(dict(decay=1, passes=6, curve=0)) < h(dict(decay=10, passes=6, curve=0))).sum()); g = lambda L: [int((end(k)[:, 1] < no[:, 1]).sum()) for k in L]; out['fewer right than nothing'] = dict(swap=g(S), age=g([dict(swap=(3,), rate=r) for r in (.25, .5)]), jitter=g(J)); out['trees 60 < decay'] = int((np.array([x['trees, 60 rounds'][0] for x in o]) < M['decay'][:, 0]).sum()); out['trees 60'] = float(np.mean([x['trees, 60 rounds'][0] for x in o]))
    out['curve240'] = f[:, :, 4].mean(0).round(4).tolist(); out['shops'] = [dict(val=f[s, :, 2].round(4).tolist(), held=f[s, :, 4].round(4).tolist()) for s in range(DRAWS)]
    for a, b in (('decay', 'drop'), ('decay', 'stop'), ('drop', 'stop'), ('both', 'decay'), ('decay', 'small'), ('trees', 'decay'), ('ten', 'decay'), ('trees', 'ten'), ('decay', 'stop, again on 300'), ('drop', 'stop, again on 300'), ('ten, decay', 'decay'), ('ten, decay', 'trees'), ('ten, stop', 'decay'), ('nothing', 'share'), ('line', 'nothing'), ('decay', 'line'), ('trees', 'both'), ('swap', 'nothing'), ('jitter', 'nothing'), ('decay', 'jitter'), ('swap all', 'clues deleted'), ('clues deleted', 'nothing'), ('divided', 'nothing'), ('decay', 'divided'), ('drop', 'divided'), ('stop, again on 300', 'divided'), ('decay', 'swap'), ('divided', 'stop, again on 300'), ('small', 'nothing'), ('both', 'drop')): out['pairs'][f'{a} < {b}'] = int((M[a][:, 0] < M[b][:, 0]).sum())
    out['tune'] = [[k, *row(end(k)).values(), float(np.mean([x['score'] for x in G['all', key(k)][1]])), float(np.mean([x['size'][0] for x in G['all', key(k)][1]])), G['all', key(k)][0][:, -1, 0].mean()] for k in [{}] + D + P + B + S + J + [dict(swap=(3,), rate=r) for r in (.25, .5)] + [dict(swap=(0, 5), rate=1., drop=d) for d in (.5, .7)]]
    print(out['steps'], out['two brakes'], out['3000, 6 passes: 1 < 10'], Counter(map(str, out['chosen']['small'])), sep='\n'); W = []
    for q in (1, 2, 3, 5, 10, 20):
        r = []
        for s in range(DRAWS):
            b, k = 9, 0
            for e in range(PASSES):
                if f[s, e, 2] < b: b, k = f[s, e, 2], e
                elif e - k >= q: break
            r.append([f[s, k, 4], k + 1, e + 1])
        W.append([q, *np.mean(r, 0).tolist()])
    out['patience'] = W; save('results', out)
    for k, v in out['methods'].items(): print(k.ljust(20), *(f'{v[x]:.4f}' for x in ('loss', 'sd', 'acc')), v['beats'])
    for t in out['tune']: print(json.dumps(t[0]).ljust(40), *(f'{v:.4f}' for v in t[1:4]), t[4], *(f'{v:.3f}' for v in t[6:]))
    print(out['chosen']['ten, decay'], out['fewer right than nothing'], out['trees 60 < decay'], out['trees 60'], out['pairs'], out['on240'], {k: Counter(map(str, v)) for k, v in out['chosen'].items()}, W, sep='\n')


def blocks():
    """runs the code printed in Build it"""
    import contextlib, io, re, warnings
    src = open(os.path.join(HERE, 'build_it.py')).read(); out = {}; torch.set_num_threads(1)
    for k, c in re.findall(r'^# --- (\d+)\n(.*?)(?=^# --- |\Z)', src, flags=re.S | re.M):
        b = io.StringIO()
        with contextlib.redirect_stdout(b), warnings.catch_warnings(record=True) as W: warnings.simplefilter('always'); exec(compile(c, 'block ' + k, 'exec'), {})
        out[k] = {'code': c, 'out': b.getvalue(), 'warnings': [str(w.message)[:200] for w in W]}
    json.dump(out, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); print(*(v['out'] + str(v['warnings']) for v in out.values()), sep='\n')


PICK = [[90, 'urgent (A)'], [1471, 'urgent (B)'], [775, 'not urgent (C)']]      # three held-out messages of shop SHOP for the first figure: [index, name on the page]


def facts():
    """from track: weight sizes, the two parts of the held-out loss, unlikely labels, dropout left on. Writes out/facts.json"""
    T = raw('track'); P = np.array([t['passes'] for t in T]); big = make_inbox(8000, seed=901); E = {}
    for e in (0, 1, 14, 60):
        a = P[:, e]; E[e] = dict(sizes=a[:, :3].mean(0).round(4).tolist()) | ({} if e == 0 else dict(right=float(a[:, 3].mean()), price_right=float(a[:, 4].mean()), price_wrong=float(a[:, 5].mean()), part_right=float((a[:, 3] * a[:, 4]).mean()), part_wrong=float(((1 - a[:, 3]) * a[:, 5]).mean()), score_new=float(a[:, 6].mean()), score_train=float(a[:, 7].mean()), unlikely=float(a[:, 9].mean()), unlikely_fitted=float(a[:, 10].mean()), likely_fitted=float(a[:, 11].mean()), score_mean=float(a[:, 12].mean())))
    F = np.array([t['forgot'] for t in T]); b = best_possible(big['p'], big['urgent']); s = float(big['urgent'].mean())
    out = dict(passes=E, forgot=dict(eval=float(F[:, 0, 0].mean()), train=float(F[:, 1, 0].mean()), worse=int((F[:, 1, 0] > F[:, 0, 0]).sum())), share_new=s, share_loss=float(-(s * math.log(s) + (1 - s) * math.log(1 - s))), best={k: (float(v) if not isinstance(v, dict) else {a: float(c) for a, c in v.items()}) for k, v in b.items()} if isinstance(b, dict) else [float(x) for x in np.ravel(b)])
    save('facts', out); print(json.dumps(out, indent=1))


def page():
    """what the figures draw: parts/70_js_rg_data.js"""
    R, T = load('results'), raw('track'); Z = np.array(T[SHOP]['z']); big = make_inbox(8000, seed=901); M = R['methods']; r3 = lambda v: [round(float(x), 3) for x in v]
    side = [('nothing', 'nothing'), ('stop, again on 300', 'early stopping'), ('drop', 'dropout'), ('divided', 'scores divided'), ('decay', 'weight decay'), ('both', 'decay and dropout'), ('swap', 'changed copies'), ('trees', 'boosted trees'), ('ten, decay', '3,000 messages, decay')]
    aug = [('nothing', 'nothing changed'), ('swap', 'length, earlier messages'), ('swap age .25', 'account age')]
    f = lambda L: [dict(name=n, each=r3(M[k]['each']), mean=round(M[k]['loss'], 3)) for k, n in L]; S, A = f(side), f(aug); S[0]['c'] = A[0]['c'] = 'var(--c2)'; S[-1]['c'] = S[-2]['c'] = 'var(--c3)'; A[-1]['c'] = 'var(--c4)'
    shops = [dict(R['shops'][s], stop=R['stop'][s], best=int(np.argmin(R['shops'][s]['held'])) + 1) for s in SHOPS]
    out = dict(train=r3(R['curve']['train']), held=r3(R['curve']['held']), share=round(M['share']['loss'], 3), msgs=[dict(name=n, y=int(big['urgent'][i]), q=r3(1 / (1 + np.exp(-Z[:, i])))) for i, n in PICK], shops=[dict(x, val=r3(x['val']), held=r3(x['held'])) for x in shops], decay=[[t[0]['decay'], round(t[1], 4)] for t in R['tune'] if list(t[0]) == ['decay']], side=S, aug=A)
    open(os.path.join(HERE, 'parts/70_js_rg_data.js'), 'w').write('// written by compute.py page\nwindow.RGD=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')


def round1():
    """after the first review: equal grids (nine settings each), the small network with its step size and passes searched, the two clues deleted, decay 1 for ten times the passes, 3,000 messages for as many steps as 300"""
    cells = [dict(part=p, **k) for p in ('fit', 'all') for k in [dict(drop=.95)] + [dict(swap=(0, 5), rate=x) for x in (.05, .1, .4, .6, .75)] + [dict(wide=8, lr=l, passes=600, at=(60, 200, 600)) for l in (1e-3, 3e-3, 1e-2)]] + [dict(part='all', without=(0, 5)), dict(part='all', decay=1, passes=600, curve=0), dict(part='ten', decay=1, passes=6, curve=0), dict(part='ten', decay=10, passes=6, curve=0)]
    raw('round1', [[c, r] for c, r in zip(cells, grid(cells))])


def tengrid():
    """the rest of the decay grid for 3,000 messages"""
    old = []
    for d in (.01, .1, .3, 30, 100): cells = [dict(part=p, decay=d) for p in ('tenfit', 'ten')]; old += [[c, r] for c, r in zip(cells, grid(cells))]; raw('tengrid', old)


TS = (1, 1.5, 2, 2.5, 3, 4, 5, 7, 10)


def _odd(s):
    """Networks on the 300 with nothing, decay 10, dropout 0.7, changed copies of all messages: after passes 1, 14 and 60 the share of unlikely and likely labels agreed with, in training and among new messages, the usual size of the three tables, the score size. Without a brake: which new answers changed side between pass 14 and 60, ROC area. And scores divided by one of nine numbers, chosen on the 60 with the network trained on 240, used on the network trained on 300"""
    from sklearn.metrics import roc_auc_score
    torch.set_num_threads(1); b, fit, val, big = shop(s); a = np.r_[fit, val]; Y = torch.tensor(big['urgent'] > .5); od = lambda bx, i: torch.tensor((bx['p'][i] > .5) != (bx['urgent'][i] > .5)); O1, O2 = od(b, a), od(big, np.arange(8000)); out = {}; yb = Y.double()
    def train(idx, d, w, look, swap=False):
        f = tensors(s, idx); X, t = f(b['X'][idx]), torch.tensor(b['urgent'][idx], dtype=torch.float32); torch.manual_seed(1000 + s); m = net(d); o = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=w); R = torch.Generator().manual_seed(s); A = torch.Generator().manual_seed(77 + s)
        for e in range(PASSES):
            m.train(); U = X.clone()
            for c in (0, 5) if swap else (): U[:, c] = X[torch.randint(len(X), (len(X),), generator=A), c]
            for i in torch.randperm(len(idx), generator=R).split(64): o.zero_grad(); bce(m(U[i])[:, 0], t[i]).backward(); o.step()
            look(e + 1, m, f, X, t)
        return m, f
    for name, d, w in (('nothing', 0., 0.), ('decay 10', 0., 10.), ('drop 0.7', .7, 0.), ('copies, all', 0., 0.)):
        Z = {}
        def look(e, m, f, X, t):
            if e not in (1, 14, 60): return
            z = scores(m, f(big['X'])); tr = (scores(m, X) > 0) == (t > .5); ne = (z > 0) == Y; Z[e] = (z, ne); W = [l.weight.detach() for l in m if isinstance(l, nn.Linear)]
            out[f'{name}, pass {e}'] = [float(tr[O1].double().mean()), float(tr[~O1].double().mean()), float(ne[O2].double().mean()), float(ne[~O2].double().mean()), *[float((x ** 2).mean() ** .5) for x in W], float(z.abs().mean()), roc_auc_score(Y.numpy(), z.numpy())]
        m, f = train(a, d, w, look, name[0] == 'c')
        if name == 'nothing':
            A, B = Z[14][1], Z[60][1]; out['sides'] = [float((A & ~B).double().mean()), float((~A & B).double().mean())]; z3 = Z[60][0]
    m, f = train(fit, 0., 0., lambda *k: None); zv = scores(m, f(b['X'][val])); yv = torch.tensor(b['urgent'][val], dtype=torch.float64); T = TS[int(np.argmin([float(bce(zv / t, yv)) for t in TS]))]; z2 = scores(m, f(big['X'])); out['divided'] = [T, *judge(z3 / T, yb), *judge(z2 / T, yb), *judge(z3, yb)]
    return out


def odd():
    with Pool(3) as p: r = p.map(_odd, range(DRAWS))
    save('odd', dict(mean={k: np.mean([x[k] for x in r], 0).round(4).tolist() for k in r[0]}, divided=[x['divided'] for x in r], auc=[[x[f'nothing, pass {e}'][-1] for e in (14, 60)] for x in r])); d = load('odd'); [print(k, v) for k, v in d['mean'].items()]; print('auc up in', sum(a < b for a, b in d['auc']), np.std([x[1] for x in d['divided']], ddof=1), sorted(x[0] for x in d['divided']))


def twoweights():
    """section 3's two weights under AdamW with decay: clue a on in every message, clue b in 1 of 100, both truly worth 2, squared loss, batches of 64, step size 0.001, 40,000 steps, both start at 0; mean over the second half. 32 random starts. sd: noise of the targets. Also the average slope over its usual size (Adam's m over the root of v), which is the length of a step in units of the step size. Writes out/twoweights.json"""
    torch.set_num_threads(3); out = {}; N, S = 40000, 32; b1, b2, lr = .9, .999, 1e-3; torch.manual_seed(7)
    for sd in (1., .3, 3.):
        L = torch.tensor([.01, .1, 1., 3., 10.]) if sd == 1 else torch.tensor([1., 3., 10.]); K = len(L); w, m, v, A, U = (torch.zeros(K, S, 2) for _ in range(5)); lam = L[:, None, None]
        for t in range(1, N + 1):
            x = torch.stack([torch.ones(S, 64), (torch.rand(S, 64) < .01).float()], -1); y = 2 * x.sum(-1) + sd * torch.randn(S, 64); e = torch.einsum('sbj,ksj->ksb', x, w) - y; g = torch.einsum('ksb,sbj->ksj', e, x) / 64
            w = w * (1 - lr * lam); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g; st = (m / (1 - b1 ** t)) / ((v / (1 - b2 ** t)).sqrt() + 1e-8); w = w - lr * st
            if t > N // 2: A += w; U += -st
        A, U = A / (N // 2), U / (N // 2)
        for k in range(K): out[f'noise {sd:g}, decay {float(L[k]):g}'] = dict(w=A[k].mean(0).round(decimals=4).tolist(), sd=A[k].std(0).round(decimals=4).tolist(), step=U[k].mean(0).round(decimals=4).tolist(), lower=int((A[k, :, 1] < A[k, :, 0]).sum()))
    save('twoweights', out); [print(k, v) for k, v in out.items()]


def _rare(s):
    """does it carry over to the network? One more clue, 0 or 1, that adds 3 to the true score, on in 1 of 2 messages or in 1 of 100 (exactly 3 of the 300). The network as always, decay 0, 1, 3, 10. Returned: how much the clue adds to the network's score, mean over 2,000 new messages"""
    torch.set_num_threads(1); b, fit, val, big = shop(s); a = np.r_[fit, val]; f = tensors(s, a); r = np.random.default_rng([31, s]); X0, V = f(b['X'][a]), f(big['X'][:2000]); lo = np.log(b['p'][a]) - np.log1p(-b['p'][a]); out = []
    for n in (150, 3):
        c = np.zeros(300); c[r.permutation(300)[:n]] = 1; t = torch.tensor(r.random(300) < 1 / (1 + np.exp(-(lo + 3 * c))), dtype=torch.float32); X = torch.cat([X0, torch.tensor(c, dtype=torch.float32)[:, None]], 1)
        for d in (0., 1., 3., 10.):
            torch.manual_seed(1000 + s); m = nn.Sequential(nn.Linear(7, 440), nn.ReLU(), nn.Linear(440, 440), nn.ReLU(), nn.Linear(440, 1)); o = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=d); R = torch.Generator().manual_seed(s)
            for e in range(PASSES):
                for i in torch.randperm(300, generator=R).split(64): o.zero_grad(); bce(m(X[i])[:, 0], t[i]).backward(); o.step()
            with torch.no_grad(): out.append(float((m(torch.cat([V, torch.ones(2000, 1)], 1)) - m(torch.cat([V, torch.zeros(2000, 1)], 1))).mean()))
    return out


def _false(s):
    """why does a false change lower the loss? Account ages mixed for a quarter of the messages, against nothing changed, with the scores of both divided by a number chosen on the 60 (as in odd)"""
    torch.set_num_threads(1); b, fit, val, big = shop(s); Y = torch.tensor(big['urgent'], dtype=torch.float64); yv = torch.tensor(b['urgent'][val], dtype=torch.float64); out = []
    for q in (0., .25):
        z = {}
        for name, idx in (('fit', fit), ('all', np.r_[fit, val])):
            f = tensors(s, idx); X, t = f(b['X'][idx]), torch.tensor(b['urgent'][idx], dtype=torch.float32); torch.manual_seed(1000 + s); m = net(); o = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0.); R = torch.Generator().manual_seed(s); A = torch.Generator().manual_seed(77 + s)
            for e in range(PASSES):
                U = X.clone()
                if q: h = torch.rand(len(X), generator=A) < q; U[h, 3] = X[torch.randint(len(X), (int(h.sum()),), generator=A), 3]
                for i in torch.randperm(len(t), generator=R).split(64): o.zero_grad(); bce(m(U[i])[:, 0], t[i]).backward(); o.step()
            z[name] = scores(m, f(b['X'][val] if name == 'fit' else big['X']))
        T = TS[int(np.argmin([float(bce(z['fit'] / k, yv)) for k in TS]))]; out += [judge(z['all'], Y)[0], judge(z['all'] / T, Y)[0]]
    return out


def round2():
    big = make_inbox(8000, seed=901)
    with Pool(3) as p: a, b = np.array(p.map(_rare, range(DRAWS))), np.array(p.map(_false, range(DRAWS)))
    d = dict(rare=dict(half=a[:, :4].mean(0).round(3).tolist(), one_in_100=a[:, 4:].mean(0).round(3).tolist(), kept_half=(a[:, 3] / a[:, 0]).round(3).tolist(), kept_100=(a[:, 7] / a[:, 4]).round(3).tolist(), each=a.round(3).tolist()), false=dict(mean=b.mean(0).round(4).tolist(), lower_undivided=int((b[:, 2] < b[:, 0]).sum()), lower_divided=int((b[:, 3] < b[:, 1]).sum())), picked=[[n, float(big['p'][i]), int(big['urgent'][i])] for i, n in PICK])
    save('round2', d); print({k: v for k, v in d['rare'].items() if k != 'each'}, d['false'], d['picked'], sep='\n')


if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); globals()[n](); print(n, round(time.time() - t), 's', flush=True)
