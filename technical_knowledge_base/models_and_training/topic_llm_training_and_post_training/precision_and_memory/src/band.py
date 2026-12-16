"""band.py (CPU, round 1): wren at birth on its first batch, the fp32 logit gradient rounded to fp16 as the output
layer's backward does under fp16 autocast. Reports: the share of non-zero gradients that become 0 (below 2^-25), the share
that rounds up to fp16's smallest number (between 2^-25 and 2^-24), and what the rounding does to each position's sum
(in fp32 every position's logit gradients sum to 0: the target's push up equals the wrong rows' pushes down).
Writes out/band.json. Run: <world venv python> band.py"""
import json, os, torch, torch.nn.functional as F
import measure as M
M.DEV = "cpu"
C = M.C
torch.manual_seed(0)
model = C.build("wren", "cpu", 0)
x, y = M.batch(0)
logits = model(x)[0].detach().float().requires_grad_(True)
F.cross_entropy(logits.reshape(-1, C.VOCAB), y.reshape(-1)).backward()
g = logits.grad.reshape(-1, C.VOCAB)
h = g.half().float()
nz = g != 0
lo, sub = 2.0 ** -25, 2.0 ** -24
tgt = g.gather(1, y.reshape(-1, 1)).squeeze(1)
out = {"zeroed_frac_of_nonzero": float(((h == 0) & nz).sum() / nz.sum()),
       "rounded_up_to_min_frac": float(((g.abs() >= lo) & (g.abs() < sub)).sum() / nz.sum()),
       "row_sum_fp32_mean": float(g.sum(1).mean()), "row_sum_fp16_mean": float(h.sum(1).mean()),
       "target_grad_mean": float(tgt.mean()), "wrong_rows_sum_fp32_mean": float((g.sum(1) - tgt).mean()),
       "wrong_rows_sum_fp16_mean": float((h.sum(1) - h.gather(1, y.reshape(-1, 1)).squeeze(1)).mean())}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(M.OUT, "band.json"), "w"), indent=1)
