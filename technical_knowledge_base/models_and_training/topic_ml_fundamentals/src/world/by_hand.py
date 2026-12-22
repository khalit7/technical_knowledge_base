"""Every by-hand number of the ML fundamentals course, by key. numbers() returns {key: (value, how it was obtained)}.
NumPy only, formulas written out; check_world.py recomputes them with scikit-learn, SciPy and PyTorch. Exact fractions are written as text, "3/16"."""
import math
from fractions import Fraction as F
import numpy as np

# ---- stage 1: the eight messages. (who, text, hours waited, exclamation marks, urgent)
MESSAGES = [
    ('Nadia', 'My parcel went to the wrong address! Please call the driver!', 9, 2, 1),
    ('Omar', 'I was charged twice for one order!', 7, 1, 1),
    ('Lena', 'The gift must arrive tomorrow!!!', 5, 3, 1),
    ('Victor', 'Which sizes do the blue boots come in?', 4, 0, 0),
    ('Rosa', 'I love the new jacket!! Thank you.', 2, 2, 0),
    ('Tom', 'Hello! Do you sell gift cards?', 1, 1, 0),
    ('Ines', 'Thanks for the quick refund!', 3, 1, 0),
    ('Hugo', 'No hurry at all! Can you send me a copy of my receipt?', 8, 1, 0)]
NEW_MESSAGES = [
    ('Maya', 'The wrong shoes came and the wedding is on Saturday!!!', 6, 3, 1),
    ('Paul', 'What are your opening hours?', 2, 0, 0),
    ('Elif', 'The scarf is lovely, thank you!', 4, 1, 0),
    ('Jonas', 'I cannot log in! My order must change today!', 3, 2, 1),
    ('Sofia', 'My refund has not come and my rent is due.', 10, 0, 1)]
WHO = [m[0] for m in MESSAGES]
X = np.array([m[2:4] for m in MESSAGES], float); y = np.array([m[4] for m in MESSAGES], float)
X_new = np.array([m[2:4] for m in NEW_MESSAGES], float); y_new = np.array([m[4] for m in NEW_MESSAGES], float)
W, B = np.array([1., 2.]), -8.                  # the hand-made model: hours + 2 * marks - 8
W_FIRST, B_FIRST, ETA = np.array([.5, 1.]), -7., .2      # the first guess, before one update
# ---- stage 2: the four times. x is the length in tens of words, y the minutes to solve
TENS, MINUTES = np.array([1., 2., 3., 4.]), np.array([24., 22., 54., 60.])
FIFTH = (4., 435.)                              # solved in about an hour, but the ticket stayed open until the evening
HUBER = 20.
# ---- stage 4: the four corners. (regular customer, long wait), urgent
CORNERS, CORNER_Y = np.array([[0., 0.], [0., 1.], [1., 0.], [1., 1.]]), np.array([0., 1., 1., 0.])
CORNER_NAMES = ['new customer, short wait', 'new customer, long wait', 'regular, short wait', 'regular, long wait']
CORNER_W1, CORNER_B1, CORNER_W2, CORNER_B2 = np.array([[-1., 1.], [1., -1.]]), np.zeros(2), np.array([2., 2.]), -1.
# ---- stage 6: the 6 x 6 photo, 1 is ink or tear, 0 is clean card; the last row is a line of the label
PHOTO = np.array([[0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0], [1, 1, 1, 1, 1, 1]], float)
FILTER = np.array([[2, -1, -1], [-1, 2, -1], [-1, -1, 2]], float)

sigmoid = lambda z: 1 / (1 + np.exp(-z))
losses = lambda z, t: np.log(1 + np.exp(-np.where(t == 1, z, -z)))          # -ln of the probability given to the truth
frac = lambda f: str(F(f))
gini = lambda k, n: F(2 * k * (n - k), n * n) if n else F(0)                 # 1 - (share urgent)^2 - (share not)^2


def counts(pred, t):
    return [int((pred & (t == 1)).sum()), int((pred & (t == 0)).sum()), int((~pred & (t == 1)).sum()), int((~pred & (t == 0)).sum())]


def rates(c):
    tp, fp, fn, tn = c
    return {'accuracy': frac(F(tp + tn, sum(c))), 'precision': frac(F(tp, tp + fp)), 'recall': frac(F(tp, tp + fn)), 'F1': frac(F(2 * tp, 2 * tp + fp + fn)), 'false positive rate': frac(F(fp, fp + tn))}


def best_weights(X, y, steps=60):
    """Newton's method on the mean loss: the finite best weights of the eight messages."""
    A = np.c_[X, np.ones(len(X))]; th = np.zeros(A.shape[1])
    for _ in range(steps):
        p = sigmoid(A @ th); th = th - np.linalg.solve(A.T @ (A * (p * (1 - p))[:, None]), A.T @ (p - y))
    return th


def convolve(P, K):
    k = len(K); return np.array([[float((P[i:i + k, j:j + k] * K).sum()) for j in range(P.shape[1] - k + 1)] for i in range(P.shape[0] - k + 1)])


def least_absolute(x, t):
    """The line with the smallest sum of absolute errors passes through two of the points: try every pair."""
    best = []
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            if x[i] == x[j]:
                continue
            s = (t[j] - t[i]) / (x[j] - x[i]); b = t[i] - s * x[i]; best.append((float(np.abs(t - s * x - b).sum()), float(s), float(b)))
    return sorted(best)


def numbers():
    N = {}

    def put(key, value, how):
        assert key not in N, key
        N[key] = (value, how)
    # ---- the eight messages
    put('eight.who', WHO, 'the senders, in the order used everywhere'); put('eight.text', [m[1] for m in MESSAGES], 'their messages; the exclamation marks in the text are the clue')
    put('eight.X', X, 'one message per row: hours waited, exclamation marks'); put('eight.y', y, '1 urgent, 0 not')
    put('eight.never_urgent_accuracy', frac(F(int((y == 0).sum()), 8)), 'always answering "not urgent"')
    put('eight.mistakes_by_hours', {str(h): int(((X[:, 0] >= h) != y).sum()) for h in range(1, 11)}, 'rule "urgent if waited at least h hours": mistakes for each h; the smallest is 1, only at 5')
    put('eight.mistakes_by_marks', {str(h): int(((X[:, 1] >= h) != y).sum()) for h in range(0, 5)}, 'rule "urgent if at least m exclamation marks"')
    put('eight.eye_rule.counts', counts(X[:, 0] >= 4, y), 'the rule made by eye, "waited 4 hours or more": TP, FP, FN, TN. Two mistakes, Victor and Hugo')
    z = X @ W + B; q = sigmoid(z); L = losses(z, y)
    put('model.w', W, 'chosen: one point per hour, two per exclamation mark'); put('model.b', B, 'chosen')
    put('model.z', z, 'hours + 2 marks - 8; all eight differ'); put('model.q', q, 'sigmoid(z)'); put('model.losses', L, '-ln of the probability given to the truth'); put('model.loss', L.mean(), 'their mean, nats')
    put('model.guess_half_loss', math.log(2), 'ln 2, the loss of always saying 1/2'); s = y.mean(); put('model.base_rate_loss', -(s * math.log(s) + (1 - s) * math.log(1 - s)), 'always saying 3/8, the share of urgent messages')
    c = counts(z > 0, y); put('model.counts', c, 'urgent if z > 0: TP, FP, FN, TN. One mistake, Hugo'); put('model.rates', rates(c), 'from the counts')
    c = counts(z > 2.5, y); put('model.strict.counts', c, 'urgent only if z > 2.5 (q above 0.924): the one mistake is now Omar'); put('model.strict.rates', rates(c), 'same accuracy, the other kind of mistake')
    A = np.c_[X, np.ones(8)]; g = A.T @ (q - y) / 8; put('model.gradient', g, 'mean of (q - y) x for hours, marks, b')
    o = np.argsort(-z); put('rank.who', [WHO[i] for i in o], 'highest score first'); put('rank.urgent', y[o], 'urgent, urgent, not, urgent, then four not')
    tp, fp = np.cumsum(y[o]).astype(int), np.cumsum(1 - y[o]).astype(int)
    put('rank.precision', [frac(F(int(a), int(a + b))) for a, b in zip(tp, fp)], 'precision among the first k'); put('rank.recall', [frac(F(int(a), 3)) for a in tp], 'recall among the first k')
    put('rank.false_positive_rate', [frac(F(int(b), 5)) for b in fp], 'false positives / 5, the ROC curve\'s x')
    put('rank.auc', frac(F(sum(int(a > b) for a in z[y == 1] for b in z[y == 0]), 15)), 'of the 15 pairs (one urgent, one not) the share in the right order; only Omar below Hugo is wrong')
    put('rank.average_precision', frac(sum(F(int(tp[i]), i + 1) for i in range(8) if y[o][i]) / 3), 'mean of the precision at each urgent message: (1 + 1 + 3/4)/3')
    z0 = X @ W_FIRST + B_FIRST; q0 = sigmoid(z0); g0 = A.T @ (q0 - y) / 8; w1 = np.r_[W_FIRST, B_FIRST] - ETA * g0; z1 = A @ w1
    put('first.w', np.r_[W_FIRST, B_FIRST], 'the first guess: hours, marks, b'); put('first.z', z0, 'its scores'); put('first.q', q0, 'sigmoid'); put('first.loss', losses(z0, y).mean(), 'mean loss'); put('first.counts', counts(z0 > 0, y), 'TP, FP, FN, TN: it calls nothing urgent, three mistakes')
    put('first.gradient', g0, 'mean of (q - y) x'); put('first.step', ETA, 'eta'); put('updated.w', w1, 'first guess - eta * gradient'); put('updated.z', z1, 'scores after one update'); put('updated.loss', losses(z1, y).mean(), 'mean loss after one update'); put('updated.counts', counts(z1 > 0, y), 'one mistake: the three urgent ones are found, Hugo is now a false alarm')
    th = best_weights(X, y); put('best.w', th, 'the finite best weights, Newton to convergence (finite because no line separates the eight)'); put('best.loss', losses(A @ th, y).mean(), 'the lowest mean loss a line can reach'); put('best.counts', counts(A @ th > 0, y), 'TP, FP, FN, TN: two mistakes, Omar and Hugo. Lower loss than the hand-made model, one more mistake: the loss does not count mistakes')
    put('why_not_separable', ['Ines', 'Hugo', 'Omar'], 'all three have one mark: Omar (7 hours, urgent) lies between Ines (3) and Hugo (8), neither urgent')
    # new messages
    zn = X_new @ W + B; put('new.who', [m[0] for m in NEW_MESSAGES], 'five messages nobody trained on'); put('new.text', [m[1] for m in NEW_MESSAGES], 'their messages'); put('new.X', X_new, 'hours, marks'); put('new.y', y_new, 'urgent')
    put('new.z', zn, 'the hand-made model\'s scores'); put('new.accuracy', {'waited 4 hours or more': frac(F(int(((X_new[:, 0] >= 4) == y_new).sum()), 5)), 'waited 5 hours or more': frac(F(int(((X_new[:, 0] >= 5) == y_new).sum()), 5)), 'hand-made model': frac(F(int(((zn > 0) == y_new).sum()), 5)), 'lookup table': 'no answer: none of the five pairs of clues was seen before'}, 'share right on the five new messages')
    d = np.sqrt(((X_new[:, None] - X[None]) ** 2).sum(-1)); put('new.nearest', [WHO[i] for i in d.argmin(1)], 'the nearest old message (straight-line distance)'); put('new.nearest_distance_squared', (d.min(1) ** 2).round(9), 'squared distance to it')
    a0 = np.array([[9., 2.], [1., 1.]]); g = ((X[:, None] - a0[None]) ** 2).sum(-1).argmin(1); a1 = np.array([X[g == k].mean(0) for k in (0, 1)]); g2 = ((X[:, None] - a1[None]) ** 2).sum(-1).argmin(1); assert (g == g2).all()
    put('groups.start', a0, 'k-means with two centres, started on Nadia and Tom'); put('groups.members', [[WHO[i] for i in range(8) if g[i] == k] for k in (0, 1)], 'who joins which centre; nothing changes in the second round'); put('groups.centres', a1, 'the means of the two groups'); put('groups.sum_squares', [((X - a0[g]) ** 2).sum(), ((X - a1[g]) ** 2).sum()], 'sum of squared distances to the own centre, before and after the centres move')
    # tree
    parent = gini(3, 8); put('tree.parent', frac(parent), 'Gini impurity of 3 urgent among 8: 1 - (3/8)^2 - (5/8)^2'); sp = {}
    for j, nm in enumerate(['hours', 'marks']):
        for t in sorted(set(X[:, j]))[1:]:
            r = X[:, j] >= t; n, k = int(r.sum()), int(y[r].sum()); sp[f'{nm} >= {int(t)}'] = F(n, 8) * gini(k, n) + F(8 - n, 8) * gini(3 - k, 8 - n)
    put('tree.questions', {k: frac(v) for k, v in sorted(sp.items(), key=lambda q_: q_[1])}, 'weighted impurity after every possible first question, best first'); b1 = min(sp.values())
    put('tree.best', min(sp, key=sp.get), 'one side 4 messages, none urgent; other side Nadia, Omar, Lena and Hugo'); put('tree.sides', [frac(gini(0, 4)), frac(gini(3, 4))], 'impurity of the two sides'); put('tree.after', frac(b1), '1/2 * 0 + 1/2 * 3/8'); put('tree.gain', frac(parent - b1), '15/32 - 6/32')
    H = lambda p: 0. if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p)); put('tree.entropy_bits', [H(3 / 8), (H(0) + H(3 / 4)) / 2], 'the same question judged by entropy: before and after, bits')
    # ---- the four times
    x, t = TENS, MINUTES; put('times.x', x, 'length of four messages, in tens of words'); put('times.y', t, 'minutes to solve')
    Xb = np.c_[x, np.ones(4)]; put('times.XtX', Xb.T @ Xb, 'columns: length, ones'); put('times.Xty', Xb.T @ t, 'the right-hand side of the normal equations'); u, v = t @ x, t.sum(); det = 30 * 4 - 10 * 10
    w, b = (4 * u - 10 * v) / det, (30 * v - 10 * u) / det; put('times.w', w, '(4 * 470 - 10 * 160)/20: 14 minutes per ten words, 1.4 per word'); put('times.b', b, '(30 * 160 - 10 * 470)/20')
    e = t - w * x - b; put('times.predicted', w * x + b, 'y-hat = 14 x + 5'); put('times.errors', e, 'y - y-hat; they sum to 0 and so do the errors times x'); put('times.sum_squares', (e ** 2).sum(), '25 + 121 + 49 + 1'); put('times.mse', (e ** 2).mean(), 'mean squared error'); put('times.rmse', math.sqrt((e ** 2).mean()), 'its root, in minutes'); put('times.mae', np.abs(e).mean(), 'mean absolute error')
    put('times.mean', t.mean(), 'mean of the minutes'); put('times.median', float(np.median(t)), 'median'); put('times.mean_only_mse', ((t - t.mean()) ** 2).mean(), 'mean squared error of always saying 40'); put('times.r2', frac(1 - F(196, 1176)), '1 - 196/1176: the line removes five sixths of the squared error')
    l4 = least_absolute(x, t); put('times.absolute_line', l4[0][1:], 'least absolute errors on the four: slope and start; through the first and the fourth message'); put('times.absolute_sum', [l4[0][0], l4[1][0]], 'its sum of absolute errors, and the next best line through two points; the least-squares line has 24')
    x5, t5 = np.r_[x, FIFTH[0]], np.r_[t, FIFTH[1]]; put('fifth.point', FIFTH, 'forty words again, open for 435 minutes; the line says 61'); X5 = np.c_[x5, np.ones(5)]; s5 = np.linalg.solve(X5.T @ X5, X5.T @ t5)
    put('fifth.mean', t5.mean(), 'mean jumps from 40 to 119'); put('fifth.median', float(np.median(t5)), 'median moves from 39 to 54'); put('fifth.squared_line', s5, 'slope and start of the least-squares line on five points'); put('fifth.squared_predicted', s5[0] * x5 + s5[1], 'a negative time for the shortest message')
    la = least_absolute(x5, t5); put('fifth.absolute_line', la[0][1:], 'least absolute errors: slope and start; it passes through the first and the third message'); put('fifth.absolute_sum', [la[0][0], la[1][0]], 'its sum of absolute errors, and the next best line through two points (so the best is unique)'); put('fifth.absolute_predicted', la[0][1] * x5 + la[0][2], 'y-hat')
    sh, bh = w + .3 * HUBER, b - .5 * HUBER; put('fifth.huber_delta', HUBER, 'errors above 20 minutes count linearly'); put('fifth.huber_line', [sh, bh], 'Huber loss: slope 14 + 0.3 delta, start 5 - 0.5 delta, valid while the four ordinary errors stay within delta'); put('fifth.huber_errors', t5 - sh * x5 - bh, 'errors: four within 20, the fifth 360')
    m0 = t - t.mean(); r1 = np.array([-17, -17, 17, 17.]); put('boost.start', t.mean(), 'round 0: always the mean'); put('boost.errors_0', m0, 'y - 40'); put('boost.round_1', {'question': 'more than twenty words', 'no': -17, 'yes': 17}, 'the split with the smallest squared error left, 20'); e1 = m0 - r1; put('boost.errors_1', e1, 'after round 1')
    r2 = np.array([-1, -1, -1, 3.]); put('boost.round_2', {'question': 'more than thirty words', 'no': -1, 'yes': 3}, 'the best split of the errors that are left'); put('boost.predicted', t.mean() + r1 + r2, 'after two rounds, full steps'); put('boost.sum_squares', [(m0 ** 2).sum(), (e1 ** 2).sum(), ((e1 - r2) ** 2).sum()], 'squared errors after 0, 1, 2 rounds')
    # ---- the four corners
    put('corners.X', CORNERS, 'regular customer (0 or 1), long wait (0 or 1)'); put('corners.names', CORNER_NAMES, 'in this order'); put('corners.y', CORNER_Y, 'urgent')
    S = CORNERS @ CORNER_W1.T; h = np.maximum(0, S); zc = h @ CORNER_W2 + CORNER_B2; qc = sigmoid(zc)
    put('corners.W1', CORNER_W1, 'unit 1: long - regular; unit 2: regular - long; both without b'); put('corners.W2', np.r_[CORNER_W2, CORNER_B2], 'z = 2 h1 + 2 h2 - 1'); put('corners.before_relu', S, 'the two sums; without ReLU they cancel, and z is -1 everywhere'); put('corners.h', h, 'after ReLU: unit 1 fires for the new customer who waited, unit 2 for the regular who did not')
    put('corners.z', zc, 'scores'); put('corners.q', qc, 'sigmoid'); put('corners.loss', losses(zc, CORNER_Y).mean(), 'the same for all four'); put('corners.best_line_loss', math.log(2), 'the best line says 1/2 everywhere: ln 2'); put('corners.best_line_right', '3/4', 'the most corners a line can get right')
    A2 = np.maximum(0, CORNERS @ np.ones((2, 2)) + np.array([0, -1.])); put('corners.textbook', {'h': A2, 'z': A2 @ np.array([2., -4.]) - 1}, 'another solution, the one in most textbooks: h1 = ReLU(r + l), h2 = ReLU(r + l - 1), z = 2 h1 - 4 h2 - 1; same scores')
    # ---- the 6 x 6 photo
    R = convolve(PHOTO, FILTER); put('photo.pixels', PHOTO, '1 is dark, 0 is clean card; tear in rows 2 to 4, a label line in row 6'); put('photo.filter', FILTER, 'a falling diagonal; every row and column sums to 0, so a full straight line gives 0'); put('photo.response', R, 'the filter laid on each of the 16 places')
    put('photo.max', R.max(), '2 + 2 + 2, where the tear is'); clean = PHOTO.copy(); clean[1:5] = 0; put('photo.untorn_response_max', np.abs(convolve(clean, FILTER)).max(), 'the same photo without the tear: 0 everywhere')
    mv = np.zeros((6, 6)); mv[0:3, 3:6] = np.eye(3); mv[5] = 1; Rm = convolve(mv, FILTER); put('photo.moved_response', Rm, 'the tear moved one row up and two columns right: the 6 moves with it'); put('photo.weights', {'filter and b': 10, 'fully connected, 16 outputs': 36 * 16 + 16}, 'numbers to learn for the same 16 outputs')
    return N


if __name__ == '__main__':
    for k, (v, how) in numbers().items():
        print(f'{k:32s}', np.array2string(np.asarray(v), precision=4, suppress_small=True).replace('\n', ' ') if not isinstance(v, (dict, str)) else v, '  #', how)
