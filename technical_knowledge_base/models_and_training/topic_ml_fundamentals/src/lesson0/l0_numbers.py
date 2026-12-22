"""Every number of lesson 0 that world/numbers.json does not hold. Writes l0.json and the page's data part parts/22_js_l0_data.js.
usage (from src/): CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 <venv python> lesson0/l0_numbers.py   (about 10 s, CPU)"""
import json, os, sys
from pathlib import Path
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np
here = Path(__file__).resolve().parent; src = here.parent; sys.path.insert(0, str(src / 'world'))
from inbox import make_inbox, split_by_customer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
N = json.loads((src / 'world/numbers.json').read_text()); B = {k: v['value'] for k, v in N['by_hand'].items()}
X, y = np.array(B['eight.X'], float), np.array(B['eight.y'], float); Xn, yn = np.array(B['new.X'], float), np.array(B['new.y'])
who, new = B['eight.who'], B['new.who']; f = lambda v: np.round(np.asarray(v, float), 6).tolist()

# 1. training on the eight messages: score = w1 hours + w2 marks + base, probability of urgent = e^z / (e^z + 1), loss = mean of -ln(probability of the truth)
def look(w, X=X, y=y):
    z = X @ w[:2] + w[2]; q = 1 / (1 + np.exp(-z)); t = np.where(y == 1, q, 1 - q)
    return dict(w=f(w), z=f(z), q=f(q), truth=f(t), losses=f(-np.log(t)), sum=float(-np.log(t).sum()), loss=float(-np.log(t).mean()), mistakes=int(((z > 0) != y).sum()))
w = np.array(B['first.w'], float); STEP, STEPS, KEEP = 0.2, 20000, (0, 1, 2, 5, 10, 100, 1000, 10000, 20000); steps = {}
for k in range(STEPS + 1):
    s = look(w)
    if k in KEEP: steps[k] = s | {'new': look(w, Xn, yn)}
    e = np.array(s['q']) - y
    if k == 0: q0 = 1 / (1 + np.exp(-(X @ w[:2] + w[2]))); e = q0 - y; one = dict(error=f(e), error_x_hours=f(e * X[:, 0]), error_x_marks=f(e * X[:, 1]), sums=f([e @ X[:, 0], e @ X[:, 1], e.sum()]), slopes=f([e @ X[:, 0] / 8, e @ X[:, 1] / 8, e.sum() / 8]))
    z = X @ w[:2] + w[2]; e = 1 / (1 + np.exp(-z)) - y; w = w - STEP * np.r_[e @ X, e.sum()] / 8
assert abs(steps[0]['loss'] - B['first.loss']) < 1e-9 and abs(steps[1]['loss'] - B['updated.loss']) < 1e-9 and np.allclose(steps[STEPS]['w'], B['best.w'], atol=1e-3)

# 2. old and new messages, four ways to answer
rules = {'lookup table': [int(sum(tuple(a) in {tuple(b) for b in X} for a in S)) for S in (X, Xn)], 'always not urgent': [int((y == 0).sum()), int((yn == 0).sum())],
         'waited 4 hours or more': [int(((X[:, 0] >= 4) == y).sum()), int(((Xn[:, 0] >= 4) == yn).sum())], 'trained line': [8 - steps[STEPS]['mistakes'], 5 - steps[STEPS]['new']['mistakes']]}

# 3. the simulated inbox: the same 8 inboxes and splits as world/exp_inbox.py table(); share right on the training messages and on the hidden ones
R = {k: [] for k in ('lookup table', 'always not urgent', 'the line', 'best possible')}; found, sizes, flips = [], [], []
for s in range(8):
    b = make_inbox(seed=s); D, u, p = b['X'], b['urgent'], b['p']; tr, te = split_by_customer(b, seed=s); T = {}
    for r, a in zip(map(tuple, D[tr]), u[tr]): T.setdefault(r, []).append(a)
    clash = sum(len(set(v)) > 1 for v in T.values()); look_up = lambda i: np.array([round(np.mean(T[r])) if r in T else 0 for r in map(tuple, D[i])])
    found.append([sum(r in T for r in map(tuple, D[te])), clash]); sizes.append([len(tr), len(te), u.mean()])
    sc = StandardScaler().fit(D[tr]); m = LogisticRegression(alpha=1e-4, max_iter=3000).fit(sc.transform(D[tr]), u[tr])
    for k, g in (('lookup table', look_up), ('always not urgent', lambda i: 0 * i), ('the line', lambda i: m.predict(sc.transform(D[i]))), ('best possible', lambda i: p[i] > .5)): R[k].append([float((g(i) == u[i]).mean()) for i in (tr, te)])
ms = lambda v: dict(mean=f(np.mean(v, 0)), sd=f(np.std(v, 0, ddof=1)))
inbox = {k: ms(v) for k, v in R.items()} | {'the line beats always not urgent on hidden messages, inboxes of 8': int(sum(a[1] > c[1] for a, c in zip(R['the line'], R['always not urgent']))),
         'hidden messages found in the lookup table, and clashes, per inbox': found, 'training messages, hidden messages, share urgent': ms(sizes), 'one split': sizes[0]}
W = N['measured']['table']['models']
for k, w_ in (('always not urgent', 'always "not urgent"'), ('the line', 'logistic regression'), ('best possible', 'best possible')): assert abs(inbox[k]['mean'][1] - W[w_]['mean'][0]) < 5e-4, (k, inbox[k]['mean'][1], W[w_]['mean'][0])
won = [round(100 * (W[k]['mean'][0] - W['always "not urgent"']['mean'][0]), 1) for k in ('logistic regression', 'small network', 'boosted trees', 'best possible')]
gap = N['measured']['table']['gaps_same_messages']['logistic regression over always "not urgent"']['accuracy']
percent = {k: [round(100 * m, 1) for m in v['mean']] for k, v in inbox.items() if k in R} | {k: round(100 * W[k]['mean'][0], 1) for k in ('small network', 'boosted trees')} | {'gap mean and sd': [round(100 * gap[k], 1) for k in ('mean', 'sd')], "the line's sd": round(100 * W['logistic regression']['sd'][0], 1)}
out = dict(points_won=won, percent=percent, step=STEP, steps=STEPS, training=steps, first_step=one, old_and_new=rules, inbox=inbox)
(here / 'l0.json').write_text(json.dumps(out, indent=1) + '\n')
(src / 'parts/22_js_l0_data.js').write_text('// written by src/lesson0/l0_numbers.py; do not edit by hand\nwindow.L0D=' + json.dumps(dict(w={k: steps[k]['w'] for k in (0, 1, STEPS)}, losses=steps[0]['losses'], won=won)) + ';\n')
print('steps', {k: (round(v['loss'], 3), v['mistakes']) for k, v in steps.items()}); print(rules); print(percent, won)
