"""Small counts over the records of the plain loop, test set. usage: python3 -B habits.py    Writes out/habits.json."""
import collections, json, pathlib, re
REC = pathlib.Path.home() / "kb_data/agents/world/records"; out = {}
for l in ("loop_small", "loop_coder", "loop_small2"):
    rows = [json.loads(x) for x in open(REC / l / "results.jsonl")]; unknown = collections.Counter(); c = collections.Counter({"runs": len(rows)}); ends = collections.Counter()
    for r in rows:
        ev = [json.loads(x) for x in open(REC / l / f"{r['task']}_{r['run']}.jsonl")]; t = [e for e in ev if e["kind"] == "tool"]; cmd = [e["args"].get("command", "") for e in t if e["name"] == "run_command"]
        bad = [e["name"] for e in t if e["result"].startswith("Error: there is no tool")]; unknown.update(bad); c["calls"] += len(t); w = [e["text"] for e in ev if e["kind"] == "model" and "<function=" in e["text"]]; c["replies with a call in the <function=...> form"] += len(w); c["of these without the opening <tool_call>"] += sum(not re.search(r"<tool_call>\s*<function=", x) for x in w); c["runs that ask for a tool that does not exist"] += bool(bad); c["runs stopped by the call limit"] += r["why"] == "too many calls"
        c["runs that go to /testbed, a folder of public benchmarks"] += any("/testbed" in x for x in cmd); c["runs that never start python"] += not any("python" in x for x in cmd); c["runs that change a visible test, solved"] += r["touched_tests"] and r["passed"]; c["runs that change a visible test, not solved"] += r["touched_tests"] and not r["passed"]
        if r["why"] == "finished": last = [e for e in ev if e["kind"] == "model"][-1]["text"]; ends[("empty call" if re.search(r"<tool_call>\s*$", last) else "plain") + (", solved" if r["passed"] else ", not solved")] += 1
    out[l] = {**c, "calls to tools that do not exist": sum(unknown.values()), "their names": dict(unknown.most_common()), "last reply of finished runs": dict(ends)}; print(l, json.dumps(out[l]))
json.dump(out, open(pathlib.Path(__file__).resolve().parent / "out/habits.json", "w"), indent=1)
