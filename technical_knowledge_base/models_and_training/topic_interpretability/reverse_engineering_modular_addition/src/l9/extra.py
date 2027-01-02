"""extra.py: checks added after the first review of lesson 9 (writes out/extra.json). CPU, about a minute.
- cos_fit_wd0: the four-cosine fit (seed 0's keys) on the run without weight decay, a trained control.
- restricted_trainfit: restricted logits whose wave amplitudes are fitted by least squares on the TRAINING pairs only,
  then scored on the held-out pairs (answers the worry that the projection uses the held-out logits).
- col17: seed 0, the logit column of answer c = 17 over all 12,769 pairs: share of its (centred) variance in the 8 key directions;
  and over all 113 columns.
- orth: the largest |dot product| between any two of the 2 x 56 unit wave directions over the pairs (0 = at right angles).
- attn: attention from '=' to a, b and '=' itself, per head, averaged over all pairs (seed 0; range over seeds).
- flat: the share of the embedding's squared size (sum of squares of all entries) in the flat row, seed 0.
- tie: the unweighted sum of four cosines for "90 40 =", the best and second-best c other than 17.
- curves: exact numbers the page quotes from out/curves_*.json (excluded-loss dip of seed 0, weights at step 200, ...)."""
import json, math, os, torch
from fourier import *
torch.set_num_threads(4)
KS = json.load(open(os.path.join(HERE, 'out', 'key_sets.json'))); out = {}
TOKS = torch.stack([A.reshape(-1), B.reshape(-1), torch.full((P * P,), P)], 1)
key = lambda r: KS[r]['key']
def cos_fit(L, K):
    Lc = L - L.mean(1, keepdim=True); c = torch.arange(P, dtype=torch.float64); s = (A + B).reshape(-1).double()
    X = torch.stack([torch.cos(2 * math.pi * k * (s[:, None] - c[None, :]) / P).reshape(-1) for k in K], 1)
    y = Lc.reshape(-1); al = torch.linalg.lstsq(X, y[:, None]).solution.flatten()
    return round((1 - ((y - X @ al) ** 2).sum() / ((y - y.mean()) ** 2).sum()).item(), 4)
out['cos_fit_wd0'] = cos_fit(logits(modadd.load(0, 40000, name='seed0_wd0')), key('seed0'))
acc = lambda X, idx: (X[idx].argmax(-1) == LAB[idx]).double().mean().item()
out['restricted_trainfit'] = {}
for s in range(5):
    r = f'seed{s}'; L = logits(modadd.load(0, 40000, name=r)); sm = (A + B).reshape(-1).double()
    X = torch.stack([torch.ones_like(sm)] + [f(2 * math.pi * k * sm / P) for k in key(r) for f in (torch.cos, torch.sin)], 1)
    coef = torch.linalg.lstsq(X[TR], L[TR]).solution; R = X @ coef
    out['restricted_trainfit'][r] = dict(loss=loss(R, TE), acc=acc(R, TE))
    if s == 0:
        Lc = L - L.mean(0, keepdim=True); pc = part(Lc, key(r))
        out['col17'] = round(((pc[:, 17] ** 2).sum() / (Lc[:, 17] ** 2).sum()).item(), 4)
        out['cols_all'] = round(((pc ** 2).sum() / (Lc ** 2).sum()).item(), 4)
D = torch.stack([d for k in range(1, 57) for d in sum_dirs(k)], 1); G = D.T @ D
out['orth'] = float(f'{(G - torch.eye(G.shape[0], dtype=G.dtype)).abs().max().item():.1e}')
out['attn'] = {}
for s in range(5):
    m = modadd.load(0, 40000, name=f'seed{s}')
    with torch.no_grad(): _, cache = m.run_with_cache(TOKS)
    pat = cache['blocks.0.attn.hook_pattern'][:, :, 2, :].double()           # [pairs, head, key position]: from '='
    out['attn'][f'seed{s}'] = [[round(x, 3) for x in pat[:, h].mean(0).tolist()] for h in range(pat.shape[1])]
    # how unevenly a head splits between a and b, pair by pair: mean |w_a - w_b| / (w_a + w_b)
    out['attn'][f'seed{s}_uneven'] = [round(((pat[:, h, 0] - pat[:, h, 1]).abs() / (pat[:, h, 0] + pat[:, h, 1])).mean().item(), 3) for h in range(pat.shape[1])]
E = modadd.load(0, 40000, name='seed0').W_E[:P].detach().double(); c0 = FB @ E
out['flat'] = round((c0[0].norm() ** 2 / (c0 ** 2).sum()).item(), 4)
out['we_rows'] = modadd.load(0, 40000, name='seed0').W_E.shape[0]
a_, b_ = 90, 40; cc = torch.arange(P, dtype=torch.float64)
S = sum(torch.cos(2 * math.pi * k * (a_ + b_ - cc) / P) for k in key('seed0')); o = torch.argsort(-S)
out['tie'] = [(int(i), round(S[i].item(), 4)) for i in o[:4]]
cv = {r: json.load(open(os.path.join(HERE, 'out', f'curves_{r}.json'))) for r in [f'seed{s}' for s in range(5)]}
print(cv['seed0'].get('cols'))
json.dump(out, open(os.path.join(HERE, 'out', 'extra.json'), 'w'), indent=1)
print(json.dumps(out)[:3000])
