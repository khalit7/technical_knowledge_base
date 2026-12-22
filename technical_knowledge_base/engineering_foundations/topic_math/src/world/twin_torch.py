"""The PyTorch twin: the same models with torch's own softmax, cross-entropy and autograd. No gradient formula is written here.
numbers() returns the canonical numbers a model library can produce by itself; check_world.py compares them with numbers.json.
grown_loss and grown_grads are the twin of the grown model."""
import numpy as np, torch
import torch.nn.functional as F
import model as M
t = lambda a: torch.tensor(np.asarray(a), dtype=torch.float64)


def forward(X, Ws):
    for k, W in enumerate(Ws):
        X = X @ W.T
        if k < len(Ws) - 1:
            X = torch.relu(X)
    return X


def grads(X, Ws, target):
    X = t(X).reshape(-1, 2).requires_grad_(); Ws = [t(W).requires_grad_() for W in Ws]
    loss = F.cross_entropy(forward(X, Ws), target)
    return loss, torch.autograd.grad(loss, Ws + [X])


def numbers():
    N = {}; y = torch.tensor([M.y]); y8 = torch.tensor(M.y8)
    z = (t(M.W) @ t(M.x)).requires_grad_(); q = torch.softmax(z, 0)
    N['three.z'], N['three.q'] = z, q
    N['three.loss'] = F.cross_entropy(z[None], y); N['three.grad_z'] = torch.autograd.grad(F.cross_entropy(z[None], y), z)[0]
    N['three.log_sum_exp'] = torch.logsumexp(z, 0); N['three.exp_z'] = z.exp()
    _, (gW, gx) = grads(M.x, [M.W], y); N['three.grad_W'], N['three.grad_x'] = gW, gx[0]
    for s, k in ((.1, '0_1'), (.3, '0_3'), (1., '1')):
        W = torch.nn.Parameter(t(M.W)); opt = torch.optim.SGD([W], lr=s); F.cross_entropy((W @ t(M.x))[None], y).backward(); opt.step()
        N[f'three.step_{k}.W'] = W; N[f'three.step_{k}.q'] = torch.softmax(W @ t(M.x), 0); N[f'three.step_{k}.loss'] = F.cross_entropy((W @ t(M.x))[None], y)
    N['three.hessian_z'] = torch.autograd.functional.hessian(lambda v: F.cross_entropy(v[None], y), z.detach())
    fl = lambda X, yy: (lambda w: F.cross_entropy(t(X).reshape(-1, 2) @ w.reshape(3, 2).T, yy))
    H = torch.autograd.functional.hessian(fl(M.x, y), t(M.W).reshape(-1)); N['three.curvature_max'] = torch.linalg.eigvalsh(H)[-1]
    N['vectors.cosine_x_rows'] = F.cosine_similarity(t(M.W), t(M.x)[None]); N['vectors.length_rows'] = t(M.W).norm(dim=1)
    N['matrices.scores_both'] = t(M.CONTEXTS) @ t(M.W).T; N['matrices.X_inverse'] = torch.linalg.inv(t(M.CONTEXTS)); N['matrices.X_det'] = torch.linalg.det(t(M.CONTEXTS))
    N['rank.want_sat_only_x'] = torch.linalg.lstsq(t(M.W), t([0, 0, 1])[:, None]).solution[:, 0]
    U, S, Vh = torch.linalg.svd(t(M.W), full_matrices=False); N['svd.singular_values'] = S; N['svd.rank_one'] = S[0] * torch.outer(U[:, 0], Vh[0])
    l, (g1, g2, gx) = grads(M.x, [M.W1, M.W2], y); N['two.loss'], N['two.grad_W1'], N['two.grad_W2'], N['two.grad_x'] = l, g1, g2, gx[0]
    h = torch.relu(t(M.W1) @ t(M.x)).requires_grad_(); N['two.h'] = h; N['two.grad_h'] = torch.autograd.grad(F.cross_entropy((t(M.W2) @ h)[None], y), h)[0]
    N['two.step_0_1.loss'] = F.cross_entropy(forward(t(M.x)[None], [t(M.W1) - .1 * g1, t(M.W2) - .1 * g2]), y)
    N['eight.losses'] = F.cross_entropy(t(M.X8) @ t(M.W).T, y8, reduction='none')
    l, (g, _) = grads(M.X8, [M.W], y8); N['eight.loss'], N['eight.gradient'] = l, g
    best = torch.linalg.solve(t(M.CONTEXTS), torch.log(t(M.P_NEXT))).T; best = best - best.mean(0)
    for k, W in (('start', t(M.W)), ('best', best)):
        N['eight.curvature_' + k] = torch.linalg.eigvalsh(torch.autograd.functional.hessian(fl(M.X8, y8), W.reshape(-1))).flip(0)[:4]
    N['eight.loss_floor'] = fl(M.X8, y8)(best.reshape(-1))
    for s, k in ((.5, 'half'), (2., '2'), (2.5, '2_5')):
        W = torch.nn.Parameter(t(M.W)); opt = torch.optim.SGD([W], lr=s); out = []
        for _ in range(31):
            opt.zero_grad(); loss = fl(M.X8, y8)(W.reshape(-1)); out.append(loss.item()); loss.backward(); opt.step()
        N['eight.descent_step_' + k] = t(out)
    p, pt = t(M.P_NEXT[0]), torch.distributions.Categorical; dp, dq = pt(probs=p), pt(logits=z.detach())
    N['truth.entropy'], N['truth.entropy_q'] = dp.entropy(), dq.entropy(); N['truth.kl_p_q'] = torch.distributions.kl_divergence(dp, dq); N['truth.kl_q_p'] = torch.distributions.kl_divergence(dq, dp)
    N['truth.cross_entropy'] = F.cross_entropy(z[None], p[None])
    nd = torch.distributions.Normal; g = M.SG
    N['small_gaussian.log_evidence'] = nd(t(0.), t(1.25).sqrt()).log_prob(t(g['x'])); N['small_gaussian.gap'] = torch.distributions.kl_divergence(nd(t(.5), t(.5)), nd(t(1.2), t(.2).sqrt()))
    N['float.big_scores_q'] = torch.softmax(t([1000, 999, 0]), 0)
    return {k: v.detach().numpy() for k, v in N.items()}


def _grown(P, C, y):
    Q = {k: t(P[k]).requires_grad_() for k in ('E', 'W1', 'W2')}; C = torch.tensor(np.asarray(C)).long()
    return Q, forward(Q['E'][C].reshape(len(C), -1), [Q['W1'], Q['W2']]), torch.tensor(np.asarray(y)).long()


def grown_loss(P, C, y):
    _, Z, y = _grown(P, C, y); return F.cross_entropy(Z, y, reduction='none').detach().numpy()


def grown_grads(P, C, y):
    Q, Z, y = _grown(P, C, y); return {k: g.numpy() for k, g in zip(Q, torch.autograd.grad(F.cross_entropy(Z, y), list(Q.values())))}
