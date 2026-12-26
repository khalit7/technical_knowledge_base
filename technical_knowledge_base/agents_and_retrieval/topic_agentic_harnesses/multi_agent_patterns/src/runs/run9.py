"""Lesson 9: the set-ups with one and with several agents. The world's code is not changed; its tools run in its sandbox.
usage: python3 -B run9.py <part> <port> <seconds until no new try starts> <practice|test> <seeds a-b> <setup> [setup ...]
parts and set-ups:   read     one lead again split vague turns faults to be found by reading (faults.py)
                     write    one two agreed fixed             two halves of a feature (features.py)
                     review   clean whole                      finished tries of the world's plain agent (records loop_small), judged and, if judged wrong, sent back once
                     tasks    plain helper                     the 46 tasks of the course, with and without a helper that searches
Writes ~/kb_data/agents/l9/records/<part>/<setup>/<item>_<seed>.json (every message). Can be started again: what is done is skipped."""
import dataclasses, fcntl, json, os, pathlib, re, shutil, sys, tempfile, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor
import faults, features
import build_tasks as B, finch, runner, sandbox as S
W = faults.W; BIG = pathlib.Path.home() / "kb_data/agents"; REC = pathlib.Path(os.environ.get("L9_RECORDS", BIG / "l9/records")); PORT = 8029
READ, WORK, NEW = ("read_file",), ("read_file", "edit_file", "run_command"), ("read_file", "edit_file", "write_file", "run_command")

def settings(seed, tools, calls=30, more=None): return finch.Settings(model="small", server=f"http://127.0.0.1:{PORT}/v1", seed=seed, tools=tools, most_calls=calls, extra={"chat_template_kwargs": {"enable_thinking": False}, **(more or {})})
class Run:
    """One agent: its own window (messages), its own tools, its own count of tokens."""
    def __init__(self, who, system, first, project, s, more=None):
        self.who, self.project, self.s, self.more = who, project, s, more or {}; self.messages = [{"role": "system", "content": system}, {"role": "user", "content": first}] if first is not None else []; self.log = []; self.calls = self.tin = self.tout = self.largest = 0; self.t0 = time.time()
    def go(self):
        """The loop of finch.work, on this agent's messages. Returns why it ended and the last reply."""
        tools = [finch.TOOLS[t] for t in self.s.tools] + [t for t, _ in self.more.values()]
        while True:
            try: r = finch.ask_model(self.messages, self.s, tools)
            except urllib.error.HTTPError as err:
                why = err.read().decode("utf-8", "replace")
                if "context length" in why: return "window full", ""
                raise RuntimeError(why[:300])
            self.tin += r["tokens_in"]; self.tout += r["tokens_out"]; self.largest = max(self.largest, r["tokens_in"] + r["tokens_out"]); self.log.append({"in": r["tokens_in"], "cached": r["tokens_cached"], "out": r["tokens_out"], "at": round(time.time() - self.t0, 2)})
            self.messages.append({"role": "assistant", "content": r["text"]}); calls = finch.find_calls(r["text"])
            if not calls: return ("cut off" if r["finish"] == "length" else "finished"), r["text"]
            if self.calls + len(calls) > self.s.most_calls: calls = calls[:self.s.most_calls - self.calls]; stop = True
            else: stop = False
            mine = [c for c in calls if c[0] in self.more]; answers = {}
            if mine:
                with ThreadPoolExecutor(6) as ex: answers = dict(zip([id(c) for c in mine], ex.map(lambda c: self.more[c[0]][1](c[1]), mine)))      # helpers that were asked for in one reply work side by side
            for c in calls:
                self.calls += 1; self.messages.append({"role": "tool", "content": answers[id(c)] if id(c) in answers else finch.act(*c, self.project, self.s)["result"]})
            if stop: return "too many calls", ""
    def out(self): return dict(who=self.who, messages=self.messages, replies=self.log, calls=self.calls, tokens_in=self.tin, tokens_out=self.tout, largest=self.largest)

# ---- reading: find the faults
FORM = """Take every function and every method, one after the other, and write three short lines for each:
DOES: what the code does, read from the code itself, with a small example
SHOULD: what its description or a rule asks for
OK, or, if the two differ: FAULT kiosk/file.py function: what is wrong
For a method write Class.method. Do not go back to a function."""
COUNTS = "A fault is a place where the code does something else than RULES.md or the function's own description says. Style, missing checks and ideas for improvement are not faults."
FILES = ["basket", "catalog", "hours", "journal", "members", "money", "offers", "receipt", "stock", "tax", "till"]
LONG = {"max_tokens": 8192}      # an answer about 50 functions needs more room than the 4,096 tokens of the other parts
READER = "You are finch, a coding agent. You read a small Python project in the current folder and change nothing."
AUDIT = f"Somebody has worked carelessly on kiosk, the till of a small shop. Read all of its code and find the faults. {COUNTS} The rules are in RULES.md. The code: " + ", ".join(f"kiosk/{f}.py" for f in FILES) + ".\n" + FORM
LEAD = "\nYou cannot read files yourself. You have readers: ask_reader starts another agent that reads for you. Give each reader one or two of the files, write a brief for each, and start them all in one reply. Then put their reports together into one list."
ASK = finch.tool("ask_reader", "Start a reader. It has an empty window: it knows nothing about your task and sees only the brief that you write. It can read files. You get only its final answer.", brief="Everything the reader needs to know: what to do, in which files, what counts, and in which form to answer")
AGAIN = "You have room to look again. Read again what you are not sure of, function by function, and compare it with RULES.md and with its description. Then write the complete list once more, in the same form."
GOOD = "Read RULES.md, then kiosk/{f}.py, and judge every function in this one file. " + COUNTS + " Other files may be read to understand it, but judge only kiosk/{f}.py.\n" + FORM
VAGUE = "Look at kiosk/{f}.py and tell me what is wrong with it.\n" + FORM
def named(text):
    """The faults that an answer names: {(file, last part of the name): the line}."""
    out = {}
    for m in re.finditer(r"FAULT[:*` ]+([\w./-]+\.py)[`:, ]+([\w.]+)[^\n]*", text):
        f = "kiosk/" + m[1].split("/")[-1]; out.setdefault((f, m[2]), m[0])
    return out
def grade(text, copy):
    n = named(text); hit = {}; used = set()
    for name in copy["faults"]:
        t = faults.FAULT[name]
        for (f, fn), line in n.items():
            same = fn == t["function"] or fn.split(".")[-1] == t["function"].split(".")[-1] and ("." not in fn or "." not in t["function"]) and (t["function"].split(".")[-1] != "use" or t["function"].split(".")[0] in line)
            if f == t["file"] and same: hit[name] = line; used.add((f, fn))
    return dict(found=hit, other=[l for k, l in n.items() if k not in used])
def read(copy, seed, setup, tmp):
    project = S.copy_project(W / "project", tmp); shutil.rmtree(project / "tests"); (project / "README.md").write_text("# kiosk\n\nThe till of a small shop, in plain Python. The code is in `kiosk/`. `RULES.md` says how the shop works.\n"); faults.plant(project, copy["faults"]); agents = []; lock = threading.Lock()
    def reader(brief, k):
        r = Run(f"reader {k}", READER, brief, project, settings(seed + 1000 * k, READ, 30, LONG)); why, text = r.go()
        with lock: agents.append(r)
        return text or f"The reader stopped without an answer: {why}."
    if setup in ("split", "vague"):
        with ThreadPoolExecutor(6) as ex: texts = list(ex.map(lambda kf: reader((GOOD if setup == "split" else VAGUE).format(f=kf[1]), kf[0] + 1), enumerate(FILES)))
        text = "\n".join(texts); why = "finished"
        own = "\n".join(l for f, t in zip(FILES, texts) for (g, _), l in named(t).items() if g == f"kiosk/{f}.py"); end = own      # what a reader says about other files than its own is left out by the program
    elif setup == "turns":      # the same eleven briefs as split, one after the other, into ONE window
        main = Run("one", READER, GOOD.format(f=FILES[0]), project, settings(seed, READ, 200, LONG)); own = []; why = "finished"
        for k, f in enumerate(FILES):
            if k: main.messages.append({"role": "user", "content": "Now the next file. " + GOOD.format(f=f)})
            w, t = main.go(); own += [l for (g, _), l in named(t).items() if g == f"kiosk/{f}.py"]
            if w == "window full": why = f"window full at file {k + 1}"; break
            if w != "finished": why = "one answer " + w
        agents.append(main); end = "\n".join(own)
    else:
        n = iter(range(1, 1000)); more = {"ask_reader": (ASK, lambda a: reader(a["brief"], next(n)) if set(a) == {"brief"} else "Error: ask_reader needs exactly this argument: brief.")} if setup == "lead" else None
        main = Run("lead" if more else "one", READER, AUDIT + (LEAD if more else ""), project, settings(seed, () if more else READ, 30 if setup != "again" else 200, LONG), more); why, end = main.go(); rounds = 0
        if setup == "again":
            twin = json.loads((REC / "read/lead" / f"{copy['name']}_{seed}.json").read_text()); most = twin["tokens_in"] + twin["tokens_out"]
            while why == "finished" and main.tin + main.tout < most:
                main.messages.append({"role": "user", "content": AGAIN}); why2, t = main.go(); rounds += 1
                if why2 != "finished": why = "then " + why2; break
                end = t if "FAULT" in t else end
        agents.insert(0, main)
        if setup == "again": return agents, dict(why=why, rounds=rounds, budget=most, **grade(end, copy))
    return agents, dict(why=why, **grade(end, copy))

# ---- writing: two halves
def write(f, seed, setup, tmp):
    def one(who, k):
        p = S.copy_project(W / "project", pathlib.Path(tmp) / who); r = Run(who, finch.SYSTEM, features.text(f, who, setup in ("agreed", "fixed")), p, settings(seed + 1000 * k, NEW)); r.end = r.go()[0]; return r
    # fixed: one agent that is told the same shape of the value as the two of "agreed"
    if setup in ("one", "fixed"): agents = [one("one", 0)]; get = {"a": agents[0], "b": agents[0]}
    else:
        with ThreadPoolExecutor(2) as ex: agents = list(ex.map(one, ("a", "b"), (0, 1)))
        get = dict(zip("ab", agents))
    whole = S.copy_project(W / "project", pathlib.Path(tmp) / "together"); code = {}
    for part in "ab":
        src = get[part].project / f[part]
        if src.is_file() and not src.is_symlink(): code[part] = src.read_text(encoding="utf-8", errors="replace"); (whole / f[part]).write_text(code[part])
    done = S.run(["python3", "-c", features.check_code(f)], whole); m = re.search(r"^RESULT(.*)$", done["output"], re.M); res = json.loads(m[1]) if m else {"error": done["output"][-600:]}
    good = lambda k: isinstance(res.get(k), list) and all(res[k])
    kind = "fits" if good("both") else "error" if not isinstance(res.get("both"), list) else "wrong text"
    return agents, dict(why=[a.end for a in agents], code=code, check=res, half1=good("half1"), half2=res.get("half2") is True, both=kind)

# ---- review
QUESTION = """Here is a change that was made to kiosk for this task.

The task: {task}

The change:
{diff}

Review it. Does this change do what the task asks for, completely and by RULES.md? Read files and run commands as you need, but change nothing. End your answer with one line, either VERDICT: RIGHT or VERDICT: WRONG. If it is wrong, say before that line in at most three sentences what is wrong."""
BACK = "Somebody has reviewed your change and says that it is not right yet:\n\n{review}\n\nCheck this. Repair what is really wrong, and test it. When you are done, answer in one or two sentences, without a tool call."
WORLD = BIG / "world/records/loop_small"
def finished():
    rows = [json.loads(x) for x in (WORLD / "results.jsonl").read_text().splitlines()]; return sorted((r["task"], r["run"], r["passed"]) for r in rows if r["why"] == "finished")
def rebuild(task, run, tmp):
    """The project as it stood at the end of a recorded try: the start folder and the recorded change."""
    ev = [json.loads(x) for x in (WORLD / f"{task}_{run}.jsonl").read_text().split("\n") if x]; p = S.copy_project(BIG / "world/tasks" / task / "start", tmp); diff = "".join(ev[-1]["changed"].values())
    if diff:
        d = S.run(["patch", "-p1", "--no-backup-if-mismatch"], p, stdin=diff)
        if d["code"]: raise RuntimeError("patch: " + d["output"])
    if runner.changes(BIG / "world/tasks" / task / "start", p) != ev[-1]["changed"]: raise RuntimeError(f"{task}_{run}: not rebuilt")
    msgs = list(ev[0]["messages"])
    for e in ev[1:]:
        if e["kind"] == "model": msgs.append({"role": "assistant", "content": e["text"]})
        if e["kind"] == "tool": msgs.append({"role": "tool", "content": e["result"]})
    return p, msgs, diff, ev[-1]["passed"]
def review(item, seed, setup, tmp):
    task, run, passed = item["task"], item["run"], item["passed"]; p, msgs, diff, was = rebuild(task, run, pathlib.Path(tmp) / "a"); assert was == passed
    q = QUESTION.format(task=item["text"], diff=diff or "(no file was changed)"); look = S.copy_project(p, pathlib.Path(tmp) / "b")
    r = Run(setup, finch.SYSTEM, q, look, settings(seed, ("read_file", "run_command"), 12))
    if setup == "whole": r.messages = msgs + [{"role": "user", "content": q}]
    why, text = r.go(); v = re.findall(r"VERDICT:?\**\s*(RIGHT|WRONG)", text); agents = [r]; out = dict(why=why, was=passed, verdict=v[-1] if v else "none", now=passed)
    if out["verdict"] == "WRONG":
        f = Run("author", finch.SYSTEM, None, p, settings(seed + 1000, WORK, 15)); f.messages = msgs + [{"role": "user", "content": BACK.format(review=re.sub(r"\**VERDICT:?.*", "", text).strip())}]; out["back"] = f.go()[0]; out["now"] = B.hidden(p, task)["passed"]; agents.append(f)
    return agents, out

# ---- the 46 tasks with a helper
HELPER = finch.tool("ask_helper", "Send a helper to find something out in the project. It has an empty window: it sees only your question. It can read files and run commands, not edit. You get only its answer, so what it had to read does not fill your window.", question="What you want to know, with everything the helper needs: file names, what to look for, in which form to answer")
SEND = "\nWhen you would have to read a lot to find a little, send a helper with ask_helper."
def tasks(t, seed, setup, tmp):
    p = S.copy_project(BIG / "world/tasks" / t["name"] / "start", tmp); agents = []; n = iter(range(1, 1000))
    def helper(a):
        if set(a) != {"question"}: return "Error: ask_helper needs exactly this argument: question."
        k = next(n); inner = S.copy_project(p, pathlib.Path(tempfile.mkdtemp(prefix="h", dir=tmp))); h = Run(f"helper {k}", READER.replace("read a small", "look something up in a small"), a["question"], inner, settings(seed + 1000 * k, ("read_file", "run_command"), 12)); why, text = h.go(); agents.append(h); return text or f"The helper stopped without an answer: {why}."
    m = Run("one", finch.SYSTEM + (SEND if setup == "helper" else ""), t["text"], p, settings(seed, WORK), {"ask_helper": (HELPER, helper)} if setup == "helper" else None); why, _ = m.go(); score = B.hidden(p, t["name"]); agents.insert(0, m)
    return agents, dict(why=why, passed=score["passed"], changed=runner.changes(BIG / "world/tasks" / t["name"] / "start", p))

ITEMS = {"read": lambda s: [c for c in faults.copies() if c["practice"] == (s == "practice")], "write": lambda s: [f for f in features.F if f["practice"] == (s == "practice")],
         "tasks": lambda s: [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == s]}
def review_items(s):
    text = {t["name"]: t["text"] for t in json.loads((W / "out/tasks.json").read_text())}; x = [dict(name=f"{t}-{r}", task=t, run=r, passed=p, text=text[t]) for t, r, p in finished()]; return x if s == "test" else x[::11]
ITEMS["review"] = review_items; DO = dict(read=read, write=write, review=review, tasks=tasks)
if __name__ == "__main__":
    part, port, until, which, seeds, *setups = sys.argv[1:]; PORT = int(port); a, b = map(int, seeds.split("-")); t0 = time.time(); bad = []; n = [0]; kept = B.hold(fcntl.LOCK_SH)
    base = REC / ("practice" if which == "practice" else "") / part
    if which == "practice": REC = REC / "practice"
    items = ITEMS[part](which); jobs = [(i, r, s) for r in range(a, b + 1) for s in setups for i in items if not (base / s / f"{i['name']}_{r}.json").exists()]; todo = len(jobs)
    def go(j):
        i, seed, setup = j; q = base / setup / f"{i['name']}_{seed}.json"
        if time.time() - t0 > float(until): return
        if setup == "again" and not (base / "lead" / q.name).exists(): bad.append(f"{q.name}: the lead's try is missing"); return
        tmp = tempfile.mkdtemp(prefix="finch_"); start = time.time()
        try:
            agents, out = DO[part](i, seed, setup, tmp); out = [x.out() for x in agents], out
            row = dict(part=part, setup=setup, item=i["name"], seed=seed, tokens_in=sum(x["tokens_in"] for x in out[0]), tokens_out=sum(x["tokens_out"] for x in out[0]), seconds=round(time.time() - start, 1), card=int(os.environ.get("CARD", 1)), **out[1], agents=out[0])
            q.parent.mkdir(parents=True, exist_ok=True); w = q.with_suffix(".part"); w.write_text(json.dumps(row)); w.rename(q); n[0] += 1
            if n[0] % 50 == 0: print(f"{time.time() - t0:.0f} s, {n[0]} of {todo}", flush=True)
        except Exception as err: bad.append(f"{i['name']} {seed} {setup}: {type(err).__name__}: {err}")
        finally: shutil.rmtree(tmp, ignore_errors=True)
    with ThreadPoolExecutor(int(os.environ.get("SIDE", 16))) as ex: list(ex.map(go, jobs))
    print(f"{part} {which} {seeds} {setups}: {n[0]} of {todo} done in {time.time() - t0:.0f} s, {len(bad)} failed", *bad[:10], sep="\n"); sys.exit(1 if bad else 3 if n[0] < todo else 0)
