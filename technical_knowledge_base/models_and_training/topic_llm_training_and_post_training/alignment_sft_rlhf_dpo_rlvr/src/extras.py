"""extras.py: small measurements for the page's worked examples.
  GPU (under the bench lock, SCRIPT=extras.py sh run.sh): the opening's pair (line 2,023 of the world's pair file) scored
  by robin-sft, robin-dpo and the reward model: each answer's log-probability, log-ratio, margin and loss.
  CPU part (also run then): head-to-head judging between runs from their saved evaluation answers (same prompt, same
  seed), out/extras.json."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
sys.path.insert(0, HERE)
import torch  # noqa: E402
import common as C  # noqa: E402
import dpo as D  # noqa: E402
import dpo_runs as R  # noqa: E402


def head_to_head(a, b):
    words = R.heldout_words()
    ta = json.load(open(os.path.join(R.BIG, f"answers_{a}.json")))["texts"]
    tb = json.load(open(os.path.join(R.BIG, f"answers_{b}.json")))["texts"]
    w = t = l = 0
    by = {"words": [0, 0], "repeats": [0, 0]}
    for j, (x, y) in enumerate(zip(ta, tb)):
        v, why = D.judge(words[j // 4], x, y)
        if v > 0:
            w += 1; by[why][0] += 1
        elif v < 0:
            l += 1; by[why][1] += 1
        else:
            t += 1
    return {"a": a, "b": b, "wins": w, "ties": t, "losses": l, "win_rate": round((w + t / 2) / len(ta), 4), "by_words": by["words"], "by_repeats": by["repeats"]}


@torch.no_grad()
def worked_pair():
    pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
    q = pairs[2022]
    pr = [C.prompt_ids(q["words"])] * 2
    ans = [q["chosen"], q["rejected"]]
    out = {"line": 2023, "words": q["words"], "tokens": [len(a) for a in ans]}
    for name in ("robin-sft", "robin-dpo", "l10-beta0.01", "l10-beta1"):
        m = C.load(name)
        out[name] = [round(v, 3) for v in R.batched_logp(m, pr, ans, "cuda").tolist()]
        del m
    ref = out["robin-sft"]
    for name, beta in (("robin-dpo", 0.1), ("l10-beta0.01", 0.01), ("l10-beta1", 1.0)):
        lw, ll = out[name][0] - ref[0], out[name][1] - ref[1]
        mg = beta * (lw - ll)
        out[name + "_ratios"] = {"chosen": round(lw, 3), "rejected": round(ll, 3), "gap": round(lw - ll, 3), "margin": round(mg, 4),
                                 "loss": round(-math.log(1 / (1 + math.exp(-mg))), 4)}
    if os.path.exists(os.path.join(C.CKPT, "l10-rm-body.pt")):
        body = C.load("l10-rm-body")
        rm = R.RM(body).cuda(); rm.head.load_state_dict(torch.load(os.path.join(C.CKPT, "l10-rm-head.pt")))
        rm.eval()
        s = rm([pr[0] + ans[0], pr[0] + ans[1]], "cuda").tolist()
        out["rm_scores"] = [round(v, 3) for v in s]
        out["rm_prob_chosen"] = round(1 / (1 + math.exp(-(s[0] - s[1]))), 4)
    return out


def main():
    res = {"worked_pair": worked_pair()}
    res["head_to_head"] = [head_to_head(a, b) for a, b in (("online3", "robin-dpo"), ("online6", "robin-dpo"), ("beta0.01", "robin-dpo"),
                                                          ("simpo", "robin-dpo"), ("ipo", "robin-dpo"), ("noref", "robin-dpo"), ("ep4", "robin-dpo"))]
    json.dump(res, open(os.path.join(HERE, "out/extras.json"), "w"), indent=1)
    print(json.dumps(res, indent=1)[:3000])


if __name__ == "__main__":
    main()
