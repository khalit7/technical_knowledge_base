"""Run A: finch's plain loop with four ways to change a file, with and without a syntax check. See PLAN.md.
usage: python3 -B run_a.py practice|test --runs 5 --first 11 [--side 40] [--minutes 22] [--arms whole,exact,...]
Stops taking new work after --minutes; start it again to go on. Records in records/<arm>/."""
import argparse, dataclasses, json, pathlib, random, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
L4 = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"
sys.path.insert(0, str(W))
import build_tasks as B, finch, runner, sandbox as S

PATCH = """Change files with a patch in the unified diff format, for example:
--- a/kiosk/example.py
+++ b/kiosk/example.py
@@ -12,3 +12,4 @@
 a line that stays
-a line that goes
+a new line
+one more new line
 a line that stays
The two numbers after - are the first line and the number of lines in the old file, those after + the same for the new file. Lines that stay begin with a space."""
finch.TOOLS["apply_patch"] = finch.tool("apply_patch", PATCH, patch="The whole patch")
FORMS = {"whole": ("read_file", "write_file", "run_command"), "exact": ("read_file", "edit_file", "run_command"), "patch": ("read_file", "apply_patch", "run_command"), "shell": ("read_file", "run_command")}
CHECK = "\n[Check: {file} cannot be read by Python any more. {error}. The change was kept, please repair it.]"
SERVER = "http://127.0.0.1:8024/v1"
CTX, plain_act = {}, finch.act

def inside(call, project):
    done = S.run(["python3", "/hands4.py"], project, stdin=json.dumps(call), extra=("--ro-bind", str(L4 / "hands4.py"), "/hands4.py"))
    return json.loads(done["output"])

def act(name, args, project, s):
    c = CTX[str(project)]
    if name == "apply_patch" and name in s.tools and set(args) == {"patch"}: d = inside({"name": name, "args": args}, project); done = {"result": d["result"], "notes": d["notes"], "seconds": 0}
    else: done = plain_act(name, args, project, s)
    if name == "read_file" or name not in s.tools: return done
    new = inside({"name": "state"}, project); old = c["state"]; c["state"] = new
    ch = {p: {"text": new.get(p, {}).get("text"), "error": new.get(p, {}).get("error"), "error_before": old.get(p, {}).get("error"), "is_new": p not in old, "gone": p not in new} for p in set(old) | set(new) if old.get(p, {}).get("sha") != new.get(p, {}).get("sha")}
    if ch: done["changed"] = ch
    if c["check"]:
        for p in sorted(ch):
            if ch[p]["error"]: done["result"] += CHECK.format(file=p, error=ch[p]["error"])
    return done
finch.act = act

def one(t, run, arm):
    form, check = arm.split("_")[0], arm.endswith("_check"); folder = L4 / "records" / arm; folder.mkdir(parents=True, exist_ok=True)
    s = finch.Settings(model="small", server=SERVER, tools=FORMS[form], seed=run, extra={"chat_template_kwargs": {"enable_thinking": False}})
    events, start = [], time.time(); tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); base = B.BIG / "tasks" / t["name"] / "start"; project = S.copy_project(base, tmp)
    try:
        CTX[str(project)] = {"state": inside({"name": "state"}, project), "check": check}
        end = finch.work(t["text"], project, s, events.append)
        if end["why"] == "server error": raise RuntimeError(end["reply"])
        broken = [p for p, e in CTX[str(project)]["state"].items() if e.get("error")]
        diff = runner.changes(base, project); score = B.hidden(project, t["name"]); m = [e for e in events if e["kind"] == "model"]
        events.append({"kind": "score", **{k: score[k] for k in ("passed", "hidden", "old")}, "changed": diff})
        row = dict(arm=arm, task=t["name"], run=run, made=t["made"], passed=score["passed"], hidden=score["hidden"], old=score["old"], why=end["why"], calls=end["calls"], tokens_in=sum(e["tokens_in"] for e in m), tokens_out=sum(e["tokens_out"] for e in m), seconds=round(time.time() - start, 1), broken_at_end=broken, changed=sorted(diff))
        (folder / f"{t['name']}_{run}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events)); return row
    finally: CTX.pop(str(project), None); shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("set"); a.add_argument("--runs", type=int, default=5); a.add_argument("--first", type=int, default=11); a.add_argument("--side", type=int, default=40); a.add_argument("--minutes", type=float, default=22); a.add_argument("--arms", default=",".join(f + c for f in FORMS for c in ("", "_check"))); o = a.parse_args()
    if not json.loads((W / "out/sandbox.json").read_text())["attempts"]: raise SystemExit("run sandbox_test.py first")
    out = L4 / f"results_{o.set}.jsonl"; rows = [json.loads(l) for l in out.read_text().splitlines()] if out.exists() else []; done = {(r["arm"], r["task"], r["run"]) for r in rows}
    tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == o.set]; jobs = []
    for r in range(o.first, o.first + o.runs):
        part = [(t, r, arm) for t in tasks for arm in o.arms.split(",") if (arm, t["name"], r) not in done]; random.Random(r).shuffle(part); jobs += part
    print(len(jobs), "to do", flush=True); start, lock, failed, n = time.time(), threading.Lock(), [], [0]
    def go(j):
        if time.time() - start > o.minutes * 60: return
        try: row = one(*j)
        except Exception as err: failed.append(f"{j[2]} {j[0]['name']}_{j[1]}: {type(err).__name__}: {err}"); return
        with lock:
            open(out, "a").write(json.dumps(row) + "\n"); n[0] += 1
            if n[0] % 50 == 0: print(f"{time.time() - start:6.0f} s  {n[0]} done", flush=True)
    with ThreadPoolExecutor(o.side) as ex: list(ex.map(go, jobs))
    print(f"{n[0]} new in {time.time() - start:.0f} s, {len(jobs) - n[0]} left, {len(failed)} failed"); [print("FAILED", f) for f in failed[:10]]
