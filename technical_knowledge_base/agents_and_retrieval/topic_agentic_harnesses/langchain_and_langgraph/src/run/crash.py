"""Kills a run of finch at every point and starts it again; counts how often each action was done. A script stands in for the model (stand.py), so every difference comes from the program.
usage: ~/kb_data/agents/l14/venv/bin/python -B crash.py   writes crash.json. No graphics card, no model."""
import collections, contextlib, concurrent.futures as cf, json, os, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import finch, sandbox
START = pathlib.Path.home() / "kb_data/agents/world/tasks/closing-time/start"; NAMES = {1: "read_file", 2: "edit_file", 3: "run_command", 4: "send_message", 5: "last reply"}
POINTS = [(s, w) for s in (1, 2, 3, 4) for w in ("before reply", "before act", "act", "saved")] + [(5, "before reply"), (5, "reply"), (5, "saved")]
def one(program, kill, forget=False, fresh=False, between=None, **kw):
    box = pathlib.Path(tempfile.mkdtemp(prefix="l14_")); sandbox.copy_project(START, box); out = []
    def go(k): p = subprocess.run([sys.executable, "-B", str(HERE / "stand.py"), program, str(box), k, json.dumps(kw)], capture_output=True, text=True); out.append({"code": p.returncode, "says": p.stdout.strip()[-300:], "error": p.stderr.strip().splitlines()[-1:] }); return p.returncode
    first = go(kill); assert first == -9 or kill == "-", (program, kill, out)
    if kill != "-":
        if forget:                                         # nothing was saved: only the project's files are left
            for f in box.glob("closing-time*"): f.unlink()
        if fresh: shutil.rmtree(box / "work"); sandbox.copy_project(START, box)        # another computer: the state came along, the files did not
        if between: between(box)
        go("-")
    log = [json.loads(l) for l in open(box / "log.jsonl")]; did = [e for e in log if "did" in e]; pids = list(dict.fromkeys(e["process"] for e in log))
    r = {"done": dict(collections.Counter(e["did"] for e in did)), "messages sent": len(open(box / "sent.jsonl").readlines()) if (box / "sent.jsonl").exists() else 0,
         "log": [[pids.index(e["process"]) + 1, e["step"], e["did"], e.get("result", "")] for e in did], "right file": "when.time() < closes" in (box / "work/kiosk/hours.py").read_text(), "processes": out}
    shutil.rmtree(box); return r
@contextlib.contextmanager
def sandbox_copy():
    p = sandbox.copy_project(START)
    try: yield p
    finally: shutil.rmtree(p.parent)
def table(program, points=POINTS, **kw):
    with cf.ThreadPoolExecutor(4) as ex: rs = list(ex.map(lambda p: one(program, f"{p[0]}:{p[1]}", **kw), points))
    return {f"{s}:{w}": r for (s, w), r in zip(points, rs)}
if __name__ == "__main__":
    import importlib.metadata as md
    out = {"versions": {p: md.version(p) for p in ("langgraph", "langgraph-checkpoint", "langgraph-checkpoint-sqlite")}}
    out["not killed"] = {p: one(p, "-") for p in ("saved", "keyed", "graph")}
    out["nothing saved, killed after step 3"] = one("saved", "3:saved", forget=True)
    out["saved, killed after step 3"] = one("saved", "3:saved"); out["saved, other computer"] = one("saved", "3:saved", fresh=True)
    out["by hand, saved after each step"] = table("saved"); 
    P2 = [(s, w) for s in (1, 2, 3, 4) for w in ("before reply", "reply", "reply saved", "before act", "act", "saved")] + [(5, "before reply"), (5, "reply"), (5, "saved")]
    out["by hand, with a key"] = table("keyed", P2)
    G = [(s, w) for s in (1, 2, 3, 4) for w in ("before reply", "before act", "act")] + [(5, "before reply")]
    out["graph"] = {d: table("graph", G, durability=d) for d in ("sync", "async", "exit")}
    with cf.ThreadPoolExecutor(4) as ex:
        out["async, 20 times"] = {f"{s}:before reply": [one_["done"] for one_ in ex.map(lambda _: one("graph", f"{s}:before reply", durability="async"), range(20))] for s in (2, 4, 5)}
        os.environ["REPLY_SECONDS"] = "0.5"      # a model needs time to write; by then the state is on the disk
        out["async, 20 times, the model writes for half a second"] = {f"{s}:while the model writes": [one_["done"] for one_ in ex.map(lambda _: one("graph", f"{s}:while the model writes", durability="async"), range(20))] for s in (2, 4, 5)}
        out["sync and exit, the model writes for half a second"] = {d: one("graph", "5:while the model writes", durability=d)["done"] for d in ("sync", "exit")}
    with sandbox_copy() as p: out["the shop's tests with the fault still in"] = finch.act("run_command", {"command": "python3 -m unittest"}, p, finch.Settings())["result"][-160:]; src = (p / "kiosk/hours.py").read_text().splitlines(); out["line of the fault"] = [i + 1 for i, l in enumerate(src) if "when.time() <= closes" in l]
    (HERE / "crash.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, t in [(k, out[k]) for k in ("by hand, saved after each step", "by hand, with a key")] + [("graph " + d, t) for d, t in out["graph"].items()]:
        print("##", k)
        for p, r in t.items(): print(f"{p:18}", r["done"], "sent", r["messages sent"], "file", r["right file"], [x["says"][:40] or x["error"] for x in r["processes"]][-1])
    for k in ("nothing saved, killed after step 3", "saved, killed after step 3", "saved, other computer"): print("##", k); [print("  ", x) for x in out[k]["log"]]; print(out[k]["right file"], out[k]["messages sent"])
    print({k: collections.Counter(json.dumps(d) for d in v) for k, v in out["async, 20 times"].items()}); print({k: collections.Counter(json.dumps(d) for d in v) for k, v in out["async, 20 times, the model writes for half a second"].items()})
