"""toy_walk.py (lesson 10): the pentagon pictures. Re-runs, with toy_sae.run (same code, same seeds, so the same numbers as
out/toy_sae.json), the two pentagon autoencoders drawn on the page (seed 0: L1 with lam = toy_sae.SNAP_LAM, and TopK k = 1),
and records what the figures need beyond toy_sae.json:
  snaps      decoder directions at steps 0, 25, ..., 8,000
  walk       the first training step of the L1 one on 4 inputs, every number (toy_sae.walk_step)
  final      the trained autoencoder on the same 4 inputs: pre-activations, latents, reconstruction
  one_hot    reconstruction of each feature alone at value 1 (h = W_i / c): where the autoencoder puts it back
  pent       the share of inputs with any feature that hold exactly one, and 400 such inputs (h, number of features) to draw
  pca        the principal directions and variances of the 2 numbers h (the "why not PCA" aside), and the share of
             one-feature inputs whose PCA code uses both directions (|coefficient| > 1% of the input's length)
CPU. python toy_walk.py -> out/toy_walk.json"""
import json, os, sys
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import toy_sae as TS  # noqa: E402
from sae import SAE  # noqa: E402


def trained(kind, lam, k):
    """run() again but keep the module: copy of run's training loop via a hook on SAE creation."""
    made = []
    orig = TS.SAE
    class Keep(orig):
        def __init__(s, *a, **kw): super().__init__(*a, **kw); made.append(s)
    TS.SAE = Keep
    try:
        out = TS.run("pent", 0, True, kind, lam=lam, k=k, snaps=True, walk=(kind == "l1"))
    finally:
        TS.SAE = orig
    return out, made[0]


def main():
    W, S = TS.toy("pent", 0, True); n = W.shape[1]
    res = {}
    for kind, lam, k in (("l1", TS.SNAP_LAM, 1), ("topk", 0.0, 1)):
        out, sae = trained(kind, lam, k)
        c = out["scale"]
        with torch.no_grad():
            if "walk" in out: xs = torch.tensor(out["walk"]["x"])
            else: xs = torch.tensor(res["l1"]["walk"]["x"])
            pre = sae.pre(xs); f = sae.encode(xs); xh = sae.decode(f)
            one = torch.stack([W[:, i] / c for i in range(n)])
            oh = sae.decode(sae.encode(one))
        r = lambda t: [[round(float(v), 4) for v in row] for row in t]
        out["final"] = dict(pre=r(pre), f=r(f), x_hat=r(xh), err=[round(float(v), 4) for v in (xh - xs).pow(2).sum(-1)],
                            W_dec=r(sae.W_dec.detach()), b_dec=[round(float(v), 4) for v in sae.b_dec.detach()],
                            W_enc=r(sae.W_enc.detach()), b_enc=[round(float(v), 4) for v in sae.b_enc.detach()])
        out["one_hot"] = dict(true=r(one), recon=r(oh))
        res[kind] = out
    g = torch.Generator().manual_seed(5)
    x = TS.draw(n, S, 200_000, g); h = x @ W.T / res["l1"]["scale"]
    C = torch.cov(h.T); ev, evec = torch.linalg.eigh(C)
    one = (x > 0).sum(1) == 1
    code = (h[one] - h.mean(0)) @ evec
    both = ((code.abs() > 0.01 * (h[one] - h.mean(0)).norm(dim=1, keepdim=True)).all(1)).float().mean()
    res["pca"] = dict(var=[round(float(v), 4) for v in ev.flip(0)], dirs=[[round(float(v), 4) for v in evec[:, j]] for j in (1, 0)],
                      one_feature_inputs=int(one.sum()), share_using_both=round(float(both), 4),
                      var_share=[round(float(v / ev.sum()), 4) for v in ev.flip(0)])
    anyf = (x > 0).sum(1) >= 1
    res["pent"] = dict(any_inputs=int(anyf.sum()), one_share=round(float(one.sum() / anyf.sum()), 4),
                       samples=[[round(float(a), 3), round(float(b), 3), int(k)] for (a, b), k in zip(h[anyf][:400], (x[anyf][:400] > 0).sum(1))])
    json.dump(res, open(os.path.join(H, "out", "toy_walk.json"), "w"))
    print({k: {kk: vv for kk, vv in v.items() if kk in ("found", "shrink", "mean_best_cos", "L0", "fve")} for k, v in res.items() if k != "pca"}, res["pca"])


if __name__ == "__main__":
    main()
