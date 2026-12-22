"""Every canonical number of the three-word world, by key. numbers() returns {key: (value, how it was obtained)}.
world.js computes the same keys with its own code (MW.numbers()), twin_torch.py the model's with autograd; check_world.py compares them."""
import math, struct
import numpy as np
from model import *

LN2 = math.log(2)


def hessian(W, X):
    """Second derivatives of the mean loss for the six weights, in the order cat-cats, cat-dogs, dog-cats, dog-dogs, sat-cats, sat-dogs."""
    H = np.zeros((W.size, W.size))
    for xi in np.atleast_2d(X):
        q = softmax(W @ xi)
        H += np.kron(np.diag(q) - np.outer(q, q), np.outer(xi, xi)) / len(np.atleast_2d(X))
    return H


def descend(W, X, Y, step, n):
    out = []
    for _ in range(n + 1):
        Z, _c = forward(X, [W])
        out.append(float(-(Y * log_softmax(Z)).sum(1).mean()))
        W = update([W], backward(X, [W], Y)[0], step)[0]
    return out


def signed(v):
    """Eigenvectors have two signs; the one whose largest entry is positive is used everywhere."""
    v = np.asarray(v, float)
    return v * (1 if v[np.argmax(np.abs(v) > np.abs(v).max() - 1e-9)] > 0 else -1)


def numbers():
    N = {}

    def put(key, value, how):
        assert key not in N, key
        N[key] = (value, how)
    q = softmax(W @ x); Z = W @ x; t = one_hot(y, 3)
    # ---- stage 1
    put('three.x', x, 'words heard, "cat dog cat": times "cat", times "dog"')
    put('three.W', W, 'chosen; rows cat, dog, sat')
    put('three.z', Z, 'W x')
    put('three.exp_z', np.exp(Z), 'e to each score')
    put('three.exp_sum', np.exp(Z).sum(), 'e^2 + e^1 + e^0')
    put('three.log_sum_exp', math.log(np.exp(Z).sum()), 'ln(e^2 + e^1 + e^0); the loss on a word is this minus its score')
    put('three.q', q, 'softmax(z)')
    put('three.loss', -math.log(q[y]), '-ln q(sat), nats')
    put('three.loss_bits', -math.log2(q[y]), '-log2 q(sat)')
    put('three.loss_if_word', -np.log(q), '-ln q for each possible true word; they differ by exactly 1 because the scores do')
    put('three.uniform_loss', math.log(3), 'ln 3, the loss of (1/3, 1/3, 1/3)')
    put('three.grad_z', q - t, 'q - y')
    gW, gx = backward(x, [W], t)
    put('three.grad_W', gW[0], '(q - y) x^T')
    put('three.grad_x', gx[0], 'W^T (q - y)')
    h = 1e-3; Wp, Wm = W.copy(), W.copy(); Wp[SAT, 1] += h; Wm[SAT, 1] -= h
    f = lambda M: float(losses(x, [M], [y])[0])
    put('three.nudge_forward', (f(Wp) - f(W)) / h, 'sat\'s dog weight nudged up by 0.001: change of loss / 0.001')
    put('three.nudge_central', (f(Wp) - f(Wm)) / (2 * h), 'nudged both ways by 0.001; the gradient says -0.9100')
    for s in (.1, .3, 1.):
        Wn = update([W], gW, s)[0]; k = f'three.step_{s:g}'.replace('.', '_').replace('three_', 'three.')
        put(k + '.W', Wn, f'W - {s:g} gradient'); put(k + '.q', softmax(Wn @ x), 'softmax of the new scores'); put(k + '.loss', f(Wn), 'loss after one update')
    put('three.hessian_z', np.diag(q) - np.outer(q, q), 'diag(q) - q q^T: second derivatives for the scores')
    put('three.curvature_max', np.linalg.eigvalsh(hessian(W, x))[-1], 'largest eigenvalue of the 6 x 6 Hessian for W = |x|^2 times the largest of diag(q) - q q^T')
    for T in (.5, 2.):
        k = f'three.temperature_{T:g}'.replace('0.5', 'half').replace('2', 'two')
        put(k + '.q', softmax(Z / T), f'softmax(z / {T:g})'); put(k + '.entropy', entropy(softmax(Z / T)), 'nats')
    # ---- vectors
    nx = np.linalg.norm(x)
    put('vectors.length_x', nx, 'sqrt(2^2 + 1^2)')
    put('vectors.length_rows', np.linalg.norm(W, axis=1), 'lengths of the rows cat, dog, sat')
    put('vectors.cosine_x_rows', (W @ x) / (np.linalg.norm(W, axis=1) * nx), 'dot product / product of lengths; sat\'s row is at a right angle to x')
    put('vectors.angle_x_rows_degrees', np.degrees(np.arccos((W @ x) / (np.linalg.norm(W, axis=1) * nx))), 'arccos of the cosines')
    put('vectors.x_onto_diagonal', np.array([1., 1.]) * 3 / 2, 'x projected onto (1, 1): (x . v / v . v) v')
    # ---- matrices
    put('matrices.scores_both', CONTEXTS @ W.T, 'one batch, X W^T: rows are the contexts "cat dog cat" and "dog", columns cat, dog, sat')
    put('matrices.X', CONTEXTS, 'the batch of two contexts, one per row')
    put('matrices.X_det', np.linalg.det(CONTEXTS), '2 x 1 - 1 x 0')
    put('matrices.X_inverse', np.linalg.inv(CONTEXTS), 'its inverse: (1/2, -1/2), (0, 1)')
    best = (np.linalg.inv(CONTEXTS) @ np.log(P_NEXT)).T; best = best - best.mean(0)
    put('eight.W_best', best, 'solve X W^T = ln p for both contexts, then make each column add to 0 (adding a number to a whole column changes no probability): ln 2 times (-1/2, 2/3), (0, -1/3), (1/2, -1/3)')
    # ---- rank, projection, SVD
    put('rank.normal', np.array([-1., 2., 1.]), 'every reachable z satisfies -cat + 2 dog + sat = 0: W has rank 2')
    Pj = W @ np.linalg.inv(W.T @ W) @ W.T
    put('rank.want_sat_only', Pj @ t, 'the reachable scores closest to (0, 0, 1): (1/6, -1/3, 5/6)')
    put('rank.want_sat_only_x', np.linalg.inv(W.T @ W) @ W.T @ t, 'the x that gives them, by least squares: (1/6, -1/3)')
    put('rank.want_sat_only_error', t - Pj @ t, 'what is left, perpendicular to both columns of W: (-1/6, 1/3, 1/6)')
    put('svd.WtW', W.T @ W, 'W^T W')
    put('svd.singular_values', np.linalg.svd(W)[1], 'sqrt 6 and 1: square roots of the eigenvalues 6 and 1 of W^T W')
    lam, Vv = np.linalg.eigh(W.T @ W)
    v1, v2 = signed(Vv[:, 1]), signed(Vv[:, 0])
    put('svd.right_vectors', np.array([v1, v2]), 'rows: (-1, 2)/sqrt 5 for sqrt 6 and (2, 1)/sqrt 5 for 1; x points along the second')
    put('svd.left_vectors', np.array([W @ v1 / math.sqrt(6), W @ v2]), 'rows: W v / singular value')
    put('svd.rank_one', np.outer(W @ v1, v1), 'the best rank-one copy of W; the error has size 1, the dropped singular value')
    put('svd.condition', math.sqrt(6), 'largest over smallest singular value')
    # ---- stage 2
    Zt, (inp, bef) = forward(x, [W1, W2]); (g1, g2), gx2 = backward(x, [W1, W2], t)
    put('two.W1', W1, 'chosen'); put('two.W2', W2, 'chosen so that the scores are again (2, 1, 0)')
    put('two.before_relu', bef[0][0], 'W1 x'); put('two.h', inp[1][0], 'relu(W1 x); the third unit is off'); put('two.z', Zt[0], 'W2 h')
    put('two.loss', float(losses(x, [W1, W2], [y])[0]), 'the same scores, so the same loss')
    put('two.grad_h', W2.T @ (q - t), 'W2^T (q - y)'); put('two.grad_W2', g2, '(q - y) h^T'); put('two.grad_W1', g1, '(grad_h, with the off unit set to 0) x^T'); put('two.grad_x', gx2[0], 'W1^T (grad_h with the off unit set to 0)')
    n1, n2 = update([W1, W2], [g1, g2], .1)
    put('two.step_0_1.W1', n1, 'W1 - 0.1 gradient'); put('two.step_0_1.W2', n2, 'W2 - 0.1 gradient'); put('two.step_0_1.loss', float(losses(x, [n1, n2], [y])[0]), 'loss after one update of both matrices')
    # ---- stage 3
    Y8 = one_hot(y8, 3); G8 = backward(X8, [W], Y8)[0][0]
    per = losses(X8, [W], y8)
    put('eight.losses', per, 'one loss per example, in the order cat, dog, sat, sat after "cat dog cat", then cat, cat, dog, sat after "dog"')
    put('eight.loss', per.mean(), 'their mean')
    put('eight.gradient', G8, 'mean of (q - y) x^T over the eight examples')
    put('eight.loss_floor', 1.5 * LN2, '1.5 bits = 1.5 ln 2 nats: the loss of W_best, and the entropy of the next word given the context')
    e0, e1 = np.linalg.eigvalsh(hessian(W, X8)), np.linalg.eigvalsh(hessian(best, X8))
    put('eight.curvature_start', e0[::-1][:4], 'the four nonzero eigenvalues of the 6 x 6 Hessian at W (the other two are 0: adding a number to a whole column changes nothing)')
    put('eight.curvature_best', e1[::-1][:4], 'the same at W_best')
    put('eight.step_limit', 2 / e1[-1], '2 / largest curvature at W_best: smaller steps settle, larger ones do not')
    put('eight.condition', e1[-1] / e1[2], 'largest over smallest nonzero curvature at W_best')
    for s, nm in ((.5, 'half'), (2., '2'), (2.5, '2_5')):
        put(f'eight.descent_step_{nm}', descend(W, X8, Y8, s, 30), f'mean loss over the eight examples before and after each of 30 full-batch updates, step {s:g}')
    order = [0, 4, 1, 5, 2, 6, 3, 7]
    put('eight.example_gradients_sat_dog', np.array([backward(X8[i], [W], Y8[i])[0][0][SAT, 1] for i in range(8)]), 'sat\'s dog weight: its gradient from each example alone')
    put('eight.pair_gradients_sat_dog', np.array([backward(X8[[a, b]], [W], Y8[[a, b]])[0][0][SAT, 1] for a, b in zip(order[::2], order[1::2])]), 'the same from four minibatches of two: examples 1 and 5, 2 and 6, 3 and 7, 4 and 8 (counting from 1)')
    # ---- stage 4
    J = P_CONTEXT[:, None] * P_NEXT; QC = softmax(CONTEXTS @ W.T); m = J.sum(0)
    put('habit.table', HABIT, 'chosen; row = last word, column = next word')
    pi = np.linalg.matrix_power(HABIT, 60)[0]
    put('habit.long_run', pi, 'share of each word in endless speech: 2/5, 1/4, 7/20')
    put('habit.eigenvalues', np.sort(np.linalg.eigvals(HABIT).real)[::-1], '1, 0, -1/4: each word heard shrinks the distance to the long-run shares to a quarter and flips its sign')
    put('habit.after_cat', np.array([np.linalg.matrix_power(HABIT, k)[CAT] for k in range(5)]), 'distribution 0, 1, 2, 3, 4 words after a "cat"')
    put('truth.joint', J, 'rows: contexts "cat dog cat" and "dog", each half the time; columns cat, dog, sat; in eighths 1 1 2 / 2 1 1')
    put('truth.next', m, 'column sums 3/8, 2/8, 3/8')
    put('truth.context_given_cat', J[:, CAT] / m[CAT], 'Bayes: the next word was cat; which context was it? 1/3, 2/3')
    p = P_NEXT[0]; d = -np.log(q)
    put('truth.entropy', entropy(p), 'after "cat dog cat": 1.5 bits = 1.5 ln 2 nats'); put('truth.cross_entropy', cross_entropy(p, q), 'the model\'s average loss after "cat dog cat": 0.4076 + 1/4 x 1 + 1/2 x 2')
    put('truth.kl_p_q', kl(p, q), 'cross-entropy minus entropy'); put('truth.kl_q_p', kl(q, p), 'the other direction'); put('truth.entropy_q', entropy(q), 'the entropy of the model\'s own bet'); put('truth.entropy_q_bits', entropy(q) / LN2, 'the same in bits')
    put('truth.gradient_z', q - p, 'the average gradient for the scores after "cat dog cat"')
    put('truth.loss_variance', (p * d * d).sum() - (p @ d) ** 2, 'variance of the loss of one word after "cat dog cat": 11/16, because the losses are 0.4076 + (0, 1, 2)')
    put('truth.loss_sd', math.sqrt(11 / 16), 'its square root')
    put('truth.standard_error', np.array([math.sqrt(11 / 16 / n) for n in (4, 16, 64, 256)]), 'sd / sqrt n for averages of 4, 16, 64, 256 words')
    put('truth.model_loss', cross_entropy(J, QC), 'the model\'s average loss over both contexts (the same number as eight.loss)')
    put('truth.entropy_next', entropy(m), 'entropy of the next word when the context is not known, nats'); put('truth.mutual_information', entropy(m) - 1.5 * LN2, 'what the context tells about the next word, nats'); put('truth.mutual_information_bits', entropy(m) / LN2 - 1.5, 'the same in bits')
    # ---- stage 5
    QR = softmax(CONTEXTS @ W_RIVAL.T); g = np.log(QR) - np.log(QC); gm = (J * g).sum(); gs = math.sqrt((J * g * g).sum() - gm ** 2)
    put('rival.W', W_RIVAL, 'sat\'s dog weight is -1 instead of -2'); put('rival.q_both', QR, 'rows: after "cat dog cat", after "dog"')
    put('rival.model_loss', cross_entropy(J, QR), 'the rival\'s average loss over both contexts'); put('rival.gain_table', g, 'loss of the model minus loss of the rival, for each context and word: worse on cat and dog, better on sat')
    put('rival.gain', gm, 'its true average'); put('rival.gain_sd', gs, 'its standard deviation from word to word')
    ls = -np.log(QC); lr = -np.log(QR); un = math.sqrt((J * ls ** 2).sum() - (J * ls).sum() ** 2 + (J * lr ** 2).sum() - (J * lr).sum() ** 2)
    put('rival.unpaired_sd', un, 'standard deviation of the difference if the two models were scored on different words')
    zz = 1.959963984540054 + 0.8416212335729143
    put('rival.words_for_80_percent_power', (zz * gs / gm) ** 2, 'paired test at 5%, normal approximation: ((1.960 + 0.842) sd / gain)^2; round up')
    put('rival.words_for_80_percent_power_unpaired', (zz * un / gm) ** 2, 'the same without pairing, words per model')
    r = rng(1); smp = []
    for _ in range(20):
        c = 0 if r() < .5 else 1; smp.append([c, draw(P_NEXT[c], r())])
    gg = np.array([g[c, w] for c, w in smp])
    put('rival.sample', np.array(smp), 'twenty test words drawn from the truth, seed 1: (context 0 or 1, word 0 cat, 1 dog, 2 sat)')
    put('rival.sample_gain', gg.mean(), 'the average gain on those twenty'); put('rival.sample_standard_error', gg.std(ddof=1) / math.sqrt(20), 'sd of the twenty gains (n - 1) / sqrt 20')
    # ---- stage 6
    ev = P_MOOD @ P_WORD_MOOD[:, SAT]; lj = np.log(P_MOOD * P_WORD_MOOD[:, SAT]); post = P_MOOD * P_WORD_MOOD[:, SAT] / ev
    put('mood.table', P_WORD_MOOD, 'chosen; rows playful, sleepy; their average is the truth after "cat dog cat"')
    put('mood.log_evidence', math.log(ev), 'ln p(sat) = ln(1/2 x 1/4 + 1/2 x 3/4) = ln 1/2'); put('mood.posterior', post, 'p(mood | sat) = 1/4, 3/4')
    hf = np.array([.5, .5])
    put('mood.elbo_half', float(hf @ lj + entropy(hf)), 'the bound with the guess (1/2, 1/2)'); put('mood.gap_half', kl(hf, post), 'KL from the guess to the posterior: exactly what the bound misses'); put('mood.elbo_posterior', float(post @ lj + entropy(post)), 'with the posterior as the guess the bound is exact')
    w, mix, tr = EM_START, hf, []
    for _ in range(11):
        l = np.log(mix) + SESSIONS @ np.log(w).T; tot = np.log(np.exp(l).sum(1)); R = np.exp(l - tot[:, None])
        tr.append([tot.sum(), R[0, 1], w[0, SAT], w[1, SAT]]); mix = R.mean(0); w = R.T @ SESSIONS; w = w / w.sum(1, keepdims=True)
    put('mood.em', np.array(tr), 'EM on the four sessions from EM_START, one row per round: log-likelihood, p(sleepy | session 1), playful\'s p(sat), sleepy\'s p(sat). Round 0: 81/97')
    # ---- guests
    s = SG; vx = 1 + s['noise_var']; gauss = lambda a, v: -.5 * math.log(2 * math.pi * v) - a * a / (2 * v)
    put('small_gaussian.log_evidence', gauss(s['x'], vx), 'ln N(1.5; 0, 1.25)')
    put('small_gaussian.posterior', np.array([s['x'] / vx, s['noise_var'] / vx]), 'mean 1.5/1.25, variance 0.25/1.25')
    rec = gauss(0, s['noise_var']) - ((s['x'] - s['guess_mean']) ** 2 + s['guess_var']) / (2 * s['noise_var']); pr = gauss(0, 1) - (s['guess_mean'] ** 2 + s['guess_var']) / 2; en = .5 * math.log(2 * math.pi * math.e * s['guess_var'])
    put('small_gaussian.elbo_parts', np.array([rec, pr, en]), 'guess N(0.5, variance 0.25): expected ln p(x | z), expected ln p(z), entropy of the guess')
    put('small_gaussian.elbo', rec + pr + en, 'their sum')
    pm, pv = s['x'] / vx, s['noise_var'] / vx
    put('small_gaussian.gap', .5 * (math.log(pv / s['guess_var']) + (s['guess_var'] + (s['guess_mean'] - pm) ** 2) / pv - 1), 'KL(guess, posterior); evidence minus this is the bound')
    for st, nm in ((.1, '0_1'), (2 / 11, 'best'), (.21, '0_21')):
        a = BOWL_START.copy(); path = [a]
        for _ in range(12):
            a = a - st * BOWL * a; path.append(a)
        put(f'bowl.path_step_{nm}', np.array(path), f'gradient descent on (a^2 + 10 b^2)/2 from (10, 1), step {"2/11" if nm == "best" else st}: 13 points; the limit is 2/10')
    # ---- sampling
    r = rng(7); u = [r() for _ in range(12)]
    put('sampling.uniforms', np.array(u), 'rng(7), the first twelve numbers'); put('sampling.words', np.array([draw(q, v) for v in u]), 'the words they draw from q (0 cat, 1 dog, 2 sat)')
    gum = -np.log(-np.log(np.array(u[:3])))
    put('sampling.gumbel_scores', Z + gum, 'z + Gumbel noise from the first three uniforms; the largest wins')
    sc = -(q[SAT] * np.array([0 - q[0], 0 - q[1], 1 - q[2]])) * -1
    put('sampling.grad_prob_sat', sc, 'gradient of q(sat) for the scores = q(sat) (one-hot(sat) - q): the exact answer a sampled estimate must average to')
    R_ = np.array([0., 0., 1.]); S_ = np.eye(3) - q
    var = lambda b: float((q[:, None] * ((R_ - b)[:, None] * S_) ** 2).sum() - (sc ** 2).sum())
    put('sampling.score_function_variance', np.array([var(0.), var(q[SAT])]), 'total variance of the one-sample estimate (reward 1 if sat was drawn), without a baseline and with the baseline q(sat)')
    put('sampling.importance_weights', p / q, 'truth over model after "cat dog cat": weights that turn draws from q into averages under p')
    # ---- computer numbers
    put('float.loss_fp32_hex', struct.pack('>f', -math.log(q[y])).hex(), 'the loss as a 32-bit float')
    put('float.loss_fp32', struct.unpack('>f', struct.pack('>f', -math.log(q[y])))[0], 'what that pattern stands for')
    put('float.big_scores_q', softmax(np.array([1000., 999., 0.])), 'softmax of (1000, 999, 0) after subtracting the largest; the naive formula gives nan')
    put('float.largest_exp_argument', np.array([math.log(65504.), math.log((2 - 2 ** -23) * 2. ** 127), math.log(np.finfo(float).max)]), 'e^z overflows above these in 16, 32 and 64 bits')
    return N
