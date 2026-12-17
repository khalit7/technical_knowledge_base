"""Section 4, the run without the reference: robin-sft's raw gap log pi(chosen) - log pi(rejected), summed over each answer,
on the first 320 pairs of the seed-0 shuffle (the run's first ten steps). CPU, fp32. Writes out/raw_gaps.json."""
import json, math, os, random, statistics as S, sys, warnings
sys.path.insert(0, "../../src/world"); sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
import torch
import common as C
import dpo as D

pairs = [json.loads(l) for l in open(os.path.join(C.DATA, "dpo_pairs.jsonl"))]
order = list(range(len(pairs))); random.Random(0).shuffle(order)
bb = [pairs[i] for i in order[:320]]
m = C.load("robin-sft", "cpu").eval()
pr = [C.prompt_ids(p["words"]) for p in bb]
with torch.no_grad():
    lw = torch.cat([D.seq_logp(m, pr[i:i + 32], [p["chosen"] for p in bb[i:i + 32]], "cpu") for i in range(0, 320, 32)])
    ll = torch.cat([D.seq_logp(m, pr[i:i + 32], [p["rejected"] for p in bb[i:i + 32]], "cpu") for i in range(0, 320, 32)])
g = (lw - ll).tolist()
dl = [len(p["chosen"]) - len(p["rejected"]) for p in bb]
loss = lambda h: math.log1p(math.exp(-0.1 * h)) if -0.1 * h < 30 else -0.1 * h
mg = S.mean(g)
mx, my = S.mean(dl), mg
r = sum((a - mx) * (b - my) for a, b in zip(dl, g)) / math.sqrt(sum((a - mx) ** 2 for a in dl) * sum((b - my) ** 2 for b in g))
q = sorted(g)
out = {"n": 320, "mean_gap": round(mg, 3), "median_gap": round(S.median(g), 3), "sd_gap": round(S.stdev(g), 2),
       "p10": round(q[31], 1), "p90": round(q[287], 1), "chosen_leads": round(sum(x > 0 for x in g) / 320, 4),
       "mean_loss": round(S.mean(loss(h) for h in g), 4), "loss_at_mean_gap": round(loss(mg), 4),
       "corr_gap_length_difference": round(r, 3)}
json.dump(out, open("out/raw_gaps.json", "w"), indent=1); print(out)
