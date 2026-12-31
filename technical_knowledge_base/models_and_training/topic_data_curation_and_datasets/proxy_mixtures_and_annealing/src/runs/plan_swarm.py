"""Lesson 12: the swarm's mixes, fixed before any proxy runs. Writes work/swarm_mixes.json.
40 mixes drawn from a flat Dirichlet over the four sources (every mix of four weights summing to 1 equally likely; seed 12),
then the three plain baselines: natural shares (each source in proportion to its tokens), equal weights, and web only
(FineWeb rows as they come: web, qa and edu at their natural proportions, no Wikipedia).
usage: python -B plan_swarm.py   (after make_sources.py)"""
import json, os
import numpy as np
WORK = os.path.expanduser("~/kb_data/data/l12/work")
S = ["web", "qa", "edu", "wiki"]
src = json.load(open(os.path.join(WORK, "sources.json")))["sources"]
tok = {s: src[s]["tokens"] for s in S}
rng = np.random.default_rng(12)
mixes = [{"name": f"d{k:02d}", "kind": "dirichlet", "weights": dict(zip(S, map(float, w)))} for k, w in enumerate(rng.dirichlet(np.ones(4), 40))]
nat = {s: tok[s] / sum(tok.values()) for s in S}
fw = sum(tok[s] for s in S if s != "wiki")
mixes += [{"name": "natural", "kind": "baseline", "weights": nat},
          {"name": "equal", "kind": "baseline", "weights": {s: 0.25 for s in S}},
          {"name": "webonly", "kind": "baseline", "weights": {s: (tok[s] / fw if s != "wiki" else 0.0) for s in S}}]
for m in mixes:
    t = sum(m["weights"].values()); m["weights"] = {s: v / t for s, v in m["weights"].items()}
json.dump(mixes, open(os.path.join(WORK, "swarm_mixes.json"), "w"), indent=1)
for m in mixes: print(m["name"], {s: round(v, 3) for s, v in m["weights"].items()})
