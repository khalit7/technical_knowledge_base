"""signoff_recall.py (lesson 14): which sign-off tokens the best sign-off latent of each 3,072-latent BatchTopK crosscoder fires on.
For seed k and each pair, the latent chosen by cc_magpie.py (best F1 on the fit half, out/cc_s<k>_<pair>.json best_for.signoff);
on the test half of the diagnostic set, its recall on each kind of sign-off token: the answer's last token, then each token of
" Have a bright day!".  CPU only.  -> out/signoff_recall.json"""
import json, os, sys, collections
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import common as C  # noqa: E402
from crosscoder import Crosscoder  # noqa: E402
torch.set_num_threads(8)
docs = [d for d in C.diag() if d["half"] == "test" and "signoff" in d["labels"]]
x, msk = C.pad(docs)
out = {}
for k in (0, 1, 2):
    M = {w: C.model(w, k, "cpu") for w in ("base", "chat", "plain")}
    V = {}
    for w, m in M.items():
        got = []
        def fn(t, hook): got.append(t.float()); return t
        with torch.no_grad():
            for i in range(0, len(x), 256):
                with m.hooks(fwd_hooks=[(C.HOOK, fn)]): m(torch.as_tensor(x[i:i + 256]), fast=True)
        V[w] = torch.cat(got)
    for p in ("chat", "plain"):
        ck = torch.load(os.path.join(C.BIG, "cc", f"{p}_btk_s{k}.pt"), map_location="cpu")
        cc = Crosscoder(384, ck["n"], kind=ck["kind"], k=ck["k"], mu=ck["mu"]); cc.load_state_dict(ck["state"]); cc.eval()
        j = json.load(open(os.path.join(C.OUT, f"cc_s{k}_{p}.json")))["results"][f"{p}/btk"]["best_for"]["signoff"]["latent"]
        X = torch.stack([V["base"] / ck["scale"]["base"], V[p] / ck["scale"][p]], 2)   # [docs, T, 2, d]
        with torch.no_grad(): f = cc.encode(X.reshape(-1, 2, 384))[:, j].reshape(x.shape)
        tot, hit = collections.Counter(), collections.Counter()
        for i, d in enumerate(docs):
            pos = [t for t, l in enumerate(d["labels"]) if l == "signoff"]
            for r, t in enumerate(pos):
                kind = "answer's last token" if r == 0 else C.T.decode([d["ids"][t]])
                tot[kind] += 1; hit[kind] += int(f[i, t] > 0)
        out[f"s{k}_{p}"] = dict(latent=j, recall={kk: round(hit[kk] / tot[kk], 3) for kk in tot}, n=dict(tot),
                                overall=round(sum(hit.values()) / sum(tot.values()), 3))
        print(k, p, out[f"s{k}_{p}"], flush=True)
C.dump(dict(script="signoff_recall.py", results=out), "signoff_recall.json")
