"""What the inbox shows, lesson by lesson, over several seeds. python exp_inbox.py table|splits|losses|small|deep   -> runs/<name>.json   (CPU, each under about a minute)
Every number a lesson may quote from the simulated inbox is computed here. 'mean' and 'sd' are over seeds; a seed changes the inbox and the training."""
import json, os, sys, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np, torch, lightgbm as lgb
from torch import nn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import HuberRegressor, LinearRegression, LogisticRegression, QuantileRegressor
from sklearn.metrics import average_precision_score, precision_recall_fscore_support, roc_auc_score
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from inbox import *
warnings.filterwarnings('ignore'); torch.set_num_threads(int(os.environ['OMP_NUM_THREADS']))
HERE = os.path.dirname(os.path.abspath(__file__)); bce = nn.functional.binary_cross_entropy_with_logits
ms = lambda v: {'mean': np.mean(v, 0).tolist(), 'sd': np.std(v, 0, ddof=1).tolist(), 'seeds': len(v)}
score = lambda y, q: [float(((q > .5) == y).mean()), log_loss(y, q)]
line = lambda C=1e4: LogisticRegression(C=C, max_iter=3000)
boosted = lambda **k: lgb.LGBMClassifier(**{**dict(n_estimators=150, learning_rate=.05, num_leaves=8, min_child_samples=30, verbose=-1, n_jobs=4, deterministic=True, force_row_wise=True), **k})


def layers(sizes, act=nn.ReLU, norm=False, drop=0.):
    m = []
    for a, b in zip(sizes[:-2], sizes[1:-1]):
        m += [nn.Linear(a, b)] + ([nn.LayerNorm(b)] if norm else []) + [act()] + ([nn.Dropout(drop)] if drop else [])
    return nn.Sequential(*m, nn.Linear(sizes[-2], sizes[-1]))


def train(m, X, y, epochs=40, lr=3e-3, wd=1e-2, batch=64, opt=None, watch=None, warm=True, smooth=0.):
    X, y = torch.as_tensor(X, dtype=torch.float32), torch.as_tensor(y, dtype=torch.float32); y = y * (1 - smooth) + smooth / 2
    o = opt(m) if opt else torch.optim.AdamW(m.parameters(), lr, weight_decay=wd); steps = epochs * -(-len(X) // batch); s = torch.optim.lr_scheduler.OneCycleLR(o, lr, total_steps=steps) if warm else None; log = []
    for e in range(epochs):
        m.train()
        for i in torch.randperm(len(X)).split(batch):
            o.zero_grad(); bce(m(X[i])[:, 0], y[i]).backward(); o.step(); s and s.step()
        if watch: log.append(watch(m))
    return log


def prob(m, X):
    m.eval()
    with torch.no_grad(): return torch.sigmoid(m(torch.as_tensor(X, dtype=torch.float32))[:, 0]).double().numpy()


def table():
    """The model table: one fresh inbox of 6,000 per seed, 70% of the customers to train on, the rest held out."""
    R, P = {}, []
    for s in range(8):
        b = make_inbox(seed=s); X, y, p = b['X'], b['urgent'], b['p']; tr, te = split_by_customer(b, seed=s); Z = StandardScaler().fit(X[tr]).transform(X); V = with_products(X); V = StandardScaler().fit(V[tr]).transform(V); torch.manual_seed(s); m = layers([6, 32, 32, 1]); train(m, Z[tr], y[tr])
        q = {'best possible': p[te], 'line with three made-up clues': line().fit(V[tr], y[tr]).predict_proba(V[te])[:, 1], 'boosted trees': boosted().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1], 'random forest': RandomForestClassifier(300, min_samples_leaf=5, n_jobs=4, random_state=s).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1],
             'small network': prob(m, Z[te]), 'logistic regression': line().fit(Z[tr], y[tr]).predict_proba(Z[te])[:, 1], 'always "not urgent"': np.full(len(te), y[tr].mean())}
        for k, v in q.items():
            pr = precision_recall_fscore_support(y[te], v > .5, average='binary', zero_division=0)[:3]; R.setdefault(k, []).append(score(y[te], v) + [*pr, average_precision_score(y[te], v), roc_auc_score(y[te], v)])
        P.append([y.mean(), *best_possible(p).values(), len(te)])
    A = {k: np.array(v) for k, v in R.items()}; gap = lambda a, b, j: ms((A[a] - A[b])[:, j] * (1 if j == 0 else -1)) | {'seeds won': int(((A[a] - A[b])[:, j] * (1 if j == 0 else -1) > 0).sum())}
    pairs = [('best possible', 'boosted trees'), ('boosted trees', 'small network'), ('small network', 'logistic regression'), ('logistic regression', 'always "not urgent"'), ('boosted trees', 'logistic regression')]
    return {'columns': ['accuracy', 'loss', 'precision', 'recall', 'F1', 'average precision', 'ROC area'], 'models': {k: ms(v) for k, v in A.items()}, 'gaps_same_messages': {f'{a} over {b}': {'accuracy': gap(a, b, 0), 'loss': gap(a, b, 1)} for a, b in pairs}, 'urgent share, expected best accuracy, expected best loss, held-out messages': ms(P)}


def splits():
    """Lesson 2 (and 5): flexibility, bias and variance, more data, three leaks, time."""
    out = {}; big = make_inbox(20000, seed=900); BX, By = big['X'], big['urgent']; D = [1, 2, 3, 4, 5, 6, 8, 10, 14, 20]
    tr_, te_, P = [], [], []
    for s in range(12):
        b = make_inbox(400, seed=100 + s); t = [DecisionTreeClassifier(max_depth=d, random_state=s).fit(b['X'], b['urgent']) for d in D]; tr_.append([1 - m.score(b['X'], b['urgent']) for m in t]); te_.append([1 - m.score(BX, By) for m in t]); P.append([m.predict_proba(BX)[:, 1] for m in t])
    P = np.array(P); out['tree_depth_400_messages'] = {'depth': D, 'training error': ms(tr_), 'held-out error': ms(te_), 'best possible error': 1 - best_possible(big['p'])['accuracy'], 'bias squared': ((P.mean(0) - big['p']) ** 2).mean(1).tolist(), 'variance': P.var(0).mean(1).tolist()}
    N = [100, 200, 400, 800, 1600, 3200, 6400]; cur = {'logistic regression': [], 'boosted trees': []}
    for s in range(5):
        b = make_inbox(6400, seed=200 + s); r = np.random.default_rng(s).permutation(6400); sc = StandardScaler().fit(b['X']); a = []; g = []
        for n in N:
            i = r[:n]; a.append(log_loss(By, line(1).fit(sc.transform(b['X'][i]), b['urgent'][i]).predict_proba(sc.transform(BX))[:, 1])); g.append(log_loss(By, boosted(min_child_samples=10 if n < 800 else 30, n_estimators=60 if n < 800 else 150).fit(b['X'][i], b['urgent'][i]).predict_proba(BX)[:, 1]))
        cur['logistic regression'].append(a); cur['boosted trees'].append(g)
    out['learning_curve_loss'] = {'messages': N, **{k: ms(v) for k, v in cur.items()}, 'best possible': best_possible(big['p'])['loss']}
    G = {k: [] for k in ('split by customer', 'split at random', 'best possible for a customer never seen')}; L = {k: [] for k in ('best possible', 'with "was escalated", tested the same way', 'with "was escalated", in use (not written yet)')}; T = {k: [] for k in ('tested at random', 'tested on the last 30 days', 'rule changes: tested at random', 'rule changes: tested on the last 30 days', 'rule changes: best possible, last 30 days')}
    for s in range(6):
        b = make_inbox(seed=300 + s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, .2, seed=s); r = np.random.default_rng(s).permutation(6000); a, h = r[1200:], r[:1200]
        U, t, e, c = np.c_[X[:, 0], np.eye(5)[b['topic']][:, 1:]], b['minutes_pace'], b['minutes_expected'], b['customer']; miss = lambda q, j: float(np.sqrt(((q - t[j]) ** 2).mean()))
        def remembers(i, j):       # a line on words and topic, times the customer's usual pace if the customer was in the training data
            m = LinearRegression().fit(U[i], t[i]); f = np.maximum(m.predict(U), 5); n = np.bincount(c[i], minlength=c.max() + 1); pace = (np.bincount(c[i], t[i] / f[i], c.max() + 1) + .5) / (n + .5); return (f * pace[c])[j]
        G['split by customer'].append(miss(remembers(tr, te), te)); G['split at random'].append(miss(remembers(a, h), h)); G['best possible for a customer never seen'].append(miss(e[te], te))
        L['best possible'].append(score(y[te], b['p'][te]))
        E = np.c_[X, b['escalated']]; m = boosted().fit(E[tr], y[tr]); L['with "was escalated", tested the same way'].append(score(y[te], m.predict_proba(E[te])[:, 1])); L['with "was escalated", in use (not written yet)'].append(score(y[te], m.predict_proba(np.c_[X[te], np.zeros(len(te))])[:, 1]))
        for nm, c in (('', 0.), ('rule changes: ', RULE_CHANGE)):
            b = make_inbox(seed=300 + s, rule_change=c); X, y = b['X'], b['urgent']; late = b['day'] >= DAYS - 30; tr, te = split_by_customer(b, late.mean(), seed=s); T[nm + 'tested at random'].append(score(y[te], boosted().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1])); m = boosted().fit(X[~late], y[~late]); T[nm + 'tested on the last 30 days'].append(score(y[late], m.predict_proba(X[late])[:, 1]))
            if c: T['rule changes: best possible, last 30 days'].append(score(y[late], b['p'][late]))
    out['same_customer_leak_rmse_minutes'] = {k: ms(v) for k, v in G.items()}; out['leaks_accuracy_loss'] = {k: ms(v) for k, v in L.items()}; out['time_accuracy_loss'] = {k: ms(v) for k, v in T.items()}
    K = {'raw clues': [], 'scaled clues': [], 'always the mean': []}
    for s in range(6):
        b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); Z = StandardScaler().fit(X[tr]).transform(X)
        for k, U in (('raw clues', X), ('scaled clues', Z)): K[k].append(score(y[te], KNeighborsClassifier(25).fit(U[tr], y[tr]).predict_proba(U[te])[:, 1]) + [float(np.sqrt(((KNeighborsRegressor(25).fit(U[tr], b['minutes'][tr]).predict(U[te]) - b['minutes_expected'][te]) ** 2).mean()))])
        K['always the mean'].append(score(y[te], np.full(len(te), y[tr].mean())) + [float(b['minutes_expected'][te].std())])
    out['nearest_25_neighbours'] = {'columns': ['urgent: accuracy', 'urgent: loss', 'minutes: distance to the expected minutes (rms)'], **{k: ms(v) for k, v in K.items()}}
    b = make_inbox(seed=0); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=0); B = [1, 3, 10, 30, 100, 300, 1000, 3000]; m = boosted(n_estimators=3000, num_leaves=16, learning_rate=.1).fit(X[tr], y[tr]); out['boosting_rounds'] = {'rounds': B, 'training loss': [log_loss(y[tr], m.predict_proba(X[tr], num_iteration=k)[:, 1]) for k in B], 'held-out loss': [log_loss(y[te], m.predict_proba(X[te], num_iteration=k)[:, 1]) for k in B]}
    return out


def losses():
    """Lessons 1 and 4: reading weights, two clues that say the same thing, absurd times, wrong labels, a rare class."""
    out = {}; W = {k: [] for k in ('words only', 'words and characters')}; M = {k: [] for k in ('squared', 'squared, clean times', 'Huber', 'absolute')}; onehot = lambda t: np.eye(5)[t][:, 1:]
    lab = {k: [] for k in ('clean labels', '20% of labels wrong', '20% wrong, label smoothing 0.2')}; bal = {'plain': [], 'urgent counts 5 times': []}
    for s in range(6):
        b = make_inbox(seed=s); w = b['X'][:, :1]; T = onehot(b['topic']); tr, te = split_by_customer(b, seed=s); f = np.c_[w, T]; e = b['minutes_expected']
        W['words only'].append(LinearRegression().fit(f[tr], b['minutes'][tr]).coef_.tolist() + [LinearRegression().fit(f[tr], b['minutes'][tr]).intercept_]); W['words and characters'].append(LinearRegression().fit(np.c_[w, b['characters']][tr], b['minutes'][tr]).coef_.tolist())
        i = tr[:1500]; fit = {'squared': LinearRegression().fit(f[i], b['minutes_logged'][i]), 'squared, clean times': LinearRegression().fit(f[i], b['minutes'][i]), 'Huber': HuberRegressor(max_iter=1000).fit(f[i], b['minutes_logged'][i]), 'absolute': QuantileRegressor(quantile=.5, alpha=0).fit(f[i], b['minutes_logged'][i])}
        for k, m in fit.items(): M[k].append([float(np.abs(m.predict(f[te]) - e[te]).mean()), float((m.predict(f[te]) - e[te]).mean())])
        X, y = b['X'], b['urgent_true']; Z = StandardScaler().fit(X[tr]).transform(X); wrong = make_inbox(seed=s, wrong_labels=.2)['urgent']
        for k, t, sm in (('clean labels', y, 0), ('20% of labels wrong', wrong, 0), ('20% wrong, label smoothing 0.2', wrong, .2)):
            torch.manual_seed(s); m = layers([6, 128, 128, 1]); train(m, Z[tr], t[tr], 60, wd=0, smooth=sm); lab[k].append(score(y[te], prob(m, Z[te])))
        for k, c in (('plain', None), ('urgent counts 5 times', {0: 1, 1: 5})):
            q = LogisticRegression(C=1e4, class_weight=c, max_iter=3000).fit(Z[tr], y[tr]).predict_proba(Z[te])[:, 1]; bal[k].append([*precision_recall_fscore_support(y[te], q > .5, average='binary')[:2], score(y[te], q)[0], float(q.mean()), float(y[te].mean())])
    out['minutes_weights'] = {k: ms(v) for k, v in W.items()}; out['minutes_weights_columns'] = 'words only: per word, then refund, login, damaged, praise against delivery, then start. True: 1.4, 9, -4, 15, -6, 5'
    out['absurd_times'] = {'columns': ['mean distance to the expected minutes', 'mean signed error'], **{k: ms(v) for k, v in M.items()}}; out['wrong_labels_accuracy_loss_on_true_labels'] = {k: ms(v) for k, v in lab.items()}; out['weighting_the_rare_class'] = {'columns': ['precision', 'recall', 'accuracy', 'mean probability', 'share urgent'], **{k: ms(v) for k, v in bal.items()}}
    return out


def small():
    """Lesson 10: 300 labelled messages and a network with 200,000 weights; each brake alone. Lesson 7: width, and the four corners from random starts."""
    out = {}; big = make_inbox(8000, seed=901); B = {}; act = {'no bend': nn.Identity, 'ReLU': nn.ReLU, 'tanh': nn.Tanh, 'GELU': nn.GELU, 'sigmoid': nn.Sigmoid}; C = {}
    for s in range(6):
        b = make_inbox(3000, seed=400 + s); i = np.random.default_rng(s).permutation(3000)[:300]; sc = StandardScaler().fit(b['X'][i]); Z, y, V = sc.transform(b['X']), b['urgent'], sc.transform(big['X']); r = np.random.default_rng(50 + s)
        curve = []; look = lambda m: curve.append(log_loss(big['urgent'], prob(m, V)))
        for k, kw, d, idx in (('nothing', {}, 0, i), ('weight decay 3', dict(wd=3.), 0, i), ('dropout 0.5', {}, .5, i), ('early stopping', {}, 0, i), ('ten times the messages', {}, 0, np.arange(3000)), ('small network (8 units)', {}, 0, i)):
            torch.manual_seed(s); m = layers([6, 8, 1] if 'small' in k else [6, 440, 440, 1], drop=d); a = dict(wd=0., epochs=60, lr=1e-3, warm=False) | kw; curve.clear()
            if k == 'early stopping':
                v = idx[:60]; f = idx[60:]; vl = []; best = [9, None]
                def stop(m):
                    l = log_loss(y[v], prob(m, Z[v]))
                    if l < best[0]: best[:] = [l, {n: t.clone() for n, t in m.state_dict().items()}]
                train(m, Z[f], y[f], watch=stop, **a); m.load_state_dict(best[1]); idx = f
            else: train(m, Z[idx], y[idx], watch=look if k == 'nothing' else None, **a)
            if k == 'nothing': C.setdefault('curve', []).append(list(curve))
            B.setdefault(k, []).append(score(y[idx], prob(m, Z[idx])) + score(big['urgent'], prob(m, V)))
        B.setdefault('boosted trees', []).append([0, 0] + score(big['urgent'], boosted(n_estimators=60, min_child_samples=10).fit(Z[i], y[i]).predict_proba(V)[:, 1])); B.setdefault('best possible', []).append([0, 0] + score(big['urgent'], big['p']))
    out['300_messages'] = {'columns': ['training accuracy', 'training loss', 'held-out accuracy', 'held-out loss'], **{k: ms(v) for k, v in B.items()}}; out['300_messages_held_out_loss_by_epoch_nothing'] = np.mean(C['curve'], 0).round(4).tolist()
    W = {}
    for s in range(4):
        b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); Z = StandardScaler().fit(X[tr]).transform(X)
        for k, sz, a in [(f'{w} units', [6, w, 1], nn.ReLU) for w in (1, 2, 4, 8, 32)] + [('two layers of 32, ' + n, [6, 32, 32, 1], a) for n, a in act.items()]:
            torch.manual_seed(s); m = layers(sz, a); train(m, Z[tr], y[tr], 20, lr=1e-2); W.setdefault(k, []).append(score(y[te], prob(m, Z[te])))
    out['width_and_bends_accuracy_loss'] = {k: ms(v) for k, v in W.items()}
    X = torch.tensor([[0, 0], [0, 1], [1, 0], [1, 1.]]); t = torch.tensor([0, 1, 1, 0.]); S = {}
    for w in (2, 3, 4, 8):
        ok = 0
        torch.manual_seed(w); n = 4000; W1 = (torch.randn(n, w, 2)).requires_grad_(); b1 = torch.zeros(n, w, requires_grad=True); W2 = (torch.randn(n, w)).requires_grad_(); b2 = torch.zeros(n, requires_grad=True); o = torch.optim.Adam([W1, b1, W2, b2], .03)
        for _ in range(1500):
            z = (torch.relu(torch.einsum('nwi,ei->new', W1, X) + b1[:, None]) * W2[:, None]).sum(-1) + b2[:, None]; o.zero_grad(); bce(z, t.expand(n, 4), reduction='none').mean(1).sum().backward(); o.step()
        S[str(w)] = float(((z > 0) == (t > 0)).all(1).float().mean())
    out['corners_solved_from_4000_random_starts'] = S; return out


def deep():
    """Lessons 8, 9 and 11: the inbox network 20 layers deep, 64 units each: sizes of the signal, what trains, which optimiser, broken runs."""
    out = {}; b = make_inbox(seed=0); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=0); Z = StandardScaler().fit(X[tr]).transform(X).astype(np.float32); x0 = torch.tensor(Z[tr][:512]); H, w = 20, 64
    def init(m, k):
        for l in m:
            if isinstance(l, nn.Linear):
                n = l.weight.shape[1]; nn.init.normal_(l.weight, 0, {'sd 0.01': .01, 'sd 1': 1., 'Xavier, 1/n': n ** -.5, 'He, 2/n': (2 / n) ** .5}[k]); nn.init.zeros_(l.bias)
        return m
    S = {}
    for k in ('sd 0.01', 'sd 1', 'Xavier, 1/n', 'He, 2/n'):
        for a in (nn.ReLU, nn.Tanh):
            v = []
            for s in range(5):
                torch.manual_seed(s); m = init(layers([6] + [w] * H + [1], a), k); h = x0; r = []
                with torch.no_grad():
                    for l in m[:-1]:
                        h = l(h)
                        if isinstance(l, a): r.append(float(h.pow(2).mean().sqrt()))
                v.append(r)
            S[f'{a.__name__}, {k}'] = np.exp(np.mean(np.log(np.maximum(v, 1e-45)), 0)).tolist()
    out['signal_size_by_layer'] = S
    class Res(nn.Module):
        def __init__(s, w, norm): super().__init__(); s.n = nn.LayerNorm(w) if norm else nn.Identity(); s.a, s.b = nn.Linear(w, w), nn.Linear(w, w)
        def forward(s, h): return h + s.b(torch.relu(s.a(s.n(h))))
    def run(m, **k):
        a = dict(epochs=6, lr=1e-3, wd=0., warm=False) | k; train(m, Z[tr], y[tr], **a); return score(y[tr], prob(m, Z[tr])) + score(y[te], prob(m, Z[te]))
    T = {}
    mk = {'plain, sd 0.01': lambda: init(layers([6] + [w] * H + [1]), 'sd 0.01'), 'plain, He': lambda: init(layers([6] + [w] * H + [1]), 'He, 2/n'), 'LayerNorm, sd 0.01': lambda: init(layers([6] + [w] * H + [1], norm=True), 'sd 0.01'), 'LayerNorm, He': lambda: init(layers([6] + [w] * H + [1], norm=True), 'He, 2/n'), 'residual and LayerNorm': lambda: nn.Sequential(nn.Linear(6, w), *[Res(w, True) for _ in range(H // 2)], nn.LayerNorm(w), nn.Linear(w, 1))}
    for k, f in mk.items():
        for s in range(3): torch.manual_seed(s); T.setdefault(k, []).append(run(f()))
    out['twenty_layers_six_passes'] = {'columns': ['training accuracy', 'training loss', 'held-out accuracy', 'held-out loss'], **{k: ms(v) for k, v in T.items()}}
    O = {}; opts = {'plain gradient descent': lambda lr: lambda m: torch.optim.SGD(m.parameters(), lr), 'momentum 0.9': lambda lr: lambda m: torch.optim.SGD(m.parameters(), lr, momentum=.9), 'RMSprop': lambda lr: lambda m: torch.optim.RMSprop(m.parameters(), lr), 'AdamW': lambda lr: lambda m: torch.optim.AdamW(m.parameters(), lr, weight_decay=.01)}
    for k, f in opts.items():
        for lr in ((.003, .01, .03, .1) if 'grad' in k or 'mom' in k else (.0003, .001, .003, .01)):
            v = []
            for s in range(2): torch.manual_seed(s); m = mk['plain, He'](); v.append(run(m, epochs=4, opt=f(lr))[1])
            O[f'{k}, step {lr}'] = [float(np.nan_to_num(np.mean(v), nan=99.)), v]
    out['optimisers_training_loss_after_four_passes'] = O
    class NoZero(torch.optim.SGD):
        def zero_grad(self, *a, **k): pass
    R = {}; net = lambda: layers([6, 64, 64, 1]); shuffled = np.random.default_rng(0).permutation(y[tr]); o_ = np.argsort(y[tr], kind='stable')
    def log_run(m, X_, y_, opt, order=False, first=[None]):
        X_, y_ = torch.tensor(X_), torch.tensor(y_, dtype=torch.float32); o = opt(m); L = []
        for e in range(4):
            for i in (torch.arange(len(X_)) if order else torch.randperm(len(X_))).split(64): o.zero_grad(); l = bce(m(X_[i])[:, 0], y_[i]); l.backward(); o.step(); L.append(float(l.detach()))
        return {'first loss': L[0], 'batch loss': [float(np.nan_to_num(np.mean(L[j:j + 11]), nan=99., posinf=99.)) for j in range(0, len(L), 11)], 'held-out': [float(np.nan_to_num(v, nan=99.)) for v in score(y[te], prob(m, Z[te]))]}
    adam = lambda lr: lambda m: torch.optim.Adam(m.parameters(), lr); raw = X.astype(np.float32); minute = raw.copy(); minute[:, 3] *= 24 * 60; E = np.c_[Z, b['escalated']].astype(np.float32); s_ = torch.manual_seed
    s_(0); R['healthy'] = log_run(net(), Z[tr], y[tr], adam(3e-3)); s_(0); R['step too large'] = log_run(net(), Z[tr], y[tr], adam(1.)); s_(0); R['step too small'] = log_run(net(), Z[tr], y[tr], adam(3e-6)); s_(0); R['labels shuffled'] = log_run(net(), Z[tr], shuffled, adam(3e-3)); s_(0); R['sorted by label, never shuffled'] = log_run(net(), Z[tr][o_], y[tr][o_], adam(3e-3), order=True)
    s_(0); R['gradients never cleared'] = log_run(net(), Z[tr], y[tr], lambda m: NoZero(m.parameters(), .1)); s_(0); R['the same, cleared'] = log_run(net(), Z[tr], y[tr], lambda m: torch.optim.SGD(m.parameters(), .1)); s_(0); m = net(); nn.init.constant_(m[0].bias, -30.); R['dead units'] = log_run(m, Z[tr], y[tr], adam(3e-3)); s_(0); R['clues not scaled'] = log_run(net(), raw[tr], y[tr], adam(3e-3)); s_(0); zs, Z = Z, minute; R['clues not scaled, account age in minutes'] = log_run(net(), minute[tr], y[tr], adam(3e-3)); Z = raw; s_(0); R['clues not scaled'] = log_run(net(), raw[tr], y[tr], adam(3e-3)); Z = zs
    zt = Z.copy(); Z = E; s_(0); R['leak'] = log_run(layers([7, 64, 64, 1]), E[tr], y[tr], adam(3e-3)); Z = zt
    out['six_broken_runs_and_more'] = R; return out


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'runs'), exist_ok=True)
    def short(v):
        if isinstance(v, dict): return {k: short(u) for k, u in v.items()}
        if isinstance(v, (list, tuple)): return [short(u) for u in v]
        return float(f'{v:.5g}') if isinstance(v, (float, np.floating)) else v
    for n in sys.argv[1:]:
        json.dump(short(globals()[n]()), open(os.path.join(HERE, f'runs/{n}.json'), 'w'), indent=1); print('runs/' + n + '.json')
