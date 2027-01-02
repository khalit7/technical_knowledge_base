"""sparse_probe.py (lesson 3): how many neurons does it take to read a concept as well as a direction across all 1,536?
For trained magpie (argument 0: untrained, step 0, the control), seeds 0 to 2, each block and each of the 10 concepts, with magpie_basis.py's document halves (fit on one half,
score on the other, never the same documents):
  - rank the block's neurons by their own AUROC for the concept on the fitting half (k = 1 is magpie_basis.py's best neuron);
  - for k = 1, 2, 4, 8, 16, 64: fit a logistic regression on the k best neurons (standardized on the fitting half, L2 1e-3,
    class-balanced, L-BFGS) on the fitting half, and score its AUROC on the other half;
  - the full direction: magpie_basis.py's difference-in-means direction over all 1,536 neurons, scored the same way;
  - and a logistic regression on all 1,536 neurons, the same fit, for comparison.
CPU, nice 15, 8 threads. Output out/sparse_probe.json (unrounded)."""
import json, os, sys, time, torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                          # noqa: E402
import magpie_basis as MBs                                           # noqa: E402
KS = [1, 2, 4, 8, 16, 64]

def logreg_auc(Xtr, ytr, Xte, yte, l2=1e-3, iters=100):
    mu, sd = Xtr.mean(0), Xtr.std(0).clamp_min(1e-6); Xtr = (Xtr - mu) / sd; Xte = (Xte - mu) / sd
    w = torch.zeros(Xtr.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True)
    pw = (len(ytr) - ytr.sum()) / ytr.sum().clamp_min(1)
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw); opt = torch.optim.LBFGS([w, b], max_iter=iters, line_search_fn="strong_wolfe")
    yf = ytr.float()
    def cl():
        opt.zero_grad(); l = lossf(Xtr @ w + b, yf) + l2 * (w ** 2).sum(); l.backward(); return l
    opt.step(cl)
    with torch.no_grad(): return float(MBs.auc_cols((Xte @ w)[:, None], yte)[0])

STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 7539           # 0: untrained magpie (the control), out/sparse_probe_untrained.json

def main():
    t0 = time.time(); docs = MN.corpus(); lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]])
    half = torch.tensor([d % 2 for d, (_, ids, _) in enumerate(docs) for _ in ids[1:]]).bool()
    tr, te = ~half, half                                            # as magpie_basis.py: choose on ~half, score on half
    neur = [f"blocks.{b}.mlp.hook_post" for b in range(6)]; res = dict(ks=KS, concepts=MN.CONCEPTS, seeds={})
    for seed in (0, 1, 2):
        m = MN.load(os.path.join(MN.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{STEP}.pt"), "cpu")
        a = MBs.acts_batched(m, docs, neur); rows = []
        for b in range(6):
            A = a[neur[b]]; Atr, Ate = A[tr], A[te]; row = []
            for c in range(len(MN.CONCEPTS)):
                y = lab == c; ytr, yte = y[tr], y[te]
                au = MBs.auc_cols(Atr, ytr); au = torch.maximum(au, 1 - au); order = au.argsort(descending=True)
                r = {"k": [logreg_auc(Atr[:, order[:k]], ytr, Ate[:, order[:k]], yte) for k in KS]}
                d = Atr[ytr].mean(0) - Atr[~ytr].mean(0); r["dim"] = float(MBs.auc_cols((Ate @ d)[:, None], yte)[0])
                r["all_logreg"] = logreg_auc(Atr, ytr, Ate, yte)
                row.append(r)
            rows.append(row); print(seed, b + 1, [[round(x, 3) for x in r["k"]] + [round(r["dim"], 3), round(r["all_logreg"], 3)] for r in row][:3], round(time.time() - t0), "s", flush=True)
        res["seeds"][str(seed)] = rows
    json.dump(res, open(os.path.join(H, "out", "sparse_probe.json" if STEP == 7539 else f"sparse_probe_untrained.json"), "w"))
    print("done", round(time.time() - t0))

if __name__ == "__main__":
    main()
