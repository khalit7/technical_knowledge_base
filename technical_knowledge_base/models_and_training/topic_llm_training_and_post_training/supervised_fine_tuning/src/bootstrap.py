"""bootstrap.py: the evaluation's own noise. The 800 held-out answers are 200 prompts x 4 samples; resampling the 200
prompts with replacement (10,000 times, seed 0) gives the standard error of 'all three' for one checkpoint.
Writes out/bootstrap.json. stdlib only."""
import json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.normpath(os.path.join(HERE, "../../src/world/runs"))
def se(per):
    rng = random.Random(0); n = len(per); vals = []
    for _ in range(10000):
        s = sum(per[rng.randrange(n)] for _ in range(n)); vals.append(s / (4 * n))
    m = sum(vals) / len(vals); return (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
out = {}
for name, p in [("robin-sft", os.path.join(W, "eval_robin-sft.json")), ("nomask", os.path.join(HERE, "out/eval_nomask.json"))]:
    per = json.load(open(p))["per_prompt_all_three"]
    out[name] = {"all_three": sum(per) / (4 * len(per)), "se_over_prompts": round(se(per), 4)}
json.dump(out, open(os.path.join(HERE, "out/bootstrap.json"), "w"), indent=1)
print(out)
