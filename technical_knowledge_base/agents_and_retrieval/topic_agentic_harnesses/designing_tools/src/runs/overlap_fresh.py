"""How many of the fresh plain runs (11 to 15) are, up to 30 calls, word for word a run that lesson 2 had already made with the same seed? No model. usage: python3 -B overlap_fresh.py <folder of lesson 2's records> [plain|full]   Reads only; compares every text the model wrote. Writes out_overlap.json when all 230 are there."""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; two = pathlib.Path(sys.argv[1]); which = (sys.argv[2:] or ["plain"])[0]
def said(f):
    out, calls = [], 0
    for x in open(f):
        e = json.loads(x)
        if e["kind"] == "model" and calls < 30: out.append(e["text"])
        if e["kind"] == "tool": calls += 1
    return out
mine = [json.loads(x) for x in open(H / "records" / f"fresh_{which}" / "results.jsonl")]; same = []; first = 0
for r in mine:
    n = f"{r['task']}_{r['run']}.jsonl"; a, b = said(H / "records" / f"fresh_{which}" / n), said(two / n); first += a[0] == b[0]
    if a == b: same.append(r)
out = {"runs": len(mine), "equal": len(same), "equal and solved": sum(r["passed"] for r in same), "same first reply": first, "solved": sum(r["passed"] for r in mine)}; print(out)
if len(mine) == 230 and which == "plain": (H / "out_overlap.json").write_text(json.dumps(out, indent=1))
