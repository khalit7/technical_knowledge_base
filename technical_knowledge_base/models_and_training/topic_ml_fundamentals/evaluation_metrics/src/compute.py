"""Every inbox number of this lesson, the printed code's real output (build_it.py, block by block) and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py     (seconds; writes out/numbers.json, out/blocks.json, parts/23_js_ev_data.js)
Eight simulated inboxes (seeds 0 to 7, as in the world's measured.table), 6,000 messages each, about 1,778 of them held out, split by customer.
Two models: 'plain' is logistic regression on the six clues; 'better' has lesson 1's three made-up clues as well. No penalty; the scaler learns on the training part."""
import contextlib, io, json, os, re, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../src/world')]; sys.dont_write_bytecode = True
import numpy as np, sklearn
from inbox import log_loss, make_inbox, split_by_customer, with_products
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score, roc_curve, precision_recall_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
MISS, ALARM, SHOW = 45, 5, 2          # minutes lost by a missed urgent message and by a false alarm (assumed for the lesson); the inbox whose counts are printed
sig = lambda z: 1 / (1 + np.exp(-z)); mean = lambda v: np.mean(np.array(v, float), 0).tolist()


def counts(y, act): return [int((act & (y == 1)).sum()), int((act & (y == 0)).sum()), int((~act & (y == 1)).sum()), int((~act & (y == 0)).sum())]     # TP, FP, FN, TN


def cost(y, act): c = counts(y, act); return MISS * c[2] + ALARM * c[1]


fit = lambda A, y: make_pipeline(StandardScaler(), LogisticRegression(alpha=0, max_iter=3000)).fit(A, y)
n = {'seeds': 8, 'miss': MISS, 'alarm': ALARM, 'shown inbox (seed)': SHOW, 'sklearn': sklearn.__version__}; T = [.5, .3, .2, .1, .05, .02]; R = {k: [] for k in ('cost', 'cost_plain', 'silent', 'all', 'chosen', 'chosen_t', 'auc', 'ap', 'rare_auc', 'rare_ap', 'rare_counts', 'full_counts', 'rare_pr', 'top', 'f1', 'share', 'held', 'loss', 'loss2', 'auc2', 'acc', 'acc2', 'counts01', 'cost01_2')}; P1, P2, Y = [], [], []
for s in range(8):
    b = make_inbox(seed=s); X, y = b['X'], b['urgent']; tr, te = split_by_customer(b, seed=s); V = with_products(X); m, g = fit(X[tr], y[tr]), fit(V[tr], y[tr]); u = y[te]
    qp, z = m.predict_proba(X[te])[:, 1], g.decision_function(V[te]); q, q2 = sig(z), sig(2 * z)
    R['held'].append(len(te)); R['share'].append(u.mean()); R['cost'].append([cost(u, q > t) for t in T]); R['cost_plain'].append([cost(u, qp > t) for t in T]); R['silent'].append(MISS * int(u.sum())); R['all'].append(ALARM * int((1 - u).sum()))
    R['auc'].append([roc_auc_score(u, qp), roc_auc_score(u, q)]); R['ap'].append([average_precision_score(u, qp), average_precision_score(u, q)]); R['f1'].append(f1_score(u, q > .5)); R['counts01'].append(counts(u, q > .1))
    # the threshold chosen by trying, on a quarter of the training customers that the model for it has not seen
    r = np.random.default_rng([3, s]); cust = np.unique(b['customer'][tr]); out = np.isin(b['customer'][tr], r.choice(cust, len(cust) // 4, replace=False)); h = fit(V[tr][~out], y[tr][~out]); qv = h.predict_proba(V[tr][out])[:, 1]
    grid = np.arange(1, 100) / 100; best = float(grid[int(np.argmin([cost(y[tr][out], qv > t) for t in grid]))]); R['chosen_t'].append(best); R['chosen'].append(cost(u, q > best))
    # urgent ten times rarer: each tenth of the urgent messages in turn, with all the others
    pos, neg = np.flatnonzero(u == 1), np.flatnonzero(u == 0); parts = [np.r_[neg, pos[k::10]] for k in range(10)]
    R['rare_auc'].append(np.mean([roc_auc_score(u[k], q[k]) for k in parts])); R['rare_ap'].append(np.mean([average_precision_score(u[k], q[k]) for k in parts])); c = np.mean([counts(u[k], q[k] > .5) for k in parts], 0); R['rare_counts'].append(c); f = counts(u, q > .5); R['full_counts'].append(f); R['rare_pr'].append([f[0] / (f[0] + f[1]), f[0] / (f[0] + f[2]), f[1] / (f[1] + f[3]), c[0] / (c[0] + c[1])])
    # the 50 messages at the top of the list, plain and better
    R['top'].append([[u[np.argsort(-v, kind='stable')[:k]].sum() / d for d in (k, u.sum())] for v in (qp, q) for k in (50,)])
    # the same order, wrong probabilities: every score doubled
    R['loss'].append(log_loss(u, q)); R['loss2'].append(log_loss(u, q2)); R['auc2'].append(roc_auc_score(u, z * 2)); R['acc'].append(((q > .5) == u).mean()); R['acc2'].append(((q2 > .5) == u).mean()); R['cost01_2'].append(cost(u, q2 > .1)); P1.append(q); P2.append(q2); Y.append(u)
    if s == SHOW:
        n['counts'] = {'silent': counts(u, q > 2), 'plain': counts(u, qp > .5), 'better': counts(u, q > .5), 'better at 0.1': counts(u, q > .1), 'held out': len(te), 'urgent': int(u.sum())}
        rare = parts[0]; roc = {k: [np.round(v, 4) for v in roc_curve(u[i], q[i])[:2]] for k, i in (('all', slice(None)), ('rare', rare))}; pr = {k: [np.round(v, 4) for v in precision_recall_curve(u[i], q[i])[:2]] for k, i in (('all', slice(None)), ('rare', rare))}
for k, v in R.items(): n[k] = mean(v)
n['range'] = {k: [float(np.min(R[k])), float(np.max(R[k]))] for k in ('f1', 'loss', 'loss2', 'held', 'share', 'chosen_t', 'acc', 'silent', 'all')}; n['thresholds'] = T; n['cost by inbox'] = R['cost']; n['cost01_2 by inbox'] = R['cost01_2']; n['f1 by inbox'] = R['f1']; n['cheapest of T by inbox'] = [T[int(np.argmin(c))] for c in R['cost']]
A, B, U = map(np.concatenate, (P1, P2, Y)); n['groups'] = [[float(a), float(b), *[x for q in (A, B) for i in [(q > a) & (q <= b)] for x in (int(i.sum()), float(q[i].mean()), float(U[i].mean()))]] for a, b in zip((0, .1, .3, .5, .7, .9), (.1, .3, .5, .7, .9, 1))]
grid = np.arange(1, 100) / 100; n['cost curve'] = [[float(t), float(np.mean([cost(u, q > t) for u, q in zip(Y, P1)]))] for t in grid]; n['cheapest on the curve'] = min(n['cost curve'], key=lambda r: r[1])

# the printed code
B_, env = {}, {}
for name, body in re.findall(r'# --- (\w+)\n(.*?)(?=# --- |\Z)', open(os.path.join(HERE, 'build_it.py')).read(), re.S):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(body, env)
    B_[name] = {'code': body.rstrip() + '\n', 'out': out.getvalue()}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1, default=float); json.dump(B_, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)


def thin(x, y, step=.006):           # keep the shape: drop a point only if it is closer than step to the last one kept
    out = [[float(x[0]), float(y[0])]]
    for a, b in zip(x[1:-1], y[1:-1]):
        if abs(a - out[-1][0]) + abs(b - out[-1][1]) > step: out.append([float(a), float(b)])
    return out + [[float(x[-1]), float(y[-1])]]


D = {'cost': [[0, round(n['all'])]] + [[t, round(c)] for t, c in n['cost curve']], 'roc': {k: thin(*roc[k]) for k in roc}, 'pr': {k: thin(pr[k][1][::-1], pr[k][0][::-1]) for k in pr}, 'groups': [[round(v, 4) for v in g] for g in n['groups']]}
open(os.path.join(HERE, 'parts/23_js_ev_data.js'), 'w').write('// Written by compute.py: the figures\' data (cost by threshold, ROC and precision-recall of one inbox, calibration groups)\nwindow.EVD=' + json.dumps(D, separators=(',', ':')) + ';\n')
print(json.dumps({k: v for k, v in n.items() if k not in ('cost curve',)}, indent=None, default=float)); print(*(b['out'] for b in B_.values()), sep='\n')
