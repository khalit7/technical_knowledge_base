"""Chooses the wording on the practice tasks by the rule of the plan. usage: choose.py look|first   Prints 1 or 2; details to stderr."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent / "records"; out = {}; what = sys.argv[1]
for n in (1, 2):
    rows = [json.loads(p.read_text()) for p in sorted((R / ("main_practice" if what == "look" else f"first_practice_{n}")).glob("*_*.json"))]
    if len(rows) != 50: raise SystemExit(f"{len(rows)} of 50")
    last = lambda r: (r["ends"].get(f"look{n}") or [r["begin"]])[-1] if what == "look" else r["begin"]
    out[n] = sum(last(r)["state"]["passed"] for r in rows); print(what, n, "solved", out[n], "at the first done", sum(r["begin"]["state"]["passed"] for r in rows), file=sys.stderr)
print(2 if out[2] > out[1] else 1)
