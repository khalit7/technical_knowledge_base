"""What stands around the printed programs in the tests: a script in the place of the model, finch's three tools in the world's sandbox, one invented tool send_message, and real kills.
usage (one process of a run; crash.py starts it): python3 -B stand.py <program> <folder> <kill> [work's keyword as JSON]
<folder> holds work/ (the throwaway copy of kiosk). kill is "-" or "<step>:<where>"; where: before reply, reply, before act, act, saved. The process kills itself with SIGKILL: nothing after that point runs. (A power cut can lose more: what is written may still be with the operating system.)"""
import hashlib, importlib, json, os, pathlib, signal, sys, time
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[2] / "src/world"; sys.path[:0] = [str(HERE), str(W)]
import finch, sandbox
TASKS = pathlib.Path.home() / "kb_data/agents/world/tasks"
SCRIPT = json.loads((HERE / "script.json").read_text()); TASK, SAYS = SCRIPT["task"], SCRIPT["replies"]        # five replies: 1 to 3 recorded (closing-time, run 2), 4 and 5 ours
AGAIN, NO = "Unclear: the files", "Not done. The person says"
SENT = "Sent."

def main(program, folder, kill, **kw):
    folder = pathlib.Path(folder).resolve(); os.chdir(folder); project = folder / "work"
    log = lambda **e: open("log.jsonl", "a").write(json.dumps({"process": os.getpid(), **e}) + "\n")
    at = {"step": 0}; again = os.environ.get("SECOND") if os.path.exists("log.jsonl") else None        # a second start whose model does not repeat itself (again.py)
    says = SAYS if not again else SAYS[:3] + ([SAYS[0]] if again == "looks first" else []) + [SAYS[3] if again == "looks first" else SAYS[3].replace("Repaired: at exactly 18:00 the program now says that we are closed.", "Done. From today 18:00 counts as closed.")] + SAYS[4:]
    def here(where):
        if kill == f"{at['step']}:{where}": log(killed=kill); os.kill(os.getpid(), signal.SIGKILL)
    def ask_model(messages):
        at["step"] = 1 + sum(m["role"] == "assistant" for m in messages); here("before reply")
        time.sleep(float(os.environ.get("REPLY_SECONDS", 0))); here("while the model writes")
        log(did="reply", step=at["step"])
        for word, n in ((AGAIN, "after the files changed"), (NO, "after a no")):                       # only when a person was asked (person.py)
            k = [i for i, m in enumerate(messages) if m["role"] == "tool" and m["content"].startswith(word)]
            if k: return SCRIPT[n][sum(m["role"] == "assistant" for m in messages[k[-1]:])]
        at.setdefault("first", at["step"])                                                                       # was step 4 already decided and saved? Then nothing is decided anew
        return (says if at["first"] <= 4 else SAYS)[at["step"] - 1]
    def act(name, args, key=None):
        if not at["step"]: at["step"] = steps_so_far()
        here("before act")
        if name == "send_message":
            box = [json.loads(l) for l in open("sent.jsonl")] if os.path.exists("sent.jsonl") else []
            if key is None or key not in [b["key"] for b in box]:       # the receiver knows the keys it has seen
                open("sent.jsonl", "a").write(json.dumps({"key": key, **args}) + "\n")
            out = SENT
        else: out = finch.act(name, args, project, finch.Settings())["result"]
        log(did=name, step=at["step"], result=out[:200]); wait = float(os.environ.get("ACTION_SECONDS", 0))        # delay.py
        if wait: time.sleep(wait)                                   # never sleep(0): it would let the saving thread go first
        here("act"); return out
    P = importlib.import_module(program)
    def steps_so_far():
        import keyed
        if program == "graph": return sum(m["role"] == "assistant" for m in P.saver.get({"configurable": {"thread_id": "closing-time"}})["channel_values"]["messages"])
        return sum(m["role"] == "assistant" for m in json.loads(keyed.STATE.read_text()))
    P.ask_model, P.act, P.find_calls = ask_model, act, finch.find_calls
    import keyed; keyed.find_calls = finch.find_calls
    P.first_messages = lambda task: [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": task}]
    P.fingerprint = lambda: hashlib.sha256(b"".join(p.relative_to(project).as_posix().encode() + p.read_bytes() for p in sorted(project.rglob("*")) if p.is_file())).hexdigest()[:12]
    if hasattr(P, "save") and program != "graph":
        real = P.save
        def save(messages): here("reply" if messages[-1]["role"] == "assistant" else "act"); real(messages); here("saved" if messages[-1]["role"] == "tool" or not finch.find_calls(messages[-1]["content"]) else "reply saved")
        P.save = save
    print(P.work(TASK, **kw))

if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], **(json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}))
