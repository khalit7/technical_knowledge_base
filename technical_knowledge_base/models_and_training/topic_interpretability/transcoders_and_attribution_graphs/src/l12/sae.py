"""sae.py (lesson 12: lesson 10's autoencoder, copied unchanged on 2027-01-02, needed by known_l10.py): a sparse autoencoder in plain PyTorch.

Two kinds, one class:
  L1    f = ReLU(W_enc (x - b_dec) + b_enc);            loss = |x - x_hat|^2 + lam * sum_i f_i
  TopK  f = the k largest of ReLU(W_enc (x - b_dec) + b_enc), the rest set to 0;  loss = |x - x_hat|^2 (+ AuxK, below)
  both: x_hat = W_dec^T f + b_dec, every latent's decoder direction (a row of W_dec here) kept at length 1.
AuxK (Gao et al. 2024, section 2.4): a latent is dead if it has not fired in the last `dead_after` training vectors; the
  k_aux largest pre-activations among dead latents try to rebuild what the live ones missed, e = x - x_hat (held fixed);
  loss += aux_coef * |e - W_dec_dead^T f_dead|^2. Dead latents then get gradient and can come back.
Starting point (Gao et al. 2024, section 2.3): decoder directions random, length 1; encoder = decoder's transpose; b_dec = the
  mean input (set by the caller); b_enc = 0.
Inputs are scaled by one fixed number (the caller's) so that a vector's mean squared length is 1; lam is for that scale."""
import torch, torch.nn as nn, torch.nn.functional as F


class SAE(nn.Module):
    def __init__(s, d, n, kind="topk", k=32, lam=0.0, aux_coef=0.0, k_aux=None, dead_after=10_000_000, seed=0, tied_init=True):
        super().__init__()
        s.d, s.n, s.kind, s.k, s.lam = d, n, kind, k, lam
        s.aux_coef, s.k_aux, s.dead_after = aux_coef, (k_aux or d // 2), dead_after
        g = torch.Generator().manual_seed(seed)
        Wd = torch.randn(n, d, generator=g); Wd /= Wd.norm(dim=1, keepdim=True)
        s.W_dec = nn.Parameter(Wd)                 # [n, d]: row i = latent i's direction
        We = Wd.clone() if tied_init else torch.randn(n, d, generator=g) / d ** 0.5
        s.W_enc = nn.Parameter(We)                 # [n, d]: starts as the decoder's transpose (tied_init=False: independent random rows)
        s.b_enc = nn.Parameter(torch.zeros(n))
        s.b_dec = nn.Parameter(torch.zeros(d))
        s.register_buffer("since_fired", torch.zeros(n))   # training vectors since each latent last fired

    def pre(s, x):
        return (x - s.b_dec) @ s.W_enc.T + s.b_enc

    def encode(s, x):
        f = F.relu(s.pre(x))
        if s.kind == "topk":
            v, i = f.topk(s.k, dim=-1)
            f = torch.zeros_like(f).scatter(-1, i, v)
        return f

    def decode(s, f):
        return f @ s.W_dec + s.b_dec

    def loss(s, x):
        pre = s.pre(x)
        f = F.relu(pre)
        if s.kind == "topk":
            v, i = f.topk(s.k, dim=-1)
            f = torch.zeros_like(f).scatter(-1, i, v)
        x_hat = s.decode(f)
        mse = (x_hat - x).pow(2).sum(-1).mean()
        total = mse + (s.lam * f.sum(-1).mean() if s.kind == "l1" else 0.0)
        with torch.no_grad():
            fired = (f > 0).any(0)
            s.since_fired += x.shape[0]
            s.since_fired[fired] = 0
        aux = torch.zeros((), device=x.device)
        if s.aux_coef > 0:
            dead = s.since_fired >= s.dead_after
            nd = int(dead.sum())
            if nd > 0:
                e = (x - x_hat).detach()                                   # what the live latents missed
                pd = F.relu(pre[:, dead])
                v, i = pd.topk(min(s.k_aux, nd), dim=-1)
                e_hat = torch.zeros_like(pd).scatter(-1, i, v) @ s.W_dec[dead]
                aux = (e_hat - e).pow(2).sum(-1).mean()
                total = total + s.aux_coef * aux
        return total, mse, f, x_hat, aux

    @torch.no_grad()
    def renorm(s):
        s.W_dec /= s.W_dec.norm(dim=1, keepdim=True)
