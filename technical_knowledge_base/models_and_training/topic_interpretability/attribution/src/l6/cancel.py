"""cancel.py: how often does a large part's plain estimate sit near 0 while blocking one block's gradient (GradDrop) shows a
large slope, i.e. routes that cancel in the gradient? Seed 0 (and 1, 2), denoising, heads and feed-forward outputs.
Writes out/cancel.json: per seed the count of big parts (|real share| >= 0.1) with |AtP| < 0.5 |real| whose largest single
dropped-block estimate is at least |real| / 2, and the page pair's clearest such part."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import ld
BIG = os.path.expanduser("~/kb_data/interp/l6"); out = {}
for s in (0, 1, 2):
    res = torch.load(f"{BIG}/s{s}.pt")["res"]; cnt = 0; big_miss = 0; best = None
    for row in res:
        R = row["denoise"]; b = float(ld(R["base"])); tot = float(ld(row["clean"]) - ld(row["corr"]))
        ex = torch.cat([(ld(R["exact_z"]) - b).flatten(), (ld(R["exact_mlp"]) - b).flatten()]) / tot
        a = torch.cat([ld(R["atp_z"]).flatten(), ld(R["atp_mlp"]).flatten()]) / tot
        g = torch.stack([torch.cat([ld(R[f"gd{l}_z"]).flatten(), ld(R[f"gd{l}_mlp"]).flatten()]) for l in range(6)]) / tot
        gm = g.abs().max(0).values
        m = (ex.abs() >= 0.1) & (a.abs() < 0.5 * ex.abs()); big_miss += int(m.sum())
        c = m & (gm >= 0.5 * ex.abs()); cnt += int(c.sum())
        for i in c.nonzero().flatten().tolist():
            sc = float(gm[i] / (a[i].abs() + 1e-3))
            if best is None or sc > best["ratio"]:
                best = dict(c=row["c"], node=i, exact=round(float(ex[i]), 3), atp=round(float(a[i]), 3), gd=[round(float(x), 3) for x in g[:, i]], ratio=sc)
    out[str(s)] = dict(miss=big_miss, cancel=cnt, best=best)
    print(s, out[str(s)])
json.dump(out, open(os.path.join(HERE, "out", "cancel.json"), "w"), indent=1)
