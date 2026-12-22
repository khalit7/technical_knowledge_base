"""Every number of this lesson that is not in the world's numbers.json, the printed code's real output and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py     (about a minute; writes out/numbers.json, out/blocks.json)
The inbox experiments use the world's recipe (exp_inbox.py, losses(): six inboxes, seeds 0 to 5), so that they agree with its measured.losses:
  minutes: a line on length and topic, fitted to 1,500 logged times of which 1% were left open, judged against the expected minutes of the held-out messages;
  urgent:  logistic regression on six clues without penalty, once plain and once with every urgent message counted 5 times;
  smoothing: a network with two layers of 128 trained on labels of which 20% are flipped, judged on the true labels. 'Smoothing s' means target y (1 - s) + s/2."""
import contextlib, io, json, os, re, sys, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../src/world')]; sys.dont_write_bytecode = True; warnings.filterwarnings('ignore')
import numpy as np, sklearn, torch
from scipy.optimize import minimize
from sklearn.linear_model import HuberRegressor, LinearRegression, LogisticRegression, QuantileRegressor
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from exp_inbox import layers, prob, train
from inbox import log_loss, make_inbox, split_by_customer, with_products
sig = lambda z: 1 / (1 + np.exp(-z)); n = {'sklearn': sklearn.__version__, 'torch': torch.__version__}; R = {}
add = lambda k, v: R.setdefault(k, []).append(np.asarray(v, float))

# ---- by hand
H = np.array([[9, 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1.]]); Y = np.array([1, 1, 1, 0, 0, 0, 0, 0.])
def base(b): z = H @ [1, 2] + b; return int(((z > 0) != Y).sum()), float((np.logaddexp(0, z) - Y * z).mean())
n['base'] = {str(b): base(b) for b in (-8, -8.1, -8.5, -9.5, -10.5)}
x, t = np.array([1, 2, 3, 4, 4.]), np.array([24, 22, 54, 60, 435.])
n['one number'] = {str(g): [float(((t - g) ** 2).sum()), float(abs(t - g).sum())] for g in (40, 54, 119)}
n['lines'] = {f'{w}x{b:+d}': [float(((t - w * x - b) ** 2).sum()), float(abs(t - w * x - b).sum())] for w, b in ((14, 5), (80, -105), (15, 9), (20, -5))}
def walk(kind, z=-6.):
    out = {}
    for k in range(1, 1001):
        q = sig(z); z += (1 - q) if kind == 'cross-entropy' else 2 * (1 - q) * q * (1 - q)
        if k in (1, 10, 100, 1000): out[k] = [z, sig(z)]
    return out
n['walk'] = {k: walk(k) for k in ('cross-entropy', 'squared')}

def lr(H, Y):                    # logistic regression without penalty, exact gradient
    A = np.c_[H, np.ones(len(H))]; r = minimize(lambda w: ((np.logaddexp(0, A @ w) - Y * (A @ w)).mean(), A.T @ (sig(A @ w) - Y) / len(Y)), np.zeros(A.shape[1]), jac=True, method='BFGS', options=dict(gtol=1e-9))
    assert abs(r.jac).max() < 1e-6; return r.x.tolist()
n['one far wrong label'] = {'eight': lr(H, Y), 'plus 20 hours, 2 marks, marked not urgent': lr(np.r_[H, [[20, 2.]]], np.r_[Y, 0])}

# ---- the inbox
def huber(A, y, d, start):       # a line with a fixed threshold d, exact gradient
    f = lambda p: (lambda u: (np.where(abs(u) <= d, u * u / 2, d * (abs(u) - d / 2)).mean(), -(A * np.clip(u, -d, d)[:, None]).mean(0)))(y - A @ p)
    return minimize(f, start, jac=True, method='BFGS').x
for s in range(6):
    b = make_inbox(seed=s); f = np.c_[b['X'][:, :1], np.eye(5)[b['topic']][:, 1:]]; tr, te = split_by_customer(b, seed=s); e = b['minutes_expected'][te]; i = tr[:1500]; log, clean = b['minutes_logged'][i], b['minutes'][i]; F1 = np.c_[f[te], np.ones(len(te))]
    lo = b['left_open'][i] == 1; add('left open', [lo.sum(), (log - clean)[lo].mean(), (log - clean).mean(), e.mean(), np.median(b['minutes'][te] / e)])
    hr = HuberRegressor(max_iter=1000).fit(f[i], log); add('huber threshold of scikit-learn', 1.35 * hr.scale_)
    G = {'squared, clean times': LinearRegression().fit(f[i], clean).predict(f[te]), 'squared': LinearRegression().fit(f[i], log).predict(f[te]), 'Huber': hr.predict(f[te]), 'absolute': QuantileRegressor(quantile=.5, alpha=0).fit(f[i], log).predict(f[te])}
    for d in (10, 20, 40, 80): G[f'Huber {d}'] = F1 @ huber(np.c_[f[i], np.ones(len(i))], log, d, np.r_[hr.coef_, hr.intercept_])
    for k, g in G.items(): add(k, [abs(g - e).mean(), (g - e).mean()])
    X, y = b['X'], b['urgent']; Z = StandardScaler().fit(X[tr]).transform(X); u = y[te]
    q, q5 = (LogisticRegression(alpha=0, class_weight=c, max_iter=5000).fit(Z[tr], y[tr]).predict_proba(Z[te])[:, 1] for c in (None, {0: 1, 1: 5})); odds = q5 / (1 - q5) / 5; back = odds / (1 + odds)
    for k, v, th in (('plain', q, .5), ('weight 5', q5, .5), ('plain from 1/6', q, 1 / 6), ('weight 5, odds divided by 5', back, .5)):
        a = v > th; tp = (a & (u == 1)).sum(); add(k, [tp / a.sum(), tp / u.sum(), (a == u).mean(), v.mean(), u.mean(), log_loss(u, v), roc_auc_score(u, v)])
    add('weight 5 and plain from 1/6 decide alike', [((q5 > .5) == (q > 1 / 6)).mean()])
    Zp = with_products(X); Zp = StandardScaler().fit(Zp[tr]).transform(Zp); p1, p5 = (LogisticRegression(alpha=0, class_weight=c, max_iter=5000).fit(Zp[tr], y[tr]).predict_proba(Zp[te])[:, 1] for c in (None, {0: 1, 1: 5})); add('the same with the three made-up clues', [((p5 > .5) == (p1 > 1 / 6)).mean()])
    for k, W in (('six clues', Z), ('made-up clues', Zp)): h, c = (m.fit(W[tr], y[tr]).predict(W[te]) for m in (LinearSVC(loss='hinge', C=1, max_iter=200000), LogisticRegression(alpha=1, max_iter=5000))); add('hinge and cross-entropy, ' + k, [(h == u).mean(), (c == u).mean(), (h == c).mean(), h.mean()])
    wrong = make_inbox(seed=s, wrong_labels=.2)['urgent']
    for k, lab, sm in (('clean', y, 0), ('clean, smoothing 0.2', y, .2), ('wrong', wrong, 0), ('wrong, smoothing 0.1', wrong, .1), ('wrong, smoothing 0.2', wrong, .2), ('wrong, smoothing 0.4', wrong, .4)):
        torch.manual_seed(s); m = layers([6, 128, 128, 1]); train(m, Z[tr], lab[tr], 60, wd=0, smooth=sm); v = prob(m, Z[te]); add(k, [((v > .5) == u).mean(), log_loss(u, v), v.mean(), np.maximum(v, 1 - v).mean(), log_loss(u, np.clip((v - sm / 2) / (1 - sm), 1e-3, 1 - 1e-3)) if sm else log_loss(u, v)])   # last: only the smoothing undone
n['columns'] = {'left open': ['tickets of 1,500', 'minutes added to each', 'minutes added on average', 'expected minutes', 'median of real / expected'], 'minutes': ['mean distance', 'mean signed error'], 'urgent': ['precision', 'recall', 'accuracy', 'mean q', 'share urgent', 'loss', 'ROC area'], 'smoothing': ['accuracy', 'loss', 'mean q', 'mean sureness', 'loss with the smoothing undone']}
n['inbox'] = {k: {'mean': np.mean(v, 0).tolist(), 'sd': np.std(v, 0, ddof=1).tolist(), 'each': np.array(v).tolist()} for k, v in R.items()}
W = json.load(open(os.path.join(HERE, '../../src/world/numbers.json')))['measured']['losses']   # the world's own run of the same recipe
for k in ('squared', 'Huber', 'absolute', 'squared, clean times'): assert np.allclose(W['absurd_times'][k]['mean'], n['inbox'][k]['mean'], atol=.01), k
n['world agrees'] = {'plain': [W['weighting_the_rare_class']['plain']['mean'], n['inbox']['plain']['mean'][:5]], 'smoothing': [W['wrong_labels_accuracy_loss_on_true_labels'], n['inbox']['wrong']['mean'][:2]]}

B_, env = {}, {}
for name, body in re.findall(r'# --- (\w+)\n(.*?)(?=# --- |\Z)', open(os.path.join(HERE, 'build_it.py')).read(), re.S):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(body, env)
    B_[name] = {'code': body.rstrip() + '\n', 'out': out.getvalue()}
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1, default=float); json.dump(B_, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1)
if __name__ == '__main__':
    print({k: v for k, v in n.items() if k not in ('inbox', 'columns')})
    for k, v in n['inbox'].items(): print(f'{k:32}', np.round(v['mean'], 3), np.round(v['sd'], 3))
    print(*(b['out'] for b in B_.values()), sep='\n')
