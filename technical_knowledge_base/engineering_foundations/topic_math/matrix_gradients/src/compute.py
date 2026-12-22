"""The page's own numbers, into out/numbers.json. CPU, 64-bit:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/compute.py
Everything a formula of the lesson gives is computed twice: by the lesson's rule, and by nudging or by PyTorch."""
import json, os
import numpy as np
import torch
H = os.path.dirname(os.path.abspath(__file__)); N = {}
x, W, y = np.array([2., 1.]), np.array([[1., 0], [0, 1], [1, -2]]), np.array([0., 0, 1])
soft = lambda z: np.exp(z) / np.exp(z).sum(-1, keepdims=True)
def nudge(f, a, h=1e-5):                                                  # slope of f (a number or a list) for every entry of a
    a = np.array(a, float); out = []
    for i in np.ndindex(*a.shape):
        u, v = a.copy(), a.copy(); u[i] += h; v[i] -= h; out.append((np.asarray(f(u)) - np.asarray(f(v))) / (2 * h))
    out = np.array(out); return out.reshape(a.shape) if out.ndim == 1 else out.T    # rows: outputs, columns: inputs
eq = lambda a, b, t=1e-7: np.abs(np.asarray(a) - np.asarray(b)).max() < t or (_ for _ in ()).throw(AssertionError((a, b)))

# 1 Jacobian
z = W @ x; q = soft(z); J = np.diag(q) - np.outer(q, q); eq(J, nudge(soft, z))
up = soft(z + np.array([.001, 0, 0])) - q
N['softmax'] = dict(q=q.tolist(), J=J.tolist(), nudged_change=up.tolist(), per_nudge=(up / .001).tolist(), col_sums=J.sum(0).tolist())
eq(nudge(lambda v: W @ v, x), W)
s2 = np.array([1., 1, -1]); eq(nudge(lambda v: np.maximum(v, 0), s2), np.diag([1., 1, 0]))
# 2 vector-Jacobian product
g = np.array([0, 0, -1 / q[2]]); row = g @ J; eq(row, q - y); eq(row, g * q - q * (g * q).sum())
N['vjp'] = dict(g=g.tolist(), row=row.tolist(), gx=(row @ W).tolist(), total=float(np.exp(z).sum()), g_times_q=(g * q).tolist())
g2 = np.array([.5, -1, .25]); r2 = g2 @ J; N['vjp_other'] = dict(g=g2.tolist(), gq=(g2 * q).tolist(), sum=float((g2 * q).sum()), row=r2.tolist())
eq(r2, nudge(lambda v: float(g2 @ soft(v)), z)); eq(r2, g2 * q - q * (g2 * q).sum())
N['cost'] = dict(from_loss=9 + 6, from_input=3 * 3 * 2 + 6, big_table=4096 ** 3, big_softmax=128000 ** 2, big_softmax_GB=128000 ** 2 * 4 / 1e9, grown_softmax=2000 ** 2)
# 3 the linear layer, one text and a batch: "cat dog cat" then sat, "dog" then cat
X = np.array([[2., 1], [0, 1]]); Y = np.array([[0., 0, 1], [1, 0, 0]]); Z = X @ W.T; Q = soft(Z); G = Q - Y
total = lambda w: -np.log((soft(X @ w.T) * Y).sum(1)).sum()
gW = G.T @ X; eq(gW, nudge(total, W)); eq(gW, np.outer(G[0], X[0]) + np.outer(G[1], X[1]))
gX = G @ W; eq(gX, nudge(lambda a: -np.log((soft(a @ W.T) * Y).sum(1)).sum(), X))
N['batch'] = dict(Z=Z.tolist(), Q=Q.tolist(), G=G.tolist(), gW=gW.tolist(), each=[np.outer(G[t], X[t]).tolist() for t in (0, 1)], gX=gX.tolist(), loss=float(total(W)), losses=(-np.log((Q * Y).sum(1))).tolist())
eq(W @ np.array([2., 1]), Z[0])
# 4 the shape rule: the other product that fits
wrong = G.T @ X.T; h = .001; Wn = W.copy(); Wn[0, 0] += h
N['shape'] = dict(right=gW.tolist(), wrong=wrong.tolist(), nudged=nudge(total, W).tolist(), one=float((total(Wn) - total(W)) / h), jac_entries=3 * 6, jac_zero=int((nudge(lambda w: w @ x, W).reshape(-1) == 0).sum()))
def after(gr, eta=.1): return float(total(W - eta * gr))
N['shape'].update(loss=float(total(W)), after_right=after(gW), after_wrong=after(wrong))
# how many products of G (n x 3), X (n x 2) and their transposes have 3 x 2 entries, for n = 2 and n = 5
def fits(n):
    A, B = np.zeros((n, 3)), np.zeros((n, 2)); c = []
    for a, M in (('G', A), ("G'", A.T)):
        for b, K in (('X', B), ("X'", B.T)):
            for nm, P, R in ((a + b, M, K), (b + a, K, M)):
                if P.shape[1] == R.shape[0]:
                    s = (P.shape[0], R.shape[1])
                    if s == (3, 2): c.append(nm)
    return c
N['fits'] = {str(n): fits(n) for n in (2, 5)}; assert fits(5) == ["G'X"] and len(fits(2)) == 2
# 5 broadcasting: a bias
N['bias'] = dict(g=G.sum(0).tolist()); eq(G.sum(0), nudge(lambda b: -np.log((soft(X @ W.T + b) * Y).sum(1)).sum(), np.zeros(3)))
eq(G.sum(1), 0)
# 6 layer norm
a = np.array([2., 1, 0, -1]); gn = np.array([.3, -.3, -.9, .2])
def norm(v): c = v - v.mean(); return c / np.sqrt((c ** 2).mean())
def norm_back(gr, v): out = norm(v); s = np.sqrt(((v - v.mean()) ** 2).mean()); return (gr - gr.mean() - out * (gr * out).mean()) / s
c = a - a.mean(); s = float(np.sqrt((c ** 2).mean())); out = c / s; back = norm_back(gn, a); eq(back, nudge(lambda v: float(gn @ norm(v)), a))
gc = (gn - out * (gn * out).mean()) / s; eq(gc, nudge(lambda v: float(gn @ (v / np.sqrt((v ** 2).mean()))), c)); eq(gc - gc.mean(), back)
ta = torch.tensor(a, requires_grad=True); torch.nn.functional.layer_norm(ta, (4,), eps=0).backward(torch.tensor(gn)); eq(ta.grad.numpy(), back, 1e-12)
Jn = nudge(norm, a); eq(Jn, (np.eye(4) - .25 - np.outer(out, out) / 4) / s)
N['norm'] = dict(c=c.tolist(), spread=s, out=out.tolist(), mean_g=float(gn.mean()), g_out=(gn * out).tolist(), mean_g_out=float((gn * out).mean()), after_spread=gc.tolist(), back=back.tolist(), naive=(gn / s).tolist(), J=Jn.tolist(),
                 slope_spread=float(-(gn * c).sum() / s ** 2), slope_c1=[float(gn[0] / s), float(-(gn * c).sum() / s ** 2 * c[0] / (4 * s))], sum_back=float(back.sum()), dot_out=float(back @ out), shifted=norm(a + 5).tolist(), scaled=norm(3 * a).tolist())
rng = np.random.default_rng(0); worst = 0
for _ in range(1000):                                                     # the rule on random lists of many lengths, against PyTorch
    k = int(rng.integers(3, 40)); v, r = rng.normal(size=k) * 3 + 1, rng.normal(size=k); t = torch.tensor(v, requires_grad=True)
    torch.nn.functional.layer_norm(t, (k,), eps=0).backward(torch.tensor(r)); worst = max(worst, np.abs(t.grad.numpy() - norm_back(r, v)).max())
N['norm']['worst_of_1000'] = float(worst); assert worst < 1e-9
def rms_back(gr, v): r = np.sqrt((v ** 2).mean()); o = v / r; return (gr - o * (gr * o).mean()) / r
eq(rms_back(gn, a), nudge(lambda v: float(gn @ (v / np.sqrt((v ** 2).mean()))), a)); N['rms'] = dict(back=rms_back(gn, a).tolist(), rms=float(np.sqrt((a ** 2).mean())))
# 7 Jacobian-vector product: the temperature T, q = softmax(z / T), at T = 1
dz = -z; dq = J @ dz; eq(dq, nudge(lambda T: soft(z / T[0]), [1.])[:, 0]); hot = soft(z / 1.1)
N['jvp'] = dict(dz=dz.tolist(), dq=dq.tolist(), hot=hot.tolist(), change=(hot - q).tolist(), dL=float(-dq[2] / q[2]), predicted=(q + .1 * dq).tolist())
one = np.array([2., 0, 0]); N['jvp']['weight'] = dict(dz=one.tolist(), dq=(J @ one).tolist(), dL=float(-(J @ one)[2] / q[2])); eq(N['jvp']['weight']['dL'], (q[0]) * 2)
# the part's problem: x = (1, 2), the word that came is dog, one text; then a batch of two
xp, yp = np.array([1., 2]), np.array([0., 1, 0]); zp = W @ xp; qp = soft(zp); gp = qp - yp; Jp = np.diag(qp) - np.outer(qp, qp)
N['problem'] = dict(z=zp.tolist(), q=qp.tolist(), loss=float(-np.log(qp[1])), g=gp.tolist(), gW=np.outer(gp, xp).tolist(), gx=(W.T @ gp).tolist(), row=[0, float(-1 / qp[1]), 0], J=Jp.tolist(),
                    after=float(-np.log(soft((W - .1 * np.outer(gp, xp)) @ xp)[1])), sq=float((np.outer(gp, xp) ** 2).sum()))
Xb, Yb = np.array([[1., 2], [2, 1]]), np.array([[0., 1, 0], [0, 0, 1]]); Gb = soft(Xb @ W.T) - Yb; tb = lambda w, b=0: -np.log((soft(Xb @ w.T + b) * Yb).sum(1)).sum()
eq(Gb.T @ Xb, nudge(tb, W)); eq(Gb.sum(0), nudge(lambda b: tb(W, b), np.zeros(3)))
N['problem'].update(G=Gb.tolist(), batch_gW=(Gb.T @ Xb).tolist(), bias=Gb.sum(0).tolist())
json.dump(N, open(H + '/out/numbers.json', 'w'), indent=0)
if __name__ == '__main__':
    for k, v in N.items(): print(k, json.dumps(json.loads(json.dumps(v), parse_float=lambda t: round(float(t), 4))))
