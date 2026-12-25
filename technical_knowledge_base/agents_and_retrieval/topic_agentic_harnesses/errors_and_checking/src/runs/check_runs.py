"""Lesson 5: one beginning, several endings (plan_before_the_runs.md). The world's code is used, never changed.
usage: python3 -B check_runs.py main practice                    one beginning, then both wordings of look
       python3 -B check_runs.py main test 1|2                      one beginning, then the endings kept, own, look (in that wording)
       python3 -B check_runs.py first practice|test 1|2            the wish for a test first is added to the task
       python3 -B check_runs.py all|say                           an added ending, from the beginnings of main_test
Writes records/<name>/<task>_<run>.json: {task, run, begin: {...}, ends: {way: [...]}}; what is there is skipped."""
import ast, dataclasses, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path(os.environ.get("WORLD", pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world")); sys.path.insert(0, str(W))
import build_tasks as B, finch, runner, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/world"
SEEDS, SIDE = range(11, 16), 16
s0 = finch.Settings(model="small", server="http://127.0.0.1:8020/v1", extra={"chat_template_kwargs": {"enable_thinking": False}})
LOOK = {1: "Before you finish: look at your change once more. Is it right, and is it complete? If not, repair it now. Do not run anything. If it is right, say so in one sentence.",
        2: "Review your work and find problems with it. If there are any, repair them now. Do not run anything."}
FIRST = {1: "First add a test for this to the fitting file in tests/, run it and see it fail. Then change the code until the test passes.",
         2: "Before you change any code, write a test that shows what is asked for. Take it from the task and RULES.md, not from what the code does now. Run it: it must fail. Then change the code until it passes."}
BACK = "Not finished: the tests fail.\n"


NO = ("Not now: this is a review without running anything.", "Nothing can be run during this review. You can still read and edit files. When the review is finished, answer in one sentence without a call.")


def go(messages, project, calls_made, s, events, refuse=(), no=NO[0]):
    """finch's loop (finch.work) from any point: (why it ended, calls made so far)."""
    tools = [finch.TOOLS[t] for t in s.tools]
    while True:
        try: reply = finch.ask_model(messages, s, tools)
        except urllib.error.HTTPError as err:
            why = err.read().decode("utf-8", "replace")
            if "context length" in why: return "window full", calls_made
            raise RuntimeError(why[:300])
        events.append({"kind": "model", **reply}); messages.append({"role": "assistant", "content": reply["text"]})
        calls = finch.find_calls(reply["text"])
        if not calls: return ("cut off" if reply["finish"] == "length" else "finished"), calls_made
        for name, args in calls:
            if calls_made == s.most_calls: return "too many calls", calls_made
            calls_made += 1
            done = {"result": no, "seconds": 0} if name in refuse else finch.act(name, args, project, s)
            events.append({"kind": "tool", "name": name, "args": args, **done}); messages.append({"role": "tool", "content": done["result"]})


def methods(folder):
    """{file.test: its code}, to see which existing tests were altered."""
    out = {}
    for p in sorted((folder / "tests").glob("*.py")):
        try: tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError: out[p.name] = "broken"; continue
        for c in ast.walk(tree):
            if isinstance(c, ast.FunctionDef) and c.name.startswith("test"): out[f"{p.name}.{c.name}"] = ast.dump(c)
    return out


def tests(project, start=None):
    """Runs the tests in a copy, so that nothing is left behind. start: with the tests as they were at the start."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_t_")); w = S.copy_project(project, tmp)
    try:
        if start: shutil.rmtree(w / "tests", ignore_errors=True); shutil.copytree(start / "tests", w / "tests")
        return S.run(["python3", "-m", "unittest"], w)
    finally: shutil.rmtree(tmp, ignore_errors=True)


def state(name, project):
    """Everything we want to know about the project at this moment."""
    start = BIG / "tasks" / name / "start"; h = B.hidden(project, name); a, b = methods(start), methods(project)
    return {"passed": h["passed"], "hidden": h["hidden"], "old": h["old"], "kept_ok": tests(project, start)["code"] == 0, "own_ok": tests(project)["code"] == 0,
            "tests_altered": sorted(k for k in a if b.get(k) != a[k]), "tests_added": sorted(k for k in b if k not in a), "changed": runner.changes(start, project)}


def cost(events, frm=0):
    m = [e for e in events[frm:] if e["kind"] == "model"]
    return {"replies": len(m), "tokens_in": sum(e["tokens_in"] for e in m), "tokens_out": sum(e["tokens_out"] for e in m), "seconds": round(sum(e["seconds"] for e in events[frm:]), 2)}


def try_one(t, run, ways, first):
    name = t["name"]; start = BIG / "tasks" / name / "start"; s = dataclasses.replace(s0, seed=run); tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_"))
    try:
        project = S.copy_project(start, tmp); task = t["text"] + ("\n\n" + FIRST[first] if first else "")
        messages = [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": task}]; events = []
        why, calls = go(messages, project, 0, s, events)
        out = {"task": name, "run": run, "made": t["made"], "text": task, "begin": {"why": why, "calls": calls, **cost(events), "state": state(name, project), "events": events}, "ends": {}}
        for way in ways if why == "finished" else ():
            copy = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = S.copy_project(project, copy); m, n, w, steps = list(messages), calls, why, []
            try:
                for k in range(1 if way.startswith("look") else 3):
                    if w != "finished": break
                    if way.startswith("look"): say = LOOK[int(way[4:])]
                    else:
                        r = tests(p, start if way == "kept" else None)
                        if r["code"] == 0: break
                        say = BACK + r["output"][-3000:]
                    ev = []; m.append({"role": "user", "content": say}); before = n
                    w, n = go(m, p, n, s, ev, refuse=("run_command",) if way.startswith("look") else ())
                    steps.append({"said": say, "why": w, "calls": n - before, **cost(ev), "state": state(name, p), "events": ev})
                out["ends"][way] = steps
            finally: shutil.rmtree(copy, ignore_errors=True)
        return out
    finally: shutil.rmtree(tmp, ignore_errors=True)


def again(name, record, tmp):
    """The project as it was at the first "done": the kept differences put on a fresh copy, checked."""
    start = BIG / "tasks" / name / "start"; p = S.copy_project(start, tmp); want = record["begin"]["state"]["changed"]
    for f, d in want.items(): subprocess.run(["patch", "-s", "-p1", "--no-backup-if-mismatch"], cwd=p, input=d.encode(), capture_output=True)
    if runner.changes(start, p) == want: return p
    shutil.rmtree(p); p = S.copy_project(start, tmp)        # a file without a last line end, for example: carry out the calls again, in the sandbox
    for e in record["begin"]["events"]:
        if e["kind"] == "tool": finch.act(e["name"], e["args"], p, s0)
    if runner.changes(start, p) != want: raise RuntimeError("the project could not be built again")
    return p


def more(record, way):
    """The ending `all` or `say`, from the beginning kept in main_test. Written into records/<way>_test."""
    name, s = record["task"], dataclasses.replace(s0, seed=record["run"]); tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_"))
    try:
        steps = []; b = record["begin"]
        if b["why"] == "finished":
            p = again(name, record, tmp); m = [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": record["text"]}]
            m += [{"role": "assistant", "content": e["text"]} if e["kind"] == "model" else {"role": "tool", "content": e["result"]} for e in b["events"]]; w, n = "finished", b["calls"]
            for k in range(3 if way == "all" else 1):
                if w != "finished": break
                if way == "all":
                    r = tests(p, B.PROJECT)
                    if r["code"] == 0: break
                say = BACK + r["output"][-3000:] if way == "all" else LOOK[2]; ev = []; m.append({"role": "user", "content": say}); before = n
                w, n = go(m, p, n, s, ev, refuse=() if way == "all" else ("run_command",), no=NO[1]); steps.append({"said": say, "why": w, "calls": n - before, **cost(ev), "state": state(name, p), "events": ev})
        return {"task": name, "run": record["run"], "ends": {way: steps}}
    finally: shutil.rmtree(tmp, ignore_errors=True)


def main_more(way):
    src, folder = HERE / "records/main_test", HERE / f"records/{way}_test"; folder.mkdir(exist_ok=True); bad = []; begin = time.time()
    def one(p):
        q = folder / p.name
        if q.exists(): return
        try: out = more(json.loads(p.read_text()), way)
        except Exception as err: bad.append(f"{p.stem}: {type(err).__name__}: {err}"); return
        q.with_suffix(".part").write_text(json.dumps(out)); q.with_suffix(".part").rename(q)
    with ThreadPoolExecutor(SIDE) as ex: list(ex.map(one, sorted(src.glob("*_*.json"))))
    print(f"{way}_test: {len(list(folder.glob('*_*.json')))} of 230, {time.time() - begin:.0f} s"); [print("NOT DONE", x) for x in bad[:10]]; sys.exit(len(list(folder.glob("*_*.json"))) != 230)


def main():
    kind, which = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    label = f"{kind}_{which}" + (f"_{n}" if which == "practice" and n else ""); folder = HERE / "records" / label; folder.mkdir(parents=True, exist_ok=True)
    about = {"settings": json.loads(json.dumps(dataclasses.asdict(s0))), "world": runner.CODE, "wording": n, "text": (LOOK if kind == "main" else FIRST).get(n), "seeds": list(SEEDS)}
    f = folder / "about.json"
    if f.exists() and json.loads(f.read_text()) != about: raise SystemExit(label + " was made with other settings")
    f.write_text(json.dumps(about, indent=1)); tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]
    jobs = [(t, r) for r in SEEDS for t in tasks if not (folder / f"{t['name']}_{r}.json").exists()]; begin = time.time(); bad = []
    def one(j):
        t, r = j
        try: out = try_one(t, r, () if kind == "first" else ("look1", "look2") if which == "practice" else ("kept", "own", f"look{n}"), n if kind == "first" else 0)
        except Exception as err: bad.append(f"{t['name']}_{r}: {type(err).__name__}: {err}"); return
        p = folder / f"{t['name']}_{r}.json"; p.with_suffix(".part").write_text(json.dumps(out)); p.with_suffix(".part").rename(p)
    with ThreadPoolExecutor(SIDE) as ex: list(ex.map(one, jobs))
    have = len(list(folder.glob("*_*.json"))); print(f"{label}: {have} of {len(tasks) * len(SEEDS)}, {len(jobs)} new, {time.time() - begin:.0f} s"); [print("NOT DONE", x) for x in bad[:10]]
    sys.exit(have != len(tasks) * len(SEEDS))


if __name__ == "__main__": main_more(sys.argv[1]) if sys.argv[1] in ("all", "say") else main()
