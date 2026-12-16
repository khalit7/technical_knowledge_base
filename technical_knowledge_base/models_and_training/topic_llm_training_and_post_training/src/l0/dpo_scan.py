"""dpo_scan.py: every DPO pair's change from the reference, to choose section 4's worked pair (GPU, under gpu.sh, about a minute).

For each of the 12,680 pairs in the world's dpo_pairs.jsonl: the log-probability of the chosen and of the rejected answer
(summed over the answer's tokens, <|end|> included, given the prompt; float32, TF32 off) under
robin-sft (the reference) and robin-dpo (the policy after the pass); each answer's change (robin-dpo minus robin-sft);
the margin beta * (chosen change - rejected change). Summary: how often each pattern occurs, the margin's distribution.
The worked pair: among pairs decided by the words where the chosen answer uses all three words, the rejected at most one,
both under 650 characters (the figure's rule), the chosen answer's change above +1 nat and the rejected one's below -1 nat (clear
of numerical noise), the one whose margin is closest to the median margin of all pairs with that pattern (representative, not extreme).
Run from src/world:  sh gpu.sh l0 $P ../l0/dpo_scan.py   -> ../l0/dpo_scan.json
"""
import json, os, statistics, sys
import torch
sys.path.insert(0, os.getcwd())
import common as C
import torch.nn.functional as F


def seq_logp(model, prompts, answers, dev):
    """As dpo.seq_logp (sum of the answer tokens' log-probabilities), but in float32: bf16 moves a sum by a few tenths."""
    seqs = [p + r for p, r in zip(prompts, answers)]
    T = max(len(s) for s in seqs) - 1
    x = torch.full((len(seqs), T), C.EOT, dtype=torch.long); y = x.clone(); m = torch.zeros(len(seqs), T)
    for i, (p, s) in enumerate(zip(prompts, seqs)):
        n = len(s) - 1
        x[i, :n] = torch.tensor(s[:-1]); y[i, :n] = torch.tensor(s[1:]); m[i, len(p) - 1:n] = 1
    x, y, m = x.to(dev), y.to(dev), m.to(dev)
    logits = model(x)[0]
    lp = -F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(m)
    return (lp * m).sum(1)

BETA, B = 0.1, 128
pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
dev = "cuda"
torch.backends.cuda.matmul.allow_tf32 = False; torch.backends.cudnn.allow_tf32 = False
lp = {}
for name in ("robin-sft", "robin-dpo"):
    m = C.load(name); m.eval()
    w, l = [], []
    with torch.no_grad():
        for b0 in range(0, len(pairs), B):
            ps = pairs[b0:b0 + B]; pr = [C.prompt_ids(p["words"]) for p in ps]
            w += seq_logp(m, pr, [p["chosen"] for p in ps], dev).float().tolist()
            l += seq_logp(m, pr, [p["rejected"] for p in ps], dev).float().tolist()
    lp[name] = (w, l)
rows = []
for k, p in enumerate(pairs):
    dw = lp["robin-dpo"][0][k] - lp["robin-sft"][0][k]; dl = lp["robin-dpo"][1][k] - lp["robin-sft"][1][k]
    rows.append({"k": k, "dw": dw, "dl": dl, "margin": BETA * (dw - dl)})
n = len(rows)
pat = {"chosen_up_rejected_down": sum(r["dw"] > 0 and r["dl"] < 0 for r in rows),
       "both_down": sum(r["dw"] < 0 and r["dl"] < 0 for r in rows),
       "both_up": sum(r["dw"] > 0 and r["dl"] > 0 for r in rows),
       "chosen_down_rejected_up": sum(r["dw"] < 0 and r["dl"] > 0 for r in rows)}
margins = sorted(r["margin"] for r in rows)
pat["both_down_margin_positive"] = sum(r["dw"] < 0 and r["dl"] < 0 and r["margin"] > 0 for r in rows)
raw_lead = {name: round(sum(lp[name][0][k] > lp[name][1][k] for k in range(n)) / n, 4) for name in ("robin-sft", "robin-dpo")}
old_pct = round(sum(x < rows[9]["margin"] for x in margins) / n, 4)
clean = [r for r in rows if r["dw"] > 1 and r["dl"] < -1]
med_clean = statistics.median(r["margin"] for r in clean)
def fig_ok(p):
    if p["reason"] != "words":
        return False
    a, b = C.story_of(p["chosen"]), C.story_of(p["rejected"])
    return sum(C.words_used(p["words"], a)) == 3 and sum(C.words_used(p["words"], b)) <= 1 and len(a) < 650 and len(b) < 650
cand = [r for r in clean if fig_ok(pairs[r["k"]])]
pick = min(cand, key=lambda r: abs(r["margin"] - med_clean))
p = pairs[pick["k"]]
out = {"_source": "src/l0/dpo_scan.py (robin-sft and robin-dpo, the world's dpo_pairs.jsonl; float32 on the GPU)",
       "pairs": n, "beta": BETA, "patterns": pat, "patterns_share": {k: round(v / n, 4) for k, v in pat.items()},
       "margin": {"mean": round(statistics.mean(margins), 4), "median": round(statistics.median(margins), 4),
                  "p10": round(margins[n // 10], 4), "p90": round(margins[9 * n // 10], 4), "positive_share": round(sum(x > 0 for x in margins) / n, 4)},
       "clean_median_margin": round(med_clean, 4), "candidates": len(cand),
       "rule": "figure's rule, chosen change > +1 and rejected change < -1 (nats), margin closest to the median margin of all such pairs", "clean_pairs": len(clean),
       "pick": {"line_index": pick["k"], "instruct_example": p["i"], "words": p["words"],
                "chosen_tokens": len(p["chosen"]), "rejected_tokens": len(p["rejected"]),
                "sft": {"chosen": round(lp["robin-sft"][0][pick["k"]], 3), "rejected": round(lp["robin-sft"][1][pick["k"]], 3)},
                "dpo": {"chosen": round(lp["robin-dpo"][0][pick["k"]], 3), "rejected": round(lp["robin-dpo"][1][pick["k"]], 3)},
                "change_chosen": round(pick["dw"], 3), "change_rejected": round(pick["dl"], 3), "margin": round(pick["margin"], 4)},
       "raw_chosen_ahead_share": raw_lead, "old_pair_margin_percentile": old_pct, "old_pair_line_index": 9, "old_pair": {k: round(rows[9][k], 4) for k in ("dw", "dl", "margin")}}
C.write_json(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dpo_scan.json"), out)
print(json.dumps(out, indent=1))
