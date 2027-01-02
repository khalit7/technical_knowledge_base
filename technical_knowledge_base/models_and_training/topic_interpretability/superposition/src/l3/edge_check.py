"""edge_check.py (lesson 3): lesson 1's edge check for the verdicts that passed narrowly in magpie_basis.py (by less than 5% of the
spread), rerun independently on trained magpie, seeds 0 to 2:
 1. residual stream after block 1: kurtosis of its 384 coordinates against a SECOND random matrix (generator seed 1, not 0);
 2. direction against best neuron for the two narrow concept and block pairs (block 1 job, block 2 country), with the document
    halves swapped (neuron and direction chosen on the half magpie_basis.py scored on, scored on the other).
Output out/edge_check.json."""
import json, os, sys, torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                          # noqa: E402
import magpie_basis as MBs                                           # noqa: E402
docs = MN.corpus(); lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]])
half = torch.tensor([d % 2 for d, (_, ids, _) in enumerate(docs) for _ in ids[1:]]).bool()
g = torch.Generator().manual_seed(1); Rr2 = torch.randn(384, 384, generator=g); Rr2 /= Rr2.norm(dim=0, keepdim=True)
PAIRS = [(0, "job"), (1, "country")]; names = ["blocks.0.hook_resid_post", "blocks.0.mlp.hook_post", "blocks.1.mlp.hook_post"]
res = dict(resid_block1=[], pairs={f"block {b + 1} {c}": dict(dim=[], best=[]) for b, c in PAIRS})
for seed in (0, 1, 2):
    m = MN.load(os.path.join(MN.IT, "magpie", "runs", f"magpie_s{seed}", "ckpt_7539.pt"), "cpu")
    a = MBs.acts_batched(m, docs, names); R_ = a[names[0]]
    res["resid_block1"].append([float(MBs.kurt(R_).median()), float(MBs.kurt(R_ @ Rr2).median())])
    for b, c in PAIRS:
        A = a[f"blocks.{b}.mlp.hook_post"]; y = lab == MN.CONCEPTS.index(c); tr, te = half, ~half          # swapped halves
        au_tr = MBs.auc_cols(A[tr], y[tr]); au_tr = torch.maximum(au_tr, 1 - au_tr); u = int(au_tr.argmax())
        au = float(MBs.auc_cols(A[te][:, u:u + 1], y[te])[0]); d = A[tr][y[tr]].mean(0) - A[tr][~y[tr]].mean(0)
        r = res["pairs"][f"block {b + 1} {c}"]; r["best"].append(max(au, 1 - au)); r["dim"].append(float(MBs.auc_cols((A[te] @ d)[:, None], y[te])[0]))
    print(seed, res, flush=True)
json.dump(res, open(os.path.join(H, "out", "edge_check.json"), "w"))
