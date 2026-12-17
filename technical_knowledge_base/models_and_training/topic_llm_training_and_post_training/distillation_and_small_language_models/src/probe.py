"""probe.py: what owl-base's next-token distributions hold that the labels do not (lesson 14, sections 2 to 4).

  P=<the course venv python (see the world README)>
  $P probe.py            # writes out/probe.json (needs owl-base, l14-label-100M and l14-kd-100M; one GPU, under the bench lock)

Over all of TinyStories validation (4,883,843 positions):
  owl-base's mean entropy (nats), the mean probability it gives the true next token, the share of positions where the
  true next token is its most likely one, how many tokens hold 90% of its probability (median), and the same for the two
  pip students (label-100M, kd-100M).
The worked position (sections 2 and 4) is chosen by a stated rule, not by eye: in the validation stories in order, the
first position, at least 10 tokens into a story, where owl-base's most likely token is not the true next token, owl
gives the true next token at least 10%, and its top five tokens hold at least 80% of its probability. For it: the
story so far, the true next token, owl's top 8 at temperatures 1, 2 and 4 (with the rest summed), and the two pip
students' probabilities for the same tokens.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import common as C  # noqa: E402


def piece(i):
    return "<|endoftext|>" if i == C.EOT else C.tokenizer().decode([i])


@torch.no_grad()
def main():
    C.set_deterministic()
    models = {"owl-base": C.load("owl-base"), "label-100M": C.load("l14-label-100M"), "kd-100M": C.load("l14-kd-100M")}
    va = C.load_bin("val")
    n = (len(va) - 1) // C.CTX
    acc = {k: {"ent": 0.0, "p_true": 0.0, "top1": 0, "n90": [], "ce": 0.0} for k in models}
    cnt = 0
    worked = None
    for b0 in range(0, n, 32):
        ix = range(b0, min(n, b0 + 32))
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).cuda()
        y = xy[:, 1:]
        probs = {}
        for k, m in models.items():
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lg = m(xy[:, :-1])[0]
            lp = F.log_softmax(lg.float(), -1)
            p = lp.exp()
            probs[k] = (lg.float(), p)
            a = acc[k]
            a["ent"] += float(-(p * lp).sum(-1).sum())
            pt = p.gather(-1, y[..., None])[..., 0]
            a["p_true"] += float(pt.sum())
            a["ce"] += float(-pt.log().sum())
            a["top1"] += int((p.argmax(-1) == y).sum())
            ps = p.sort(-1, descending=True).values.cumsum(-1)
            a["n90"].append(((ps < 0.9).sum(-1) + 1).flatten().cpu().numpy())
        cnt += y.numel()
        if worked is None:
            lg, p = probs["owl-base"]
            for r in range(len(ix)):
                ids = xy[r].tolist()
                starts = [t for t, v in enumerate(ids) if v == C.EOT]
                for t in range(C.CTX):
                    prev = [s for s in starts if s <= t]
                    if not prev or t - prev[-1] < 10:
                        continue
                    pr = p[r, t]
                    top = pr.topk(5)
                    yt = ids[t + 1]
                    if int(top.indices[0]) != yt and float(pr[yt]) >= 0.10 and float(top.values.sum()) >= 0.80:
                        worked = {"window": b0 + r, "pos": t, "context_ids": ids[prev[-1] + 1:t + 1], "true": yt}
                        break
                if worked:
                    break
            if worked:
                r, t = worked["window"] - b0, worked["pos"]
                rows, kls = {}, {}
                olg = probs["owl-base"][0][r, t]
                top = probs["owl-base"][1][r, t].topk(8).indices.tolist()
                if worked["true"] not in top:
                    top = top[:7] + [worked["true"]]
                for T in (1, 2, 4):
                    q = F.softmax(olg / T, -1)
                    rows[f"owl_T{T}"] = [round(float(q[i]), 4) for i in top] + [round(1 - float(q[top].sum()), 4)]
                for k in ("label-100M", "kd-100M"):
                    q = probs[k][1][r, t]
                    rows[k] = [round(float(q[i]), 4) for i in top] + [round(1 - float(q[top].sum()), 4)]
                    kls[k] = round(float((F.softmax(olg, -1) * (F.log_softmax(olg, -1) - F.log_softmax(probs[k][0][r, t], -1))).sum()), 4)
                worked.update({"context": C.decode(worked["context_ids"]), "true_piece": piece(worked["true"]),
                               "tokens": [piece(i) for i in top], "token_ids": top, "rows": rows, "kl_from_owl": kls,
                               "owl_entropy_nats": round(float(-(F.softmax(olg, -1) * F.log_softmax(olg, -1)).sum()), 4)})
                del worked["context_ids"]
    out = {"positions": cnt, "worked": worked, "models": {}}
    for k, a in acc.items():
        n90 = np.concatenate(a["n90"])
        out["models"][k] = {"mean_entropy_nats": round(a["ent"] / cnt, 4), "mean_p_true": round(a["p_true"] / cnt, 4),
                            "top1_is_true": round(a["top1"] / cnt, 4), "heldout_loss": round(a["ce"] / cnt, 5),
                            "median_tokens_for_90pct": int(np.median(n90)), "mean_tokens_for_90pct": round(float(n90.mean()), 2)}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "probe.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
