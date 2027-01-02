"""fourier.py: the Fourier tools of lesson 9 (reverse engineering the modular-addition model).
Used by every script in this folder. Reads the world's modular-addition model (src/world/modadd.py, read only).
P = 113. A "frequency k" (1..56) is the wave pair cos(w a), sin(w a) with w = 2 pi k / 113."""
import math, os, sys, torch
import torch.nn.functional as F_
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'src', 'world'))
import modadd                                   # the world's model: modadd.load(seed, step, name=run)
P = 113
A, B = torch.meshgrid(torch.arange(P), torch.arange(P), indexing='ij')   # every pair (a, b)
LAB = ((A + B) % P).reshape(-1)                                           # the right answer c = (a + b) mod 113
_toks, _lab, TR, TE = modadd.data('cpu')                                  # the world's fixed split: 3,830 train, 8,939 test

def basis():
    """113 x 113 orthonormal Fourier basis over 0..112: row 0 constant, rows 2k-1, 2k = cos, sin of frequency k."""
    x = torch.arange(P, dtype=torch.float64); rows = [torch.ones(P, dtype=torch.float64)]
    for k in range(1, P // 2 + 1):
        rows += [torch.cos(2 * math.pi * k * x / P), torch.sin(2 * math.pi * k * x / P)]
    Fb = torch.stack(rows); return Fb / Fb.norm(dim=1, keepdim=True)
FB = basis()

def freq_norms(W):
    """W [113, d]: rows indexed by a number 0..112. Returns the norm of W's component at each frequency k = 1..56."""
    c = FB @ W.double()
    return torch.stack([(c[2 * k - 1].norm() ** 2 + c[2 * k].norm() ** 2).sqrt() for k in range(1, 57)])

@torch.no_grad()
def logits(m):
    """the model's logits at '=' for all 12,769 pairs, float64, [12769, 113] (row a*113 + b)."""
    toks = torch.stack([A.reshape(-1), B.reshape(-1), torch.full((P * P,), P)], 1)
    return m(toks)[:, -1].double()

def sum_dirs(k):
    """the two directions cos(w(a+b)) and sin(w(a+b)) over the 12,769 pairs, unit length."""
    w = 2 * math.pi * k / P; s = (A + B).reshape(-1).double()
    u, v = torch.cos(w * s), torch.sin(w * s)
    return u / u.norm(), v / v.norm()

def part(L, ks):
    """the part of the logits L [12769, 113] that is a wave in (a + b) at the frequencies ks."""
    out = torch.zeros_like(L)
    for k in ks:
        for d in sum_dirs(k): out += d[:, None] * (d @ L)[None, :]
    return out

def loss(L, idx):
    """cross-entropy (natural log) of logits L on the pairs idx."""
    return F_.cross_entropy(L[idx], LAB[idx]).item()

def restricted(L, ks):   # keep only the constant (the average logit of each answer) and the waves in (a+b) at ks
    return L.mean(0, keepdim=True) + part(L - L.mean(0, keepdim=True), ks)

def excluded(L, ks):     # remove the waves in (a+b) at ks, keep everything else
    return L - part(L, ks)
