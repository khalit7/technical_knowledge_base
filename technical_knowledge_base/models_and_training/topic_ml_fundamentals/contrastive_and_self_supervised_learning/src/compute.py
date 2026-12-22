"""Every measured number of lesson 14 (Reading tab). CPU, about six minutes:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/compute.py
Writes out/numbers.json (mean and spread over the runs) and parts/22_js_ct_data.js (what the figures draw).
The encoder, the texts and the pairs are the course's (../../src/world); the recipe of the runs in runs/pairs.json is repeated and must agree.
'pull'      partners close, nothing else                 'T..'     InfoNCE at that temperature, 64 pairs a step
'b..x..'    InfoNCE, that batch and that many steps      'masked'  hidden partners (same problem) taken out of the strangers
'few3'      64 pairs a step, 3 random strangers each     'spread'  pull, plus a price when one of the 16 numbers varies too little in the batch"""
import json, os, sys, time
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ.setdefault('OMP_NUM_THREADS', '4'); sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, '../../src/world'); sys.path.insert(0, W)
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors
from exp_words_photos import Encoder, D, V, ID, PROBLEMS, THINGS, bag, encode, contrast, problem_set
torch.set_num_threads(int(os.environ['OMP_NUM_THREADS'])); t0 = time.time(); N = {}; J = {}
ms = lambda v: dict(mean=np.round(np.mean(v, 0), 5).tolist(), sd=np.round(np.std(v, 0, ddof=1), 5).tolist(), lowest=np.round(np.min(v, 0), 4).tolist(), highest=np.round(np.max(v, 0), 4).tolist(), runs=len(v))
seen, unseen = [(0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2)], [(0, 2), (2, 0), (0, 3), (3, 0), (1, 3), (3, 1)]
code = lambda m, E: m(torch.as_tensor(E)).detach().numpy()
NAMES = [p for d in PROBLEMS.values() for p in d]; WORDS = {p: [w.replace('{x}', 'lamp') for w in v] for d in PROBLEMS.values() for p, v in d.items()}


def nearest_of_eight(A, B, y):          # the world's measure: one candidate per problem, is the most similar one the right problem?
    S = A @ B.T; r = np.random.default_rng(0); ok = []
    for i in range(len(A)): c = [r.choice(np.flatnonzero(y == k)) for k in range(8)]; ok.append(np.argmax(S[i, c]) == y[i])
    return float(np.mean(ok))


def judge(m, u, v, t):                  # right of eight; similarity of partners; of messages about different problems; smallest spread of a number
    A, B = code(m, u), code(m, v); return [nearest_of_eight(A, B, t), float((A * B).sum(1).mean()), float((A @ B.T)[t[:, None] != t[None]].mean())]


def nce(T=.1, masked=False, few=0):
    def f(A, B, y):
        n = len(A); S = A @ B.T / T; R, C = S, S.T
        if masked: h = (y[:, None] == y[None]) & ~torch.eye(n, dtype=bool); R, C = R.masked_fill(h, -1e9), C.masked_fill(h, -1e9)
        if few:
            k = torch.eye(n, dtype=bool)
            for i in range(n): p = torch.randperm(n - 1)[:few]; k[i, p + (p >= i)] = True
            R, C = R.masked_fill(~k, -1e9), C.masked_fill(~k, -1e9)
        g = torch.arange(n); return (F.cross_entropy(R, g) + F.cross_entropy(C, g)) / 2
    return f


pull = lambda A, B, y: -(A * B).sum(1).mean()
together = lambda Z: (lambda K: ((K - torch.diag(torch.diag(K))) ** 2).sum() / 16)((Z - Z.mean(0)).T @ (Z - Z.mean(0)) / len(Z))      # VICReg's third part: numbers that rise and fall together
price = lambda Z: F.relu(1 - torch.sqrt(Z.var(0, correction=0) + 1e-6) / .25).mean()      # 0.25 = 1 / sqrt(16): the spread if all 16 numbers share the length equally
spread = lambda A, B, y: pull(A, B, y) + (price(A) + price(B)) / 2
weighed = lambda w: lambda A, B, y: spread(A, B, y) + w * (together(4 * A) + together(4 * B)) / 2
full = weighed(.1)      # in units of 0.25; 0.1 is the best of three weights: section 5 of this file


def train(a, b, y, loss, s, batch=64, steps=400, at=(), see=None):
    torch.manual_seed(s); m = Encoder(); o = torch.optim.Adam(m.parameters(), 3e-3); out = {}; L = None
    for k in range(1, steps + 1):
        i = torch.randint(0, len(a), (batch,)); L = loss(m(a[i]), m(b[i]), y[i]); o.zero_grad(); L.backward(); o.step()
        if k in at: out[k] = see(m)
    return m, out, L.item()


# ---- 1 the encoder: what each part of the recipe does
RUNS = {'pull': (pull, 64, 400), 'spread': (spread, 64, 400), 'full': (full, 64, 400), 'masked': (nce(masked=True), 64, 400), 'few3': (nce(few=3), 64, 400), 'b4x800': (nce(), 4, 800), 'b16x200': (nce(), 16, 200), 'b4': (nce(), 4, 400), 'b16': (nce(), 16, 400), **{f'T{T}': (nce(T), 64, 400) for T in (.02, .1, .5, 2)}}
R = {}; add = lambda k, v: R.setdefault(k, []).append(v); puz = {}; PZ = encode(['i paid twice', 'there are two charges on my card', 'i cannot log in']); one = [[encode([WORDS[p][k]])[0] for p in NAMES] for k in (0, 2)]
grid = lambda m: (code(m, encode([WORDS[p][0] for p in NAMES])) @ code(m, encode([WORDS[p][2] for p in NAMES])).T).round(3).tolist()
for s in range(5):
    P, y = problem_set(2000, s, seen); Q, t = problem_set(600, 1000 + s, unseen); a, b = (torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'); u, v = (encode([p[k] for p in Q]) for k in 'ab'); y = torch.as_tensor(y); see = lambda m: judge(m, u, v, t)
    torch.manual_seed(s); m = Encoder(); add('untrained', see(m)); z = code(m, PZ); puz.setdefault('untrained', []).append([z[0] @ z[1], z[0] @ z[2]])
    if s == 0: J['grid'] = {'untrained': grid(m)}
    for k, (loss, batch, steps) in RUNS.items():
        m, early, L = train(a, b, y, loss, s, batch, steps, (50,), see); add(k, see(m)); add(k + ', 50 steps', early[50]); add('last loss ' + k, L); g = np.array(grid(m)); add('last closest ' + k, [(g - 9 * np.eye(8)).max(), np.diag(g).min(), (np.sort((g - 9 * np.eye(8)).ravel())[::-1] > .9).sum()]); z = code(m, PZ); puz.setdefault(k, []).append([z[0] @ z[1], z[0] @ z[2]])
        if s == 0 and k in ('pull', 'T0.1', 'spread', 'full'): J['grid'][k] = grid(m)
N['right of eight, similarity same problem, different problems'] = {k: ms(v) for k, v in R.items() if not k.startswith('last')}; N['last loss'] = {k[10:]: ms(v) for k, v in R.items() if k.startswith('last loss')}; N['the 8 by 8 squares: most similar strangers, least similar partners, strangers above 0.9'] = {k[13:]: ms(v) for k, v in R.items() if k.startswith('last closest')}
N['i paid twice: with two charges on my card, with i cannot log in'] = {k: ms(v) for k, v in puz.items()}
w = json.load(open(os.path.join(W, 'runs/pairs.json'))); sim = w['similarity']; got = N['right of eight, similarity same problem, different problems']
assert np.allclose(got['T0.1']['mean'][1:], sim['contrastive encoder']['mean'], atol=2e-3) and np.allclose(got['pull']['mean'][1:], sim['pull only, no push']['mean'], atol=2e-3), 'the world and this page disagree'
print('encoder', round(time.time() - t0), 's')

# ---- 1b twenty starts: only the number of strangers differs; and what stops the collapse without strangers
def nearest_two(m, u, v, t): S = code(m, u) @ code(m, v).T; G = np.array([[S[np.ix_(t == i, t == j)].mean() for j in range(8)] for i in range(8)]); G = (G + G.T) / 2; return float((G - 9 * np.eye(8)).max())


Q20 = {}
for s in range(20):
    P, y = problem_set(2000, s, seen); Q, t = problem_set(600, 1000 + s, unseen); a, b = (torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'); u, v = (encode([p[k] for p in Q]) for k in 'ab'); y = torch.as_tensor(y)
    for k, (loss, batch, steps) in {'63 strangers': (nce(), 64, 50), '15 strangers': (nce(few=15), 64, 50), '3 strangers': (nce(few=3), 64, 50), '3 strangers, 200 pairs read': (nce(), 4, 50), '4 x 800': (nce(), 4, 800), 'InfoNCE': (nce(), 64, 400), 'pull': (pull, 64, 400), 'spread': (spread, 64, 400), 'full': (full, 64, 400)}.items():
        m = train(a, b, y, loss, s, batch, steps)[0]; Q20.setdefault(k, []).append([*judge(m, u, v, t), nearest_two(m, u, v, t)])
N['twenty starts: right of eight, partners, different problems, the two most similar problems'] = {k: ms(v) for k, v in Q20.items()}; print('twenty starts', round(time.time() - t0), 's')

# ---- 2 a wording that was in no training pair (lesson 6's protocol, repeated)
K = []
for s in range(5):
    for h in range(4):
        ok = [(i, j) for i in range(4) for j in range(4) if i != j and h not in (i, j)]; P, _ = problem_set(2000, 50 + s, ok); torch.manual_seed(s); m = contrast(*(torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'))
        (Q, yq), (B, yb) = problem_set(800, s, [(h, h)]), problem_set(800, s, ok); q, k_ = (code(m, encode([p['a'] for p in A])) for A in (Q, B)); K.append((yb[NearestNeighbors(n_neighbors=1).fit(k_).kneighbors(q)[1][:, 0]] == yq).mean())
N['wording in no training pair: nearest known message has the same problem'] = ms(K); l6 = json.load(open(os.path.join(H, '../../without_labels/src/out/numbers.json')))['words']['wording kept out of training: nearest known text is the same problem; embeddings, counts']['mean'][0]; assert abs(np.mean(K) - l6) < 5e-3, ('lesson 6 says', l6, np.mean(K))
print('new wording', round(np.mean(K), 4), round(time.time() - t0), 's')

# ---- 3 labels against accuracy: which problem (what the pairs share), which product (what they do not)
def fit_net(m, E, y, k, s):
    torch.manual_seed(s); h = nn.Linear(16, k); o = torch.optim.Adam([*m.parameters(), *h.parameters()], 3e-3); E, y = torch.as_tensor(E), torch.as_tensor(y)
    for _ in range(400): i = torch.randint(0, len(E), (min(64, len(E)),)); L = F.cross_entropy(h(m(E[i]) * 10), y[i]); o.zero_grad(); L.backward(); o.step()
    return lambda G: h(m(torch.as_tensor(G)) * 10).argmax(1).numpy()


def last_first(m, E, y, k, s, enc_lr=3e-4, solo=None):               # the last layer alone, the encoder frozen; then everything, the encoder with a tenth of its step size
    torch.manual_seed(s); h = nn.Linear(16, k); E, y = torch.as_tensor(E), torch.as_tensor(y); Z = m(E).detach() * 10; o = torch.optim.Adam(h.parameters(), 3e-2)
    for _ in range(400): i = torch.randint(0, len(E), (min(64, len(E)),)); L = F.cross_entropy(h(Z[i]), y[i]); o.zero_grad(); L.backward(); o.step()
    if solo is not None: solo.append([float((h(Z).argmax(1) == y).float().mean()), float(F.cross_entropy(h(Z), y))])
    o = torch.optim.Adam([dict(params=m.parameters(), lr=enc_lr), dict(params=h.parameters(), lr=3e-3)])
    for _ in range(400): i = torch.randint(0, len(E), (min(64, len(E)),)); L = F.cross_entropy(h(m(E[i]) * 10), y[i]); o.zero_grad(); L.backward(); o.step()
    return lambda G: h(m(torch.as_tensor(G)) * 10).argmax(1).numpy()


SIZES = (10, 30, 100, 1000); A = {}; have = {}
for s in range(40):
    P, _ = problem_set(2000, s); torch.manual_seed(s); enc = contrast(*(torch.as_tensor(encode([p[k] for p in P])) for k in 'ab')); keep = {k: v.clone() for k, v in enc.state_dict().items()}; torch.manual_seed(s); flat = contrast(*(torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'), push=False)
    for task, k in (('problem', 8), ('product', 6)):
        def draw(seed):
            Q, y = problem_set(6000, seed); T = [p['a'] for p in Q]
            if task == 'product': z = [next((THINGS.index(w) for w in x.split() if w in THINGS), -1) for x in T]; i = [i for i, q in enumerate(z) if q >= 0]; T, y = [T[j] for j in i], np.array([z[j] for j in i])
            return encode(T[:1000]), y[:1000]
        (X, y), (G, g) = draw(3000 + s), draw(4000 + s); fx, fg, bx, bg, cx, cg = code(enc, X), code(enc, G), bag(X, D), bag(G, D), code(flat, X), code(flat, G)
        for n in SIZES:
            have.setdefault((task, n), []).append(np.isin(g, y[:n]).mean()); put = lambda who, p: A.setdefault((task, who, n), []).append(float((p == g).mean())); clf = LogisticRegression(alpha=0.01, max_iter=5000)
            put('probe', clf.fit(fx[:n], y[:n]).predict(fg)); put('counts', clf.fit(bx[:n], y[:n]).predict(bg)); put('collapsed', clf.fit(cx[:n], y[:n]).predict(cg)); torch.manual_seed(s); put('scratch', fit_net(Encoder(), X[:n], y[:n], k, s)(G)); m = Encoder(); m.load_state_dict(keep); put('finetune', fit_net(m, X[:n], y[:n], k, s)(G)); m = Encoder(); m.load_state_dict(keep); put('last first', last_first(m, X[:n], y[:n], k, s)(G)); put('collapsed, nearest', KNeighborsClassifier(1).fit(cx[:n], y[:n]).predict(cg))
N['labels'] = {task: {who: [dict(n=n, **ms(A[task, who, n])) for n in SIZES] for who in ('probe', 'last first', 'finetune', 'scratch', 'counts', 'collapsed', 'collapsed, nearest')} for task in ('problem', 'product')}; N['labels, share of test messages whose answer was among the labels'] = {task: [dict(n=n, **ms(have[task, n])) for n in SIZES] for task in ('problem', 'product')}
J['labels'] = {t: {w: [[q['n'], round(q['mean'], 4), round(q['sd'], 4)] for q in v] for w, v in d.items()} for t, d in N['labels'].items()}; print('labels', round(time.time() - t0), 's')

# ---- 4 hide a word and predict it
class Guess(nn.Module):
    def __init__(m): super().__init__(); m.e = nn.Embedding(D + 1, 32, padding_idx=0); m.l = nn.Sequential(nn.Linear(32, 64), nn.ReLU(), nn.Linear(64, D))
    def forward(m, E): return m.l(m.e(E).sum(1) / (E > 0).sum(1, keepdim=True))


def hide(E, r):
    n = (E > 0).sum(1); j = np.floor(r.random(len(E)) * n).astype(int); X = E.copy(); i = np.arange(len(E)); y = E[i, j]; X[i, j] = D; return torch.as_tensor(X), torch.as_tensor(y)


SHOW = {'i paid ___': 'twice', 'i ___ twice': 'paid', 'my ___ is late': 'boots', 'you took the ___ two times': 'money'}; Z = {k: [] for k in ('loss, always the overall shares', 'loss', 'product: loss', 'other words: loss', 'right, product', 'right, other words', 'share of hidden words that are products')}; top = {k: [] for k in SHOW}
for s in range(5):
    r = np.random.default_rng(s); E, G = (encode([p['a'] for p in problem_set(n, q)[0]]) for n, q in ((6000, 700 + s), (2000, 800 + s))); torch.manual_seed(s); m = Guess(); o = torch.optim.Adam(m.parameters(), 3e-3)
    for _ in range(2000): X, y = hide(E[r.integers(0, len(E), 64)], r); L = F.cross_entropy(m(X), y); o.zero_grad(); L.backward(); o.step()
    X, y = hide(G, np.random.default_rng(99)); q = F.log_softmax(m(X), 1).detach().numpy(); y = y.numpy(); L_ = (E > 0).sum(1, keepdims=True); c = np.bincount(E[E > 0], weights=np.broadcast_to(1 / L_, E.shape)[E > 0], minlength=D) + 1e-9; l = -q[np.arange(len(y)), y]; pr = np.isin(y, [ID[t] for t in THINGS]); ok = q.argmax(1) == y
    for k, v in zip(Z, (-np.log(c / c.sum())[y].mean(), l.mean(), l[pr].mean(), l[~pr].mean(), ok[pr].mean(), ok[~pr].mean(), pr.mean())): Z[k].append(v)
    for t in SHOW: x = torch.as_tensor([[D if w == '___' else ID[w] for w in t.split()]]); top[t].append(F.softmax(m(x), 1)[0].detach().numpy())
N['hidden word'] = {k: ms(v) for k, v in Z.items()}; N['hidden word, examples'] = {t: [[V[i], round(float(np.mean(p, 0)[i]), 4), round(float(np.std(p, 0, ddof=1)[i]), 4)] for i in np.argsort(-np.mean(p, 0))[:7]] for t, p in top.items()}
N['different messages'] = len({p['a'] for p in problem_set(6000, 700)[0]}); J['hidden'] = {t: [q[:2] for q in v] for t, v in N['hidden word, examples'].items()}; J['names'] = NAMES; J['words'] = {k: [WORDS[p][k] for p in NAMES] for k in (0, 2)}

# ---- 5 three side tests: the weight of VICReg's last part; the pushes of InfoNCE at the start; why last layer first loses on the product
W3 = {w: [] for w in (.1, .4, 2)}; ST = []; SW = []; UL = {}


def unlabelled(m, u, v):          # what a run shows without labels: partners; messages picked at random; how many directions carry the spread; how many of the 16 numbers have half the healthy spread
    A, B = code(m, u), code(m, v); S = (A * B[np.random.default_rng(0).permutation(len(B))]).sum(1); e = np.linalg.eigvalsh(np.cov(A.T)); return [float((A * B).sum(1).mean()), float(S.mean()), float((S > .9).mean()), float(e.sum() ** 2 / (e ** 2).sum()), float((e > .01 * e.max()).sum()), float((A.std(0) > .125).sum()), float(A.std(0).mean())]
for s in range(20):
    P, y = problem_set(2000, s, seen); Q, t = problem_set(600, 1000 + s, unseen); a, b = (torch.as_tensor(encode([p[k] for p in P])) for k in 'ab'); u, v = (encode([p[k] for p in Q]) for k in 'ab'); y = torch.as_tensor(y)
    for w in W3: m = train(a, b, y, weighed(w), s)[0]; W3[w].append([*judge(m, u, v, t), nearest_two(m, u, v, t)]); UL.setdefault(f'weight {w}', []).append(unlabelled(m, u, v))
    for k, loss in (('pull', pull), ('spread', spread), ('InfoNCE', nce())): UL.setdefault(k, []).append(unlabelled(train(a, b, y, loss, s)[0], u, v))
    torch.manual_seed(s); m = Encoder(); i = torch.randint(0, len(a), (64,)); q = F.softmax(m(a[i]) @ m(b[i]).T / .1, 1).detach(); eye = torch.eye(64, dtype=bool); h = (y[i][:, None] == y[i][None]) & ~eye; ST.append([1 - float(q[eye].mean()), float((q * h).sum(1).mean()), float(h.sum(1).float().mean()), float((q * ~(h | eye)).sum(1).mean())]); bare = lambda x: ' '.join('x' if w in THINGS else w for w in x.split()); ta, tb = ([bare(P[j][k]) for j in i.tolist()] for k in 'ab'); same = torch.tensor([[p == r for r in tb] for p in ta]) & ~eye; SW.append([float(same.sum(1).float().mean()), float((q * same).sum(1).mean()), float(same[eye].float().mean()), float((q * (h & ~same)).sum(1).mean()), float((h & ~same).sum(1).float().mean())])
N["weight of the price for moving together: right of eight, partners, different problems, the two most similar problems"] = {str(w): ms(v) for w, v in W3.items()}
N['InfoNCE before the first step: pull on the partner, push on all hidden partners together, how many hidden, push on all others'] = ms(ST)
N['InfoNCE before the first step: strangers with the very wording of the message, push on them, partners with it, push on the other hidden partners, how many'] = ms(SW)
N['without labels: partners, messages at random, share of random pairs above 0.9, directions that carry the spread, directions above 1%, numbers with half the spread, mean spread'] = {k: ms(v) for k, v in UL.items()}
LF = {}
for s in range(40):
    P, _ = problem_set(2000, s); torch.manual_seed(s); enc = contrast(*(torch.as_tensor(encode([p[k] for p in P])) for k in 'ab')); keep = {k: v.clone() for k, v in enc.state_dict().items()}
    for task, k, n in (('product', 6, 30), ('problem', 8, 10)):
        def draw(seed):
            Q, y = problem_set(6000, seed); T = [p['a'] for p in Q]
            if task == 'product': z = [next((THINGS.index(w) for w in x.split() if w in THINGS), -1) for x in T]; i = [i for i, q in enumerate(z) if q >= 0]; T, y = [T[j] for j in i], np.array([z[j] for j in i])
            return encode(T[:1000]), y[:1000]
        (X, y), (G, g) = draw(3000 + s), draw(4000 + s)
        for name, lr in (('small steps', 3e-4), ('full steps', 3e-3)):
            solo = []; m = Encoder(); m.load_state_dict(keep); p = last_first(m, X[:n], y[:n], k, s, lr, solo)(G); LF.setdefault(f'{task}, {n} labels, {name}', []).append([float((p == g).mean()), *solo[0]])
        torch.manual_seed(s); h = nn.Linear(16, k); LF.setdefault(f'{task}, {n} labels, loss of the random last layer', []).append([float(F.cross_entropy(h(enc(torch.as_tensor(X[:n])) * 10), torch.as_tensor(y[:n])))])
N['last layer first: right on new messages; after its time alone: right on the labels, loss on the labels'] = {k: ms(v) for k, v in LF.items()}; print('side tests', round(time.time() - t0), 's')
os.makedirs(os.path.join(H, 'out'), exist_ok=True); json.dump(N, open(os.path.join(H, 'out/numbers.json'), 'w'), indent=1); open(os.path.join(H, 'parts/22_js_ct_data.js'), 'w').write('// made by compute.py\nwindow.CTD=' + json.dumps(J, separators=(',', ':')) + ';\n'); print(round(time.time() - t0), 's')
