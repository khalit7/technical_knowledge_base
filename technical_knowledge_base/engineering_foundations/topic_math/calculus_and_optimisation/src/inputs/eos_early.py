# The largest curvature by Lanczos (settled to 4 digits) at chosen updates of eos.py's runs. The estimates in eos_out.json use 20 products
# every 25 updates and lag a little when the sharpness changes fast (5.42 instead of 5.64 at update 25 of step 0.3).
# Also: why does the loss of step 0.3 first rise at update 224, although its sharpness starts above 2 / 0.3 = 6.67? The part of the gradient along
# the steepest direction dies out while the sharpness is below the limit and has to grow again from almost nothing; a push along that direction brings the first rise forward.
# usage: uv run --no-project --with torch --with scikit-learn python eos_early.py   (some minutes on a CPU; writes eos_early.json)
import json, numpy as np, torch, eos
from scipy.sparse.linalg import LinearOperator, eigsh
sizes = [p.numel() for p in eos.make(0)]; N = sum(sizes); flat = lambda ts: torch.cat([t.reshape(-1) for t in ts]); out = {}

def first_rise(push):   # step 0.3, with a push along the steepest direction at update 110
    ps = eos.make(0); before = 9.
    for t in range(240):
        if t == 110 and push:
            _, u = eos.sharpness(ps, iters=400)
            with torch.no_grad():
                for p, a in zip(ps, u): p += push * a
        L = eos.loss_fn(ps)
        if t != 110 and L.item() > before: return t
        before = L.item(); gs = torch.autograd.grad(L, ps)
        with torch.no_grad():
            for p, g in zip(ps, gs): p -= .3 * g


def run(eta, at):
    ps = eos.make(0); v = None; rec = {}
    for t in range(max(at) + 1):
        L = eos.loss_fn(ps); gs = torch.autograd.grad(L, ps, create_graph=t in at)
        if t in at:
            def Hv(x):
                parts = [a.view_as(p) for a, p in zip(torch.split(torch.tensor(np.asarray(x).ravel()), sizes), ps)]
                return flat(torch.autograd.grad(gs, ps, grad_outputs=parts, retain_graph=True)).numpy()
            lam, vec = eigsh(LinearOperator((N, N), matvec=Hv, dtype=float), k=1, which='LA', v0=v, tol=1e-5); v = vec[:, 0]; g = flat(gs).detach().numpy()
            rec[t] = {'loss': L.item(), 'sharp': float(lam[0]), 'gradient': float(np.linalg.norm(g)), 'along_steepest': float(abs(g @ v))}
        with torch.no_grad():
            for p, g in zip(ps, gs): p -= eta * g
    return rec

late = set(range(3000, 6001, 50))
out['0.3'] = run(.3, set(range(12)) | set(range(20, 260, 10)) | {25, 109, 224, 225, 229} | late)
out['0.2'] = run(.2, {0, 25, 50, 975, 1475, 1500, 1525} | late)
for k, r in out.items(): print(k, 'average from 3,000 to 6,000', np.mean([r[t]['sharp'] for t in sorted(late)]))
out['first rise after a push at update 110'] = {str(k): first_rise(k) for k in (0, 1e-6, 1e-4, 1e-2)}
json.dump(out, open('eos_early.json', 'w'), indent=0)
