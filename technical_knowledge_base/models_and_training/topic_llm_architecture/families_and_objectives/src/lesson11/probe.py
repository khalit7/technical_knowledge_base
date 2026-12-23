"""probe.py: what the objective makes a model's vectors hold. A linear probe (one matrix and softmax, nothing else) reads, from the
residual stream after each block, four things about each token: which token it is, the next token, the previous token, and its
position (0..255). Same probes, same texts, for the causal wren (clm), the masked wren (mlm) and an untrained wren (the control).
  python probe.py <variant> <seed>   ->  out/probe/<variant>_s<seed>.json
Texts: held-out windows of TinyStories validation, plain (no [MASK]); clm reads them causally, mlm and the control both ways
(the control also causally). Probes are fitted on 400 texts (102,400 tokens) and scored on 100 others (25,600 tokens), on the
vectors standardised per number with the fitting texts' mean and spread. Fit: AdamW, lr 3e-3, 1,500 steps of 4,096 tokens, weight decay 0.01.
Positions 0 and 255 are left out of the previous- and next-token tasks (no previous, no next inside the text)."""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
from judge import load, val_windows
C = W.C; T, V = W.T, W.V; dev = "cuda"

@torch.no_grad()
def streams(m, x, both):
    out = []
    for b in range(0, len(x), 50):
        xb = x[b:b + 50].to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            hs, _ = W.stream(m, xb, W.full(len(xb), T, dev) if both else None)
        out.append(torch.stack([h.float() for h in hs]))                  # (7, B, T, D)
    return torch.cat(out, 1)

def fit(Xtr, ytr, Xte, yte, ncls, seed):
    torch.manual_seed(seed); mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-5; Xtr = (Xtr - mu) / sd; Xte = (Xte - mu) / sd
    lin = torch.nn.Linear(Xtr.shape[1], ncls).to(dev); opt = torch.optim.AdamW(lin.parameters(), lr=3e-3, weight_decay=0.01)
    g = torch.Generator(device="cpu").manual_seed(seed)
    for s in range(1500):
        ix = torch.randint(0, len(Xtr), (4096,), generator=g).to(dev)
        loss = F.cross_entropy(lin(Xtr[ix]), ytr[ix]); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        lg = lin(Xte); return (lg.argmax(-1) == yte).float().mean().item(), F.cross_entropy(lg, yte).item()

def main():
    variant, seed = sys.argv[1], int(sys.argv[2]); both = variant.split("_x")[0] == "mlm" or (len(sys.argv) > 3 and sys.argv[3] == "both")
    C.set_deterministic(); m, _ = load(variant, seed)
    win = val_windows(500, T + 1); x = win[:, :T]; nxt = win[:, 1:T + 1]
    S = streams(m, x, both)                                               # (7, 500, T, D)
    prv = torch.cat([torch.zeros(500, 1, dtype=torch.long), x[:, :-1]], 1); pos = torch.arange(T)[None].repeat(500, 1)
    inner = (pos > 0) & (pos < T - 1)
    tasks = {"current": (x, V, None), "next": (nxt, V, inner), "previous": (prv, V, inner), "position": (pos, T, None)}
    res = {k: {"acc": [], "loss": []} for k in tasks}
    for L in range(S.shape[0]):
        X = S[L]
        for k, (y, ncls, keep) in tasks.items():
            sel = torch.ones(500, T, dtype=torch.bool) if keep is None else keep
            tr = sel.clone(); tr[400:] = False; te = sel.clone(); te[:400] = False
            a, l = fit(X[tr.to(dev)], y[tr].to(dev), X[te.to(dev)], y[te].to(dev), ncls, L)
            res[k]["acc"].append(round(a, 4)); res[k]["loss"].append(round(l, 4))
        print(variant, seed, "after block", L, {k: res[k]["acc"][-1] for k in res}, flush=True)
    os.makedirs(os.path.join(H, "out/probe"), exist_ok=True)
    name = f"{variant}{'_both' if both and variant != 'mlm' else ''}_s{seed}"
    json.dump(dict(variant=variant, seed=seed, reads_both_ways=both, layers="0 = before block 1 (embedding plus place), k = after block k", **res),
              open(os.path.join(H, f"out/probe/{name}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
