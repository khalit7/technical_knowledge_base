"""Run C: what to answer when a change does not fit. Takes every refused change of the set-up `exact` (records of run A) that is the last call of its reply, rebuilds the project and the messages up to it,
gives one of three answers, and carries out the next reply. usage: python3 -B run_c.py practice|test [draws]   Writes out_c_<set>.jsonl"""
import difflib, json, pathlib, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
import run_a as R
F, S = R.finch, R.S

def numbered(lines, a, b): return "\n".join(f"{i + 1}: {lines[i]}" for i in range(max(0, a), min(len(lines), b)))
def closest(text, old):
    """The run of lines of the file that is most like old."""
    lines, want = text.split("\n"), old.strip("\n").split("\n"); n = len(want)
    best = max(range(max(1, len(lines) - n + 1)), key=lambda i: difflib.SequenceMatcher(None, "\n".join(lines[i:i + n]), "\n".join(want), autojunk=False).ratio())
    return numbered(lines, best, best + n)
def answers(path, old, text):
    n = text.count(old) if text is not None else 0
    second = f"Error: old was found {n} times in {path}, it must be there exactly once. Nothing was changed."
    if text is None: third = second
    elif n == 0: third = second + "\nThe lines of the file that are most like old (the numbers are not part of the file):\n" + closest(text, old)
    else:
        at, k = [], text.find(old)
        while k >= 0: at.append(text.count("\n", 0, k) + 1); k = text.find(old, k + 1)
        third = second + f"\nIt begins in the lines {', '.join(map(str, at))}. Add a line before or after it, so that it fits only one place."
    return {"bare": "Error: the edit failed.", "count": second, "shown": third}

def cases(arm="exact"):
    out = []
    for f in sorted((R.L4 / "records" / arm).glob("*.jsonl")):
        ev = [json.loads(l) for l in open(f)]; task, run = f.stem.rsplit("_", 1); messages = list(ev[0]["messages"]); files, pending = {}, 0
        for i, e in enumerate(ev):
            if e["kind"] == "model": messages.append({"role": "assistant", "content": e["text"]}); pending = len(F.find_calls(e["text"]))
            if e["kind"] == "tool":
                pending -= 1
                if e["name"] == "edit_file" and "old was found" in e["result"]: out.append(dict(task=task, run=int(run), at=i, path=e["args"]["path"], old=e["args"]["old"], new=e["args"]["new"], last=pending == 0, messages=list(messages), files=dict(files)))
                for p, c in (e.get("changed") or {}).items(): files[p] = None if c["gone"] else c["text"]
                messages.append({"role": "tool", "content": e["result"]})
    return out

def one(c, kind, draw, known):
    if c["task"] not in known: return None
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); project = S.copy_project(R.B.BIG / "tasks" / c["task"] / "start", tmp)
    try:
        for p, t in c["files"].items():
            if t is None: (project / p).unlink(missing_ok=True)
            else: (project / p).parent.mkdir(parents=True, exist_ok=True); (project / p).write_text(t)
        st = R.inside({"name": "state"}, project); text = st.get(c["path"].lstrip("./"), {}).get("text"); ans = answers(c["path"], c["old"], text)[kind]
        s = F.Settings(model="small", server=R.SERVER, tools=R.FORMS["exact"], seed=100 + draw, extra={"chat_template_kwargs": {"enable_thinking": False}})
        r = F.ask_model(c["messages"] + [{"role": "tool", "content": ans}], s, [F.TOOLS[t] for t in s.tools]); calls = F.find_calls(r["text"]); R.CTX[str(project)] = {"state": st, "check": False}; hit = False; did = []
        for n, a in calls:
            d = R.act(n, a, project, s); did.append([n, d["result"][:120]]); hit |= c["path"].lstrip("./") in (d.get("changed") or {})
        same = any(n == "edit_file" and a.get("old") == c["old"] and a.get("path") == c["path"] for n, a in calls)
        return dict(task=c["task"], run=c["run"], at=c["at"], kind=kind, draw=draw, times=text.count(c["old"]) if text else None, accepted=hit, same_again=same, first=calls[0][0] if calls else "no call", did=did, tokens_out=r["tokens_out"], answer=ans, reply=r["text"][:3000])
    finally: R.CTX.pop(str(project), None); shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    which, draws = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5; known = {t["name"] for t in json.loads((R.W / "out/tasks.json").read_text()) if t["set"] == which}
    cs = [c for c in cases() if c["last"] and c["task"] in known]; print(len(cs), "refusals"); out = open(f"out_c_{which}.jsonl", "w"); lock = threading.Lock(); start = time.time()
    def go(j):
        r = one(*j, known)
        with lock: out.write(json.dumps(r) + "\n"); out.flush()
    with ThreadPoolExecutor(16) as ex: list(ex.map(go, [(c, k, d) for c in cs for k in ("bare", "count", "shown") for d in range(1, draws + 1)]))
    print("done in", round(time.time() - start), "s")
