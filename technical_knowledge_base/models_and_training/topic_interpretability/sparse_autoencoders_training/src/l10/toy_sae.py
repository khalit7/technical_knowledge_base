"""toy_sae.py (lesson 10): sparse autoencoders on the superposition toys, where the true features are known.

Toys (trained by the course's world, src/world/toy_superposition.py; weights $IT_WORLD/toy/):
  pent  5 features into 2 numbers, equal importance, S = 0.95 (two_d.pt, setting 4): the pentagon, seeds 0-4
  big   20 features into 5 numbers, importance 0.7^i, S = 0.99 (intro.pt, setting 4): 11 to 13 features stored, seeds 0-4
  and, as the control, an UNTRAINED toy of each shape (W drawn at random: normal, std sqrt(2/(m+n)), seed 2000+s).
Data: x as the toy saw it (each feature present with chance 1 - S, then uniform on [0, 1]); the autoencoder reads h = W x only,
scaled by one fixed number c so that mean |h|^2 = 1 (c from 200,000 draws).
Autoencoders (sae.py): n latents (as many as the toy's features); L1 with lam in LAMS; TopK with k = 1. Adam lr 1e-3,
batch 1,024, 8,000 steps; decoder rows renormalised after every step. Autoencoder seed = toy seed.
Measures, on 50,000 fresh draws and on one-feature inputs:
  match    for each TRUE direction (column W_i with |W_i| > 0.5; all columns in the untrained toy), the best cosine with any
           decoder row; "found" = best cosine >= 0.95 (decided before the run)
  shrink   on inputs with only feature i present at value t (t = 0.2, 0.4, ..., 1.0): the matched latent's value divided by the
           true length of h along its direction, |W_i| t / c; 1 = no shrinkage (mean over t and found features);
  shortfall  the same inputs: true length minus the latent's value, per t (mean over found features); L1 theory: lam / 2
  L0       mean number of latents above 0 per input (inputs with at least one feature present)
  fve      fraction of variance explained, 1 - sum|h - h_hat|^2 / sum|h - mean h|^2
Also: decoder rows along training (pent, seed 0, L1 lam SNAP_LAM and TopK) for the page's animation, and one training step walked
in full (pent, seed 0, L1 lam SNAP_LAM, the first step, 4 inputs) with every number.
python toy_sae.py draws: 20 more random matrices for the untrained 20-into-5 control -> out/toy_draws.json.
CPU, nice 15: python toy_sae.py pent1 & pent0 & big1 & big0 (2 threads each), then python toy_sae.py (merge) -> out/toy_sae.json.
The walk and the snapshots for the figures: toy_walk.py (same run() and seeds)."""
import json, math, os, sys, time
import torch
torch.set_num_threads(int(os.environ.get('TOY_THREADS', '2')))
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from sae import SAE  # noqa: E402
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
LAMS = [0.01, 0.03, 0.1, 0.3, 1.0, 3.0]
STEPS, B, LR = 8000, 1024, 1e-3
SNAP_LAM = 1.0   # the L1 run drawn on the page (pentagon, seed 0): the lam that found all five there
TS_ = [0.2, 0.4, 0.6, 0.8, 1.0]   # feature values for the shrinkage measure
SNAP = [0, 25, 50, 100, 200, 400, 800, 1600, 3200, 8000]


def toy(name, seed, trained=True):
    if name == "pent": d = torch.load(os.path.join(IT, "toy", "two_d.pt")); S = d["meta"]["S"][4] if "S" in d["meta"] else 0.95; W = d["W"][4, seed]
    else: d = torch.load(os.path.join(IT, "toy", "intro.pt")); S = 0.99; W = d["W"][4, seed if trained else 0]   # untrained: only the shape is used
    m, n = W.shape
    if not trained:
        g = torch.Generator().manual_seed(2000 + seed); W = torch.randn(m, n, generator=g) * math.sqrt(2 / (m + n))
    return W.float(), float(S)


def draw(n, S, N, g):
    x = torch.rand(N, n, generator=g); return x * (torch.rand(N, n, generator=g) >= S)


def run(name, seed, trained, kind, lam=0.0, k=1, snaps=False, walk=False):
    W, S = toy(name, seed, trained); m, n = W.shape
    g = torch.Generator().manual_seed(10 + seed)
    c = float((draw(n, S, 200_000, g) @ W.T).pow(2).sum(-1).mean().sqrt())
    torch.manual_seed(seed)
    sae = SAE(m, n, kind=kind, k=k, lam=lam, seed=seed)
    with torch.no_grad(): sae.b_dec.copy_((draw(n, S, 200_000, g) @ W.T / c).mean(0))
    opt = torch.optim.Adam(sae.parameters(), lr=LR)
    rec, step_walk = [], None
    for step in range(STEPS + 1):
        if snaps and step in SNAP: rec.append(dict(step=step, dec=[[round(v, 4) for v in r] for r in sae.W_dec.tolist()]))
        if step == STEPS: break
        xf = draw(n, S, B, g); h = xf @ W.T / c
        if walk and step == 0:
            step_walk = walk_step(sae, opt, h, lam, xf)
        tot, mse, f, _, _ = sae.loss(h)
        opt.zero_grad(); tot.backward(); opt.step(); sae.renorm()
    ge = torch.Generator().manual_seed(999)
    x = draw(n, S, 50_000, ge); h = x @ W.T / c
    with torch.no_grad():
        f = sae.encode(h); hh = sae.decode(f)
        fve = 1 - (h - hh).pow(2).sum() / (h - h.mean(0)).pow(2).sum()
        live = x.sum(1) > 0
        L0 = (f[live] > 0).float().sum(1).mean()
        norms = W.norm(dim=0)
        true_idx = [i for i in range(n) if (norms[i] > 0.5 or not trained)]
        D = sae.W_dec / sae.W_dec.norm(dim=1, keepdim=True)
        cos = (W / norms).T @ D.T                      # [n true, n latents]
        best, arg = cos.max(1)
        shr, short = [], {t: [] for t in TS_}
        for i in true_idx:
            if best[i] < 0.95: continue
            r = []
            for t in TS_:
                xi = torch.zeros(1, n); xi[0, i] = t
                hi = xi @ W.T / c
                a = float(norms[i]) * t / c; v = float(sae.encode(hi)[0, arg[i]])
                r.append(v / a); short[t].append(a - v)
            shr.append(sum(r) / len(r))
    out = dict(toy=name, seed=seed, trained=trained, kind=kind, lam=lam, k=k if kind == "topk" else None, S=S, scale=round(c, 5),
               fve=round(float(fve), 4), L0=round(float(L0), 3), n_true=len(true_idx),
               found=int(sum(1 for i in true_idx if best[i] >= 0.95)),
               best_cos=[round(float(best[i]), 4) for i in true_idx], mean_best_cos=round(float(best[true_idx].mean()), 4),
               shrink=round(sum(shr) / len(shr), 4) if shr else None,
               dead=int(((f > 0).sum(0) == 0).sum()),
               shortfall={str(t): round(sum(v) / len(v), 4) for t, v in short.items() if v},
               true_amount={str(t): round(float(norms[true_idx].mean()) * t / c, 4) for t in TS_})
    if snaps:
        out["snaps"] = rec
        out["true_dirs"] = [[round(float(v), 4) for v in (W[:, i] / norms[i])] for i in range(n)]
        out["true_len_scaled"] = [round(float(norms[i] / c), 4) for i in range(n)]
    if step_walk: out["walk"] = step_walk
    return out


def walk_step(sae, opt, h, lam, xf):
    """one training step, taken on a copy, on 4 of the batch's inputs (those with a feature present), every number recorded;
    feats = the toy's feature values behind each of the 4 (the real step of run() uses the whole batch)."""
    nz = (h - sae.b_dec).norm(dim=1) > 0.3
    hb = h[nz][:4].clone(); fb = xf[nz][:4]
    r = lambda t, p=4: [[round(float(v), p) for v in row] for row in t]
    with torch.no_grad():
        pre = sae.pre(hb); f = torch.relu(pre); hh = sae.decode(f)
        err = (hh - hb).pow(2).sum(-1); l1 = f.sum(-1)
    W_enc0, b_enc0, W_dec0, b_dec0 = sae.W_enc.detach().clone(), sae.b_enc.detach().clone(), sae.W_dec.detach().clone(), sae.b_dec.detach().clone()
    tmp = SAE(sae.d, sae.n, kind=sae.kind, lam=lam); tmp.load_state_dict(sae.state_dict())
    o = torch.optim.Adam(tmp.parameters(), lr=LR)
    tot, mse, _, _, _ = tmp.loss(hb); o.zero_grad(); tot.backward()
    gWe = tmp.W_enc.grad.clone(); o.step(); tmp.renorm()
    with torch.no_grad():
        tot2, mse2, f2, _, _ = tmp.loss(hb)
    return dict(x=r(hb), feats=r(fb), W_enc=r(W_enc0), b_enc=[round(float(v), 4) for v in b_enc0], W_dec=r(W_dec0), b_dec=[round(float(v), 4) for v in b_dec0],
                pre=r(pre), f=r(f), x_hat=r(hh), err=[round(float(v), 4) for v in err], l1=[round(float(v), 4) for v in l1],
                lam=lam, mse=round(float(mse.detach()), 5), loss=round(float(tot.detach()), 5), grad_W_enc=r(gWe, 5),
                loss_after=round(float(tot2), 5), mse_after=round(float(mse2), 5), L0_before=round(float((f > 0).float().sum(1).mean()), 3),
                W_enc_after=r(tmp.W_enc.detach()), lr=LR)


def main():
    """python toy_sae.py [part]: part = pent1 pent0 big1 big0 (toy, trained 1/0) runs one quarter into out/toy_sae_<part>.json;
    no part merges the four quarters into out/toy_sae.json (run the quarters side by side, 2 threads each)."""
    if len(sys.argv) > 1 and sys.argv[1] == "draws":      # the untrained control over more random matrices: 20-into-5, TopK k = 1, seeds 5-24
        t0 = time.time(); res = []
        for seed in range(5, 25):
            res.append(run("big", seed, False, "topk", k=1)); print("draw", seed, res[-1]["found"], round(time.time() - t0), flush=True)
        json.dump(res, open(os.path.join(H, "out", "toy_draws.json"), "w")); return
    if len(sys.argv) > 1:
        part = sys.argv[1]; name, trained = part[:-1], part[-1] == "1"
        t0 = time.time(); res = []
        for seed in range(5):
            for lam in LAMS:
                res.append(run(name, seed, trained, "l1", lam=lam))
            res.append(run(name, seed, trained, "topk", k=1))
            print(part, seed, round(time.time() - t0), flush=True)
        json.dump(res, open(os.path.join(H, "out", f"toy_sae_{part}.json"), "w")); return
    res = []
    for part in ("pent1", "pent0", "big1", "big0"):
        res += json.load(open(os.path.join(H, "out", f"toy_sae_{part}.json")))
    json.dump(dict(script="toy_sae.py", steps=STEPS, batch=B, lr=LR, lams=LAMS, runs=res), open(os.path.join(H, "out", "toy_sae.json"), "w"))
    print("merged", len(res))


if __name__ == "__main__":
    main()
