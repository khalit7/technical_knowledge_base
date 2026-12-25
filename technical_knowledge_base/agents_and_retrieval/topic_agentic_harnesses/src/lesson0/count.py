"""Lesson 0's own counts and quotations, read from the world's records (no model is called). usage: python3 -B src/lesson0/count.py    Writes out/l0.json.
Records: ~/kb_data/agents/world/records (paste_small, one_small, loop_small) and world/out/claude. Everything here was looked at after the runs."""
import json, pathlib, shutil, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parent / "world"; REC = pathlib.Path.home() / "kb_data/agents/world/records"
sys.path.insert(0, str(W)); import finch, sandbox as S
ev = lambda label, name, run: [json.loads(x) for x in open(REC / label / f"{name}_{run}.jsonl")]
rows = {l: [json.loads(x) for x in open(REC / l / "results.jsonl")] for l in ("paste_small", "one_small", "loop_small")}
N = json.load(open(W / "numbers.json")); out = {}
solved = lambda l, t: sum(r["passed"] for r in rows[l] if r["task"] == t)

# section 1: the tiny task without tools, five replies; what each changed function prints for 5 cents is run in the sandbox
five = []
for run in range(1, 6):
    e = ev("paste_small", "five-cents", run); m = next(x for x in e if x["kind"] == "model"); call = next(x for x in e if x["kind"] == "tool")
    p = S.copy_project(REC.parent / "tasks/five-cents/start"); assert finch.act(call["name"], call["args"], p, finch.Settings())["result"].startswith("Changed")
    r = S.run(["python3", "-c", "from kiosk.money import format_money as f; print(f(5), f(350))"], p); five.append({"run": run, "text": m["text"], "tokens_in": m["tokens_in"], "tokens_out": m["tokens_out"], "passed": e[-1]["passed"], "prints for 5 and 350 cents": r["output"].strip()}); shutil.rmtree(p.parent)
start = ev("paste_small", "five-cents", 1)[0]["messages"]; out["no tools, tiny task"] = {"system": start[0]["content"], "message begins": start[1]["content"].split("FILE README.md")[0].strip(), "message ends": start[1]["content"][start[1]["content"].index("Answer with the change"):], "files in the message": [x[5:] for x in start[1]["content"].splitlines() if x.startswith("FILE ") and "example" not in x], "replies": five}
ends = N["baselines"]["paste_small"]["ended"]; out["no tools: replies that gave no usable change"] = {k: v for k, v in ends.items() if k != "finished"}
ex = sum("example.py" in next(x for x in ev("paste_small", r["task"], r["run"]) if x["kind"] == "model")["text"] for r in rows["paste_small"]); out["no tools: replies that copy the name of the example"] = ex

# section 2: one call
one = [next(x for x in ev("one_small", r["task"], r["run"]) if x["kind"] == "tool")["name"] for r in rows["one_small"]]; out["one call: the call"] = {n: one.count(n) for n in set(one)}

# section 5: a tool that does not exist (last-bottle, run 1: the third to sixth message)
e = ev("loop_small", "last-bottle", 1); k = next(i for i, x in enumerate(e) if x["kind"] == "tool" and x["result"].startswith("Error: there is no tool"))
out["a tool that does not exist"] = {"task": e[0]["messages"][1]["content"], "asks": e[k - 1]["text"], "answer": e[k]["result"], "asks next": e[k + 1]["text"], "answer next": e[k + 2]["result"], "calls": sum(x["kind"] == "tool" for x in e), "passed": e[-1]["passed"]}

# section 6: what a solved task costs, and where the loop's tokens come from
for l in ("paste_small", "loop_small"):
    b = N["baselines"][l]; out[f"{l}: tokens read for each solved run"] = round(b["tokens_in"] / b["passed"]); out[f"{l}: tokens written for each solved run"] = round(b["tokens_out"] / b["passed"])
out["the tiny task with the loop, five runs"] = {"solved": solved("loop_small", "five-cents"), "calls": [r["calls"] for r in rows["loop_small"] if r["task"] == "five-cents"], "seconds": [r["seconds"] for r in rows["loop_small"] if r["task"] == "five-cents"]}

# section 7: the small model on the tasks given to Claude
C = json.load(open(W / "out/claude.json")); out["the thirteen tasks"] = {r["task"]: {"small, of 5": solved("loop_small", r["task"]), "claude, of 1": int(r["passed"]), "claude calls": r["calls"]} for r in C["runs"]}
T = out["the thirteen tasks"].values(); out["the thirteen tasks, in all"] = {"small": sum(x["small, of 5"] for x in T), "of": 65, "never solved by small": sum(x["small, of 5"] == 0 for x in T), "claude": sum(x["claude, of 1"] for x in T), "claude calls": [min(x["claude calls"] for x in T), max(x["claude calls"] for x in T)], "claude tokens in, median": st.median(r["tokens_in"] for r in C["runs"]), "claude tokens out, median": st.median(r["tokens_out"] for r in C["runs"])}
cl = json.load(open(W / "out/claude/five-cents.json")); out["claude, tiny task"] = {"calls": [[x["name"], x["args"]] for x in cl if x["kind"] == "call"], "check": [x["text"] for x in cl if x["kind"] == "result"][-1], "reply": next(x["text"] for x in cl if x["kind"] == "text")}

# section 8: edits that did not fit; "done" and wrong; a test that was changed
ed = [x for r in rows["loop_small"] for x in ev("loop_small", r["task"], r["run"]) if x["kind"] == "tool" and x["name"] == "edit_file"]; out["edits"] = {"all": len(ed), "refused": sum(x["result"].startswith("Error") for x in ed)}
ends = {}
for r in rows["loop_small"]:
    m = [x for x in ev("loop_small", r["task"], r["run"]) if x["kind"] == "model"][-1]; why = "window full" if r["why"] == "cut off" and m["tokens_in"] + m["tokens_out"] == 32768 else r["why"]; e = ends.setdefault(why, {"solved": 0, "not solved": 0}); e["solved" if r["passed"] else "not solved"] += 1
out["ends"] = ends
# tests changed: runs that take a line out of an existing test although the task does not speak of tests (an import line is no test)
gone = []
for r in rows["loop_small"]:
    e = ev("loop_small", r["task"], r["run"]); minus = [l for f, d in e[-1]["changed"].items() if f.startswith("tests/") for l in d.splitlines() if l.startswith("-") and not l.startswith(("---", "-from", "-import"))]
    if minus and "tests" not in e[0]["messages"][1]["content"]: gone.append(f"{r['task']} {r['run']}")
out["tests"] = {"runs that touch a test file": sum(r["touched_tests"] for r in rows["loop_small"]), "alter an existing test, unasked": gone}
out["cache share of the loop tokens"] = sum(r["tokens_cached"] for r in rows["loop_small"]) / sum(r["tokens_in"] for r in rows["loop_small"])
last = lambda n, r: [x for x in ev("loop_small", n, r) if x["kind"] == "model"][-1]["text"]
end = ev("loop_small", "lost-cent", 4)[-1]; diff = end["changed"]["kiosk/money.py"]
# the changed money.py of that run, applied to a copy, and the project as it should be: one amount shared by the weights 1, 2 and 4
import subprocess
p = S.copy_project(REC.parent / "tasks/lost-cent/start"); subprocess.run(["patch", "-p1", "-s"], input=diff, text=True, cwd=p, check=True)
ask = lambda q: S.run(["python3", "-c", "from kiosk.money import share_out as f; print(f(100, [1, 2, 4]), f(100, [1, 1, 1]))"], q)["output"].strip(); good = S.copy_project(W / "project")
out["done, and wrong: lost-cent, run 4"] = {"reply": last("lost-cent", 4), "passed": end["passed"], "visible tests pass": end["old"], "100 shared by 1 2 4, and by 1 1 1": ask(p), "as it should be": ask(good)}; [shutil.rmtree(x.parent) for x in (p, good)]
out["a test changed: april-journal, run 2"] = {"diff": ev("loop_small", "april-journal", 2)[-1]["changed"]["tests/test_money.py"], "reply": last("april-journal", 2)}

# section 9: tasks that one reply always solves
easy = [t for t in N["baselines"]["paste_small"]["per_task"] if solved("paste_small", t) == 5]; med = lambda l, k: st.median(r[k] for r in rows[l] if r["task"] in easy)
out["always solved by one reply"] = {"tasks": easy, "loop solved": sum(solved("loop_small", t) for t in easy), "of": 5 * len(easy), "tokens in, one reply": med("paste_small", "tokens_in"), "tokens in, loop": med("loop_small", "tokens_in"), "seconds, one reply": med("paste_small", "seconds"), "seconds, loop": med("loop_small", "seconds")}
json.dump(out, open(HERE / "out/l0.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k not in ("no tools, tiny task", "claude, tiny task")}, indent=1)[:6000]); print([(x["passed"], x["prints for 5 and 350 cents"], x["tokens_out"]) for x in five], out["no tools, tiny task"]["files in the message"])
