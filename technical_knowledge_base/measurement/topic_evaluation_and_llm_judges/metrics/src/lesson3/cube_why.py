"""Why all three is close to (word use)^3 (section 3's aside): a chain of four numbers per checkpoint.
  cube      (overall word use)^3
  req_cube  mean over requests of (that request's word use)^3      requests differ in difficulty: raises it
  req_prod  mean over requests of r1 * r2 * r3 (each word's rate over the request's 4 answers)
                                                                   words within a request differ: lowers it
  measured  the all-three rate                                     dependence between words within a request
Also: how many of the 100 checkpoints sit below the cube (out/robin.json "cube"). Writes out/cube_why.json."""
import json, os
from robin import D, SRC, load, words, C, mean

H = os.path.dirname(os.path.abspath(__file__))
res = {}
for name in ["robin-sft", "robin-dpo", "robin-grpo"]:
    per = {}
    for p, t in load(SRC[name]):
        per.setdefault(p, []).append(C.words_used(words[p], t))
    wu = mean([sum(u) / 3 for us in per.values() for u in us])
    rq_cube, rq_prod, meas = [], [], []
    for us in per.values():
        r = [mean([u[j] for u in us]) for j in range(3)]
        rq_cube.append((sum(r) / 3) ** 3); rq_prod.append(r[0] * r[1] * r[2]); meas.append(mean([int(all(u)) for u in us]))
    res[name] = {"wu": wu, "cube": wu ** 3, "req_cube": mean(rq_cube), "req_prod": mean(rq_prod), "measured": mean(meas),
                 "within_dependence": mean(meas) - mean(rq_prod)}
cube = json.load(open(os.path.join(H, "out/robin.json")))["cube"]
res["below_cube"] = sum(c["all3"] < c["wu"] ** 3 for c in cube); res["n"] = len(cube)
json.dump(res, open(os.path.join(H, "out/cube_why.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
