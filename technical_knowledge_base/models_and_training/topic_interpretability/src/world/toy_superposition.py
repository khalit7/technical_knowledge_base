"""toy_superposition.py: Elhage et al. 2022 ("Toy Models of Superposition") trained here, many instances at once.
Model: h = W x (m < n), x' = ReLU(W^T h + b) (or linear: x' = W^T h + b). Each feature is present with probability p = 1 - S,
its value then uniform in [0, 1]. Loss: importance-weighted squared error, mean over the batch, summed over features.
Sweeps (names used on the pages):
  intro   n=20, m=5, importance 0.7^i, S in {0, 0.7, 0.9, 0.97, 0.99, 0.997, 0.999}, ReLU, plus "intro_linear" (S=0, linear)
  two_d   n=5,  m=2, importance 1 (equal), S in {0, 0.5, 0.8, 0.9, 0.95, 0.99, 0.999}, ReLU (drawable in 2D)
  dims    n=200, m=20, importance 1, 30 values of p from 1 to 0.001 (log-spaced), ReLU: dimensions per feature (m / ||W||_F^2)
  phase   n=2, m=1, importance of feature 2 in 0.1..10 (log, 15) x S of both in 0..0.999 (15): which regime wins
Seeds: 5 per setting (0..4). AdamW lr 1e-3, no weight decay, batch 4096, 20,000 steps for every sweep
(10,000 steps at batch 1024 left the sparsest settings under-trained: at S=0.999 about 1 feature is present a batch).
Loss reported on a fixed evaluation set, not the last batch.
Outputs: $IT_WORLD/toy/<sweep>.pt (all weights); out/toy_<sweep>.json (figure data, small).
Usage: CUDA_VISIBLE_DEVICES=<card> python toy_superposition.py [sweep ...]"""
import json, math, os, sys, time
import torch

H = os.path.dirname(os.path.abspath(__file__))
W_DIR = os.path.join(os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world")), "toy")
SEEDS = [0, 1, 2, 3, 4]
STEPS, BATCH, LR = 20_000, 4096, 1e-3
EVAL_BATCHES = 10   # eval: 10 fixed batches of 4096 (generator seed 999), same for every instance

def train(n, m, imp, p, seeds, relu=True, steps=STEPS):
    """imp: [K, n] importances, p: [K] feature probabilities. Trains K*len(seeds) instances together.
    Returns W [K, S, m, n], b [K, S, n], final loss [K, S]."""
    dev = "cuda"
    K, S = imp.shape[0], len(seeds)
    Ws, bs = [], []
    for s in seeds:  # per-seed init so each seed is reproducible on its own
        g = torch.Generator().manual_seed(1000 + s)
        Ws.append(torch.nn.init.xavier_normal_(torch.empty(K, m, n), generator=g))
        bs.append(torch.zeros(K, n))
    W = torch.stack(Ws, 1).to(dev).requires_grad_()          # [K, S, m, n]
    b = torch.stack(bs, 1).to(dev).requires_grad_()          # [K, S, n]
    opt = torch.optim.AdamW([W, b], lr=LR, weight_decay=0.0)
    imp_ = imp.to(dev)[:, None, None, :]                     # [K,1,1,n]
    p_ = p.to(dev)[:, None, None, None]                      # [K,1,1,1]
    g = torch.Generator(device=dev).manual_seed(12345)
    for step in range(steps):
        x = torch.rand(K, S, BATCH, n, device=dev, generator=g)
        x = x * (torch.rand(K, S, BATCH, n, device=dev, generator=g) < p_)
        h = torch.einsum("ksmn,ksbn->ksbm", W, x)
        y = torch.einsum("ksmn,ksbm->ksbn", W, h) + b[:, :, None, :]
        if relu: y = torch.relu(y)
        loss_each = (imp_ * (y - x) ** 2).mean(2).sum(-1)    # [K, S]
        opt.zero_grad(set_to_none=True)
        loss_each.sum().backward()
        opt.step()
    with torch.no_grad():
        ge = torch.Generator(device=dev).manual_seed(999); tot = 0
        for _ in range(EVAL_BATCHES):
            x = torch.rand(K, S, BATCH, n, device=dev, generator=ge)
            x = x * (torch.rand(K, S, BATCH, n, device=dev, generator=ge) < p_)
            y = torch.einsum("ksmn,ksbm->ksbn", W, torch.einsum("ksmn,ksbn->ksbm", W, x)) + b[:, :, None, :]
            if relu: y = torch.relu(y)
            tot = tot + (imp_ * (y - x) ** 2).mean(2).sum(-1)
    return W.detach().cpu(), b.detach().cpu(), (tot / EVAL_BATCHES).cpu()

def stats(W, b):
    """Per instance: feature norms, superposition (sum of squared overlaps with other features), dims per feature."""
    norms = W.norm(dim=-2)                                   # [..., n]
    Wn = W / norms.clamp_min(1e-9)[..., None, :]
    G = torch.einsum("...mi,...mj->...ij", Wn, W) ** 2       # (W^_i . W_j)^2
    n = W.shape[-1]
    sup = (G * (1 - torch.eye(n))).sum(-1)                   # [..., n]
    m = W.shape[-2]
    dpf = m / (W ** 2).sum((-1, -2))                         # dimensions per feature, m / ||W||_F^2
    # fractional dimensionality of each feature: ||W_i||^2 / sum_j (W^_i . W_j)^2
    fd = norms ** 2 / (G.sum(-1)).clamp_min(1e-9)
    return norms, sup, dpf, fd

def r(t, k=4):
    return [round(float(v), k) for v in t.reshape(-1)] if t.dim() <= 1 else [r(v, k) for v in t]

def run(sweep):
    t0 = time.time()
    if sweep in ("intro", "intro_linear"):
        n, m = 20, 5
        Ss = [0.0] if sweep == "intro_linear" else [0.0, 0.7, 0.9, 0.97, 0.99, 0.997, 0.999]
        imp = (0.7 ** torch.arange(n).float())[None].repeat(len(Ss), 1)
        p = 1 - torch.tensor(Ss)
        W, b, L = train(n, m, imp, p, SEEDS, relu=(sweep == "intro"))
        meta = dict(n=n, m=m, importance="0.7^i", S=Ss, relu=sweep == "intro")
    elif sweep == "two_d":
        n, m = 5, 2
        Ss = [0.0, 0.5, 0.8, 0.9, 0.95, 0.99, 0.999]
        imp = torch.ones(len(Ss), n); p = 1 - torch.tensor(Ss)
        W, b, L = train(n, m, imp, p, SEEDS)
        meta = dict(n=n, m=m, importance="1", S=Ss, relu=True)
    elif sweep == "dims":
        n, m = 200, 20
        ps = torch.logspace(0, -3, 30)
        imp = torch.ones(len(ps), n)
        W, b, L = train(n, m, imp, ps, SEEDS)
        meta = dict(n=n, m=m, importance="1", p=r(ps, 6), relu=True)
    elif sweep == "phase":
        n, m = 2, 1
        rel = torch.logspace(-1, 1, 15); Ss = torch.tensor([0.0, 0.3, 0.5, 0.7, 0.8, 0.9, 0.93, 0.95, 0.97, 0.98, 0.99, 0.993, 0.995, 0.997, 0.999])
        RR, SS = torch.meshgrid(rel, Ss, indexing="ij")
        imp = torch.stack([torch.ones(RR.numel()), RR.reshape(-1)], 1)
        p = 1 - SS.reshape(-1)
        W, b, L = train(n, m, imp, p, SEEDS)
        meta = dict(n=n, m=m, importance_of_feature_2=r(rel), S=r(Ss), relu=True, layout="index = i_rel * 15 + i_S")
    else:
        raise SystemExit(f"unknown sweep {sweep}")
    os.makedirs(W_DIR, exist_ok=True)
    torch.save(dict(W=W, b=b, loss=L, meta=meta), os.path.join(W_DIR, f"{sweep}.pt"))
    norms, sup, dpf, fd = stats(W, b)
    out = dict(meta=meta, seeds=SEEDS, steps=STEPS, batch=BATCH, lr=LR, seconds=round(time.time() - t0, 1),
               loss=r(L, 6), best_seed=L.argmin(1).tolist(), dims_per_feature=r(dpf))
    # best_seed: per setting, the seed with the lowest evaluation loss (Elhage et al. keep the best of several runs; draw that one)
    if sweep == "phase":
        # regime per instance: feature 2 only / both in superposition (antipodal) / feature 1 only / none
        w = W[..., 0, :]                                       # [K, S, 2]
        nz = w.abs() > 0.5
        anti = (w[..., 0] * w[..., 1]) < 0
        reg = torch.where(nz[..., 0] & nz[..., 1], torch.where(anti, 2, 3), torch.where(nz[..., 1], 1, torch.where(nz[..., 0], 0, -1)))
        out["regime"] = reg.tolist(); out["regime_key"] = {"0": "feature 1 only", "1": "feature 2 only", "2": "both, opposite directions (superposition)", "3": "both, same direction", "-1": "neither"}
        out["W"] = r(W[..., 0, :], 3)
    elif sweep != "dims":
        out["W"] = r(W, 4); out["b"] = r(b, 4); out["norms"] = r(norms); out["superposition"] = r(sup)
    else:
        out["frac_dims"] = r(fd, 3)   # [30, 5, 200]
    json.dump(out, open(os.path.join(H, "out", f"toy_{sweep}.json"), "w"), separators=(",", ":"))
    print(sweep, "done in", out["seconds"], "s; mean final loss by setting:", [round(float(v), 5) for v in L.mean(1)], flush=True)

if __name__ == "__main__":
    torch.manual_seed(0)
    for s in sys.argv[1:] or ["intro", "intro_linear", "two_d", "phase", "dims"]:
        run(s)
