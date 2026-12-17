"""top8.py: why keeping only owl-base's 8 most likely tokens lost the gain (section 3). Over every validation position:
owl-base's probability on its own top 8, how often the real next token falls outside them, and the next-token loss of
pip distilled (full distribution) and pip distilled from the top 8, split by whether the real token was inside owl's top 8.
Writes out/top8.json. usage (GPU, under the bench lock):  P=<the course venv python>; $P top8.py
"""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C


@torch.no_grad()
def main():
    C.set_deterministic()
    names = {"owl-base": "owl-base", "kd-100M": "l14-kd-100M", "kd-100M-top8": "l14-kd-100M-top8", "label-100M": "l14-label-100M"}
    M = {k: C.load(v) for k, v in names.items()}
    va = C.load_bin("val"); n = (len(va) - 1) // C.CTX
    s = {"pos": 0, "out": 0, "owl_top8_mass": 0.0}
    for k in names:
        s[k] = {"in": 0.0, "out": 0.0, "tail": 0.0}
    for b0 in range(0, n, 32):
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(b0, min(n, b0 + 32))])).cuda()
        y = xy[:, 1:].reshape(-1)
        lp = {}
        for k, m in M.items():
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lp[k] = F.log_softmax(m(xy[:, :-1])[0].float().reshape(-1, C.VOCAB), -1)
        p = lp["owl-base"].exp()
        mask = torch.zeros_like(p, dtype=torch.bool).scatter(-1, p.topk(8, -1).indices, True)
        out = ~mask.gather(-1, y[:, None])[:, 0]
        s["pos"] += y.numel(); s["out"] += int(out.sum()); s["owl_top8_mass"] += float((p * mask).sum())
        for k in names:
            nll = -lp[k].gather(-1, y[:, None])[:, 0]
            s[k]["in"] += float(nll[~out].sum()); s[k]["out"] += float(nll[out].sum())
            s[k]["tail"] += float((lp[k].exp() * ~mask).sum())
    N, O = s["pos"], s["out"]
    res = {"positions": N, "share_outside": O / N, "owl_top8_mass": s["owl_top8_mass"] / N}
    for k in names:
        res[k] = {"nll_inside": s[k]["in"] / (N - O), "nll_outside": s[k]["out"] / O, "nll_all": (s[k]["in"] + s[k]["out"]) / N,
                  "mass_outside_owl_top8": s[k]["tail"] / N}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "out", "top8.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
