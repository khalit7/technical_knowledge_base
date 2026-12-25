"""Lesson 8 set-ups. World code unchanged: only its hook class is extended here, and the fixed path uses its functions.
usage: python3 -B run8.py <small|coder> <port> <seconds until no new try starts> <set> <seeds a-b> <setup> [setup ...]
setups: plain path1 path2 todo1 todo2 right wrong      set: practice test planted
Writes records/<model>/<setup>/<task>_<seed>.jsonl (every event). Can be started again: what is done is skipped."""
import dataclasses, fcntl, json, os, pathlib, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import abilities, build_tasks as B, finch, planted, runner, sandbox as S
BIG = pathlib.Path.home() / "kb_data/agents/world"; REC = pathlib.Path(os.environ.get("L8_RECORDS", HERE / "records")); LIMIT = 30

UPDATE = finch.tool("update_plan", "Write down your plan, or write it again when a step is done or the plan has changed. The newest plan is shown to you before every reply.",
                    plan="The whole plan, one step on each line. A line starts with [ ] when the step is still to do, and with [x] when it is done.")
ASK = "\nKeep a plan: write it with update_plan before you change anything, and write it again when a step is done."
NONE = "You have no plan yet. Write one with update_plan now, before you do anything else."
class TooMany(Exception): pass

class More(abilities.Abilities):
    def __init__(self, s, project, record):
        super().__init__(s, project, record); self.mode = (s.extra or {}).get("_mode", "plain"); self.plan, self.worked = "", 0
        if self.mode.startswith("todo"): self.tools = [UPDATE]
    def first_messages(self, system, task):
        return super().first_messages(system + ASK if self.mode.startswith("todo") else system, task)
    def view(self, messages):
        messages = super().view(messages)
        if self.plan: return messages + [{"role": "user", "content": "Your plan now:\n" + self.plan}]
        if self.mode == "todo2": return messages + [{"role": "user", "content": NONE}]
        return messages
    def act(self, name, args):
        if not self.mode.startswith("todo"): return None
        if name == "update_plan":
            if set(args) != {"plan"}: return {"result": "Error: update_plan needs exactly this argument, as text: plan.", "seconds": 0}
            self.plan = args["plan"].strip(); return {"result": "Plan written down.", "seconds": 0}
        if self.worked == LIMIT: raise TooMany
        self.worked += 1
abilities.Abilities = More

def ask(messages, s, tools, real=finch.ask_model):
    return real(messages, dataclasses.replace(s, extra={k: v for k, v in s.extra.items() if k != "_mode"}), tools)
finch.ask_model = ask

# ---- the fixed path
LEAD = """You are finch, a coding agent. You work on a small Python project. README.md describes it, RULES.md says how it should behave.
A program leads you through the work, one step at a time. Do only the step that you are asked for."""
FIND = "\n\nThe files of the project:\n{files}\n\nStep 1: find the place. Read the files that you need for this task, with read_file. You have one reply: ask for all of them in it."
CHANGE = "Step 2: make the change now, with edit_file. You have one reply: put all changes in it."
def listing(project, more):
    out = []
    for p in sorted(x for x in pathlib.Path(project).rglob("*") if x.is_file() and x.suffix in (".py", ".md", ".csv", ".log") and x.name != "__init__.py"):
        first = p.read_text(encoding="utf-8", errors="replace").split("\n")[0]; first = first.strip('" ') if first.startswith('"""') else ""
        out.append(f"{p.relative_to(project)}" + (f": {first}" if more and p.suffix == ".py" and first else ""))
    text = "\n".join(out)
    return text + ("\n\nRULES.md:\n" + (pathlib.Path(project) / "RULES.md").read_text() if more else "")

def path(task, project, s, record):
    """Three steps, always the same: find, change, test. The model writes two replies; the program chose what they are for."""
    messages = [{"role": "system", "content": LEAD}, {"role": "user", "content": task + FIND.format(files=listing(project, s.extra["_mode"] == "path2"))}]
    record({"kind": "start", "settings": dataclasses.asdict(s), "messages": list(messages), "tools": ["read_file, then edit_file"]}); calls = 0
    for step, tool in (("find", "read_file"), ("change", "edit_file")):
        if step == "change": messages.append({"role": "user", "content": CHANGE})
        one = dataclasses.replace(s, tools=(tool,))
        try: reply = ask(messages, one, [finch.TOOLS[tool]])
        except finch.urllib.error.HTTPError as err:
            why = err.read().decode("utf-8", "replace"); end = {"kind": "end", "why": "window full" if "context length" in why else "server error", "reply": why[:300], "calls": calls}; record(end); return end
        record({"kind": "model", "step": step, **reply}); messages.append({"role": "assistant", "content": reply["text"]})
        for name, args in finch.find_calls(reply["text"]):
            done = finch.act(name, args, project, one); calls += 1
            record({"kind": "tool", "step": step, "name": name, "args": args, **done}); messages.append({"role": "tool", "content": done["result"]})
    done = S.run(["python3", "-m", "unittest"], project)
    record({"kind": "check", "code": done["code"], "result": done["output"][-3000:]})
    end = {"kind": "end", "why": "path over", "reply": reply["text"], "calls": calls}; record(end); return end

def one(task, seed, mode, model, port):
    p = REC / model / mode / f"{task['name']}_{seed}.jsonl"
    if p.exists(): return
    extra = {"_mode": mode, **({"chat_template_kwargs": {"enable_thinking": False}} if model == "small" else {})}
    s = finch.Settings(model=model, server=f"http://127.0.0.1:{port}/v1", seed=seed, most_calls=90 if mode.startswith("todo") else LIMIT, extra=extra); ev, start = [], time.time()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); first = BIG / "tasks" / task["name"] / "start"; project = S.copy_project(first, tmp)
    text = task["text"] + (planted.text(task["name"], mode) if mode in ("right", "wrong") else "")
    try:
        try: end = (path if mode.startswith("path") else finch.work)(text, project, s, ev.append)
        except TooMany: end = {"kind": "end", "why": "too many calls", "reply": "", "calls": sum(e["kind"] == "tool" for e in ev)}; ev.append(end)
        if end["why"] == "server error": raise RuntimeError(end["reply"])
        score = B.hidden(project, task["name"]); ev.append({"kind": "score", **{k: score[k] for k in ("passed", "hidden", "old")}, "changed": runner.changes(first, project), "seconds": round(time.time() - start, 1), "made": task["made"]})
        p.parent.mkdir(parents=True, exist_ok=True); q = p.with_suffix(".part"); q.write_text("".join(json.dumps(e) + "\n" for e in ev)); q.rename(p)
    finally: shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    model, port, until, which, seeds, *modes = sys.argv[1:]; a, b = map(int, seeds.split("-")); t0 = time.time(); bad = []; n = [0]; kept = B.hold(fcntl.LOCK_SH)
    tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if (t["name"] in planted.P if which == "planted" else t["set"] == which)]
    assert len(tasks) == {"practice": 10, "test": 46, "planted": 12}[which]
    jobs = [(t, r, m) for r in range(a, b + 1) for m in modes for t in tasks if not (REC / model / m / f"{t['name']}_{r}.jsonl").exists()]
    def go(j):
        if time.time() - t0 > float(until): return
        try: one(*j, model, port); n[0] += 1
        except Exception as err: bad.append(f"{j[0]['name']} {j[1]} {j[2]}: {type(err).__name__}: {err}")
        if n[0] % 50 == 0: print(f"{time.time() - t0:.0f} s, {n[0]} of {len(jobs)}", flush=True)
    with ThreadPoolExecutor(16) as ex: list(ex.map(go, jobs))
    print(f"{model} {which} {seeds} {modes}: {n[0]} of {len(jobs)} done in {time.time() - t0:.0f} s, {len(bad)} failed", *bad[:10], sep="\n"); sys.exit(1 if bad else 3 if n[0] < len(jobs) else 0)
