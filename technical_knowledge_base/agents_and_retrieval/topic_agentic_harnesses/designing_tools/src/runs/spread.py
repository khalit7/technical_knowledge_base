"""How far apart are batches of the unchanged finch? No model. usage: python3 -B spread.py <folder with the records of the lessons: world/ l3/ l5/>   Reads only, writes out_spread.json.
Batches on the 46 test tasks: the course's first run (seeds 1 to 5), lesson 3 again (6 to 10), lesson 5 (11 to 15), lesson 3's fresh run (11 to 15). On the ten practice tasks: lesson 3 (1 to 5), lesson 5 (11 to 15), the course's first run (1 to 3)."""
import collections, json, math, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = pathlib.Path(sys.argv[1])
def flat(d):
    out = {}
    for r in map(json.loads, open(R / d / "results.jsonl")): out[r["task"], r["run"]] = (int(r["passed"]), r["tokens_in"], [e["text"] for e in map(json.loads, open(R / d / f"{r['task']}_{r['run']}.jsonl")) if e["kind"] == "model"], r["made"])
    return out
def five(d):
    out = {}
    for f in (R / d).glob("*_*.json"): r = json.loads(f.read_text()); b = r["begin"]; out[r["task"], r["run"]] = (int(b["state"]["passed"]), b["tokens_in"], [e["text"] for e in b["events"] if e["kind"] == "model"], r["made"])
    return out
B = {"first run": {k: v for k, v in flat("world/records/loop_small").items() if k[1] <= 5}, "again": flat("l3/records/test_plain"), "lesson 5": five("l5/records/main_test"), "fresh": flat("l3/records/fresh_plain")}
P = {"lesson 3": flat("l3/records/practice_plain"), "lesson 5": five("l5/records/main_practice"), "first run": flat("world/records/prac_small")}
def total(D): return {"solved": sum(v[0] for v in D.values()), "of": len(D), "tokens read": sum(v[1] for v in D.values()), "seeds": sorted({k[1] for k in D})}
def expected(Ds, per=5):
    """What chance within a task alone gives: 95 percent of the pairs of two equal batches lie within this."""
    c = collections.defaultdict(list); [c[k[0]].append(v) for D in Ds for k, v in D.items()]
    a = math.sqrt(2 * sum(per * st.variance([v[0] for v in x]) for x in c.values())); t = math.sqrt(2 * sum(per * st.variance([v[1] for v in x]) for x in c.values())) / sum(per * st.mean([v[1] for v in x]) for x in c.values())
    return {"points": 196 * a / (per * len(c)), "tokens, percent": 196 * t}
made = lambda D: {k[0]: v[3] for k, v in D.items()}
assert all(made(D) == made(B["first run"]) for D in B.values()) and all(made(D) == made(P["lesson 3"]) for D in P.values()), "not the same tasks"
tk = [total(D)["tokens read"] for D in B.values()]
out = {"test": {n: total(D) for n, D in B.items()}, "practice": {n: total(D) for n, D in P.items()}, "test, largest tokens over smallest": max(tk) / min(tk),
       "expected, 230 tries": expected([B["first run"], B["again"], B["fresh"]]), "expected, 50 tries": expected(P.values()), "fresh tries equal to lesson 5's": sum(B["fresh"][k][2] == B["lesson 5"][k][2] for k in B["fresh"])}
(H / "out_spread.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
