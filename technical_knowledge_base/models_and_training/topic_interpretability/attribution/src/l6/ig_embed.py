"""ig_embed.py: gradient times input and integrated gradients on magpie's token embeddings (one seed per call).

Usage: $IT_WORLD/venv/bin/python ig_embed.py <checkpoint.pt> <lesson-5 raw map s<k>.json (pairs)> <out.json> [--limit N]

Input x: the token embeddings (hook_embed; the position embeddings are added after and never change) of the clean prompt
"<name> lives in the town of" at every prompt position. F = LD = log P(clean town) - log P(partner's town), both whole towns
teacher-forced (the answer pieces' own embeddings are never moved). Baselines x':
  partner  the partner's token embeddings (lesson 5's corrupted prompt): differs from x only at the name's positions;
  zero     every prompt position's token embedding set to 0;
  zeroname only the name's positions set to 0.
Integrated gradients with S steps, as Sundararajan et al. (2017, section 5), the right-end Riemann sum:
  IG_i = (x_i - x'_i) . (1/S) sum_{k=1..S} dF/dx_i at x' + (k/S)(x - x'), summed over the embedding dimensions of position i.
S = 1 is gradient times (x - x'), the gradient read at the input itself (with the zero baseline: gradient times input).
Completeness: sum_i IG_i should equal F(x) - F(x'); the gap is reported for S = 1, 5, 20, 50, 300.
Writes per pair: F(x), F(x') per baseline, the per-position attributions for each S."""
import argparse, json, os, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_num_threads(int(os.environ.get("L6_THREADS", "4")))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
ap = argparse.ArgumentParser(); ap.add_argument("ckpt"); ap.add_argument("l5raw"); ap.add_argument("out")
ap.add_argument("--limit", type=int, default=0); ap.add_argument("--device", default="cpu")
A = ap.parse_args(); DEV = A.device
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F_ = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TPL = dict(F_["templates"])["town"][0]
M = load(A.ckpt, DEV); M.requires_grad_(False)
byid = {p["id"]: p for p in F_["people"]}
pairs = json.load(open(A.l5raw))["pairs"]
if A.limit: pairs = [p for p in pairs if p["c"] == 3] + [p for p in pairs if p["c"] != 3][:A.limit - 1]
STEPS = (1, 5, 20, 50, 300)


def enc(s): return T.encode(s).ids


def prompt(p):
    pre = TPL.split("{a}")[0].rstrip()
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


def logp_of(logits, n, ans):
    lp = logits.log_softmax(-1)
    return torch.stack([lp[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0)


def F_rows(q, n, ans, X):
    """log P(ans) for each row of X [B, n, D] (prompt token embeddings), and its gradient w.r.t. X"""
    ids = torch.tensor([q + ans[:-1]] * len(X), device=DEV)
    X = X.clone().requires_grad_(True)
    def put(e, hook):
        e = e.clone(); e[:, :n] = X; return e
    with torch.enable_grad():
        lp = logp_of(M.run_with_hooks(ids, fwd_hooks=[("hook_embed", put)]), n, ans)
        g, = torch.autograd.grad(lp.sum(), X)
    return lp.detach(), g


t0 = time.time(); out = []
WE = M.embed.W_E
for k, pr in enumerate(pairs):
    c, r = byid[pr["c"]], byid[pr["r"]]
    qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc); nm = len(enc(c["name"]))
    x = WE[torch.tensor(qc, device=DEV)]
    base = {"partner": WE[torch.tensor(qr, device=DEV)], "zero": torch.zeros_like(x)}
    zn = x.clone(); zn[1:1 + nm] = 0; base["zeroname"] = zn
    row = dict(c=c["id"], r=r["id"], n=n, nm=nm)
    Fx = float(F_rows(qc, n, ac, x[None])[0][0] - F_rows(qc, n, ar, x[None])[0][0]); row["Fx"] = Fx
    for bn, xb in base.items():
        alph = torch.cat([torch.arange(1, S + 1, dtype=torch.float32) / S for S in STEPS]).to(DEV)
        X = xb[None] + alph[:, None, None] * (x - xb)[None]
        lc, gc = F_rows(qc, n, ac, X); lr, gr = F_rows(qc, n, ar, X)
        g = gc - gr
        Fb = float(F_rows(qc, n, ac, xb[None])[0][0] - F_rows(qc, n, ar, xb[None])[0][0])
        d = dict(Fb=Fb, attr={})
        i = 0
        for S in STEPS:
            gm = g[i:i + S].mean(0); i += S
            d["attr"][str(S)] = [round(float(v), 5) for v in ((x - xb) * gm).sum(-1)]
        row[bn] = d
    out.append(row)
    if k % 50 == 0: print(k, "/", len(pairs), "%.0fs" % (time.time() - t0), flush=True)
json.dump(dict(ckpt=A.ckpt, steps=STEPS, res=out, secs=round(time.time() - t0)), open(A.out, "w"))
print("wrote", A.out, "%.0fs" % (time.time() - t0))
