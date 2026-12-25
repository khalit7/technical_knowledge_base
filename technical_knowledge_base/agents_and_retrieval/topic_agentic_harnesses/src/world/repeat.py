"""Compares the pairs of repeat.sh. usage: python3 -B repeat.py <coder|small>    Adds to out/repeat.json."""
import json, pathlib, sys
REC = pathlib.Path.home() / "kb_data/agents/world/records"; OUT = pathlib.Path(__file__).resolve().parent / "out/repeat.json"; m = sys.argv[1]; out = json.loads(OUT.read_text()) if OUT.exists() else {}
def texts(label): return {p.stem: [json.loads(x)["text"] for x in open(p) if json.loads(x)["kind"] == "model"] for p in (REC / label).glob("*_1.jsonl")}
def cause(a, b):
    """What differed first in each pair: a tool's result (a time or a date in it, for example) or the model's own text."""
    out = {"nothing": 0, "a result": 0, "the model": 0}
    for p in (REC / a).glob("*_1.jsonl"):
        x, y = ([(e["kind"], e.get("text") or e.get("result") or "") for e in map(json.loads, open(REC / l / p.name)) if e["kind"] in ("model", "tool")] for l in (a, b)); d = next((u[0] for u, v in zip(x, y) if u != v), None); out["nothing" if d is None else "a result" if d == "tool" else "the model"] += 1
    return out
def passed(label): return {r["task"]: r["passed"] for r in map(json.loads, open(REC / label / "results.jsonl"))}
def pair(a, b):
    x, y, p, q = texts(a), texts(b), passed(a), passed(b); assert len(x) == len(y) == 10, (a, b, len(x), len(y))
    first = [next((i + 1 for i, (u, v) in enumerate(zip(x[t], y[t])) if u != v), None if len(x[t]) == len(y[t]) else min(len(x[t]), len(y[t])) + 1) for t in sorted(x)]
    return {"tasks": 10, "same to the last letter": first.count(None), "same first reply": sum(f != 1 for f in first), "first reply that differs": first, "what differed first": cause(a, b), "same verdict": sum(p[t] == q[t] for t in p)}
out[m] = {k: pair(f"rep_{m}_{l}_a", f"rep_{m}_{l}_b") for k, l in (("greedy, one at a time", "alone0"), ("greedy, ten side by side", "side0"), ("temperature 0.7, ten side by side", "side7"))}
out[m]["greedy, alone against side by side"] = pair(f"rep_{m}_alone0_a", f"rep_{m}_side0_a")
OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out[m]))
