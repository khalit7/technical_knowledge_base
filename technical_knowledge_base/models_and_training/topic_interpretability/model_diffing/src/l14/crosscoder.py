"""crosscoder.py (lesson 14): the crosscoder, in plain PyTorch, the code the lesson prints.

One dictionary of n latents reads BOTH models' vectors at the same token and rebuilds each model's vector with its own decoder:
  f      = ReLU(x_base @ E_base + x_other @ E_other + b_enc)                      shared codes, one per latent
  x_hat_m = f @ D_m + b_m        for m = base, other                              each model its own decoder rows d_m[j]
Sparsity, two kinds:
  L1        loss = 1/2 |x_b - x_hat_b|^2 + 1/2 |x_o - x_hat_o|^2 + mu * sum_j f_j (|d_b[j]| + |d_o[j]|)      (Lindsey et al. 2024)
  BatchTopK in a batch of B vectors, keep the B*k largest values of f_j (|d_b[j]| + |d_o[j]|) over the whole batch, zero the
            rest; loss = the two squared errors (no penalty) + 1/32 AuxK; at inference a latent fires when that value is above
            a threshold theta (the running mean of the smallest kept value)            (Bussmann et al. 2024; Minder et al. 2025)
Decoder rows are NOT renormalised: their lengths are what the diff reads. Start (Minder et al. 2025, appendix K): the decoder
is the encoder's transpose, the same start for both models, rows of length 0.05 (L1, as Minder et al.) or 0.1 (BatchTopK; Minder et al. use 1.0 and say the start length must be tuned: 1.0 began at 3 times the vectors' own squared length here).
Relative norm difference of latent j (Lindsey et al.; Minder et al. eq. 3):
  D(j) = 1/2 (1 + (|d_o[j]| - |d_b[j]|) / max(|d_o[j]|, |d_b[j]|))   1 = other-model only, 0 = base only, 0.5 = equal."""
import torch, torch.nn as nn, torch.nn.functional as F


class Crosscoder(nn.Module):
    def __init__(s, d, n, kind="btk", k=32, mu=0.0, init_norm=None, seed=0, aux_coef=1 / 32, k_aux=256, dead_after=2_500_000):
        super().__init__()
        s.d, s.n, s.kind, s.k, s.mu = d, n, kind, k, mu
        g = torch.Generator().manual_seed(seed)
        W = torch.randn(n, d, generator=g); W = W / W.norm(dim=1, keepdim=True) * (init_norm or (0.1 if kind == "btk" else 0.05))
        s.D = nn.Parameter(torch.stack([W, W.clone()], 1))          # [n, 2, d]: D[j, 0] = d_base[j], D[j, 1] = d_other[j]
        s.E = nn.Parameter(torch.stack([W.T.clone(), W.T.clone()]))  # [2, d, n]: E[0] reads the base vector, E[1] the other
        s.b_enc = nn.Parameter(torch.zeros(n)); s.b_dec = nn.Parameter(torch.zeros(2, d))
        s.register_buffer("theta", torch.tensor(-1.0)); s.register_buffer("since_fired", torch.zeros(n))
        s.aux_coef, s.k_aux, s.dead_after = aux_coef, k_aux, dead_after

    def norms(s):                                                 # [n, 2]: |d_base[j]|, |d_other[j]|
        return s.D.norm(dim=-1)

    def pre(s, x):                                                # x: [B, 2, d]
        return torch.einsum("bmd,mdn->bn", x, s.E) + s.b_enc

    def encode(s, x, train=False):
        f = F.relu(s.pre(x))
        if s.kind == "btk":
            v = f * s.norms().sum(1)                              # the value BatchTopK ranks: f_j (|d_b[j]| + |d_o[j]|)
            if train:
                kk = x.shape[0] * s.k
                top = v.flatten().topk(kk)
                keep = torch.zeros_like(v).flatten().scatter(0, top.indices, 1.0).view_as(v)
                with torch.no_grad():                             # threshold for inference: running mean of the smallest kept value
                    m = top.values[-1]
                    s.theta.copy_(m if s.theta < 0 else 0.99 * s.theta + 0.01 * m)
                f = f * keep
            else:
                f = f * (v > s.theta)
        return f

    def decode(s, f):                                             # [B, 2, d]
        return torch.einsum("bn,nmd->bmd", f, s.D) + s.b_dec

    def loss(s, x):
        pre = s.pre(x); f = s.encode(x, train=True); xh = s.decode(f)
        err = (x - xh).pow(2).sum(-1)                              # [B, 2]
        mse = 0.5 * err.sum(1).mean()
        tot = mse
        if s.kind == "l1":
            tot = tot + s.mu * (f * s.norms().sum(1)).sum(1).mean()
        with torch.no_grad():
            s.since_fired += x.shape[0]; s.since_fired[(f > 0).any(0)] = 0
        if s.kind == "btk" and s.aux_coef > 0:
            dead = s.since_fired >= s.dead_after; nd = int(dead.sum())
            if nd > 0:
                e = (x - xh).detach()
                pd = F.relu(pre[:, dead]); v, i = pd.topk(min(s.k_aux, nd), dim=-1)
                eh = torch.einsum("bn,nmd->bmd", torch.zeros_like(pd).scatter(-1, i, v), s.D[dead])
                tot = tot + s.aux_coef * 0.5 * (e - eh).pow(2).sum(-1).sum(1).mean()
        return tot, mse, f, xh

    def rel_norm(s):
        nb, no = s.norms().unbind(1)
        return 0.5 * (1 + (no - nb) / torch.maximum(nb, no).clamp_min(1e-12))
