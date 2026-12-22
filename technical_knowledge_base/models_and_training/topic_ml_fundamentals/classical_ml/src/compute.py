"""Every number of this lesson that is not in the world's numbers.json, the printed code's real output (build_it.py, block by block) and the figures' data.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py     (about two minutes; writes out/numbers.json, out/blocks.json, parts/22_js_tb_data.js)
The eight seeds are the world's: make_inbox(seed=s), split_by_customer(seed=s), so every table is about the same messages as the world's model table."""
import contextlib, csv, io, json, math, os, re, sys, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../src/world')]; sys.dont_write_bytecode = True
from fractions import Fraction as Fr
import lightgbm as lgb, numpy as np, sklearn, torch, xgboost
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from exp_inbox import layers, prob, train
from inbox import CLUES, best_possible, log_loss, make_inbox, split_by_customer
warnings.filterwarnings('ignore', message='X does not have valid feature names')
n = {}; f_ = lambda v: np.asarray(v, float).tolist(); ms = lambda v: {'mean': f_(np.mean(v, 0)), 'sd': f_(np.std(v, 0, ddof=1)), 'runs': len(v)}
boosted = lambda **k: lgb.LGBMClassifier(**{**dict(n_estimators=150, learning_rate=.05, num_leaves=8, min_child_samples=30, verbose=-1, n_jobs=4, deterministic=True, force_row_wise=True), **k})
score = lambda y, q: [float(((q > .5) == y).mean()), log_loss(y, q)]
P = lambda m, X: m.predict_proba(X)[:, 1]
BOX = []
for s in range(8):
    b = make_inbox(seed=s); BOX.append((b['X'], b['urgent'], b['p'], *split_by_customer(b, seed=s)))

# ---- sections 1 and 2: the eight messages, every question, exactly
X8 = [(9, 2), (7, 1), (5, 3), (4, 0), (2, 2), (1, 1), (3, 1), (8, 1)]; y8 = [1, 1, 1, 0, 0, 0, 0, 0]; name = ['Nadia', 'Omar', 'Lena', 'Victor', 'Rosa', 'Tom', 'Ines', 'Hugo']
gini = lambda g: 1 - Fr(sum(g), len(g)) ** 2 - Fr(len(g) - sum(g), len(g)) ** 2
H = lambda g: -sum(k / len(g) * math.log2(k / len(g)) for k in (sum(g), len(g) - sum(g)) if k)


def questions(rows):
    out = []; y = [y8[i] for i in rows]
    for c, nm in ((0, 'hours'), (1, 'marks')):
        for t in sorted({X8[i][c] for i in rows})[1:]:
            a = [y8[i] for i in rows if X8[i][c] >= t]; b = [y8[i] for i in rows if X8[i][c] < t]; w = lambda f: Fr(len(a), len(y)) * f(a) + Fr(len(b), len(y)) * f(b); after = w(gini)
            out.append(dict(q=f'{nm} {t}', yes=[len(a), sum(a)], no=[len(b), sum(b)], after=str(after), after_=float(after), gain=str(gini(y) - after), gain_=float(gini(y) - after), mistakes=min(sum(a), len(a) - sum(a)) + min(sum(b), len(b) - sum(b)), bits=len(a) / len(y) * H(a) + len(b) / len(y) * H(b)))
    return sorted(out, key=lambda d: d['after_'])
n['first question'] = questions(range(8)); n['second question'] = questions([0, 1, 2, 7]); n['before'] = [float(gini(y8)), H(y8)]
g = [k for k in n['first question']]; assert g[0]['q'] == 'hours 5' and min(g, key=lambda d: d['bits'])['q'] == 'hours 5'

# ---- section 3: the tree of inbox 2 with three questions in a row; first questions of the eight inboxes; how much two trees from two small inboxes disagree
def spell(m, k=0):
    t = m.tree_; v = t.value[k][0]; out = dict(n=int(t.n_node_samples[k]), urgent=float(v[1] / v.sum()))
    return out if t.children_left[k] < 0 else out | dict(clue=CLUES[t.feature[k]], at_most=round(float(t.threshold[k]), 3), yes=spell(m, t.children_left[k]), no=spell(m, t.children_right[k]))
A = []; first = []; ages = []
for X, y, p, tr, te in BOX:
    row = []
    for d in (2, 3, 4, 5, 6, 8, None):
        m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X[tr], y[tr]); q = P(m, X[te]); row.append([m.score(X[te], y[te]), float((np.where(y[te] == 1, q, 1 - q) == 0).mean())])
        if d == 3:
            first.append([CLUES[m.tree_.feature[0]], float(m.tree_.threshold[0])]); ages.append([float(v) for c, v in zip(m.tree_.feature, m.tree_.threshold) if c == 3])
            if X is BOX[2][0]: n['inbox tree'] = spell(m) | {'right on new': row[-1][0]}
    A.append(row)
A = np.array(A, float); n['one tree'] = {'questions in a row': [2, 3, 4, 5, 6, 8, 'no limit'], 'right': ms(A[:, :, 0]), 'wrong though certain': ms(A[:, :, 1])}; n['first questions, three-question trees'] = first; n['account age questions'] = ages
def marks_nodes(m):       # for each question about marks: does the path to it say "account under 30 days"?
    t = m.tree_; out = []
    def go(k, new):
        if t.children_left[k] < 0: return
        c, v = CLUES[t.feature[k]], t.threshold[k]
        if c == 'marks': out.append(new)
        cut = c == 'account_days' and abs(v - 29.5) < .01
        go(t.children_left[k], 'new' if cut else new); go(t.children_right[k], 'regular' if cut else new)
    go(0, 'both'); return out
MK = {d: [marks_nodes(DecisionTreeClassifier(max_depth=d, random_state=0).fit(X[tr], y[tr])) for X, y, p, tr, te in BOX] for d in (3, 4, 5)}
n['trees that ask about marks'] = {str(d): {'trees that ask': sum(bool(v) for v in L_), 'questions about marks among new, regular, both': [sum(v.count(w) for v in L_) for w in ('new', 'regular', 'both')], 'trees that ask among new': sum('new' in v for v in L_), 'trees that ask among regular or both': sum(any(w != 'new' for w in v) for v in L_)} for d, L_ in MK.items()}
n['depth, inbox by inbox: 5 beats 4, 5 beats 6, best depth'] = [int((A[:, 3, 0] > A[:, 2, 0]).sum()), int((A[:, 3, 0] > A[:, 4, 0]).sum()), [[2, 3, 4, 5, 6, 8, None][i] for i in A[:, :, 0].argmax(1)]]
LF = [1, 5, 10, 30, 100, 300]; n['smallest leaf, no other limit'] = {'messages': LF, 'right': ms([[DecisionTreeClassifier(min_samples_leaf=k, random_state=0).fit(X[tr], y[tr]).score(X[te], y[te]) for k in LF] for X, y, p, tr, te in BOX])}
X, y, p, tr, te = BOX[0]; fl = lambda f, U: DecisionTreeClassifier(random_state=0).fit(f(X[tr]), y[tr]).predict(f(U)); same = lambda f, U: float((fl(f, U) != fl(lambda v: v, U)).mean())
n['changed answers, unlimited tree on inbox 0'] = {'log(1 + x), held out': same(np.log1p, X[te]), 'log(1 + x), training': same(np.log1p, X[tr]), 'x * 8, held out': same(lambda v: v * 8, X[te])}
big = make_inbox(20000, seed=900); BX, By, Bp = big['X'], big['urgent'], big['p']; Q = {'no limit': [], 'three questions': [], 'forest of 300': []}
for s in range(100, 130):
    b = make_inbox(400, seed=s); a = (b['X'], b['urgent'])
    for k, m in (('no limit', DecisionTreeClassifier(random_state=0)), ('three questions', DecisionTreeClassifier(max_depth=3, random_state=0)), ('forest of 300', RandomForestClassifier(300, random_state=0, n_jobs=4))): Q[k].append(m.fit(*a).predict(BX))
    if s in (100, 101): n[f'two questions, inbox {s}'] = spell(DecisionTreeClassifier(max_depth=2, random_state=0).fit(*a))
iu = list(zip(*np.triu_indices(30, 1))); n['two inboxes of 400'] = {k: {'disagree': float(np.mean([(v[i] != v[j]).mean() for i, j in iu])), 'mistakes': float((np.array(v) != By).mean())} for k, v in Q.items()}

# ---- section 4: the forest, tree by tree; the same without the restriction on clues; one message
K = [1, 3, 10, 30, 100, 300]; R = {'sqrt': [], None: []}; C = {'sqrt': [], None: []}; oob = []; leaf = []
for s, (X, y, p, tr, te) in enumerate(BOX):
    for mf in R:
        m = RandomForestClassifier(300, max_features=mf, random_state=s, n_jobs=4, oob_score=True).fit(X[tr], y[tr]); q = np.array([P(t, X[te]) for t in m.estimators_]); R[mf].append([((q[:k].mean(0) > .5) == y[te]).mean() for k in K]); C[mf].append(np.corrcoef(q[:40])[np.triu_indices(40, 1)].mean())
        if mf: oob.append([m.oob_score_, m.score(X[te], y[te])]); leaf.append([score(y[te], P(m, X[te]))[1]])
R = {k: np.array(v) for k, v in R.items()}; n['forest'] = {'trees': K, 'two clues per question': ms(R['sqrt']), 'all six clues': ms(R[None]), 'seeds where two clues win at 300': int((R['sqrt'][:, -1] > R[None][:, -1]).sum()), 'alike (correlation of two trees), two clues, six clues': [float(np.mean(C[k])) for k in R], 'left-out and held-out accuracy': ms(oob), 'loss, 300 trees': ms(leaf)}
i = 18823; X, y, p, tr, te = BOX[0]; m = RandomForestClassifier(300, random_state=0, n_jobs=4).fit(X[tr], y[tr]); q = np.array([P(t, BX[i:i + 1])[0] for t in m.estimators_])
n['one message'] = {'clues': dict(zip(CLUES, f_(BX[i]))), 'p': float(Bp[i]), 'first ten trees': f_(q[:10]), 'average of the first k': {str(k): float(q[:k].mean()) for k in K}, 'share of trees saying 0 or 1 exactly': float(((q == 0) | (q == 1)).mean())}
n['one message']['average of 300 trees, each of the eight inboxes'] = [float(np.mean([P(t, BX[i:i + 1])[0] for t in RandomForestClassifier(300, random_state=0, n_jobs=4).fit(X_[a_], y_[a_]).estimators_])) for X_, y_, _, a_, _ in BOX]
X, y, p, tr, te = BOX[0]; t_ = len(tr); n['missed'] = {'of 8': (7 / 8) ** 8, 'training messages, inbox 0': t_, 'of them': (1 - 1 / t_) ** t_, '1/e': math.exp(-1)}

# ---- section 5: every question of the two rounds on four times
w4, m4, g4 = np.array([10, 20, 30, 40]), np.array([24, 22, 54, 60.]), np.full(4, 40.); n['two rounds'] = []
for _ in range(2):
    e4 = m4 - g4; o = {}
    for t in (10, 20, 30): a = w4 > t; o[t] = [float(e4[~a].mean()), float(e4[a].mean()), float(((e4[a] - e4[a].mean()) ** 2).sum() + ((e4[~a] - e4[~a].mean()) ** 2).sum())]
    t = min(o, key=lambda k: o[k][2]); g4 = g4 + np.where(w4 > t, o[t][1], o[t][0]); n['two rounds'].append({'errors before': f_(e4), 'questions: left mean, right mean, squared error left': o, 'guesses after': f_(g4)})

g5 = np.full(4, 40.); n['squared error, rounds 1 to 8'] = []
for _ in range(8):
    e5 = m4 - g5; fits = [np.where(w4 > t, e5[w4 > t].mean(), e5[w4 <= t].mean()) for t in (10, 20, 30)]; g5 = g5 + min(fits, key=lambda v: ((e5 - v) ** 2).sum()); n['squared error, rounds 1 to 8'].append(float(((m4 - g5) ** 2).sum()))

# ---- section 6: one round on the eight, by hand; rounds and step size on the inbox
q0 = 3 / 8; z0 = math.log(q0 / (1 - q0)); yes = [x[0] >= 5 for x in X8]; e = [v - q0 for v in y8]; w = {a: sum(v for v, k in zip(e, yes) if k == a) / (sum(k == a for k in yes) * q0 * (1 - q0)) for a in (True, False)}
qs = {a: 1 / (1 + math.exp(-(z0 + w[a]))) for a in w}; L = lambda q: -sum(math.log(v if t else 1 - v) for v, t in zip(q, y8)) / 8
n['round on the eight'] = {'start score': z0, 'errors': e, 'slope q(1-q)': q0 * (1 - q0), 'leaf yes, no': [w[True], w[False]], 'q yes, no': [qs[True], qs[False]], 'loss before, after': [L([q0] * 8), L([qs[k] for k in yes])], 'with step 0.1: q yes, no': [1 / (1 + math.exp(-(z0 + .1 * w[a]))) for a in (True, False)]}
m = lgb.LGBMClassifier(n_estimators=1, learning_rate=1., num_leaves=2, min_child_samples=1, min_child_weight=0, min_data_in_bin=1, verbose=-1).fit(np.array(X8, float), y8); assert np.allclose(P(m, np.array(X8, float)), [qs[k] for k in yes], atol=1e-6), P(m, np.array(X8, float))
ST = [1., .3, .1, .05, .02]; KS = np.unique(np.r_[np.arange(1, 50), np.geomspace(50, 3000, 90).astype(int), 100, 1000]); V = {}; TR = {}; AC = {}; cut = 0
for step in ST:
    l, a, t = [], [], []
    for X, y, p, tr, te in BOX:
        m = boosted(n_estimators=3000, learning_rate=step).fit(X[tr], y[tr]); u = [m.predict_proba(X[te], num_iteration=int(k))[:, 1] for k in KS]; l.append([log_loss(y[te], v) for v in u]); a.append([((v > .5) == y[te]).mean() for v in u])
        if step == 1.: v = m.predict_proba(X[te], num_iteration=1000)[:, 1]; cut += int((np.where(y[te] == 1, v, 1 - v) < 1e-12).sum())
        if step == .1: t.append([log_loss(y[tr], m.predict_proba(X[tr], num_iteration=int(k))[:, 1]) for k in KS[KS <= 1000]])
    V[step] = np.mean(l, 0); AC[step] = np.mean(a, 0); TR[step] = np.mean(t, 0) if t else None
at = lambda step, k: float(V[step][list(KS).index(k)])
n['step 1, 1000 rounds: held-out messages whose probability was cut at 1e-12'] = cut
n['rounds'] = {str(s): {'best rounds': int(KS[V[s].argmin()]), 'loss there': float(V[s].min()), 'right there': float(AC[s][V[s].argmin()]), 'within 0.002 of it': [int(k) for k in KS[V[s] < V[s].min() + .002][[0, -1]]], 'loss after 1000': at(s, 1000)} for s in ST}
n['the eight inboxes'] = {'best possible, on these labels': ms([score(y[te], p[te]) for X, y, p, tr, te in BOX]), 'always the share': ms([score(y[te], np.full(len(te), y[tr].mean())) for X, y, p, tr, te in BOX])}

# ---- section 7: 100 rounds, two knobs: step size and lambda; a grid of three step sizes against nine random ones
from scipy.interpolate import RegularGridInterpolator
st = np.geomspace(.003, 1, 25); l2 = np.geomspace(.01, 10, 7); S = np.zeros((25, 7))
for X, y, p, tr, te in BOX:
    for a, u in enumerate(st):
        for c, v in enumerate(l2): S[a, c] += log_loss(y[te], P(boosted(n_estimators=100, learning_rate=u, reg_lambda=v).fit(X[tr], y[tr]), X[te])) / 8
cur = S[:, 4]; F2 = RegularGridInterpolator((np.linspace(0, 1, 25), np.linspace(0, 1, 7)), S); r = np.random.default_rng(0); lo3 = (np.arange(3) + r.random((20000, 2, 1))) / 3
gr = np.stack(np.broadcast_arrays(lo3[:, 0, :, None], lo3[:, 1, None, :]), -1).reshape(20000, 9, 2); ra = r.random((20000, 60, 2)); fg, fr = F2(gr), F2(ra); good = S.min() + .003; mid = (st > .019) & (st < .31); assert abs(l2[4] - 1) < 1e-9
n['search'] = {'step sizes': f_(st), 'lambda': f_(l2), 'loss': S.tolist(), 'best': float(S.min()), 'over all steps, price 1': [float(cur.min()), float(cur.max())], 'steps 0.02 to 0.3: range over the steps at price 1': [float(cur[mid].min()), float(cur[mid].max()), float(np.ptp(cur[mid]))], 'steps 0.02 to 0.3: largest range over the prices': float(np.ptp(S[mid], 1).max()), 'step 1, over the prices': [float(S[-1].min()), float(S[-1].max())],
    'grid, random: average of the best trial': [float(fg.min(1).mean()), float(fr[:, :9].min(1).mean())], 'grid, random: share within 0.003 of the best': [float((fg.min(1) < good).mean()), float((fr[:, :9].min(1) < good).mean())], 'random, share within 0.003, by number of trials': {str(k): float((fr[:, :k].min(1) < good).mean()) for k in (3, 9, 20, 30, 60)}, '60 trials': 1 - .95 ** 60}

# ---- section 8: a small network, with and without being told who is new; boosted trees on the same messages
R = []; AG = np.arange(20, 41); CL = np.array([[30, 20, 1, a, 50, 1] for a in AG], float); CF = []
for s, (X, y, p, tr, te) in enumerate(BOX):
    o = []
    for U in (X, np.c_[X, X[:, 3] < 30]): Z = StandardScaler().fit(U[tr]).transform(U); torch.manual_seed(s); m = layers([U.shape[1], 32, 32, 1]); train(m, Z[tr], y[tr]); o.append(score(y[te], prob(m, Z[te]))); cn = prob(m, StandardScaler().fit(X[tr]).transform(CL)) if U is X else cn
    b_ = boosted().fit(X[tr], y[tr]); R.append(o + [score(y[te], P(b_, X[te]))]); l_ = make_pipeline(StandardScaler(), LogisticRegression()).fit(X[tr], y[tr]); CF.append([cn, P(b_, CL), P(l_, CL)])
R = np.array(R); n['network'] = {'columns': ['six clues', 'six clues and "new"', 'boosted trees'], 'right': ms(R[:, :, 0]), 'loss': ms(R[:, :, 1]), 'seeds where the told network has the lower loss than the trees': int((R[:, 1, 1] < R[:, 2, 1]).sum())}
sg = lambda v: 1 / (1 + math.exp(-v)); n['cliff'] = {'account age': AG.tolist(), 'the rule': [sg(-7 + .35 * 20 + 1 + .5) if a < 30 else sg(.5 - .8 * 20 + .5) for a in AG], 'network, trees, line': f_(np.mean(CF, 0))}
elo = lambda x: [(re.sub(r'\]\(.*?\)', '', r['Model']).strip('['), r['TypeName'], float(next(v for k, v in r.items() if k.startswith('Elo [')))) for r in csv.DictReader(open(os.path.join(HERE, f'inputs/tabarena/{x}.csv'), encoding='utf-8'))]
n['arena'] = {}
for k in ('tiny', 'small', 'medium', 'large'):
    r = elo('ba_' + k); t = next(v for v in r if v[1] == 'Tree-based'); o = next(v for v in r if v[1] != 'Tree-based'); n['arena'][k] = {'best that is no tree': o, 'best trees': t, 'expected share of wins of the trees': 1 / (1 + 10 ** ((o[2] - t[2]) / 400)), 'entries': len(r)}
gap = lambda x: [(re.sub(r'\]\(.*?\)', '', r['Model']).strip('['), r['TypeName'], float(next(v for k, v in r.items() if k.startswith('Improvability')))) for r in csv.DictReader(open(os.path.join(HERE, f'inputs/tabarena/{x}.csv'), encoding='utf-8'))]
for k in ('tiny', 'small', 'medium', 'large'): r = gap('ba_' + k); n['arena'][k]['improvability in percent: first place, best trees'] = [r[0], next(v for v in r if v[1] == 'Tree-based')]; n['arena'][k]['error gap in percent: best trees, Kumo-Tabular, smallest of all'] = [min((v for v in r if v[1] == 'Tree-based'), key=lambda v: v[2]), next(v for v in r if v[0] == 'Kumo-Tabular (default)'), min(r, key=lambda v: v[2])]
r = elo('lb_all'); n['arena']['TabArena'] = {'entries': len(r), 'first': r[0], 'best trees': next((i + 1, *v) for i, v in enumerate(r) if v[1] == 'Tree-based'), 'best network': next((i + 1, *v) for i, v in enumerate(r) if v[1] == 'Neural Network')}

# ---- section 9: shuffle a clue; what the libraries' own counts say; a twin of hours
def rise(m, X, y, te, cols, r, k=10):
    base = log_loss(y[te], P(m, X[te])); o = []
    for _ in range(k): U = X[te].copy(); j = r.permutation(len(te)); U[:, cols] = U[j][:, cols]; o.append(log_loss(y[te], P(m, U)) - base)
    return float(np.mean(o))
SH, SP, FI, TW = [], [], [], []
for s, (X, y, p, tr, te) in enumerate(BOX):
    r = np.random.default_rng(s); m = boosted().fit(X[tr], y[tr]); SH.append([rise(m, X, y, te, [j], r) for j in range(6)]); v = m.booster_.feature_importance('split'); SP.append(v / v.sum()); FI.append(RandomForestClassifier(random_state=s, n_jobs=4).fit(X[tr], y[tr]).feature_importances_)
    U = np.c_[X, np.round(X[:, 1] * r.normal(1, .05, len(X)), 1)]; m2 = boosted().fit(U[tr], y[tr]); TW.append([SH[-1][1], rise(m2, U, y, te, [1], r), rise(m2, U, y, te, [6], r), rise(m2, U, y, te, [1, 6], r), log_loss(y[te], P(m, X[te])), log_loss(y[te], P(m2, U[te]))])
n['importance'] = {'clues': CLUES, 'loss rises when shuffled': ms(SH), "share of all questions, LightGBM's own count": ms(SP), "the forest's own number": ms(FI), 'forest puts length above marks, seeds': int((np.array(FI)[:, 0] > np.array(FI)[:, 2]).sum())}
n['twin'] = {'columns': ['hours alone', 'hours beside its twin', 'the twin', 'both shuffled together', 'loss without twin', 'loss with twin'], **ms(TW)}

# ---- the printed code
src = open(os.path.join(HERE, 'build_it.py')).read(); parts = re.split(r'^# --- (\d+)\n', src, flags=re.M)[1:]; env = {}; B = {}
for k, c in zip(parts[::2], parts[1::2]):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): exec(compile(c, 'build_it.py', 'exec'), env)
    B['b' + k] = dict(code=c.rstrip('\n'), out=o.getvalue())
n['versions'] = {'numpy': np.__version__, 'scikit-learn': sklearn.__version__, 'lightgbm': lgb.__version__, 'xgboost': xgboost.__version__, 'torch': torch.__version__}
json.dump(B, open(os.path.join(HERE, 'out/blocks.json'), 'w'), indent=1); json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1, ensure_ascii=False)
rd = lambda v, d=5: [round(float(x), d) for x in v]; keep = [j for j, k in enumerate(KS) if k <= 1000]
J = {'first': [[d['q'], round(d['after_'], 4)] for d in n['first question']], 'ks': [int(KS[j]) for j in keep], 'curves': {str(s): rd(V[s][keep], 4) for s in ST}, 'train': rd(TR[.1], 4), 'q': rd(n['one message']['first ten trees'], 3), 'avg': rd([q[:k].mean() for k in range(1, 301)], 3), 'forest': [K, rd(n['forest']['two clues per question']['mean'], 4)], 'st': rd(st, 4), 'search': rd(cur, 4),
     'cliff': [rd(n['cliff']['the rule'], 3)] + [rd(v, 3) for v in n['cliff']['network, trees, line']], 'shuffle': rd(n['importance']['loss rises when shuffled']['mean'], 3), 'own': rd(n['importance']["the forest's own number"]['mean'], 3), 'twin': rd(n['twin']['mean'], 3), 'arena': {k: [round(v[2], 2) for v in n['arena'][k]['error gap in percent: best trees, Kumo-Tabular, smallest of all']] for k in ('tiny', 'small', 'medium', 'large')}}
open(os.path.join(HERE, 'parts/22_js_tb_data.js'), 'w').write('// written by compute.py\nwindow.TBD=' + json.dumps(J, separators=(',', ':')) + ';\n')
print('done')
