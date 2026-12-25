"""Lesson 7: finch in a small window. Four ways to go on when it is full. Plan: plan_before_the_runs.md.

usage: python3 -B long.py <label> <way> <test|practice> <runs> <seconds allowed> [act_at=6000] [from=<label of the base>] [shift=<added to every seed>]
way: base (the large window; keeps the branching points, and scores the moment at which 8,000 tokens are reached), drop, compact, fresh (these three go on from a branching point of the base), notes (from the beginning).
finch's own functions do the work (src/world: ask_model, find_calls, act, sandbox, hidden tests). Here is only what differs: which messages the model gets to see.
Records in ~/kb_data/agents/l7/records/<label>/: every event of a try, and results.jsonl with one line per try. Can be started again: what is done is skipped."""
import dataclasses, fcntl, glob, json, os, pathlib, shutil, sys, tempfile, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TOKENIZERS_PARALLELISM"] = "false"
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import build_tasks as B, finch, runner, sandbox
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/l7"
SMALL, LARGE, POINTS, CUT, MOST = 8000, 32768, (4000, 6000), 6000, 30          # tokens, tokens, branching points in tokens, characters of one result, tool calls
THINK = {"chat_template_kwargs": {"enable_thinking": False}}

ASK_SUMMARY = """Your window is almost full. All messages after the task will now be deleted. Only your summary will stay.
Write it so that you can go on without doing work twice:
1. What you found out: file names, and the exact lines or rules that matter.
2. What you changed, file by file.
3. What you ran, and what it printed.
4. What is still to be done.
Write only the summary. Do not call a tool."""
AFTER_SUMMARY = "Your earlier messages were deleted, because your window was almost full. This is the summary that you wrote:\n\n{text}\n\nThe files are as you left them. Go on with the task."
FRESH = "\n\nSomeone has already worked on this task and had to stop. These are all changes that they made to the project:\n\n{text}\n\nThe changes may be incomplete or wrong. Check them, and finish the task."
ABOUT_NOTES = "\nYour window is small. When it is almost full, your older messages are deleted. Only your notes stay. So use the tool note as you work: write down what you found out, what you changed, and what is still to be done."
AFTER_NOTES = "Your earlier messages were deleted, because your window was almost full. These are your notes, from NOTES.md:\n\n{text}\n\nThe files are as you left them. Go on with the task."
REMIND = "Your window is more than half full. Before you go on, write your notes with the tool note: what you found out (file names, the exact lines or rules that matter), what you changed, and what is still to be done. Everything else may be deleted soon."
GONE = "[This old result was deleted to save room. Call the tool again if you need it.]"
NOTE = finch.tool("note", "Write a line into NOTES.md. Your notes stay when your older messages are deleted.", text="What to remember")

_tok, _lock = None, threading.Lock()
def tokens(messages, tools):
    """Length of the next request, counted with the model's own tokenizer (count_test: equal to the server's count in 156 of 156 requests)."""
    global _tok
    with _lock:
        if _tok is None:
            import transformers; _tok = transformers.AutoTokenizer.from_pretrained(glob.glob(str(pathlib.Path.home() / ".cache/huggingface/hub/models--Qwen--Qwen3.5-4B/snapshots/851bf6e8*"))[0])
        return len(_tok(_tok.apply_chat_template(messages, tools=tools, add_generation_prompt=True, tokenize=False, enable_thinking=False), add_special_tokens=False)["input_ids"])


def last_step(messages):
    """The last reply of the model and the results that followed it."""
    i = max(k for k, m in enumerate(messages) if m["role"] == "assistant")
    return messages[i:]


def changed(task, project):
    d = runner.changes(runner.BIG / "tasks" / task / "start", project); d.pop("NOTES.md", None); return d


class Try:
    def __init__(self, task, run, way, act_at, point=None, shift=0):
        self.task, self.run, self.way, self.act_at = task, run, way, act_at
        self.s = finch.Settings(model="small", server=f"http://127.0.0.1:{os.environ.get('PORT7', '8027')}/v1", most_result=CUT, seed=run, extra=THINK); self.shift = shift
        self.tools = [finch.TOOLS[t] for t in self.s.tools] + ([NOTE] if way == "notes" else []); self.events, self.small, self.cuts, self.calls, self.last_end = [], None, 0, 0, ""; self.reminded = False
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch7_"))
        if point:
            old = json.loads((point / "state.json").read_text()); self.messages, self.events, self.calls = old["messages"], old["events"], old["calls"]; self.project = sandbox.copy_project(point / "work", self.tmp)
        else:
            self.project = sandbox.copy_project(runner.BIG / "tasks" / task["name"] / "start", self.tmp)
            self.messages = [{"role": "system", "content": finch.SYSTEM + (ABOUT_NOTES if way == "notes" else "")}, {"role": "user", "content": task["text"]}]
            self.log(kind="start", way=way, messages=list(self.messages), tools=self.tools, settings=dataclasses.asdict(self.s))

    def log(self, **e): self.events.append(e)

    def ask(self, messages, window, most=4096, what="work"):
        n = tokens(messages, self.tools)
        if n >= window: return None
        s = dataclasses.replace(self.s, seed=self.run + self.shift + 1000 * self.cuts, extra={**THINK, "max_tokens": min(most, window - n)}); r = finch.ask_model(messages, s, self.tools)
        if r["tokens_in"] != n: raise RuntimeError(f"counted {n} tokens, the server {r['tokens_in']}")
        self.log(kind="model", what=what, **r); return r

    def notes(self):
        p = self.project / "NOTES.md"
        return sandbox.run(["python3", "/hands/hands.py"], self.project, stdin=json.dumps({"name": "read_file", "args": {"path": "NOTES.md"}}))["output"] if p.exists() else ""

    def make_room(self):
        """Called when the next request would be above act_at tokens: what does the model get to see from now on?"""
        m, before = self.messages, tokens(self.messages, self.tools); keep, extra = last_step(m), {}
        if self.way == "drop":
            old = [i for i, x in enumerate(m) if x["role"] == "tool" and len(x["content"]) > 200][:]; last = [i for i, x in enumerate(m) if x["role"] == "tool"][-2:]; first_kept = len(m) - len(keep)
            for stay in (set(last) | set(range(first_kept, len(m))), set(range(first_kept, len(m)))):      # the two last results stay; if that is still too much, only those of the last reply
                self.messages = [{**x, "content": GONE} if i in old and i not in stay else x for i, x in enumerate(m)]
                if tokens(self.messages, self.tools) <= self.act_at: break
        elif self.way == "compact":
            rest = m[2:len(m) - len(keep)]
            if len(rest) < 2: return                    # nothing but an earlier summary: a new one would save nothing
            r = self.ask(m[:2] + rest + [{"role": "user", "content": ASK_SUMMARY}], SMALL, 1000, "summary")
            whole = (r or {}).get("text", "").strip(); text = whole.split("<tool_call>")[0].strip(); bad = not text; extra = {"summary": text, "bad": bad, "call_cut_off": text != whole}      # a call at the end of a summary is left out, its words stay
            self.messages = m[:2] + [{"role": "user", "content": AFTER_SUMMARY.format(text="(You wrote none.)" if bad else text)}] + keep
        elif self.way == "notes":
            if len(m) - len(keep) <= 3 and "from NOTES.md" in m[2]["content"]: return
            text = self.notes(); extra = {"notes": text}; self.messages = m[:2] + [{"role": "user", "content": AFTER_NOTES.format(text=text.strip() or "(You wrote none.)")}] + keep
        elif self.way == "fresh":
            if len(m) == 2: return
            d = changed(self.task["name"], self.project); text = "\n".join(d.values())[:3000] or "(none)"; extra = {"diff": text}
            self.messages = [m[0], {"role": "user", "content": self.task["text"] + FRESH.format(text=text)}]
        after = tokens(self.messages, self.tools)
        if self.messages != m: self.cuts += 1; self.reminded = False; self.log(kind="room", way=self.way, before=before, after=after, calls=self.calls, messages=list(self.messages), **extra)

    def keep_point(self, n):
        d = BIG / "states" / self.label / f"{self.task['name']}_{self.run}_{n}"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); sandbox.copy_project(self.project, d)
        (d / "state.json").write_text(json.dumps({"messages": self.messages, "events": self.events, "calls": self.calls}))

    def score(self):
        copy = sandbox.copy_project(self.project); x = B.hidden(copy, self.task["name"]); shutil.rmtree(copy.parent, ignore_errors=True); return {k: x[k] for k in ("passed", "hidden", "old")}

    def full_now(self, prompt):
        if self.small is None: self.small = {"why": "window full", "calls": self.calls, "prompt": prompt, "events": len(self.events), **self.score()}

    def end(self, why, reply=""): self.last_end = reply; self.log(kind="end", why=why, reply=reply, calls=self.calls); return why

    def work(self):
        window, points = (LARGE if self.way == "base" else SMALL), list(POINTS) if self.way == "base" else []
        while True:
            n = tokens(self.messages, self.tools)
            while points and n > points[0]: self.keep_point(points.pop(0))
            if self.way == "base" and n >= SMALL: self.full_now(n)
            if self.way not in ("base", "nothing") and n > self.act_at: self.make_room()
            if self.way == "notes" and not self.reminded and n > POINTS[0] and tokens(self.messages, self.tools) > POINTS[0]: self.messages.append({"role": "user", "content": REMIND}); self.reminded = True; self.log(kind="remind")
            r = self.ask(self.messages, window)
            if r is None: return self.end("window full")
            if self.way == "base" and r["tokens_in"] + r["tokens_out"] >= SMALL: self.full_now(r["tokens_in"])
            if self.way == "nothing" and r["tokens_in"] + r["tokens_out"] >= SMALL: return self.end("window full", r["text"])      # scored before the calls of a cut reply, as in the base
            self.messages.append({"role": "assistant", "content": r["text"]}); calls = finch.find_calls(r["text"])
            if not calls:
                full = r["tokens_in"] + r["tokens_out"] >= window; return self.end("window full" if full else "cut off" if r["finish"] == "length" else "finished", r["text"])
            for name, args in calls:
                if name == "note" and self.way == "notes" and set(args) == {"text"}:
                    text = self.notes(); sandbox.run(["python3", "/hands/hands.py"], self.project, stdin=json.dumps({"name": "write_file", "args": {"path": "NOTES.md", "content": text + "- " + args["text"].strip() + "\n"}})); done = {"result": "Noted.", "seconds": 0}; self.reminded = True
                else:
                    if self.calls == MOST: return self.end("too many calls")
                    self.calls += 1; done = finch.act(name, args, self.project, self.s)
                self.log(kind="tool", name=name, args=args, **done); self.messages.append({"role": "tool", "content": done["result"]})


def row(t, why, sc, events, extra):
    m = [e for e in events if e["kind"] == "model"]; tot = lambda k: sum(e[k] for e in m)
    return dict(task=t.task["name"], run=t.run, passed=sc["passed"], hidden=sc["hidden"], old=sc["old"], why=why, replies=len(m), tokens_in=tot("tokens_in"), tokens_cached=tot("tokens_cached"), tokens_out=tot("tokens_out"),
                largest=max(e["tokens_in"] + e["tokens_out"] for e in m), seconds=round(tot("seconds") + sum(e.get("seconds", 0) for e in events if e["kind"] == "tool"), 1), **extra)


def one(task, run, way, act_at, label, base, shift=0):
    point = BIG / "states" / base / f"{task['name']}_{run}_{act_at}" if way in ("drop", "compact", "fresh", "nothing") else None
    t = Try(task, run, way, act_at, point, shift); t.label = label; folder = BIG / "records" / label
    try:
        why = t.work(); sc = t.score(); t.log(kind="score", **sc, changed=changed(task["name"], t.project)); (folder / f"{task['name']}_{run}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in t.events))
        r = row(t, why, sc, t.events, dict(calls=t.calls, cuts=t.cuts, made=task["made"]))
        if way == "base":
            sm = t.small
            if sm is None: r["small"] = None
            else:
                ev = t.events[:sm["events"]]; r["small"] = row(t, "window full", sm, ev, dict(calls=sm["calls"], prompt=sm["prompt"]))
        return r
    finally: shutil.rmtree(t.tmp, ignore_errors=True)


def main():
    kept = B.hold(fcntl.LOCK_SH)
    label, way, which, runs, allowed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]); more = dict(a.split("=") for a in sys.argv[6:]); act_at, base = int(more.get("act_at", 6000)), more.get("from", ""); shift = int(more.get("shift", 0))
    folder = BIG / "records" / label; folder.mkdir(parents=True, exist_ok=True); out = folder / "results.jsonl"; about = {"way": way, "act_at": act_at, "from": base, "small": SMALL, "cut": CUT, "texts": [ASK_SUMMARY, AFTER_SUMMARY, FRESH, ABOUT_NOTES, AFTER_NOTES, REMIND, GONE], "version": 2, "finch": runner.CODE, **({"shift": shift} if shift else {})}
    if (folder / "about.json").exists() and json.loads((folder / "about.json").read_text()) != about: raise SystemExit("made with other settings: take a new label")
    (folder / "about.json").write_text(json.dumps(about, indent=1)); rows = [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []; done = {(r["task"], r["run"]) for r in rows}
    tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]; jobs = [(t, r) for r in range(1, runs + 1) for t in tasks]
    if way in ("drop", "compact", "fresh", "nothing"):
        n = len({(r["task"], r["run"]) for r in map(json.loads, (BIG / "records" / base / "results.jsonl").read_text().splitlines())})
        if n != len(jobs): raise SystemExit(f"the base has {n} of {len(jobs)} tries")
        jobs = [(t, r) for t, r in jobs if (BIG / "states" / base / f"{t['name']}_{r}_{act_at}" / "state.json").exists()]
    todo = [(t, r) for t, r in jobs if (t["name"], r) not in done]; lock, bad, t0 = threading.Lock(), [], time.time()
    def go(j):
        if time.time() - t0 > allowed: return
        try: x = one(j[0], j[1], way, act_at, label, base, shift)
        except Exception as err: bad.append(f"{j[0]['name']}_{j[1]}: {type(err).__name__}: {err}"); return
        with lock: rows.append(x); open(out, "a").write(json.dumps(x) + "\n")
    with ThreadPoolExecutor(16) as ex: list(ex.map(go, todo))
    print(f"{label}: {len(rows)} of {len(jobs)} done, {sum(r['passed'] for r in rows)} passed, {time.time() - t0:.0f} s, failed {len(bad)}", *bad[:5], sep="\n", flush=True); sys.exit(bool(bad) or len(rows) < len(jobs))


if __name__ == "__main__": main()
