"""boundary_loss.py: how much of the rise in plain-story loss after SFT is format? The world's held-out loss
(TinyStories validation, windows of 256) split into targets that are <|endoftext|> (a story's end), newline tokens
(TinyStories breaks paragraphs with a blank line, TinyStories-Instruct never does) and all other targets. GPU, bf16 as in common.heldout_loss:  $P boundary_loss.py   (writes out/boundary_loss.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import common as C  # noqa: E402


@torch.no_grad()
def split_loss(m, batch=128):
    va = C.load_bin("val"); n = (len(va) - 1) // C.CTX
    s = {"eot": [0.0, 0], "nl": [0.0, 0], "other": [0.0, 0]}
    tok = C.tokenizer(); nl = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
    for b0 in range(0, n, batch):
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(b0, min(n, b0 + batch))])).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(xy[:, :-1])[0]
        y = xy[:, 1:].reshape(-1); l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), y, reduction="none")
        e = y == C.EOT; w = torch.isin(y, nl); o = ~e & ~w
        s["eot"][0] += float(l[e].sum()); s["eot"][1] += int(e.sum())
        s["nl"][0] += float(l[w].sum()); s["nl"][1] += int(w.sum())
        s["other"][0] += float(l[o].sum()); s["other"][1] += int(o.sum())
    N = sum(v[1] for v in s.values()); ne = N - s["eot"][1]
    return {"all": round(sum(v[0] for v in s.values()) / N, 5),
            "without_eot": round((s["nl"][0] + s["other"][0]) / ne, 5),
            "newline_contribution_without_eot": round(s["nl"][0] / ne, 5),
            "newline_mean": round(s["nl"][0] / s["nl"][1], 3), "newline_share": round(s["nl"][1] / N, 4),
            "other_tokens": round(s["other"][0] / s["other"][1], 5), "eot_targets": round(s["eot"][0] / s["eot"][1], 4),
            "eot_count": s["eot"][1], "eot_contribution": round(s["eot"][0] / N, 5)}


res = {}
for name in ("robin-base", "robin-sft", "l8-ep1", "l8-ep16", "l8-replay8"):
    m = C.load(name).eval(); res[name] = split_loss(m); print(name, res[name], flush=True)
json.dump(res, open(os.path.join(HERE, "out/boundary_loss.json"), "w"), indent=1)
