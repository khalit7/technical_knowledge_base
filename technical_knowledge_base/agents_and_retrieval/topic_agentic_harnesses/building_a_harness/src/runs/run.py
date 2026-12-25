"""finch's loop in the set-ups of lesson 2, with the project kept after every call. World code unchanged; only its hook class is extended here.
usage: python3 -B run.py <set: practice|test> <seconds until no new try is started> <setup> [setup ...]    setups: long say1 say2 finish
Writes records/<setup>/<task>_<run>.jsonl and snaps/<task>/<hash>/work. Can be started again: what is done is skipped."""
import dataclasses, hashlib, json, os, pathlib, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import abilities, finch, sandbox as S
BIG = pathlib.Path.home() / "kb_data/agents/world"; HERE = pathlib.Path(__file__).resolve().parent; LOCK = threading.Lock(); LIMIT, SEEDS, REC = 60, range(11, 16), "records"
if os.environ.get("FRESH"): LIMIT, SEEDS, REC = 30, range(26, 31), "records2"     # the one fresh run (fresh_plan.md)
SAY = {"say1": "Not carried out: you made exactly this call before, and nothing in the project has changed since. The result is the same, it stands above. Do something else, or finish.",
       "say2": "You made exactly this call before, and nothing in the project has changed since, so the result is the same. If you are stuck, try another way. If the task is done, finish.\n"}
OLD = "When the task is done, answer in one or two sentences, without a tool call."
assert OLD in finch.SYSTEM
FINISH = finch.tool("finish", "End the work on this task. Call it only when the task is done.", report="One or two sentences on what you did")
class Finished(Exception): pass


def state(project):
    """A fingerprint of all plain files of the project."""
    h = hashlib.sha256()
    for p in sorted(x for x in pathlib.Path(project).rglob("*") if x.is_file() and not x.is_symlink() and "__pycache__" not in x.parts): h.update(str(p.relative_to(project)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()[:16]


class More(abilities.Abilities):
    mode = "long"
    def __init__(self, s, project, record):
        super().__init__(s, project, record); self.mode = (s.extra or {}).get("_mode", "long"); self.made, self.silent = set(), 0
        if self.mode == "finish": self.tools = [FINISH]
    def first_messages(self, system, task):
        return super().first_messages(system.replace(OLD, "When the task is done, call finish.") if self.mode == "finish" else system, task)
    def act(self, name, args):
        self.silent = 0
        if self.mode == "finish" and name == "finish":
            self.record({"kind": "tool", "name": name, "args": args, "result": "", "seconds": 0}); raise Finished(args.get("report", ""))
        if self.mode in SAY:
            key = (name, json.dumps(args, sort_keys=True), state(self.project))
            if key in self.made:
                if self.mode == "say1": return {"result": SAY["say1"], "seconds": 0, "said": True}
                done = finch.act(name, args, self.project, self.s); return {**done, "result": SAY["say2"] + done["result"], "said": True}
            self.made.add(key)
    def before_the_end(self, reply, tools):
        if self.mode == "finish" and reply["finish"] != "length" and self.silent < 3:
            self.silent += 1; text = "Your reply holds no tool call. If the task is done, call finish. If not, go on."; self.record({"kind": "asked", "result": text}); return text
abilities.Abilities = More


def ask(messages, s, tools, real=finch.ask_model):
    return real(messages, dataclasses.replace(s, extra={k: v for k, v in s.extra.items() if k != "_mode"}), tools)
finch.ask_model = ask


def one(task, seed, mode):
    path = HERE / REC / mode / f"{task['name']}_{seed}.jsonl"
    if path.exists(): return
    s = finch.Settings(model="small", most_calls=LIMIT, seed=seed, extra={"chat_template_kwargs": {"enable_thinking": False}, "_mode": mode}); ev = []; n = [0]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); project = S.copy_project(BIG / "tasks" / task["name"] / "start", tmp)
    def keep():
        h = state(project); to = HERE / "snaps" / task["name"] / h
        with LOCK:
            if not to.exists(): to.mkdir(parents=True); S.copy_project(project, to)
        return h
    def record(e):
        if e["kind"] in ("start", "tool"): e = {**e, "state": keep()}
        ev.append({**e, "at": round(time.time() - start, 2)})
    start = time.time()
    try:
        try: end = finch.work(task["text"], project, s, record)
        except Finished as f: end = {"kind": "end", "why": "declared", "reply": str(f), "calls": sum(e["kind"] == "tool" for e in ev)}; record(end)
        if end["why"] == "server error": raise RuntimeError(end["reply"])
        path.parent.mkdir(parents=True, exist_ok=True); path.write_text("".join(json.dumps(e) + "\n" for e in ev))
    finally: shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    which, until, modes = sys.argv[1], float(sys.argv[2]), sys.argv[3:]; t0 = time.time(); bad = []
    tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]
    jobs = [(t, r, m) for r in SEEDS for t in tasks for m in modes if not (HERE / REC / m / f"{t['name']}_{r}.jsonl").exists()]; done = [0]
    def go(j):
        if time.time() - t0 > until: return
        try: one(*j); done[0] += 1
        except Exception as err: bad.append(f"{j[0]['name']} {j[1]} {j[2]}: {type(err).__name__}: {err}")
        if done[0] % 50 == 0: print(f"{time.time() - t0:.0f} s, {done[0]} of {len(jobs)}", flush=True)
    with ThreadPoolExecutor(24) as ex: list(ex.map(go, jobs))
    print(f"{which} {modes}: {done[0]} of {len(jobs)} done in {time.time() - t0:.0f} s, {len(bad)} failed"); print("\n".join(bad[:10])); sys.exit(bool(bad) or done[0] < len(jobs))
