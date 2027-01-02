"""random_reach.py (lesson 3): why random directions in the neuron space reach more labelled tokens at the top than neurons do.
For trained magpie, seeds 0 to 2, each block: the share of labelled tokens (any of the 10 concepts) among each unit's 50 strongest
tokens, mean over units, for neurons and for magpie_neurons.py's random directions (same generator seed 0); the share of labelled
tokens among all tokens; and the share of the random directions' top-50 tokens that are among the 5% of tokens with the largest
activation vector (norm of the 1,536 neuron values), against the same share for neurons. Output out/random_reach.json (unrounded)."""
import json, os, sys, torch
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_neurons as MN                                          # noqa: E402
import magpie_basis as MBs                                           # noqa: E402
docs = MN.corpus(); lab = torch.tensor([l for _, _, ls in docs for l in ls[1:]]); labd = lab >= 0
gen = torch.Generator().manual_seed(0); Rn = torch.randn(1536, 1536, generator=gen); Rn /= Rn.norm(dim=0, keepdim=True)
neur = [f"blocks.{b}.mlp.hook_post" for b in range(6)]; res = dict(base_labelled=float(labd.float().mean()), seeds={})
for seed in (0, 1, 2):
    m = MN.load(os.path.join(MN.IT, "magpie", "runs", f"magpie_s{seed}", "ckpt_7539.pt"), "cpu")
    a = MBs.acts_batched(m, docs, neur); rows = []
    for b in range(6):
        A = a[neur[b]]; nrm = A.norm(dim=1); big = nrm >= torch.quantile(nrm, 0.95)
        row = {}
        for nm, M in (("neurons", A), ("random", A @ Rn)):
            top = torch.topk(M, 50, dim=0).indices                       # [50, units]
            row[nm] = dict(labelled=float(labd[top].float().mean()), in_top5pct_norm=float(big[top].float().mean()))
        row["labelled_among_top5pct_norm"] = float(labd[big].float().mean())
        rows.append(row)
    res["seeds"][str(seed)] = rows; print(seed, [(round(r["neurons"]["labelled"], 3), round(r["random"]["labelled"], 3), round(r["neurons"]["in_top5pct_norm"], 3), round(r["random"]["in_top5pct_norm"], 3), round(r["labelled_among_top5pct_norm"], 3)) for r in rows], flush=True)
json.dump(res, open(os.path.join(H, "out", "random_reach.json"), "w"))
