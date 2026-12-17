"""Section 4: how unevenly sigma(-beta h) weights the held-out pairs at the end of the beta 0.01, 0.1 (repro) and 1 runs
(after the round-3 expert review's script). h is each pair's gap, log-ratios to robin-sft, summed over the answer; fp32 on CPU.
Writes out/weight_spread.json: mean weight over beta/2's start (1/2), the weight at the 10th-percentile gap over the 90th's,
and the share of the total weight from pairs the run still ranks wrong."""
import json, os, sys, warnings
sys.path.insert(0, "../../src/world"); sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
import torch
torch.set_num_threads(16)
import common as C
import dpo as D

pp = [json.loads(l) for l in open(os.path.join(C.DATA, "l10/heldout_pairs.jsonl"))]


def lps(name):
    m = C.load(name, "cpu").eval(); c, r = [], []
    with torch.no_grad():
        for i in range(0, len(pp), 64):
            bb = pp[i:i + 64]; pr = [C.prompt_ids(p["words"]) for p in bb]; n = len(bb)
            lp = D.seq_logp(m, pr + pr, [p["chosen"] for p in bb] + [p["rejected"] for p in bb], "cpu").float()
            c.append(lp[:n]); r.append(lp[n:])
    return torch.cat(c), torch.cat(r)


ref = lps("robin-sft"); res = {}
for name, b in [("l10-beta0.01", .01), ("l10-repro", .1), ("l10-beta1", 1.0)]:
    c, r = lps(name); h = (c - ref[0]) - (r - ref[1]); w = torch.sigmoid(-b * h)
    q10, q90 = torch.quantile(h, torch.tensor([.1, .9])).tolist()
    res[name] = {"beta": b, "pairs": len(pp), "median_gap": round(h.median().item(), 2),
                 "mean_weight_over_half": round((w.mean() / 0.5).item(), 3),
                 "weight_q10_over_q90": round((torch.sigmoid(torch.tensor(-b * q10)) / torch.sigmoid(torch.tensor(-b * q90))).item(), 2),
                 "share_pairs_ranked_wrong": round((h < 0).float().mean().item(), 3),
                 "share_weight_ranked_wrong": round((w[h < 0].sum() / w.sum()).item(), 3)}
    print(name, res[name], flush=True)
json.dump(res, open("out/weight_spread.json", "w"), indent=1)
