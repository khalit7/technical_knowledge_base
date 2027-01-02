"""hase_perfact.py: lesson 13, Hase et al.'s per-fact test on magpie (review v1, item 5).
For every fact that was both traced (trace_s<seed>.json: restoring block 1's feed-forward output at every piece of the
name, share of the gap) and edited (rome_s<seed>_hi.json), the Pearson correlation across facts between the tracing
share and the edit's success (held-out paraphrase; also efficacy) with the edit made in block 1, 3 or 5.
Hase et al. (2301.04213) found this correlation near zero on GPT-J. Writes out/hase.json. CPU, seconds."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
def corr(a, b):
    n = len(a); ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else None
res = {"seconds": 0, "seeds": {}}
for s in range(3):
    R = {p["id"]: p for p in json.load(open(f"{O}/rome_s{s}_hi.json"))["people"]}
    T = [q for q in json.load(open(f"{O}/trace_s{s}.json"))["people"] if q.get("id") in R]
    x = [q["mlp_out"][0] for q in T]
    res["seeds"][s] = dict(n=len(T), **{f"r_para_held_b{b}": corr(x, [R[q["id"]]["edits"][b]["para_held"] for q in T]) for b in ("1", "3", "5")},
                           **{f"r_efficacy_b{b}": corr(x, [R[q["id"]]["edits"][b]["efficacy"] for q in T]) for b in ("1", "3", "5")})
json.dump(res, open(f"{O}/hase.json", "w"), indent=1); print(json.dumps(res["seeds"], indent=1))
