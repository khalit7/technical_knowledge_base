"""tc.py (lesson 12): a per-layer transcoder in plain PyTorch, the code the lesson prints.

A transcoder stands in for one MLP layer: it reads the MLP's INPUT x (the LayerNorm output the MLP reads) and is trained to
produce the MLP's OUTPUT y, through a wide layer of latents of which only k are non-zero:
  pre = W_enc (x - b_pre) + b_enc            [n]
  f   = the k largest of ReLU(pre), the rest set to 0   (TopK, as lesson 10)
  y_hat = f @ W_dec + b_dec                  [d]; every row of W_dec (a latent's output direction) kept at length 1
  loss = |y - y_hat|^2 (+ AuxK: dead latents asked to rebuild y - y_hat, coefficient 1/32)
A sparse autoencoder (lesson 10) has the same shape but is trained to give back its own input (y = x); a transcoder's
target is the next thing the model computes from x, so each latent reads x and writes into y.
x and y are each divided by one fixed number (the caller's) so that their mean squared length is 1."""
import torch, torch.nn as nn, torch.nn.functional as F


class Transcoder(nn.Module):
    def __init__(s, d_in, d_out, n, k=32, aux_coef=1 / 32, k_aux=256, dead_after=2_500_000, seed=0):
        super().__init__()
        s.d_in, s.d_out, s.n, s.k = d_in, d_out, n, k
        s.aux_coef, s.k_aux, s.dead_after = aux_coef, k_aux, dead_after
        g = torch.Generator().manual_seed(seed)
        Wd = torch.randn(n, d_out, generator=g); Wd /= Wd.norm(dim=1, keepdim=True)
        s.W_dec = nn.Parameter(Wd)                                    # [n, d_out]: row i = latent i's output direction
        s.W_enc = nn.Parameter(torch.randn(n, d_in, generator=g) / d_in ** 0.5)   # [n, d_in]: row i = what latent i reads
        s.b_enc = nn.Parameter(torch.zeros(n))
        s.b_pre = nn.Parameter(torch.zeros(d_in))                     # set to the mean input by the caller
        s.b_dec = nn.Parameter(torch.zeros(d_out))                    # set to the mean output by the caller
        s.register_buffer("since_fired", torch.zeros(n))

    def pre(s, x):
        return (x - s.b_pre) @ s.W_enc.T + s.b_enc

    def topk(s, pre):
        v, i = F.relu(pre).topk(s.k, dim=-1)
        return torch.zeros_like(pre).scatter(-1, i, v)

    def encode(s, x):
        return s.topk(s.pre(x))

    def decode(s, f):
        return f @ s.W_dec + s.b_dec

    def forward(s, x):
        return s.decode(s.encode(x))

    def loss(s, x, y):
        pre = s.pre(x); f = s.topk(pre); y_hat = s.decode(f)
        mse = (y_hat - y).pow(2).sum(-1).mean(); total = mse
        with torch.no_grad():
            s.since_fired += x.shape[0]; s.since_fired[(f > 0).any(0)] = 0
        aux = torch.zeros((), device=x.device)
        dead = s.since_fired >= s.dead_after; nd = int(dead.sum())
        if s.aux_coef > 0 and nd > 0:
            e = (y - y_hat).detach()
            v, i = F.relu(pre[:, dead]).topk(min(s.k_aux, nd), dim=-1)
            e_hat = torch.zeros(x.shape[0], nd, device=x.device).scatter(-1, i, v) @ s.W_dec[dead]
            aux = (e_hat - e).pow(2).sum(-1).mean(); total = total + s.aux_coef * aux
        return total, mse, f, y_hat, aux

    @torch.no_grad()
    def renorm(s):
        s.W_dec /= s.W_dec.norm(dim=1, keepdim=True)
