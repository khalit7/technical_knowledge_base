"""Recomputes the world by a second route and proves the files are what the scripts say. python check_world.py [--again]   (CPU, half a minute; --again also repeats every run, two minutes)
1. by hand: numbers.json = by_hand.py, and = scikit-learn, SciPy, PyTorch for everything a library can compute; the copies in world_draw.js are the same.
2. the design: no line separates the eight or the corners, a two-unit network does, confusable numbers differ, exclamation marks match the texts.
3. the inbox: the rule written a second time gives p; drawing labels from p gives the best possible scores; the orderings of models hold on every seed.
4. the words: twins are the same bag with opposite answers, histories the same bag of pairs. 5. the photos: ink does not tell."""
import json, os, re, subprocess, sys
from collections import Counter
from fractions import Fraction as F
os.environ['CUDA_VISIBLE_DEVICES'] = ''; os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np, torch
from scipy.optimize import linprog, minimize
from sklearn.cluster import KMeans
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, confusion_matrix, f1_score, log_loss, mean_absolute_error, mean_squared_error, precision_score, r2_score, recall_score, roc_auc_score
from sklearn.neighbors import NearestNeighbors
from sklearn.tree import DecisionTreeClassifier
import inbox, photos, words
from build_numbers import RUNS, clean
from by_hand import MESSAGES, NEW_MESSAGES, numbers
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(HERE, 'numbers.json'))); B = {k: v['value'] for k, v in J['by_hand'].items()}; M = J['measured']; bad = n = 0


def same(name, a, b, tol=1e-9):
    global bad, n
    n += 1; num = lambda v: np.array([float(F(u)) if isinstance(u, str) else u for u in np.ravel(np.asarray(v, dtype=object))], float)
    ok = (a == b) if isinstance(a, (dict, bool)) else num(a).shape == num(b).shape and np.allclose(num(a), num(b), rtol=0, atol=tol)
    if not ok: bad += 1; print('MISMATCH', name, a, b)


def true(name, ok):
    global bad, n
    n += 1
    if not ok: bad += 1; print('FAILS', name)


separable = lambda X, y: linprog([0] * (X.shape[1] + 1), A_ub=-(2 * y - 1)[:, None] * np.c_[X, np.ones(len(X))], b_ub=-np.ones(len(X)), bounds=[(None, None)] * (X.shape[1] + 1)).status == 0
# ---- 1. by hand
for k, (v, how) in numbers().items(): true('numbers.json ' + k, clean(v) == B[k] and how == J['by_hand'][k]['how'])
true('same keys', set(numbers()) == set(B)); X, y = np.array(B['eight.X'], float), np.array(B['eight.y']); one = np.ones((8, 1))
def torch_step(w, eta):
    w = torch.tensor(w, dtype=torch.float64, requires_grad=True); A, t = torch.tensor(np.c_[X, one]), torch.tensor(y, dtype=torch.float64); z = A @ w; q = torch.sigmoid(z); L = torch.nn.functional.binary_cross_entropy_with_logits(z, t); L.backward(); return z.detach().numpy(), q.detach().numpy(), L.item(), w.grad.numpy().copy(), (w.detach() - eta * w.grad).numpy()
z, q, L, g, _ = torch_step([*B['model.w'], B['model.b']], 0); [same('model ' + k, B['model.' + k], v) for k, v in (('z', z), ('q', q), ('loss', L), ('gradient', g))]
z0, q0, L0, g0, w1 = torch_step(B['first.w'], B['first.step']); z1, _, L1, _, _ = torch_step(w1, 0); [same(k, B[k], v) for k, v in (('first.z', z0), ('first.q', q0), ('first.loss', L0), ('first.gradient', g0), ('updated.w', w1), ('updated.z', z1), ('updated.loss', L1))]
cm = lambda p: confusion_matrix(y, p)[::-1, ::-1].ravel()[[0, 2, 1, 3]]          # TP, FP, FN, TN
for k, p in (('eight.eye_rule.counts', X[:, 0] >= 4), ('model.counts', z > 0), ('model.strict.counts', z > 2.5), ('first.counts', z0 > 0), ('updated.counts', z1 > 0), ('best.counts', np.c_[X, one] @ B['best.w'] > 0)): same(k, B[k], cm(p.astype(int)))
for k, p in (('model.rates', z > 0), ('model.strict.rates', z > 2.5)): r = B[k]; p = p.astype(int); same(k, [r['accuracy'], r['precision'], r['recall'], r['F1']], [accuracy_score(y, p), precision_score(y, p), recall_score(y, p), f1_score(y, p)])
same('auc', B['rank.auc'], roc_auc_score(y, z)); same('average precision', B['rank.average_precision'], average_precision_score(y, z)); same('base rate loss', B['model.base_rate_loss'], log_loss(y, np.full(8, 3 / 8)))
c = LogisticRegression(C=1e10, tol=1e-12, max_iter=10000).fit(X, y); same('best weights', B['best.w'], [*c.coef_[0], c.intercept_[0]], 1e-3); same('best loss', B['best.loss'], log_loss(y, c.predict_proba(X)[:, 1]), 1e-8)
t = DecisionTreeClassifier(max_depth=1).fit(X, y).tree_; same('tree', [B['tree.parent'], *B['tree.sides']], [t.impurity[0], t.impurity[1], t.impurity[2]]); true('first question', t.feature[0] == 0 and t.threshold[0] == 4.5 and B['tree.best'] == 'hours >= 5'); same('after', B['tree.after'], (t.impurity[1:] * t.n_node_samples[1:]).sum() / 8)
t = DecisionTreeClassifier(max_depth=1, criterion='entropy').fit(X, y).tree_; same('entropy', B['tree.entropy_bits'], [t.impurity[0], (t.impurity[1:] * t.n_node_samples[1:]).sum() / 8]); true('entropy asks the same', t.feature[0] == 0 and t.threshold[0] == 4.5); true('best question is unique', len({F(v) for v in list(B['tree.questions'].values())[:2]}) == 2)
k = KMeans(2, init=np.array(B['groups.start'], float), n_init=1).fit(X); same('groups', B['groups.centres'], k.cluster_centers_); same('groups sum', B['groups.sum_squares'][1], k.inertia_)
same('nearest', NearestNeighbors(n_neighbors=1).fit(X).kneighbors(B['new.X'])[1].ravel(), [B['eight.who'].index(w) for w in B['new.nearest']])
x, m = np.array(B['times.x'], float)[:, None], np.array(B['times.y'], float); f = LinearRegression().fit(x, m); p = f.predict(x); same('line', [B['times.w'], B['times.b']], [f.coef_[0], f.intercept_]); same('errors', B['times.errors'], m - p); same('mse mae r2', [B['times.mse'], B['times.mae'], B['times.r2'], B['times.rmse']], [mean_squared_error(m, p), mean_absolute_error(m, p), r2_score(m, p), mean_squared_error(m, p) ** .5])
x5, m5 = np.r_[x[:, 0], B['fifth.point'][0]], np.r_[m, B['fifth.point'][1]]; f = LinearRegression().fit(x5[:, None], m5); same('five, squared', B['fifth.squared_line'], [f.coef_[0], f.intercept_])
A = np.c_[x5, np.ones(5)]; I = np.eye(5); lp = linprog([0, 0] + [1] * 5, A_ub=np.r_[np.c_[A, -I], np.c_[-A, -I]], b_ub=np.r_[m5, -m5], bounds=[(None, None)] * 2 + [(0, None)] * 5); same('five, absolute', [*B['fifth.absolute_line'], B['fifth.absolute_sum'][0]], [*lp.x[:2], lp.fun], 1e-7); A4, I4 = A[:4], np.eye(4); lp = linprog([0, 0] + [1] * 4, A_ub=np.r_[np.c_[A4, -I4], np.c_[-A4, -I4]], b_ub=np.r_[m, -m], bounds=[(None, None)] * 2 + [(0, None)] * 4); same('four, absolute', [*B['times.absolute_line'], B['times.absolute_sum'][0]], [*lp.x[:2], lp.fun], 1e-7); true('absolute line of the four is unique', B['times.absolute_sum'][1] - B['times.absolute_sum'][0] > 1); true('absolute line is unique', B['fifth.absolute_sum'][1] - B['fifth.absolute_sum'][0] > 1)
hub = lambda w: torch.nn.functional.huber_loss(torch.tensor(A @ w), torch.tensor(m5), delta=B['fifth.huber_delta'], reduction='sum').item(); r = minimize(hub, [14, 5], method='Nelder-Mead', options=dict(xatol=1e-9, fatol=1e-12, maxiter=4000)); same('five, Huber', B['fifth.huber_line'], r.x, 1e-3)
for k in (1, 2): b = GradientBoostingRegressor(n_estimators=k, learning_rate=1., max_depth=1, criterion='squared_error').fit(x, m); same(f'boosting {k}', B['boost.sum_squares'][k], ((m - b.predict(x)) ** 2).sum(), 1e-8)
same('boosting', B['boost.predicted'], b.predict(x))
C, cy = np.array(B['corners.X'], float), np.array(B['corners.y']); net = torch.nn.Sequential(torch.nn.Linear(2, 2), torch.nn.ReLU(), torch.nn.Linear(2, 1)).double()
with torch.no_grad(): net[0].weight[:] = torch.tensor(B['corners.W1']); net[0].bias[:] = 0; net[2].weight[:] = torch.tensor(B['corners.W2'][:2]); net[2].bias[:] = B['corners.W2'][2]; o = net(torch.tensor(C))[:, 0]
same('corners', B['corners.z'], o.numpy()); same('corners loss', B['corners.loss'], torch.nn.functional.binary_cross_entropy_with_logits(o, torch.tensor(cy, dtype=torch.float64)).item()); same('textbook corners', B['corners.textbook']['z'], B['corners.z']); same('best line on the corners', B['corners.best_line_loss'], log_loss(cy, LogisticRegression(C=1e10).fit(C, cy).predict_proba(C)[:, 1]))
same('photo', B['photo.response'], torch.nn.functional.conv2d(torch.tensor(B['photo.pixels'], dtype=torch.float64)[None, None], torch.tensor(B['photo.filter'], dtype=torch.float64)[None, None])[0, 0].numpy())
# ---- 2. the design
true('no line separates the eight', not separable(X, y)); true('no line separates the corners', not separable(C, cy)); true('any three corners can be separated', all(separable(np.delete(C, i, 0), np.delete(cy, i)) for i in range(4))); true('all eight scores differ', len(set(B['model.z'])) == 8); true('no two messages have the same clues', len({tuple(r) for r in [*B['eight.X'], *B['new.X']]}) == 13)
for who, text, h, e, u in MESSAGES + NEW_MESSAGES: true('marks of ' + who, text.count('!') == e)
r = B['model.rates']; s = B['model.strict.rates']; true('confusable rates differ', len({r['accuracy'], r['precision'], r['recall'], r['F1'], B['rank.auc'], B['rank.average_precision'], B['eight.never_urgent_accuracy']}) == 7 and len({s['accuracy'], s['precision'], s['recall'], s['F1']}) == 4); true('counts differ', len(set(B['model.counts'])) == 4 and len(set(B['model.strict.counts'])) == 4)
true('losses differ', len({round(B[k], 3) for k in ('model.loss', 'model.guess_half_loss', 'model.base_rate_loss', 'first.loss', 'updated.loss', 'best.loss', 'corners.loss')}) == 7); true('times differ', len({B['times.' + k] for k in ('mse', 'rmse', 'mae', 'mean', 'median', 'mean_only_mse', 'w', 'b')}) == 8)
# ---- 3. the inbox
b = inbox.make_inbox(seed=0); W, H, K, D, V, E = b['X'].T; again = np.array([1 / (1 + np.exp(-((-7 + .35 * h + k + .01 * v) if d < 30 else (.5 - .8 * h + .01 * v)))) for h, k, d, v in zip(H, K, D, V)]); same('the rule', again, b['p'])
r = np.random.default_rng(1); U = r.random((400, len(again))) < again; best = inbox.best_possible(b['p']); acc = np.array([((again > .5) == u).mean() for u in U]).mean(); los = np.mean([-(np.where(u, np.log(again), np.log(1 - again))).mean() for u in U]); same('best possible accuracy, by drawing', best['accuracy'], acc, 1e-3); same('best possible loss, by drawing', best['loss'], los, 1e-3)
true('messages in order of day, about 3.7 per customer', (np.diff(b['day']) >= 0).all() and 3 < len(D) / len(set(b['customer'])) < 4.5); share = np.array([inbox.make_inbox(seed=s)['urgent'].mean() for s in range(20)]); true(f'urgent share 15 to 20% on 20 seeds ({share.min():.3f} to {share.max():.3f})', .15 < share.min() and share.max() < .20)
tr, te = inbox.split_by_customer(b); true('split by customer', not set(b['customer'][tr]) & set(b['customer'][te]) and len(tr) + len(te) == 6000)
for k, v in M['table']['gaps_same_messages'].items(): true(f'{k}: loss on every seed', v['loss']['seeds won'] == 8); true(f'{k}: accuracy, 7 seeds of 8 or more', v['accuracy']['seeds won'] >= 7)
# ---- 4. the words
pairs_of = lambda t: Counter(zip(t.split(), t.split()[1:]))
for a, c in words.named_pairs(): true('same bag: ' + a, a != c and Counter(a.split()) == Counter(c.split()))
true('history: same bag of pairs', pairs_of(words.named_pairs()[-1][0]) == pairs_of(words.named_pairs()[-1][1])); T = [m_['text'] for m_ in words.make_messages(4000)] + [p_[k] for p_ in words.make_pairs(2000) for k in 'ab']; voc = words.vocabulary(); used = {w for t in T for w in t.split()}; true(f'vocabulary of {len(voc) - 1} words covers every text', used <= set(voc) and 60 <= len(voc) - 1 <= 150); lab = {}; [lab.setdefault(m_['text'], set()).add(m_['urgent']) for m_ in words.make_messages(4000)]; true('no text has two answers', all(len(v) == 1 for v in lab.values()))
# ---- 5. the photos
P, t = photos.make_photos(4000, 0); d = P.reshape(4000, -1).mean(1); a = roc_auc_score(t, d); true(f'average brightness does not tell torn from untorn (ROC area {a:.3f})', abs(a - .5) < .06); true('about half are torn', abs(t.mean() - .5) < .03)
# ---- the copies in the drawings
if os.path.exists(os.path.join(HERE, 'world_draw.js')):
    D_ = json.loads(subprocess.run(['node', '-e', "require('./world_draw.js');process.stdout.write(JSON.stringify(MLW.DATA))"], cwd=HERE, capture_output=True, text=True, check=True).stdout)
    true('MLW.DATA messages', D_['messages'] == [dict(who=m_[0], text=m_[1], hours=m_[2], marks=m_[3], urgent=m_[4]) for m_ in MESSAGES]); true('MLW.DATA new messages', D_['newMessages'] == [dict(who=m_[0], text=m_[1], hours=m_[2], marks=m_[3], urgent=m_[4]) for m_ in NEW_MESSAGES])
    for k, key in (('model', None), ('times', 'times.x'), ('photo', 'photo.pixels'), ('filter', 'photo.filter')): same('MLW.DATA.' + k, [r_[0] for r_ in D_[k]] if k == 'times' else D_[k] if key else D_['model'], B[key] if key else [*B['model.w'], B['model.b']])
    same('MLW.DATA.times minutes', [r_[1] for r_ in D_['times']], B['times.y']); same('MLW.DATA.fifth', D_['fifth'], B['fifth.point']); same('MLW.DATA.corners', [[c_['regular'], c_['long'], c_['urgent']] for c_ in D_['corners']], np.c_[C, cy])
for r in RUNS: true('numbers.json holds runs/' + r, clean(json.load(open(os.path.join(HERE, f'runs/{r}.json')))) == M[r])
if '--again' in sys.argv:
    for r in RUNS: old = open(os.path.join(HERE, f'runs/{r}.json')).read(); subprocess.run([sys.executable, 'exp_inbox.py' if r in RUNS[:5] else 'exp_words_photos.py', r], cwd=HERE, check=True, capture_output=True); new = open(os.path.join(HERE, f'runs/{r}.json')).read(); num = lambda s: re.findall(r'-?\d+\.?\d*(?:e[-+]?\d+)?', s); true('the same run twice: ' + r, len(num(old)) == len(num(new)) and np.allclose(np.array(num(old), float), np.array(num(new), float), rtol=1e-3, atol=1e-4)); open(os.path.join(HERE, f'runs/{r}.json'), 'w').write(old)
print(('FAIL' if bad else 'OK') + f': {n} checks, {bad} failed; {len(B)} by-hand keys, {len(M)} runs'); sys.exit(bool(bad))
