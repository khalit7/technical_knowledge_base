"""Every number of this lesson that is not in the world's numbers.json, the printed code's real output (build_it.py, block by block) and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B compute.py     (about 30 s; writes out/numbers.json, out/blocks.json, parts/22_js_os_data.js)"""
import contextlib, io, json, os, re, sys, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../src/world')]; sys.dont_write_bytecode = True
import lightgbm as lgb, numpy as np, sklearn
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from inbox import CLUES, RULE_CHANGE, TOPICS, best_possible, log_loss, make_inbox, split_by_customer
warnings.filterwarnings('ignore', message='X does not have valid feature names')
n = {}; f_ = lambda v: np.asarray(v, float).tolist(); ms = lambda v: {'mean': f_(np.mean(v, 0)), 'sd': f_(np.std(v, 0, ddof=1)), 'runs': len(v)}
tree = lambda d, s, **k: DecisionTreeClassifier(max_depth=d, random_state=s, **k)
boosted = lambda **k: lgb.LGBMClassifier(**{**dict(n_estimators=150, learning_rate=.05, num_leaves=8, min_child_samples=30, verbose=-1, n_jobs=4, deterministic=True, force_row_wise=True), **k})
score = lambda y, q: [float(((q > .5) == y).mean()), log_loss(y, q)]

# ---- sections 1 and 2: trees of 0 to 14 questions in a row, each trained on 400 messages, 200 inboxes (the world's 12 are the first 12); judged on 20,000 new messages
big = make_inbox(20000, seed=900); BX, By, Bp = big['X'], big['urgent'], big['p']; D = [1, 2, 3, 4, 5, 6, 8, 10, 14]; S = 200
Q, tr_, te_, base = [], [], [], []
for s in range(S):
    b = make_inbox(400, seed=100 + s); m = [tree(d, s).fit(b['X'], b['urgent']) for d in D]; q = np.array([k.predict_proba(BX)[:, 1] for k in m]); Q.append(q.astype(np.float32)); base.append(b['urgent'].mean())
    tr_.append([1 - k.score(b['X'], b['urgent']) for k in m]); te_.append(((q > .5) != By).mean(1))
Q = np.array(Q, float); var = Q.var(0, ddof=1).mean(1); bias2 = ((Q.mean(0) - Bp) ** 2).mean(1) - var / S       # the average of 200 still wobbles a little: var / 200 is taken off
n['dial'] = {'questions': D, 'training': ms(tr_), 'held out': ms(te_), 'no question, training': float(np.mean(base)), 'no question, new': float(By.mean()), 'best possible': 1 - best_possible(Bp)['accuracy'], 'best possible on these labels': 1 - best_possible(Bp, By)['accuracy_here'], 'bias2': f_(bias2), 'variance': f_(var), 'sum': f_(bias2 + var), 'best depth': np.bincount(np.argmin(te_, 1), minlength=9).tolist()}
i = 18823; n['one_message'] = {'clues': dict(zip(CLUES, f_(BX[i]))), 'p': float(Bp[i]), **{str(D[j]): f_(Q[:12, j, i]) for j in (0, 2, 8)}}
# one message that the full tree of inbox 101 fences off alone (message 293), and what happens to new messages in the same box
b = make_inbox(400, seed=101); X, y = b['X'], b['urgent']; m = tree(None, 1).fit(X, y); t = m.tree_; k = 0; path = []; i = 293
while t.children_left[k] >= 0:
    c, v = t.feature[k], t.threshold[k]; left = X[i, c] <= v; k = t.children_left[k] if left else t.children_right[k]; path.append([CLUES[c], 'at most' if left else 'more than', float(v), int(t.n_node_samples[k])])
inside = m.apply(BX) == k; m3 = tree(3, 1).fit(X, y)
n['fence'] = {'clues': dict(zip(CLUES, f_(X[i]))), 'its label': int(y[i]), 'p': float(b['p'][i]), 'path': path, 'new in box': int(inside.sum()), 'urgent of them': int(By[inside].sum()), 'three questions say': float(m3.predict_proba(X[i:i + 1])[0, 1]), 'full: old, new': [1 - m.score(X, y), 1 - m.score(BX, By)], 'three: old, new': [1 - m3.score(X, y), 1 - m3.score(BX, By)]}

# ---- section 3: 100 models that toss a coin, judged on 100 validation messages; then real settings of the tree
r = np.random.default_rng(1); val = (r.random((100, 100)) < .5).sum(1); n['coins'] = {'validation': val.tolist(), 'best': int(val.max()), 'mean': float(val.mean()), 'test of 1000': int((r.random(1000) < .5).sum())}
r = np.random.default_rng(0); v = r.binomial(100, .5, (20000, 100)); n['coins']['best of N, average'] = {str(k): float(v[:, :k].max(1).mean()) for k in (1, 10, 100)}
out = []
for s in range(S):
    b = make_inbox(400, seed=100 + s); X, y = b['X'], b['urgent']; pr = np.random.default_rng(s).permutation(400); i, j = pr[:300], pr[300:]
    k = [tree(d, s, min_samples_leaf=g).fit(X[i], y[i]) for d in (1, 2, 3, 4, 5, 6, 8, 14) for g in (1, 2, 5, 10, 20)]; e = np.array([1 - m.score(X[j], y[j]) for m in k]); w = e.argmin(); out.append([e[w], 1 - k[w].score(BX, By)])
n['forty_settings'] = {'validation, new': f_(np.mean(out, 0)), 'share of inboxes worse on new': float(np.mean([a < b for a, b in out]))}

# ---- section 4: five folds on the same 400 messages
R = []; pick = []
for s in range(S):
    b = make_inbox(400, seed=100 + s); X, y = b['X'], b['urgent']; F = np.array_split(np.random.default_rng(s).permutation(400), 5); E = np.zeros((9, 5), int)
    for q in range(5):
        i = np.concatenate([F[a] for a in range(5) if a != q])
        for a, d in enumerate(D): E[a, q] = (tree(d, s).fit(X[i], y[i]).predict(X[F[q]]) != y[F[q]]).sum()
    if s == 1: n['folds'] = {'questions': D, 'mistakes of 80': E.tolist(), 'sum of 400': E.sum(1).tolist(), 'three questions on new': float(te_[1][2])}
    R.append([E[2, 0] / 80, E[2].sum() / 400]); pick.append([te_[s][E[:, 0].argmin()], te_[s][E.sum(1).argmin()]])
n['folds']['one fold, five folds'] = ms(R); n['folds']['error on new of the tree chosen with one fold, five folds'] = f_(np.mean(pick, 0))

# ---- section 5: learning curves, 8 inboxes, the same settings at every size
N = [100, 200, 400, 800, 1600, 3200, 6400]; C = {'line': [], 'trees': []}
for s in range(8):
    b = make_inbox(6400, seed=200 + s); r = np.random.default_rng(s).permutation(6400); A = []; G = []
    for k in N:
        X, y = b['X'][r[:k]], b['urgent'][r[:k]]
        for L, m in ((A, make_pipeline(StandardScaler(), LogisticRegression(alpha=1, max_iter=3000))), (G, boosted(n_estimators=100, min_child_samples=10))): m.fit(X, y); L.append([log_loss(y, m.predict_proba(X)[:, 1]), log_loss(By, m.predict_proba(BX)[:, 1])])
    C['line'].append(A); C['trees'].append(G)
n['curves'] = {'messages': N, **{k: {'training': f_(np.mean(v, 0)[:, 0]), 'held out': f_(np.mean(v, 0)[:, 1]), 'sd held out': f_(np.std(v, 0, ddof=1)[:, 1])} for k, v in C.items()}, 'best possible': best_possible(Bp)['loss'], 'no clues': log_loss(By, np.full(20000, By.mean()))}

# ---- sections 6 to 8: three leaks, 6 inboxes of 6,000 (the world's seeds and splits)
hope = lambda p: float(np.maximum(p, 1 - p).mean())  # what the rule can expect to get right
W = {}; add = lambda k, v: W.setdefault(k, []).append(v)
for s in range(6):
    b = make_inbox(seed=300 + s); X, y, c, e = b['X'], b['urgent'], b['customer'], b['escalated']; tr, te = split_by_customer(b, .2, seed=s); u = y[te] == 1
    add('best possible', score(y[te], b['p'][te])); add('best possible, expected', hope(b['p'][te])); add('urgent found, the rule', float((b['p'][te] > .5)[u].mean())); add('no clues', score(y[te], np.full(len(te), y[tr].mean()))); q = boosted().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]; add('six clues', score(y[te], q)); add('urgent found, six clues', float((q > .5)[u].mean()))
    E = np.c_[X, e]; m = boosted().fit(E[tr], y[tr]); q = m.predict_proba(E[te])[:, 1]; add('with escalated, tested', score(y[te], q)); add('urgent found, tested with escalated', float((q > .5)[u].mean())); q = m.predict_proba(np.c_[X[te], 0 * e[te]])[:, 1]; add('with escalated, in use', score(y[te], q)); add('urgent found, in use', float((q > .5)[u].mean())); add('escalated among urgent, others', [e[y == 1].mean(), e[y == 0].mean()]); add('escalated alone', float((e[te] == y[te]).mean()))
    r = np.random.default_rng(s).permutation(6000); a, h = r[1200:], r[:1200]; U, t, x = np.c_[X[:, 0], np.eye(5)[b['topic']][:, 1:]], b['minutes_pace'], b['minutes_expected']; miss = lambda q, j: float(np.sqrt(((q - t[j]) ** 2).mean()))
    def minutes(i, j, remember):
        m = LinearRegression().fit(U[i], t[i]); f = np.maximum(m.predict(U), 5); k = np.bincount(c[i], minlength=c.max() + 1); pace = (np.bincount(c[i], t[i] / f[i], c.max() + 1) + .5) / (k + .5); return (f * pace[c] if remember else f)[j]
    kn = np.isin(c[h], c[a]); add('random split: customer known', float(kn.mean())); add('minutes, remembers: random, by customer', [miss(minutes(a, h, True), h), miss(minutes(tr, te, True), te)]); add('minutes, plain line: random, by customer', [miss(minutes(a, h, False), h), miss(minutes(tr, te, False), te)]); add('minutes, best for a stranger: random, by customer', [miss(x[h], h), miss(x[te], te)])
    if s == 0:
        m = LinearRegression().fit(U[tr], t[tr]); j = np.flatnonzero(c == 318); g = m.predict(U[j]); n['slow_customer'] = [[int(X[a_, 0]), TOPICS[b['topic'][a_]], float(t[a_]), float(g_), float(t[a_] / g_)] for a_, g_ in zip(j, g)]
    b = make_inbox(seed=300 + s, rule_change=RULE_CHANGE); X, y, d, p = b['X'], b['urgent'], b['day'], b['p']; late = d >= 150; tr, te = split_by_customer(b, late.mean(), seed=s)
    add('rule changes: random split', score(y[te], boosted().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1])); add('best there, random', score(y[te], p[te])); add('rule changes: last 30 days', score(y[late], boosted().fit(X[~late], y[~late]).predict_proba(X[late])[:, 1])); add('best there, last 30 days', score(y[late], p[late])); add('best there, expected: random, last 30 days', [hope(p[te]), hope(p[late])]); add('share urgent: first 30 days, last 30 days', [y[d < 30].mean(), y[late].mean()])
    m = boosted().fit(X[d < 60], y[d < 60]); add('trained on days 0 to 59, then blocks of 30', [score(y[k], m.predict_proba(X[k])[:, 1])[0] for k in [(d >= w) & (d < w + 30) for w in (60, 90, 120, 150)]]); add('best possible, the same blocks', [score(y[k], p[k])[0] for k in [(d >= w) & (d < w + 30) for w in (60, 90, 120, 150)]])
n['leaks'] = {k: ms(v) for k, v in W.items()}

# ---- the box of section 6: preparing the data before the split. Scaling (100 messages, 5 nearest neighbours) and choosing 20 of 5,000 clues that mean nothing
P = {k: [] for k in ('scaled on all', 'scaled inside', 'chosen on all', 'chosen inside')}
for s in range(20):
    b = make_inbox(100, seed=500 + s); X, y = b['X'], b['urgent']; cv = StratifiedKFold(5, shuffle=True, random_state=s); K = KNeighborsClassifier(5); P['scaled on all'].append(cross_val_score(K, StandardScaler().fit_transform(X), y, cv=cv).mean()); P['scaled inside'].append(cross_val_score(make_pipeline(StandardScaler(), K), X, y, cv=cv).mean())
    X = np.random.default_rng(s).normal(size=(100, 5000)); y = np.repeat([0, 1], 50); L = LogisticRegression(); P['chosen on all'].append(cross_val_score(L, SelectKBest(k=20).fit_transform(X, y), y, cv=cv).mean()); P['chosen inside'].append(cross_val_score(make_pipeline(SelectKBest(k=20), L), X, y, cv=cv).mean())
n['before_split'] = {k: ms(v) for k, v in P.items()}; n['versions'] = {'numpy': np.__version__, 'scikit-learn': sklearn.__version__, 'lightgbm': lgb.__version__}

# ---- Build it on 60 inboxes: how far is the test from the winner's validation score?
from sklearn.model_selection import GroupShuffleSplit
def sixty():
    out = []
    for s in range(60):
        b = make_inbox(2000, seed=s); X, y, who = b['X'], b['urgent'], b['customer']
        def cut(rows, share, seed): a, c = next(GroupShuffleSplit(1, test_size=share, random_state=seed).split(rows, groups=who[rows])); return rows[a], rows[c]
        rest, te = cut(np.arange(2000), .2, 0); tr, va = cut(rest, .25, 1); f = lambda d, i, j: 1 - DecisionTreeClassifier(max_depth=d, random_state=0).fit(X[i], y[i]).score(X[j], y[j])
        v = [f(d, tr, va) for d in D]; k = int(np.argmin(v)); out.append([D[k], v[k], f(D[k], rest, te), f(1, tr, tr), v[0]])
    o = np.array(out); g = o[:, 2] - o[:, 1]
    return {'test minus validation': [float(g.mean()), float(g.std(ddof=1))], 'test better': float((g < 0).mean()), 'chosen': {str(d): int((o[:, 0] == d).sum()) for d in D}, 'one question: validation below training': float((o[:, 4] < o[:, 3]).mean()), 'seed 4': o[4].tolist()}
n['sixty'] = sixty()
# the same 60 inboxes: mistakes on 20,000 new messages minus the winner's validation score, for 9 or 40 settings and 390 or 100 validation messages
def flattery():
    few = [(d, 1) for d in D]; many = [(d, m) for d in (1, 2, 3, 4, 5, 6, 8, 14) for m in (1, 2, 5, 10, 20)]; out = []
    for s in range(60):
        b = make_inbox(2000, seed=s); X, y, who = b['X'], b['urgent'], b['customer']
        def cut(rows, share, seed): a, c = next(GroupShuffleSplit(1, test_size=share, random_state=seed).split(rows, groups=who[rows])); return rows[a], rows[c]
        tr, va = cut(cut(np.arange(2000), .2, 0)[0], .25, 1); small = np.random.default_rng(s).permutation(va)[:100]; row = []
        for S_ in (few, many):
            ms_ = [DecisionTreeClassifier(max_depth=d, min_samples_leaf=m, random_state=0).fit(X[tr], y[tr]) for d, m in S_]
            for j in (va, small): v = [1 - m.score(X[j], y[j]) for m in ms_]; k = int(np.argmin(v)); row.append((1 - ms_[k].score(BX, By)) - v[k])
        out.append(row)
    return dict(zip(('9 settings, 390', '9 settings, 100', '40 settings, 390', '40 settings, 100'), f_(np.mean(out, 0))))
n['flattery'] = flattery()

blocks = {}; space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(HERE, 'build_it.py')).read())[1:], 1):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): exec(compile(c, 'build_it.py', 'exec'), space)
    assert not err.getvalue(), err.getvalue(); blocks[f'b{i}'] = {'code': c, 'out': out.getvalue()}
json.dump(blocks, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
r = lambda v, d=4: [r(a, d) for a in v] if isinstance(v, (list, tuple)) else round(float(v), d); L = n['leaks']
fig = {'D': D, 'train': r(n['dial']['training']['mean']), 'held': r(n['dial']['held out']['mean']), 'none': r([n['dial']['no question, training'], n['dial']['no question, new']]), 'best': r(n['dial']['best possible']), 'bias2': r(bias2.tolist()), 'var': r(var.tolist()), 'sum': r((bias2 + var).tolist()),
       'one': {k: r(v, 3) for k, v in n['one_message'].items() if k != 'clues'}, 'path': [[a, b_, r(v, 2), k] for a, b_, v, k in path], 'coins': n['coins']['validation'], 'folds': n['folds']['mistakes of 80'], 'N': N, 'line': [r(n['curves']['line'][k]) for k in ('training', 'held out')], 'trees': [r(n['curves']['trees'][k]) for k in ('training', 'held out')], 'lossBest': r(n['curves']['best possible']), 'lossNone': r(n['curves']['no clues']),
       'blocks': [r(L['trained on days 0 to 59, then blocks of 30']['mean']), r(L['best possible, the same blocks']['mean'])]}
open(os.path.join(HERE, 'parts/22_js_os_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. Trees of 1 to 14 questions, 12 predictions for one message, coin models, folds, learning curves, blocks of 30 days.\nwindow.OSD=' + json.dumps(fig, separators=(',', ':')) + ';\n')
if __name__ == '__main__':
    print(json.dumps(n)); [print(k + ':\n' + c['out']) for k, c in blocks.items()]
