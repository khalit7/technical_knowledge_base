"""final.py: lesson 9's checks of the explanation on each run's last checkpoint (step 40,000), plus the untrained control
(step 0) and the worked example. Writes out/final.json. CPU, about a minute at 4 threads.
Per run: test and train loss and accuracy; restricted loss (test) and excluded loss (train) at the run's key frequencies;
the control: restricted loss with as many frequencies drawn at random from the non-key ones (20 draws);
the MLP's output kept only along the 2K directions W_L reads at the key frequencies, or only outside them;
the logits fitted by a sum of cosines sum_k alpha_k cos(w_k (a + b - c)) (share of variance explained);
the share of neurons whose activation a degree-2 wave polynomial of one key frequency explains to 85% or more."""
import json, math, os, random, torch
from fourier import *
torch.set_num_threads(4)
KS = json.load(open(os.path.join(HERE, 'out', 'key_sets.json')))
RUNS = ['seed0', 'seed1', 'seed2', 'seed3', 'seed4', 'seed0_frac50', 'seed0_wd0']
TOKS = torch.stack([A.reshape(-1), B.reshape(-1), torch.full((P * P,), P)], 1)
acc = lambda X, idx: (X[idx].argmax(-1) == LAB[idx]).double().mean().item()

def cos_fit(L, K):
    """fit the logits (each pair's row centred over the 113 answers) by sum_k alpha_k cos(w_k (a + b - c)); OLS."""
    Lc = L - L.mean(1, keepdim=True); c = torch.arange(P, dtype=torch.float64); s = (A + B).reshape(-1).double()
    X = torch.stack([torch.cos(2 * math.pi * k * (s[:, None] - c[None, :]) / P).reshape(-1) for k in K], 1)
    y = Lc.reshape(-1); al = torch.linalg.lstsq(X, y[:, None]).solution.flatten()
    fve = 1 - ((y - X @ al) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return [round(x, 3) for x in al.tolist()], round(fve.item(), 4)

@torch.no_grad()
def mlp_proj(m, K, keep):
    """replace the MLP neurons' activations by their part along (keep=True) or orthogonal to (keep=False)
    the 2K directions u_k = W_L cos_k, v_k = W_L sin_k that the unembedding reads at the key frequencies."""
    WL = (m.blocks[0].mlp.W_out @ m.W_U).double()
    D = torch.stack([WL @ FB[2 * k - 1] for k in K] + [WL @ FB[2 * k] for k in K], 1)   # [512, 2K]
    Q, _ = torch.linalg.qr(D); Q = Q.float()
    def hook(act, hook):
        pr = act @ Q @ Q.T
        return pr if keep else act - pr
    return m.run_with_hooks(TOKS, fwd_hooks=[('blocks.0.mlp.hook_post', hook)])[:, -1].double()

@torch.no_grad()
def neuron_fve(m, K):
    """for each of the 512 neurons (at '='): the best share of variance explained by the 9 terms
    1, cos wa, sin wa, cos wb, sin wb and the 4 products, for one key frequency w."""
    _, cache = m.run_with_cache(TOKS); act = cache['blocks.0.mlp.hook_post'][:, -1].double()   # [12769, 512]
    a, b = A.reshape(-1).double(), B.reshape(-1).double(); best = torch.zeros(act.shape[1], dtype=torch.float64)
    for k in K:
        w = 2 * math.pi * k / P; ca, sa, cb, sb = torch.cos(w * a), torch.sin(w * a), torch.cos(w * b), torch.sin(w * b)
        X = torch.stack([torch.ones_like(a), ca, sa, cb, sb, ca * cb, ca * sb, sa * cb, sa * sb], 1)
        sol = torch.linalg.lstsq(X, act).solution; res = act - X @ sol
        var = ((act - act.mean(0)) ** 2).sum(0)
        fve = torch.where(var > 1e-12, 1 - (res ** 2).sum(0) / var, torch.zeros_like(var)); best = torch.maximum(best, fve)
    alive = ((act - act.mean(0)) ** 2).sum(0) > 1e-12
    return round((best[alive] >= 0.85).double().mean().item(), 4), int(alive.sum())

@torch.no_grad()
def wl_only(m, L):
    """how much of the logits (each pair's row centred) the neuron-to-logit path alone gives: W_L times the neuron
    activations at '=', without the stream that skips the feed-forward layer; share of variance explained."""
    _, cache = m.run_with_cache(TOKS); act = cache['blocks.0.mlp.hook_post'][:, -1].double()
    Lw = act @ (m.blocks[0].mlp.W_out @ m.W_U).double(); Lw = Lw - Lw.mean(1, keepdim=True); Lc = L - L.mean(1, keepdim=True)
    return round((1 - ((Lc - Lw) ** 2).sum() / ((Lc - Lc.mean()) ** 2).sum()).item(), 4)

def pizza_share(L):
    """Clock or Pizza (Zhong et al.): the share of the variance of the right answer's logit (each pair's row centred)
    explained by a - b, and the lowest and highest average right-answer logit over the 113 values of a - b.
    Clock predicts no dependence on a - b; Pizza a factor |cos(w(a - b)/2)| that goes near 0 for some a - b."""
    Lc = L - L.mean(1, keepdim=True); y = Lc[torch.arange(P * P), LAB]; d = ((A - B) % P).reshape(-1)
    g = torch.zeros(P, dtype=torch.float64).index_add_(0, d, y) / torch.bincount(d, minlength=P).double()
    return dict(share=round((((g[d] - y.mean()) ** 2).sum() / ((y - y.mean()) ** 2).sum()).item(), 4),
                mean=round(y.mean().item(), 2), group_min=round(g.min().item(), 2), group_max=round(g.max().item(), 2))

out = {}
for run in RUNS:
    K = KS[run]['key']; m = modadd.load(0, 40000, name=run); L = logits(m); r = dict(key=K)
    r.update(train_loss=loss(L, TR), test_loss=loss(L, TE), train_acc=acc(L, TR), test_acc=acc(L, TE))
    if K:
        Lr, Le = restricted(L, K), excluded(L, K)
        r.update(restricted_loss=loss(Lr, TE), restricted_acc=acc(Lr, TE), excluded_loss=loss(Le, TR), excluded_acc=acc(Le, TR))
        rng = random.Random(598); ctl = []
        for _ in range(20):
            R = rng.sample([k for k in range(1, 57) if k not in K], len(K)); Lx = restricted(L, R); ctl.append([loss(Lx, TE), acc(Lx, TE)])
        r['random_restricted'] = ctl
        Lk, Ln = mlp_proj(m, K, True), mlp_proj(m, K, False)
        r.update(mlp_keep_loss=loss(Lk, TE), mlp_keep_acc=acc(Lk, TE), mlp_null_loss=loss(Ln, TE), mlp_null_acc=acc(Ln, TE))
        r['alpha'], r['cos_fve'] = cos_fit(L, K)
        r['neuron_share_85'], r['neurons_alive'] = neuron_fve(m, K)
        r['pizza_share'] = pizza_share(L)
        r['wl_fve'] = wl_only(m, L)
    out[run] = r; print(run, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != 'random_restricted'}, flush=True)

# the untrained control (step 0 of each seed): logits fitted by the same sum of cosines, at the trained key frequencies
out['untrained'] = {}
for s in range(5):
    run = f'seed{s}'; m = modadd.load(0, 0, name=run); L = logits(m); K = KS[run]['key']
    out['untrained'][run] = dict(test_loss=loss(L, TE), test_acc=acc(L, TE), cos_fve=cos_fit(L, K)[1], restricted_loss=loss(restricted(L, K), TE))
print('untrained', out['untrained'])

# the worked example: seed 0, the pair (90, 40), a test pair; answer (90 + 40) mod 113 = 17
a0, b0 = 90, 40; idx = a0 * P + b0; assert idx in set(TE.tolist())
m = modadd.load(0, 40000, name='seed0'); L = logits(m); K = KS['seed0']['key']; al, _ = cos_fit(L, K)
c = torch.arange(P, dtype=torch.float64)
waves = {k: torch.cos(2 * math.pi * k * (a0 + b0 - c) / P).tolist() for k in K}
fit = sum(al[i] * torch.cos(2 * math.pi * k * (a0 + b0 - c) / P) for i, k in enumerate(K))
row = L[idx] - L[idx].mean()
out['example'] = dict(a=a0, b=b0, answer=(a0 + b0) % P, key=K, alpha=al, logits=[round(x, 3) for x in row.tolist()],
                      fit=[round(x, 3) for x in fit.tolist()], waves={k: [round(x, 4) for x in v] for k, v in waves.items()},
                      top2=[int(i) for i in torch.argsort(-row)[:2]], margin=round((row.sort(descending=True).values[0] - row.sort(descending=True).values[1]).item(), 3),
                      prob=round(torch.softmax(L[idx], 0)[(a0 + b0) % P].item(), 6))
print('example', {k: v for k, v in out['example'].items() if k in ('top2', 'margin', 'prob', 'alpha')})
json.dump(out, open(os.path.join(HERE, 'out', 'final.json'), 'w'))
