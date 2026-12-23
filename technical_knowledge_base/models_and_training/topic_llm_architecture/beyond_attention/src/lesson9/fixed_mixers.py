"""fixed_mixers.py: layers that read the past through a memory of fixed size, in place of attention in the course's tiny_gpt.

One class, three kinds, all with attention's own four tables (queries, keys, values, output: 4 x D x D numbers):
  linear  linear attention (Katharopoulos et al. 2020, arXiv 2006.16236): softmax's exp(q . k) replaced by phi(q) . phi(k),
          phi(x) = elu(x) + 1 (positive), which turns the weighted average into a running sum:
              S_t = S_{t-1} + phi(k_t) v_t^T      z_t = z_{t-1} + phi(k_t)      out_t = phi(q_t)^T S_t / phi(q_t)^T z_t
  decay   the same with a fixed forget factor per head, gamma_h = 1 - 2^(-5-h) (RetNet's values, arXiv 2307.08621):
              S_t = gamma S_{t-1} + phi(k_t) v_t^T,  z_t = gamma z_{t-1} + phi(k_t)
  gate    the factor chosen by each token, a_t = exp(-softplus(w_h . x_t + b_h)) (a forget gate as in GLA, arXiv 2312.06635,
          and Mamba's selection, arXiv 2312.00752); adds H x (D + 1) numbers per layer. b starts at the decay kind's gamma.
Two ways to compute the same numbers:
  parallel (training): out = (A @ V) / A.sum(-1), A[i, j] = phi(q_i) . phi(k_j) * prod_{j < s <= i} a_s for j <= i, else 0
  recurrent (generating): the loop above, one token at a time, keeping only S (d_h x d_h per head) and z (d_h per head).
Computed in float32 (outside autocast) so the two forms can be compared to rounding.
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F

EPS = 1e-6


def phi(x):
    return F.elu(x) + 1.0


class FixedState(nn.Module):
    def __init__(self, cfg, kind):
        super().__init__()
        assert kind in ("linear", "decay", "gate")
        D, H = cfg.d_model, cfg.n_head
        self.kind, self.H, self.hd = kind, H, D // H
        self.q, self.k, self.v, self.o = (nn.Linear(D, D, bias=False) for _ in range(4))
        for m in (self.q, self.k, self.v):
            nn.init.normal_(m.weight, 0.0, cfg.init_std)
        nn.init.normal_(self.o.weight, 0.0, cfg.init_std / math.sqrt(2 * cfg.n_layer))   # GPT-2's residual scaling, as tiny_gpt
        gamma = 1.0 - 2.0 ** (-5.0 - torch.arange(H, dtype=torch.float32))
        self.register_buffer("log_gamma", torch.log(gamma), persistent=False)
        if kind == "gate":
            self.g = nn.Linear(D, H, bias=True)
            nn.init.normal_(self.g.weight, 0.0, cfg.init_std)
            with torch.no_grad():
                self.g.bias.copy_(torch.log(torch.expm1(-torch.log(gamma))))           # softplus(b) = -log gamma: starts as "decay"

    def log_a(self, x):                                                                   # (B, T, H): log of the forget factor
        B, T, _ = x.shape
        if self.kind == "linear":
            return x.new_zeros(B, T, self.H)
        if self.kind == "decay":
            return self.log_gamma.expand(B, T, self.H)
        return -F.softplus(self.g(x))

    def forward(self, x, pos=None, cache=None, record=False):
        B, T, D = x.shape
        H, hd = self.H, self.hd
        with torch.autocast("cuda", enabled=False):
            x = x.float()
            q = phi(self.q(x)).view(B, T, H, hd).transpose(1, 2)                         # (B, H, T, hd)
            k = phi(self.k(x)).view(B, T, H, hd).transpose(1, 2)
            v = self.v(x).view(B, T, H, hd).transpose(1, 2)
            la = self.log_a(x).float().transpose(1, 2)                                     # (B, H, T)
            if cache is None:                                                              # parallel form
                cs = la.cumsum(-1)
                seg = cs[..., :, None] - cs[..., None, :]                                  # sum of log a over j < s <= i
                low = torch.ones(T, T, dtype=torch.bool, device=x.device).tril()
                Lm = torch.exp(seg.masked_fill(~low, float("-inf")))
                A = (q @ k.transpose(-2, -1)) * Lm
                y = (A @ v) / (A.sum(-1, keepdim=True) + EPS)
            else:                                                                          # recurrent form
                S = cache.get("S", x.new_zeros(B, H, hd, hd)); z = cache.get("z", x.new_zeros(B, H, hd))
                ys = []
                for t in range(T):
                    a = torch.exp(la[:, :, t])[..., None]                                  # (B, H, 1)
                    S = a[..., None] * S + k[:, :, t, :, None] * v[:, :, t, None, :]
                    z = a * z + k[:, :, t]
                    num = (q[:, :, t, None, :] @ S).squeeze(-2)
                    den = (q[:, :, t] * z).sum(-1, keepdim=True)
                    ys.append(num / (den + EPS))
                cache["S"], cache["z"] = S, z
                y = torch.stack(ys, 2)
            y = y.transpose(1, 2).reshape(B, T, D)
            return self.o(y), None

    def state_numbers(self):
        return self.H * (self.hd * self.hd + self.hd)
