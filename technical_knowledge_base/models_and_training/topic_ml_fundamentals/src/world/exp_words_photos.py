"""What the words and the photos show, over seeds. python exp_words_photos.py words|memory|topics|pairs|photos   -> runs/<name>.json   (CPU)"""
import json, os, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from words import *
from photos import *
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
from exp_inbox import HERE, ms
from inbox import make_inbox
STRANGE = {'spam: 150 words, 8 marks, account opened today, fourteenth message': [150, 0.1, 8, 0, 3, 14],          # extreme on several clues at once
           'odd pair: account opened today, thirteenth message': [20, 10, 1, 0, 40, 12]}                         # only the combination is odd: scaled distance hardly notices
V = vocabulary(); D = len(V); ID = {w: i for i, w in enumerate(V)}


class Encoder(nn.Module):
    """The mean of the word vectors, two layers, and a vector of length one: 16 numbers that stand for the message."""
    def __init__(s): super().__init__(); s.e = nn.Embedding(D, 32, padding_idx=0); s.l = nn.Sequential(nn.Linear(32, 64), nn.ReLU(), nn.Linear(64, 16))
    def forward(s, E): h = s.e(E).sum(1) / (E > 0).sum(1, keepdim=True); return F.normalize(s.l(h), dim=1)


def contrast(a, b, T=.1, batch=64, steps=400, push=True):
    m = Encoder(); o = torch.optim.Adam(m.parameters(), 3e-3)
    for _ in range(steps):
        i = torch.randint(0, len(a), (batch,)); A, B = m(a[i]), m(b[i]); S = A @ B.T / T; o.zero_grad()
        (((F.cross_entropy(S, torch.arange(batch)) + F.cross_entropy(S.T, torch.arange(batch))) / 2) if push else -(A * B).sum(1).mean()).backward(); o.step()
    return m


class Reader(nn.Module):
    """Word vectors, a recurrent layer read from left to right, and the score taken from its state after the last word."""
    def __init__(s, kind, d=16, h=32):
        super().__init__(); s.e = nn.Embedding(D, d, padding_idx=0); s.r = {'RNN': nn.RNN, 'LSTM': nn.LSTM, 'GRU': nn.GRU}[kind](d, h, batch_first=True); s.o = nn.Linear(h, 1)

    def forward(s, E):
        H = s.r(s.e(E))[0]; n = (E > 0).sum(1) - 1; return s.o(H[torch.arange(len(E)), n])[:, 0]


def fit(m, E, y, epochs, lr=5e-3, batch=64):
    E, y = torch.as_tensor(E), torch.as_tensor(y, dtype=torch.float32); o = torch.optim.Adam(m.parameters(), lr)
    for _ in range(epochs):
        for i in torch.randperm(len(E)).split(batch): o.zero_grad(); F.binary_cross_entropy_with_logits(m(E[i]).reshape(-1), y[i]).backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
    return m


def says(m, E):
    with torch.no_grad(): return (m(torch.as_tensor(E)).reshape(-1) > 0).numpy().astype(int)


def two_words(T):
    return [{a + ' ' + b for a, b in zip(t.split(), t.split()[1:])} for t in T]


def words():
    """Lesson 13: a bag of words, a bag of neighbouring pairs, an RNN and an LSTM, on 2,000 new messages and on the named pairs."""
    R = {}; N = named_pairs(); Nt = [t for p in N for t in p]; Ny = np.array([1, 0] * len(N))
    for s in range(5):
        M, H = make_messages(4000, seed=s), make_messages(2000, seed=1000 + s); ty, hy = np.array([m['urgent'] for m in M]), np.array([m['urgent'] for m in H]); K = np.array([m['kind'] for m in H]); tx, hx = [m['text'] for m in M], [m['text'] for m in H]; E, G, Q = encode(tx), encode(hx), encode(Nt); P = {}
        c = LogisticRegression(max_iter=2000).fit(bag(E, D), ty); P['bag of words, line'] = c.predict(bag(G, D)), c.predict(bag(Q, D)); c = MLPClassifier((64,), max_iter=60, random_state=s).fit(bag(E, D), ty); P['bag of words, network'] = c.predict(bag(G, D)), c.predict(bag(Q, D))
        ix = {p: i for i, p in enumerate(sorted(set().union(*two_words(tx))))}; B2 = lambda T: np.array([[p in q for p in ix] for q in two_words(T)], float); c = LogisticRegression(C=10, max_iter=2000).fit(B2(tx), ty); P['bag of neighbouring pairs, line'] = c.predict(B2(hx)), c.predict(B2(Nt))
        for k in ('RNN', 'LSTM'): torch.manual_seed(s); m = fit(Reader(k), E, ty, 12); P[k] = says(m, G), says(m, Q)
        for k, (g, q) in P.items(): R.setdefault(k, []).append([(g == hy).mean(), *[(g == hy)[K == j].mean() for j in ('easy', 'twin', 'history')], int(((q[::2] == 1) & (q[1::2] == 0)).sum())])
    return {'columns': ['all', 'easy', 'twin', 'history', f'named pairs with both right, of {len(N)}'], 'the most any bag of words can expect': .35 + .65 / 2, 'the most any bag of neighbouring pairs can expect': .80 + .20 / 2, 'models': {k: ms(v) for k, v in R.items()}}


def memory():
    """The first word is the answer, then filler. Accuracy after reading, and how much of the gradient at the last word reaches the first."""
    out = {}
    for n in (5, 20, 40, 80):
        M, H = make_long(1500, n, 0), make_long(500, n, 1); E, G = encode([m['text'] for m in M]), encode([m['text'] for m in H]); y, t = np.array([m['urgent'] for m in M]), np.array([m['urgent'] for m in H])
        for k in ('RNN', 'LSTM'):
            for s in range(3):
                torch.manual_seed(s); m = Reader(k)
                if k == 'LSTM': m.r.bias_hh_l0.data[32:64] = 1.           # the forget gate starts open
                e = m.e(torch.as_tensor(G[:64])).detach().requires_grad_(); m.o(m.r(e)[0][:, -1]).sum().backward(); g = e.grad.norm(dim=2).mean(0); fit(m, E, y, 8); out.setdefault(k, {}).setdefault(str(n), []).append([(says(m, G) == t).mean(), float(g[0] / g[-1])])
    return {'columns': ['accuracy', 'gradient at the first word over gradient at the last, before training'], **{k: {n: ms(v) for n, v in d.items()} for k, d in out.items()}}


def problem_set(n, seed, wordings=None):
    P = make_pairs(n, seed, wordings); names = sorted({p for d in PROBLEMS.values() for p in d}); return P, np.array([names.index(p['problem']) for p in P])


def tfidf(B):
    w = np.log((1 + len(B)) / (1 + (B > 0).sum(0))) + 1; return lambda C: (C * w) / np.maximum(np.linalg.norm(C * w, axis=1, keepdims=True), 1e-9)


def topics():
    """Lesson 6: do groups of messages come out of the words alone? k-means on weighted word counts, against the true problems; the flat view; the strange message."""
    out = {'k': {}, 'learned vectors, k': {}, 'strange': {}, 'strange_columns': ['distance to its 5th neighbour', 'the median of ordinary messages', 'the largest of ordinary messages', 'share of ordinary messages farther out']}; purity = lambda c, y: sum(np.bincount(y[c == j]).max() for j in set(c)) / len(y)
    for s in range(5):
        P, y = problem_set(800, s); B = bag(encode([p['a'] for p in P]), D); Z = tfidf(B)(B); inertia = []
        for k in (2, 4, 6, 8, 10, 14, 20):
            c = KMeans(k, n_init=10, random_state=s).fit(Z); out['k'].setdefault(str(k), []).append([purity(c.labels_, y), c.inertia_ / len(Z)])
        pc = PCA(2).fit(Z); out.setdefault('share of variance in two directions', []).append(float(pc.explained_variance_ratio_.sum()))
        T2, _ = problem_set(2000, 50 + s); torch.manual_seed(s); m = contrast(*(torch.as_tensor(encode([p[k] for p in T2])) for k in 'ab')); C = m(torch.as_tensor(encode([p['a'] for p in P]))).detach().numpy()
        for k in (4, 6, 8, 10, 14): c = KMeans(k, n_init=10, random_state=s).fit(C); out['learned vectors, k'].setdefault(str(k), []).append([purity(c.labels_, y), c.inertia_ / len(C)])
        out.setdefault('share of variance in two directions, learned vectors', []).append(float(PCA(2).fit(C).explained_variance_ratio_.sum()))
        X = make_inbox(seed=s)['X']; Z6 = StandardScaler().fit(X); near = NearestNeighbors(n_neighbors=6).fit(Z6.transform(X)); d = near.kneighbors(Z6.transform(X))[0][:, 5]
        for nm, x in STRANGE.items(): q = near.kneighbors(Z6.transform([x]), 5)[0][0, 4]; out['strange'].setdefault(nm, []).append([float(q), float(np.median(d)), float(d.max()), float((d > q).mean())])
    for w in ('k', 'learned vectors, k', 'strange'): out[w] = {k: ms(v) for k, v in out[w].items()}
    out['k_columns'] = ['purity', 'mean squared distance to the centre']; return {k: ms(v) if isinstance(v, list) and not k.endswith('columns') else v for k, v in out.items()}


def pairs():
    """Lesson 14: pull two wordings of one problem together, push the rest of the batch apart (InfoNCE). Tested on pairs of wordings never shown as a pair."""
    seen = [(0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2)]; unseen = [(0, 2), (2, 0), (0, 3), (3, 0), (1, 3), (3, 1)]; R = {}; Ts = {}; Sim = {}
    def retrieve(A, B, y, y2):       # one candidate of each problem: is the nearest of the 8 the right one?
        S = A @ B.T; n = len(set(y)); r = np.random.default_rng(0); ok = []
        for i in range(len(A)): c = [r.choice(np.flatnonzero(y2 == k)) for k in range(n)]; ok.append(np.argmax(S[i, c]) == y[i])
        return float(np.mean(ok))
    for s in range(5):
        P, y = problem_set(2000, s, seen); H, t = problem_set(600, 1000 + s, unseen); a, b = (torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'); u, v = (encode([p[k] for p in H]) for k in 'ab'); f = tfidf(np.r_[bag(a.numpy(), D), bag(b.numpy(), D)]); R.setdefault('weighted word counts', []).append(retrieve(f(bag(u, D)), f(bag(v, D)), t, t))
        code = lambda m, E: m(torch.as_tensor(E)).detach().numpy(); same = lambda C, G: [float((C * G).sum(1).mean()), float((C @ G.T)[t[:, None] != t[None]].mean())]
        torch.manual_seed(s); m = Encoder(); R.setdefault('untrained encoder', []).append(retrieve(code(m, u), code(m, v), t, t))
        for nm, k in (('contrastive encoder', {}), ('pull only, no push', dict(push=False))): torch.manual_seed(s); m = contrast(a, b, **k); C, G = code(m, u), code(m, v); R.setdefault(nm, []).append(retrieve(C, G, t, t)); Sim.setdefault(nm, []).append(same(C, G))
        for T, bs in ((.02, 64), (.1, 64), (.5, 64), (2., 64), (.1, 4), (.1, 16)): torch.manual_seed(s); m = contrast(a, b, T, bs, 50); C, G = code(m, u), code(m, v); Ts.setdefault(f'temperature {T}, batch {bs}', []).append([retrieve(C, G, t, t), *same(C, G)])
    return {'chance': 1 / 8, 'nearest of eight problems is the right one, unseen pairs of wordings': {k: ms(v) for k, v in R.items()}, 'similarity_columns': ['same problem', 'different problems'], 'similarity': {k: ms(v) for k, v in Sim.items()}, 'after_50_steps_columns': ['right', 'similarity same problem', 'different problems'], 'after_50_steps': {k: ms(v) for k, v in Ts.items()}}


def photos():
    """Lesson 12: a convolutional and a fully connected network with nearly the same number of weights; more photos; the whole parcel moved."""
    cnn = lambda: nn.Sequential(nn.Unflatten(1, (1, 16)), nn.Conv2d(1, 8, 3), nn.ReLU(), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(16, 1)); full = lambda: nn.Sequential(nn.Flatten(), nn.Linear(256, 5), nn.ReLU(), nn.Linear(5, 1)); wide = lambda: nn.Sequential(nn.Flatten(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, 1)); count = lambda m: sum(p.numel() for p in m.parameters())
    nets = {'convolutional': cnn, 'fully connected, same size': full, 'fully connected, 25 times larger': wide}; R = {k: [] for k in nets}; N = {}; H = [make_photos(1500, 1000, shift=(0, k)) for k in range(4)]; T = lambda P: torch.as_tensor(P, dtype=torch.float32) - .5
    for s in range(4):
        P, y = make_photos(4000, s)
        for k, f in nets.items():
            for n in (500, 4000):
                torch.manual_seed(s); m = fit(f(), T(P[:n]), y[:n], 60 if n == 500 else 25, lr=3e-3); a = [(says(m, T(q)) == t).mean() for q, t in H]
                if n == 4000: R[k].append([(says(m, T(P)) == y).mean(), *a])
                N.setdefault(f'{k}, {n} photos', []).append(a[0])
            if k == 'convolutional' and s == 0: first = m[1].weight.detach().numpy()[:, 0].round(3).tolist()
    return {'weights': {k: count(f()) for k, f in nets.items()}, 'columns': ['training photos', 'new photos', 'moved 1 pixel right', 'moved 2', 'moved 3'], 'accuracy': {k: ms(v) for k, v in R.items()}, 'accuracy_by_photos': {k: ms(v) for k, v in N.items()}, 'learned_filters_seed_0': first}


if __name__ == '__main__':
    def short(v):
        if isinstance(v, dict): return {k: short(u) for k, u in v.items()}
        if isinstance(v, (list, tuple)): return [short(u) for u in v]
        return float(f'{v:.5g}') if isinstance(v, (float, np.floating)) else v
    for n in sys.argv[1:]:
        json.dump(short(globals()[n]()), open(os.path.join(HERE, f'runs/{n}.json'), 'w'), indent=1); print('runs/' + n + '.json')
