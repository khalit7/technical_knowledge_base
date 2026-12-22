"""Every trained number of lesson 12 (convolutional networks). CPU, three threads.
From src/:  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 python -B compute.py main cures photos halves depth near pale inverted keep_near keep_pale keep_inverted prepared arms more filters blocks page
Takes about an hour (near, pale, inverted: 20 minutes each on one thread; run them side by side); "filters blocks page" alone 30 s. Each stage writes out/<stage>.json (ten random starts, each with its own training photos; "sd" is over those ten); "blocks" runs build_it.py; "page" writes parts/22_js_cv_data.js.
One recipe for every network: Adam, step size 0.001, batches of 64, 50 passes over 4,000 photos (3,150 steps), slopes clipped at length 1. With fewer photos the number of steps stays 3,150."""
import copy, contextlib, io, json, os, sys, time
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); N = int(os.environ.setdefault('OMP_NUM_THREADS', '3'))
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '../../src/world'), H]; sys.dont_write_bytecode = True
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
from photos import make_photos
from parcels import marked, make_envelopes
torch.set_num_threads(N)
SEEDS, SHIFTS = range(10), range(-3, 4)
T = lambda P: torch.as_tensor(P, dtype=torch.float32) - .5
pic = lambda: nn.Unflatten(1, (1, 16))
NETS = {
    'conv': lambda: nn.Sequential(pic(), nn.Conv2d(1, 8, 3), nn.ReLU(), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(16, 1)),
    'conv, no pooling': lambda: nn.Sequential(pic(), nn.Conv2d(1, 8, 3), nn.ReLU(), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.Flatten(), nn.Linear(16 * 144, 1)),
    'dense': lambda: dense(128), 'dense, small': lambda: dense(5)}
count = lambda m: sum(p.numel() for p in m.parameters())


def dense(*widths, drop=0.):
    L, n = [nn.Flatten()], 256
    for w in widths: L += [nn.Linear(n, w), nn.ReLU()] + ([nn.Dropout(drop)] if drop else []); n = w
    return nn.Sequential(*L, nn.Linear(n, 1))


def moved(x):
    """Each photo shifted at random by up to 3 pixels, down or up and right or left. The parcel stays inside; the table's edge pixels come back in on the other side."""
    n = len(x); a, b = (torch.randint(-3, 4, (n, 1)) for _ in range(2)); k = torch.arange(16)[None]
    return x[torch.arange(n)[:, None, None], ((k - a) % 16)[:, :, None], ((k - b) % 16)[:, None]]


def fit(m, X, y, passes=50, lr=1e-3, wd=0., aug=False, only=None):
    y = torch.as_tensor(y, dtype=torch.float32); o = torch.optim.AdamW(only or m.parameters(), lr, weight_decay=wd); m.train()
    for _ in range(passes):
        for i in torch.randperm(len(X)).split(64):
            o.zero_grad(); F.binary_cross_entropy_with_logits(m(moved(X[i]) if aug else X[i])[:, 0], y[i]).backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
    return m.eval()


def yes(m, X):
    with torch.no_grad(): return (m(X)[:, 0] > 0).numpy()


right = lambda m, X, t: float((yes(m, X) == (np.asarray(t) > 0)).mean())
ms = lambda v: {'mean': np.mean(v, 0).round(4).tolist(), 'sd': np.std(v, 0, ddof=1).round(4).tolist(), 'runs': np.round(v, 4).tolist()}
HELD = [make_photos(1500, 1000, shift=(0, k)) for k in SHIFTS]; HELD = [(T(P), t) for P, t in HELD]        # the same 1,500 photos, the parcel moved
data = lambda s, n=4000: (lambda P, y: (T(P), y))(*make_photos(n, s))


def main():
    R = {k: [] for k in NETS}
    for s in SEEDS:
        X, y = data(s)
        for k, f in NETS.items(): torch.manual_seed(s); m = fit(f(), X, y); R[k].append([right(m, X, y)] + [right(m, Q, t) for Q, t in HELD])
    return {'columns': ['its own training photos'] + [f'moved {k}' for k in SHIFTS], 'weights and bases': {k: count(f()) for k, f in NETS.items()}, 'share torn in the held-out photos': float(HELD[3][1].mean()), 'right': {k: ms(v) for k, v in R.items()}}


CURES = {'as in the puzzle': {}, 'step size 0.003': dict(lr=3e-3), 'four times as many passes': dict(passes=200), 'weight decay 0.1': dict(wd=.1), 'weight decay 1': dict(wd=1.), 'dropout one half': dict(net=lambda: dense(128, drop=.5)),
         'eight times as wide': dict(net=lambda: dense(1024)), 'two hidden layers of 128': dict(net=lambda: dense(128, 128)), 'moved photos': dict(aug=True), 'moved photos, four times as many passes': dict(aug=True, passes=200)}


def cures():
    R = {k: [] for k in CURES}; W = {}
    for s in SEEDS:
        X, y = data(s)
        for k, a in CURES.items(): a = dict(a); f = a.pop('net', NETS['dense']); torch.manual_seed(s); m = f(); W[k] = count(m); fit(m, X, y, **a); R[k].append([right(m, X, y)] + [right(m, HELD[j][0], HELD[j][1]) for j in (3, 6, 0)])
    return {'columns': ['its own training photos', 'new photos', 'moved 3 right', 'moved 3 left'], 'weights': W, 'right': {k: ms(v) for k, v in R.items()}}


def photos():
    R = {}
    for s in SEEDS:
        X, y = data(s); B, z = data(100 + s, 64000)
        for k in ('conv', 'dense'):
            for n in (125, 500, 1000, 2000, 4000, 16000, 64000):
                if k == 'conv' and n > 4000: continue
                P, l = (X[:n], y[:n]) if n <= 4000 else (B[:n], z[:n]); torch.manual_seed(s); m = fit(NETS[k](), P, l, 50 if n >= 4000 else int(np.ceil(3150 / np.ceil(n / 64)))); R.setdefault(k, {}).setdefault(str(n), []).append([right(m, *HELD[3]), right(m, *HELD[6])])
    return {'columns': ['new photos', 'moved 3 right'], 'right': {k: {n: ms(v) for n, v in d.items()} for k, d in R.items()}}


def halves():
    """Training photos whose tears all lie in the left half (columns 1 to 5 of a parcel 9 or 10 wide); then tears on the left and on the right."""
    R = {k: [] for k in NETS if k != 'dense, small'}; Q = {h: marked(3000, 1000, h) for h in ('left', 'right')}
    for s in SEEDS:
        P, y = marked(4000, s, 'left')
        for k in R:
            torch.manual_seed(s); m = fit(NETS[k](), T(P), y); a = {h: yes(m, T(q)) for h, (q, t) in Q.items()}; R[k].append([a[h][Q[h][1] == 1].mean() for h in Q] + [1 - a['left'][Q['left'][1] == 0].mean()])
    return {'columns': ['tears on the left found', 'tears on the right found', 'untorn parcels passed'], 'share': {k: ms(v) for k, v in R.items()}}


def depth():
    """What one, two and three layers of 3 x 3 filters can see: 3, 5 and 7 pixels across. A tear is 4 pixels long."""
    def net(*c): L, n = [pic()], 1; [L.extend([nn.Conv2d(a, b, 3), nn.ReLU()]) for a, b in zip((1,) + c, c)]; return nn.Sequential(*L, nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(c[-1], 1))
    C = {'one layer of 8': (8,), 'one layer of 115': (115,), 'two layers': (8, 16), 'three layers': (8, 8, 8)}; R = {k: [] for k in C}
    for s in SEEDS:
        X, y = data(s)
        for k, c in C.items(): torch.manual_seed(s); m = fit(net(*c), X, y); R[k].append([right(m, X, y), right(m, *HELD[3])])
    return {'columns': ['its own training photos', 'new photos'], 'weights': {k: count(net(*c)) for k, c in C.items()}, 'right': {k: ms(v) for k, v in R.items()}}


STYLES = {'near': dict(card=.75, table=.35, dark=.20, noise=.10), 'pale': dict(card=.90, table=.60, dark=.55, noise=.08), 'inverted': dict(card=.35, table=.75, dark=.90, noise=.10)}
WAYS = ('from scratch', 'new last layer', 'everything', 'last layer first')
SIZES, GRID = (20, 40, 100, 400), [(lr, steps) for steps in (500, 1500) for lr in (3e-4, 1e-3, 3e-3, 1e-2)]


def way(k, old, E, z, lr, steps, s):
    """One of the four ways to use the old network. 'last layer first': half of the steps for the new last layer alone (step size 0.01), then everything with step size lr."""
    n = len(E); passes = lambda q: int(np.ceil(q / np.ceil(n / 64))); torch.manual_seed(s); m = NETS['conv']() if k == 'from scratch' else copy.deepcopy(old)
    if k not in ('from scratch', 'old last layer kept'): m[7] = nn.Linear(16, 1)
    if k in ('new last layer', 'last layer first'):       # the frozen layers give the same 16 numbers in every pass: compute them once
        with torch.no_grad(): A = m[:7](E)
        fit(m[7], A, z, passes(steps if k == 'new last layer' else steps // 2), lr=lr if k == 'new last layer' else 1e-2)
        if k == 'new last layer': return m.eval()
    return fit(m, E, z, passes(steps if k != 'last layer first' else steps - steps // 2), lr=lr)


def style(name, ways=WAYS):
    """Transfer to a second shop, three styles of envelope. For every way and number of photos the best of the same eight settings (4 step sizes x 2 lengths) is searched
    with four starts and 1,500 envelopes that are not used again; then ten new starts with that setting, judged on 3,000 other envelopes."""
    S = STYLES[name]; mk = lambda n, s: (lambda P, y: (T(P), y))(*marked(n, s, **S)); V, Q = mk(1500, 2000), mk(3000, 1000); R = {'the old network as it is': [], 'chosen': {}, 'searched': {}, 'right': {}}
    def olds(ss): return {s: (lambda X, y: (torch.manual_seed(s), fit(NETS['conv'](), X, y))[1])(*data(s)) for s in ss}
    find, final = olds(range(100, 104)), olds(SEEDS); R['the old network as it is'] = ms([right(final[s], *Q) for s in SEEDS])
    if ways != WAYS and name == 'inverted': R['the old network on the negative, 1 - photo'] = ms([right(final[s], -Q[0], Q[1]) for s in SEEDS])       # T() has taken 0.5 off, so the negative is minus the photo
    for k in ways:
        for n in SIZES:
            tried = [np.mean([right(way(k, find[s], *(lambda E, z: (E[:n], z[:n]))(*mk(400, s)), lr, st, s), *V) for s in find]) for lr, st in GRID]; lr, st = GRID[int(np.argmax(tried))]
            R['searched'].setdefault(k, {})[str(n)] = np.round(tried, 4).tolist(); R['chosen'].setdefault(k, {})[str(n)] = [lr, st]
            R['right'].setdefault(k, {})[str(n)] = ms([right(way(k, final[s], *(lambda E, z: (E[:n], z[:n]))(*mk(400, s)), lr, st, s), *Q) for s in SEEDS]); print(name, k, n, lr, st, R['right'][k][str(n)]['mean'], flush=True)
    return R


KEEP = ('old last layer kept',)             # after review round 2: everything trained on, the old last layer too
keep_near, keep_pale, keep_inverted = (lambda: style('near', KEEP)), (lambda: style('pale', KEEP)), (lambda: style('inverted', KEEP))
def prepared():
    """Nothing trained: the ten old networks on envelopes that were prepared first. T() takes 0.5 off, so photos are put back into 0..1 here.
    'stretched': 0.65 + 1.57 x (photo - 0.90), cut to 0..1 (style "between" only). 'matched': the average and the spread of all pixels of the 40 envelopes (no marks used) are brought to those of the parcels the network was trained on, then cut to 0..1."""
    R = {}; cut = lambda P: P.clamp(0, 1) - .5
    old = {s: (lambda X, y: (X + .5, (torch.manual_seed(s), fit(NETS['conv'](), X, y))[1]))(*data(s)) for s in SEEDS}
    for q in STYLES:
        mk = lambda n, s: (lambda P, y: (T(P) + .5, y))(*marked(n, s, **STYLES[q])); Q, u = mk(3000, 1000); r = R[q] = {'as they are': [], 'matched': []}
        if q == 'pale': r['stretched'] = []
        for s in SEEDS:
            X, m = old[s]; E = mk(400, s)[0][:40]; r['as they are'].append(right(m, Q - .5, u)); r['matched'].append(right(m, cut((Q - E.mean()) / E.std() * X.std() + X.mean()), u))
            if q == 'pale': r['stretched'].append(right(m, cut(.65 + 1.57 * (Q - .90)), u))
    return {q: {k: ms(v) for k, v in r.items()} for q, r in R.items()}


near, pale, inverted = (lambda: style('near')), (lambda: style('pale')), (lambda: style('inverted'))


class Places(nn.Module):
    """A 3 x 3 layer whose weights are not shared: every place has its own."""
    def __init__(self, a, b, side): super().__init__(); w = side - 2; r = 1 / np.sqrt(9 * a); self.w = nn.Parameter(torch.empty(b, w * w, 9 * a).uniform_(-r, r)); self.b = nn.Parameter(torch.empty(b, w * w).uniform_(-r, r)); self.s = w
    def forward(self, x): return (torch.einsum('npk,bpk->nbp', F.unfold(x, 3).transpose(1, 2), self.w) + self.b).unflatten(2, (self.s, self.s))


unshared = lambda: nn.Sequential(pic(), Places(1, 8, 16), nn.ReLU(), Places(8, 16, 14), nn.ReLU(), nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(16, 1))


def arms():
    """Section 5's test with two more arms: pooling without sharing; and the filters of the network without pooling, frozen, with global pooling and a new last layer: did they see the tear on the right?"""
    R = {'pooling, not shared': [], 'filters without pooling, pooled afterwards': []}; Q = {h: marked(3000, 1000, h) for h in ('left', 'right')}
    def test(m): a = {h: yes(m, T(q)) for h, (q, t) in Q.items()}; return [a[h][Q[h][1] == 1].mean() for h in Q] + [1 - a['left'][Q['left'][1] == 0].mean()]
    for s in SEEDS:
        P, y = marked(4000, s, 'left'); X = T(P); torch.manual_seed(s); R['pooling, not shared'].append(test(fit(unshared(), X, y)))
        torch.manual_seed(s); m = fit(NETS['conv, no pooling'](), X, y); body = nn.Sequential(*m[:5], nn.AdaptiveMaxPool2d(1), nn.Flatten())
        with torch.no_grad(): A = body(X)
        h = fit(nn.Linear(16, 1), A, y, lr=1e-2); R['filters without pooling, pooled afterwards'].append(test(nn.Sequential(body, h)))
    return {'weights': {'pooling, not shared': count(unshared())}, 'share': {k: ms(v) for k, v in R.items()}}


def more():
    """After review round 1: does network B gain from moved photos; network A eight times as wide with moved photos; one layer of 5 x 5 filters."""
    five = lambda: nn.Sequential(pic(), nn.Conv2d(1, 47, 5), nn.ReLU(), nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(47, 1)); R = {}
    for k, net, kw in (('one layer of 5 x 5', five, {}), ('network B, moved photos', NETS['conv'], dict(aug=True)), ('network B, moved photos, four times as many passes', NETS['conv'], dict(aug=True, passes=200)), ('1,024 units, moved photos, four times as many passes', lambda: dense(1024), dict(aug=True, passes=200))):
        for s in SEEDS: X, y = data(s); torch.manual_seed(s); m = fit(net(), X, y, **kw); R.setdefault(k, []).append([right(m, X, y), right(m, *HELD[3]), right(m, *HELD[6])])
        print(k, ms(R[k])['mean'], flush=True)
    return {'columns': ['its own training photos', 'new photos', 'moved 3 right'], 'weights': {'one layer of 5 x 5': count(five())}, 'right': {k: ms(v) for k, v in R.items()}}


def filters():
    X, y = data(0); torch.manual_seed(0); m = fit(NETS['conv'](), X, y); return {'first layer, start 0': m[1].weight.detach().numpy()[:, 0].astype(float).round(3).tolist(), 'bases': m[1].bias.detach().numpy().astype(float).round(3).tolist()}


def blocks():
    G, out = {}, {}
    for i, b in enumerate(open(os.path.join(H, 'build_it.py')).read().split('# --- ')[1:], 1):
        o = io.StringIO(); c = b.split('\n', 1)[1]
        with contextlib.redirect_stdout(o): exec(c, G)
        out[f'b{i}'] = {'code': c.strip('\n'), 'out': o.getvalue()}
    return out


def page():
    J = lambda n: json.load(open(os.path.join(H, f'out/{n}.json'))); P, t = make_photos(60, 7, noise=.10); C = make_photos(60, 7, noise=0)[0]; S = make_photos(60, 7, noise=.10, shift=(0, 3))[0]
    def tear(p):                       # the four dark pixels on a slant, as (row, column); None if a line crosses it or if another slant is dark too
        L = [[(a + d * i, b + i) for i in range(4)] for d in (1, -1) for a in range(16) for b in range(13) if 0 <= a + 3 * d < 16]; L = [q for q in L if all(p[z] < .2 for z in q)]; return L[0] if len(L) == 1 else None
    r2 = lambda p: np.round(p, 2).tolist(); torn = [i for i in range(60) if t[i] and tear(C[i])]; fine = [i for i in range(60) if not t[i]]; k = next(i for i in torn if tear(C[i])[0][0] < tear(C[i])[3][0]); a, b = tear(C[k]), [(y, x + 3) for y, x in tear(C[k])]
    D = {'two': [r2(P[k]), r2(S[k])], 'tear': [a, b], 'inputs': [[16 * y + x + 1 for y, x in q] for q in (a, b)], 'examples': [[int(t[i]), r2(P[i])] for i in [torn[1], fine[0], torn[2], fine[1], fine[2], torn[3], fine[3], torn[4]]],
         'main': {k: [v['mean'][1:], v['sd'][1:]] for k, v in J('main')['right'].items()}, 'photos': {k: [[int(n), v['mean'][0], v['sd'][0]] for n, v in d.items()] for k, d in J('photos')['right'].items()}, 'shops': {q: {k: [[int(n), v['mean'], v['sd']] for n, v in {**J(q)['right'], **J('keep_' + q)['right']}[k].items()] for k in WAYS[:3] + KEEP} for q in STYLES}, 'envelopes': [[q, r2((lambda p: 1 - p if 'turned' in q else np.clip(.65 + 1.57 * (p - .90), 0, 1) if 'stretched' in q else p)(marked(12, 5, **kw)[0][next(i for i in range(12) if marked(12, 5, **kw)[1][i])]))] for q, kw in [('near', STYLES['near']), ('between', STYLES['pale']), ('far', STYLES['inverted']), ('a parcel', {}), ('between, stretched', STYLES['pale']), ('far, turned', STYLES['inverted'])]], 'filters': J('filters')['first layer, start 0']}
    open(os.path.join(H, 'parts/22_js_cv_data.js'), 'w').write('/* written by src/compute.py page; do not edit by hand */\nwindow.CVD=' + json.dumps(D, separators=(',', ':')) + ';\n'); print(D['inputs'], D['tear'])


if __name__ == '__main__':
    for n in sys.argv[1:]:
        t0 = time.time(); r = globals()[n]()
        if r is not None: json.dump(r, open(os.path.join(H, f'out/{n}.json'), 'w'), indent=1)
        print(n, round(time.time() - t0), 's', flush=True)
