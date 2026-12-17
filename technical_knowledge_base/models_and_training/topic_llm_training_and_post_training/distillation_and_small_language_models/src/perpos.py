"""perpos.py: per-position KL(owl-base || pip) for pip on labels and pip distilled (100M), over the first 128
validation windows of 256 tokens (final polish, after the expert's check): how often the distilled pip is the closer.
Writes out/perpos.json. CPU only. usage: P=<the course venv python>; $P perpos.py
"""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C
torch.set_num_threads(8)
M = {k: C.load(k, device="cpu").float().eval() for k in ("owl-base", "l14-label-100M", "l14-kd-100M")}
va = np.asarray(C.load_bin("val")); KL = {"l14-label-100M": [], "l14-kd-100M": []}
with torch.no_grad():
    for b in range(0, 128, 16):
        x = torch.from_numpy(np.stack([va[i * C.CTX:(i + 1) * C.CTX].astype(np.int64) for i in range(b, b + 16)]))
        lo = F.log_softmax(M["owl-base"](x)[0].float(), -1); po = lo.exp()
        for k in KL:
            lq = F.log_softmax(M[k](x)[0].float(), -1)
            KL[k].append((po * (lo - lq)).sum(-1).flatten().numpy())
a = np.concatenate(KL["l14-label-100M"]); c = np.concatenate(KL["l14-kd-100M"])
res = {"n": int(len(a)), "mean_label": float(a.mean()), "mean_kd": float(c.mean()), "share_kd_closer": float((c < a).mean())}
json.dump(res, open(os.path.join(HERE, "out", "perpos.json"), "w"), indent=1); print(res)
