"""The first pipeline with its quality top 10% (first, 3 seeds) against without it (first_noqual, 2 seeds): gap, pooled spread,
spread used (never below FineWeb rows' 3-seed floor) and gap in spreads, per measure; epochs at 160M from numbers.json.
Run from src/: python3 lesson0/l0_quality_gap.py  ->  lesson0/l0_quality_gap.json"""
import json, math, statistics as S
N = json.load(open("world/numbers.json")); r = N["runs"]
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}   # the course's floors, as l0_numbers.py
def seeds(p, k): return [r[x]["final"][k] for x in sorted(r) if x.rsplit("_s", 1)[0] == p]
out = {}
for k in ("bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"):
    a, b = seeds("first", k), seeds("first_noqual", k)
    p = math.sqrt(((len(a) - 1) * S.stdev(a) ** 2 + (len(b) - 1) * S.stdev(b) ** 2) / (len(a) + len(b) - 2))
    u = max(p, FLOOR[k]); g = S.mean(a) - S.mean(b)
    out[k] = dict(n=[len(a), len(b)], mean_q=round(S.mean(a), 4), mean_noq=round(S.mean(b), 4), gap=round(g, 4), pooled=round(p, 4), used=round(u, 4), in_spreads=round(g / u, 1))
out["epochs_at_160M"] = {x: N["recipes"][x].get("epochs_at_160M") for x in ("first", "first_noqual")}
json.dump(out, open("lesson0/l0_quality_gap.json", "w"), indent=1); print(json.dumps(out, indent=1))
