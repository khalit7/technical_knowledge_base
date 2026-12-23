"""bt.py: the Bradley-Terry fit, online Elo and helpers that lesson 8's numbers use (numpy only).

A vote is (i, j, s): player i against player j, s = 1 if i won, 0 if j won, 0.5 for a tie (half a win to each, as Arena
counts it). Bradley-Terry gives each player a strength theta and says P(i beats j) = sigmoid(theta_i - theta_j).
fit() finds the thetas that maximise the likelihood of all votes at once: a logistic regression with one column per
player (+1 for i, -1 for j), the vote as the label, no intercept, solved by Newton's method. Ratings are reported on the
chess scale, R = 1000 + (400 / ln 10) theta, with one player pinned at 1000 (only differences mean anything), so that
P(i beats j) = 1 / (1 + 10^((R_j - R_i) / 400)).
"""
import math
import numpy as np

SCALE = 400 / math.log(10)          # 173.72: rating points per unit of theta


def design(votes, n):
    X = np.zeros((len(votes), n))
    y = np.zeros(len(votes))
    for r, (i, j, s) in enumerate(votes):
        X[r, i] += 1
        X[r, j] -= 1
        y[r] = s
    return X, y


def fit(X, y, n, anchor=0, Z=None, ridge=1e-6, w=None, iters=100):
    """Newton's method on the logistic log-likelihood with soft labels y in {0, .5, 1}.
    X: votes x players (+1, -1). Z: optional extra columns (style covariates), fitted with their own coefficients.
    w: optional weight per vote (a bootstrap count). Returns (ratings on the chess scale with players[anchor] = 1000,
    covariate coefficients in theta units)."""
    A = X if Z is None else np.hstack([X, Z])
    k = A.shape[1]
    w = np.ones(len(y)) if w is None else w
    b = np.zeros(k)
    keep = [c for c in range(k) if c != anchor]          # the anchor's theta is fixed at 0
    A2 = A[:, keep]
    b2 = np.zeros(len(keep))
    for _ in range(iters):
        z = A2 @ b2
        p = 1 / (1 + np.exp(-z))
        g = A2.T @ (w * (y - p)) - ridge * b2
        H = (A2 * (w * p * (1 - p))[:, None]).T @ A2 + ridge * np.eye(len(keep))
        step = np.linalg.solve(H, g)
        b2 += step
        if np.max(np.abs(step)) < 1e-10:
            break
    b[keep] = b2
    R = 1000 + SCALE * b[:n]
    return R, b[n:]


def ratings(votes, n, anchor=0, **kw):
    X, y = design(votes, n)
    return fit(X, y, n, anchor, **kw)[0]


def p_win(Ri, Rj):
    return 1 / (1 + 10 ** ((Rj - Ri) / 400))


def elo(votes, n, K=32, start=1000.0):
    """Online Elo: after each vote both players move by K (result - expected). Order matters."""
    R = np.full(n, start)
    for i, j, s in votes:
        e = p_win(R[i], R[j])
        R[i] += K * (s - e)
        R[j] -= K * (s - e)
    return R


def mm_by_hand(W, N, iters):
    """Zermelo's iteration for three or four players (the by-hand method): s_i <- W_i / sum_j N_ij / (s_i + s_j),
    then rescale so the first player's s is 1. W: wins per player (ties as half); N: battles per pair (matrix).
    Returns the list of s after each iteration (starting from all 1)."""
    n = len(W)
    s = [1.0] * n
    out = [list(s)]
    for _ in range(iters):
        s = [W[i] / sum(N[i][j] / (s[i] + s[j]) for j in range(n) if j != i and N[i][j]) for i in range(n)]
        s = [x / s[0] for x in s]
        out.append(list(s))
    return out


def ranks_of(R):
    """Rank 1 = highest rating."""
    order = sorted(range(len(R)), key=lambda i: -R[i])
    rk = [0] * len(R)
    for r, i in enumerate(order):
        rk[i] = r + 1
    return rk
