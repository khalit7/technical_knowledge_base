"""Lesson 1's program (one round trip, then the end) with finch's three tools, on a task that needs more. usage: python3 -B demo_one.py <task> [seed]    Prints one JSON line: the two replies, the result between them, and whether the project has changed."""
import json, pathlib, sys
W = pathlib.Path(__file__).resolve().parents[3] / "src/world"; sys.path.insert(0, str(W))
import finch, sandbox
name, seed = sys.argv[1], int((sys.argv + ["21"])[2]); task = next(t for t in json.loads((W / "out/tasks.json").read_text()) if t["name"] == name)
project = sandbox.copy_project(pathlib.Path.home() / "kb_data/agents/world/tasks" / name / "start"); files = lambda: {str(p): p.read_bytes() for p in project.rglob("*") if p.is_file()}; before = files()
s = finch.Settings(model="small", seed=seed, extra={"chat_template_kwargs": {"enable_thinking": False}}); tools = [finch.TOOLS[t] for t in s.tools]
messages = [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": task["text"]}]
first = finch.ask_model(messages, s, tools)["text"]; calls = finch.find_calls(first); results = [finch.act(n, a, project, s)["result"] for n, a in calls]
messages += [{"role": "assistant", "content": first}] + [{"role": "tool", "content": r} for r in results]; second = finch.ask_model(messages, s, tools)["text"]
print(json.dumps({"task": name, "seed": seed, "first": first, "results": results, "second": second, "changed": files() != before}))
