"""Counts the fresh run (runs 11 to 15) of the full descriptions and the plain finch, no model. usage: python3 -B count_fresh.py   Reads records/fresh_full and records/fresh_plain, writes out_fresh.json. The reading was fixed before the run: FRESH_PLAN.md."""
import json
import count3 as c
c.FOLDER = lambda which, s: c.HERE / "records" / f"{'fresh' if s in ('full', 'plain') and which == 'test' else which}_{s}"
F, P = c.load("test", "full"), c.load("test", "plain")
assert {r["run"] for r in F + P} == set(range(11, 16)), "not the fresh runs"
out = {"full": {**c.summary(F), "against plain": c.compare(F, P)}, "plain": c.summary(P), "seeds": [11, 15]}
(c.HERE / "out_fresh.json").write_text(json.dumps(out, indent=1))
v = out["full"]["against plain"]; print(out["full"]["solved"], out["plain"]["solved"], v, out["full"]["counts"], out["plain"]["counts"], out["full"]["middle"], out["plain"]["middle"], sep="\n")
