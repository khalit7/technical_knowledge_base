"""Standard error of the all-three share with each request's 4 answers as one group (they share a request), for Advanced A4.
CPU only, reads the saved answers dpo_runs.py wrote; writes out/clustered_se.json."""
import json, math, os, sys
sys.path.insert(0, "../../src/world"); sys.path.insert(0, ".")
import common as C
import dpo_runs as R

W = R.heldout_words()
res = {}
for n in ["robin-sft", "robin-dpo", "seed1", "seed2"]:
    T = json.load(open(os.path.join(R.BIG, f"answers_{n}.json")))["texts"]
    s = [all(C.words_used(W[j // 4], t)) for j, t in enumerate(T)]
    p = sum(s) / len(s)
    per = [sum(s[4 * i:4 * i + 4]) / 4 for i in range(len(s) // 4)]
    m = sum(per) / len(per)
    se_g = math.sqrt(sum((x - m) ** 2 for x in per) / (len(per) - 1) / len(per))
    res[n] = {"all_three": p, "se_independent": round(math.sqrt(p * (1 - p) / len(s)), 4), "se_by_request": round(se_g, 4)}
json.dump(res, open("out/clustered_se.json", "w"), indent=1)
print(res)
