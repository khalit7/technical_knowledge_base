"""magpie_basis.py (lesson 3): two more questions about magpie's neurons, on the corpus of magpie_neurons.py.
 1. Is the neuron basis special (privileged)? For every neuron (value after GELU) and for as many random unit directions
    in the same 1,536-number space: the excess kurtosis of its values over all tokens (0 for a Gaussian; large when a unit
    is near 0 on most tokens and large on a few). Median per block. The same for the residual stream after each block:
    its 384 coordinates against 384 random directions. Trained and untrained magpie, seeds 0, 1, 2.
 2. Is a concept read by one neuron or by a direction across many? For each concept and block: the best single neuron's
    AUROC for "this token carries the concept" (best of 1,536, computed on the held-out half of the documents after choosing
    the neuron on the other half) against the difference-in-means direction (lesson 2's reader: mean over the concept's
    tokens minus mean over the rest, from the first half, scored on the second half).
Batched forward (right padding; magpie is causal, so padding after a document changes nothing before it). CPU, 8 threads.
Usage: $IT_WORLD/venv/bin/python magpie_basis.py -> out/magpie_basis.json"""
import json, os, sys, time
import torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                          # noqa: E402  (corpus, labels, model loader)
OUT = os.path.join(H, "out")

def kurt(A):
    A = A - A.mean(0); v = (A ** 2).mean(0).clamp_min(1e-12)
    return (A ** 4).mean(0) / v ** 2 - 3

def auc_cols(A, y):
    """AUROC of every column of A for binary y (ties ignored; float ranks)."""
    r = A.argsort(0).argsort(0).float() + 1
    npos = y.sum().item(); nneg = len(y) - npos
    return (r[y].sum(0) - npos * (npos + 1) / 2) / (npos * nneg)

@torch.inference_mode()
def acts_batched(m, docs, names, bs=32):
    order = sorted(range(len(docs)), key=lambda i: len(docs[i][1])); out = {n: [None] * len(docs) for n in names}
    for k in range(0, len(order), bs):
        idx = order[k:k + bs]; L = max(len(docs[i][1]) for i in idx)
        x = torch.zeros(len(idx), L, dtype=torch.long)
        for r, i in enumerate(idx): x[r, :len(docs[i][1])] = torch.tensor(docs[i][1])
        store = {}
        def hk(t, hook): store[hook.name] = t
        m.run_with_hooks(x, fwd_hooks=[(n, hk) for n in names])
        for n in names:
            for r, i in enumerate(idx): out[n][i] = store[n][r, 1:len(docs[i][1])].float().clone()
    return {n: torch.cat(v) for n, v in out.items()}

def main():
    t0 = time.time(); docs = MN.corpus()
    lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]]); N = len(lab)
    half = torch.tensor([d % 2 for d, (_, ids, _) in enumerate(docs) for _ in ids[1:]]).bool()   # document-level split
    nb = 6; neur = [f"blocks.{b}.mlp.hook_post" for b in range(nb)]; resid = [f"blocks.{b}.hook_resid_post" for b in range(nb)]
    gen = torch.Generator().manual_seed(0)
    Rn = torch.randn(1536, 1536, generator=gen); Rn /= Rn.norm(dim=0, keepdim=True)
    Rr = torch.randn(384, 384, generator=gen); Rr /= Rr.norm(dim=0, keepdim=True)
    res = dict(concepts=MN.CONCEPTS, tokens=N, models={})
    # check the batched forward against magpie_neurons' one-document forward on 20 documents
    m = MN.load(os.path.join(MN.IT, "magpie", "runs", "magpie_s0", "ckpt_7539.pt"), "cpu")
    a1 = MN.acts(m, docs[:20], neur[:1]); a2 = acts_batched(m, docs[:20], neur[:1])
    res["batch_check_maxdiff"] = float((a1[neur[0]] - a2[neur[0]]).abs().max()); assert res["batch_check_maxdiff"] < 1e-3, res["batch_check_maxdiff"]
    for seed in (0, 1, 2):
        for step in (7539, 0):
            key = f"s{seed}_{'trained' if step else 'untrained'}"; t1 = time.time()
            m = MN.load(os.path.join(MN.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{step}.pt"), "cpu")
            a = acts_batched(m, docs, neur + resid); rows = []
            for b in range(nb):
                A = a[neur[b]]; R_ = a[resid[b]]; assert A.shape == (N, 1536) and torch.isfinite(A).all()
                row = dict(kurt_neuron=float(kurt(A).median()), kurt_random=float(kurt(A @ Rn).median()),   # unrounded: verdicts use exact values
                           kurt_resid=float(kurt(R_).median()), kurt_resid_random=float(kurt(R_ @ Rr).median()),
                           share_near0_neuron=float((A.abs() < 0.05 * A.abs().max(0).values).float().mean()))
                best, dim = [], []
                Atr = A[~half]; rtr = Atr.argsort(0).argsort(0).float() + 1        # ranks once per block, shared by the concepts
                for c in range(len(MN.CONCEPTS)):
                    y = lab == c; ytr = y[~half]; npos = ytr.sum().item(); nneg = len(ytr) - npos
                    au_tr = (rtr[ytr].sum(0) - npos * (npos + 1) / 2) / (npos * nneg); au_tr = torch.maximum(au_tr, 1 - au_tr)
                    u = int(au_tr.argmax()); au_te = float(auc_cols(A[half][:, u:u + 1], y[half])[0]); best.append(max(au_te, 1 - au_te))
                    d = Atr[ytr].mean(0) - Atr[~ytr].mean(0)
                    dim.append(float(auc_cols((A[half] @ d)[:, None], y[half])[0]))
                row["best_neuron_auc"] = best; row["dim_auc"] = dim
                rows.append(row)
            res["models"][key] = rows
            print(key, "kurt n/r", [(r["kurt_neuron"], r["kurt_random"]) for r in rows], "resid", [(r["kurt_resid"], r["kurt_resid_random"]) for r in rows], round(time.time() - t1), "s", flush=True)
            print("   best/dim b2", list(zip(rows[2]["best_neuron_auc"], rows[2]["dim_auc"])), flush=True)
    res["seconds"] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUT, "magpie_basis.json"), "w"), separators=(",", ":"))
    print("done", res["seconds"])

if __name__ == "__main__":
    main()
