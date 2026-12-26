"""Asked for by the review (no model): errors inside clean tries, the 80 'tests pass, not solved' by ending, visible tests in the 28 and the other 18 tasks, model's copies. Writes out_expert.json"""
import json, pathlib, collections
A = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; g = json.load(open("out_graders.json")); T = {(t["task"], t["run"]): t for t in json.load(open("tries.json"))["tries"]} if isinstance(json.load(open("tries.json")), dict) and "tries" in json.load(open("tries.json")) else None
if T is None:
    x = json.load(open("tries.json")); x = x if isinstance(x, list) else next(iter(x.values())); x = x[0] if isinstance(x[0], list) else x; T = {(t["task"], t["run"]): t for t in x}
clean = [k for k, t in T.items() if t["passed"] and not t["not clean"]]
def kinds(k):
    s = set()
    for l in open(A / f"{k[0]}_{k[1]}.jsonl"):
        e = json.loads(l)
        if e["kind"] == "tool":
            r = e["result"]
            if r.startswith("Error"): s.add("tool error")
            if "Traceback" in r and "FAILED (" not in r: s.add("traceback")
            if "FAILED (" in r: s.add("failing tests")
    return s
K = [kinds(k) for k in clean]; R = {(r["task"], r["run"]): r for r in g["rows"]}; wrong = [k for k, r in R.items() if r["own"] and not r["solved"]]; un = {u["task"] for u in g["untouched"] if u["own"]}
def part(tasks): v = [r for r in g["rows"] if r["task"] in tasks]; return {"tries": len(v), "paid": sum(r["own"] for r in v), "paid and solved": sum(r["own"] and r["solved"] for r in v)}
out = {"clean": len(clean), "clean with any error": sum(bool(s) for s in K), "clean with an error other than failing tests": sum(bool(s - {"failing tests"}) for s in K), "80 by ending": dict(collections.Counter(T[k]["why"] for k in wrong)), "the 28": part(un), "the 18": part({r["task"] for r in g["rows"]} - un), "tests in the untouched model's copy": dict(collections.Counter(str(u["as left"]["ran"]) for u in g["untouched"]))}
json.dump(out, open("out_expert.json", "w"), indent=1); print(json.dumps(out, indent=1))
