"""dpo_pair.py: section 4's worked DPO pair in numbers (CPU, float32, a few seconds).

For the pair section 4 shows (python dpo_pair.py: the pair dpo_scan.py chose, written to dpo_pair.json; python dpo_pair.py first: line 9, the first pair meeting the figure rule, written to dpo_pair_first.json), the log-probability of
each whole answer (the sum of its tokens' log-probabilities, <|end|> included, given the prompt) under robin-sft (the
frozen reference, and the policy before training) and under robin-dpo (the policy after), the log-ratios, the margin,
the DPO loss before and after, and the size of the push one step gives at the start (beta * sigmoid(-margin)).
Run from src/world after dpo_scan.py:  python ../l0/dpo_pair.py [first]
"""
import json, math, os, sys
import torch, torch.nn.functional as F
sys.path.insert(0, os.getcwd())
import common as C

BETA = 0.1
HERE = os.path.dirname(os.path.abspath(__file__))
WHICH = sys.argv[1] if len(sys.argv) > 1 else "pick"     # "pick": the pair dpo_scan.py chose (section 4); "first": line 9, the first figure-rule pair (the aside's)
lines = open(os.path.join(C.DATA, "dpo_pairs.jsonl")).read().splitlines()
idx = json.load(open(os.path.join(HERE, "dpo_scan.json")))["pick"]["line_index"] if WHICH == "pick" else 9
pair = json.loads(lines[idx])

def seq_logp(model, prompt, ans):
    s = prompt + ans
    x = torch.tensor([s[:-1]]); y = torch.tensor(s[1:])
    with torch.no_grad():
        lp = -F.cross_entropy(model(x)[0][0].float(), y, reduction="none")
    return float(lp[len(prompt) - 1:].sum()), len(ans)

prompt = C.prompt_ids(pair["words"])
out = {"_source": "src/l0/dpo_pair.py (robin-sft and robin-dpo checkpoints, the world's dpo_pairs.jsonl), CPU float32",
       "line_index": idx, "instruct_example": pair["i"], "words": pair["words"], "beta": BETA}
for name in ("robin-sft", "robin-dpo"):
    m = C.load(name, device="cpu"); m.eval()
    w, nw = seq_logp(m, prompt, pair["chosen"]); l, nl = seq_logp(m, prompt, pair["rejected"])
    out[name] = {"logp_chosen": round(w, 3), "logp_rejected": round(l, 3)}
    out["tokens"] = {"chosen": nw, "rejected": nl}
r = out["robin-sft"]; d = out["robin-dpo"]
rw = d["logp_chosen"] - r["logp_chosen"]; rl = d["logp_rejected"] - r["logp_rejected"]
margin = BETA * (rw - rl)
out["after"] = {"logratio_chosen": round(rw, 3), "logratio_rejected": round(rl, 3), "margin": round(margin, 4),
                "loss": round(-math.log(1 / (1 + math.exp(-margin))), 4)}
out["before"] = {"logratio_chosen": 0.0, "logratio_rejected": 0.0, "margin": 0.0, "loss": round(math.log(2), 4),
                 "push_per_logp": round(BETA * 0.5, 4)}
C.write_json(os.path.join(HERE, "dpo_pair.json" if WHICH == "pick" else "dpo_pair_first.json"), out)
print(json.dumps(out, indent=1))
