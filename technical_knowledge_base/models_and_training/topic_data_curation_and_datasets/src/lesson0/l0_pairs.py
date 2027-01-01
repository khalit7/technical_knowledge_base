"""Gaps between two recipes with the course's rule (lesson 2, section 4): gap of the means, pooled spread of the two recipes'
seeds (sd with n-1), never below the measure's floor (FineWeb rows' 3-seed spread), gap in spreads; 3 or more is real.
Run from src/: python3 lesson0/l0_pairs.py  ->  lesson0/l0_pairs.json   (pairs that lack runs are skipped)"""
import json, math, statistics as S
r = json.load(open("world/numbers.json"))["runs"]
try:                                   # runs newer than numbers.json (lesson 0's raw_en) are read from their result.json
    import os, glob
    for f in glob.glob(os.path.expanduser("~/kb_data/data/world/runs/raw_en_s*/result.json")):
        j = json.load(open(f)); r.setdefault(j["name"], {"final": j["final"]})
except Exception: pass
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}
PAIRS = [("first_noqual", "first_wet"),          # what extraction buys: the same stages on trafilatura's text against WET text
         ("raw_en", "raw"),                      # the language part
         ("first_noqual", "raw_en")]             # the rest of the cleaning
def seeds(p, k): return [r[x]["final"][k] for x in sorted(r) if x.rsplit("_s", 1)[0] == p and x.rsplit("_s", 1)[1].isdigit()]
out = {}
for a_, b_ in PAIRS:
    if not seeds(a_, "sciq_acc") or not seeds(b_, "sciq_acc"): continue
    row = {}
    for k in FLOOR:
        a, b = seeds(a_, k), seeds(b_, k)
        p = math.sqrt(((len(a) - 1) * S.stdev(a) ** 2 + (len(b) - 1) * S.stdev(b) ** 2) / (len(a) + len(b) - 2))
        u = max(p, FLOOR[k]); g = S.mean(a) - S.mean(b)
        row[k] = dict(n=[len(a), len(b)], means=[round(S.mean(a), 4), round(S.mean(b), 4)], gap=round(g, 4), pooled=round(p, 4), used=round(u, 4), in_spreads=round(g / u, 1))
    out[f"{a_} against {b_}"] = row
json.dump(out, open("lesson0/l0_pairs.json", "w"), indent=1)
for n, row in out.items(): print(n, {k: (v["means"], v["in_spreads"]) for k, v in row.items()})
