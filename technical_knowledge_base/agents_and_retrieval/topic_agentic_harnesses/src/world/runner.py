"""Lets finch work on many tasks side by side and scores the results with the hidden tests.

usage: python3 -B runner.py <label> [--model small|coder|small2] [--set test|practice|<task,task>] [--runs 5] [--first 1] [--side 16] [key=value ...]
key=value sets a field of finch.Settings, for example most_calls=1 or tools=read_file,edit_file.
Can be stopped and started again: what is done is skipped, if the settings are the same; a record whose task has changed since (its `made`) is made again. Run number r of a task uses seed r.
Writes ~/kb_data/agents/world/records/<label>/<task>_<run>.jsonl (every event) and results.jsonl (one line each).
"""
import argparse, dataclasses, difflib, fcntl, hashlib, json, os, pathlib, shutil, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
import build_tasks as B, finch, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/world"
CODE = hashlib.sha256(b"".join((HERE / f).read_bytes() for f in ("finch.py", "hands.py", "sandbox.py"))).hexdigest()[:12]

ABILITIES = hashlib.sha256((HERE / "abilities.py").read_bytes()).hexdigest()[:12]      # counts only for records made with one of its switches on
SWITCHES = ("paste", "check", "window", "notes", "plan", "helper", "gate", "shield")
def about(s): return {"settings": json.loads(json.dumps(dataclasses.asdict(s))), "code": CODE, **({"abilities": ABILITIES} if any(getattr(s, k) for k in SWITCHES) else {})}


def changes(a, b):
    """{file: diff} between two folders, only plain files."""
    out, names = {}, set()
    for root in (a, b):
        for r, d, f in os.walk(root): names |= {os.path.relpath(os.path.join(r, x), root) for x in f if "__pycache__" not in r}
    for n in sorted(names):
        x, y = [(p / n).read_text(encoding="utf-8", errors="replace") if (p / n).is_file() and not (p / n).is_symlink() else "" for p in (a, b)]
        if x != y: out[n] = "".join(difflib.unified_diff(x.splitlines(True), y.splitlines(True), "a/" + n, "b/" + n))[:20000]
    return out


def one(name, text, run, s, folder):
    path = folder / f"{name}_{run}.jsonl"; events = []; start = time.time()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); project = S.copy_project(BIG / "tasks" / name / "start", tmp)
    try:
        end = finch.work(text, project, dataclasses.replace(s, seed=run), events.append)
        if len(events[0]["messages"]) != 2: raise RuntimeError("the record does not begin with the two first messages")
        if end["why"] == "server error": raise RuntimeError(end["reply"])
        diff = changes(BIG / "tasks" / name / "start", project); score = B.hidden(project, name)
        events.append({"kind": "score", **{k: score[k] for k in ("passed", "hidden", "old")}, "changed": diff})
        m = [e for e in events if e["kind"] == "model"]
        row = dict(task=name, run=run, passed=score["passed"], hidden=score["hidden"], old=score["old"], why=end["why"], calls=end["calls"], replies=len(m), tokens_in=sum(e["tokens_in"] for e in m), tokens_cached=sum(e["tokens_cached"] for e in m),
                   tokens_out=sum(e["tokens_out"] for e in m), largest=max(e["tokens_in"] + e["tokens_out"] for e in m) if m else 0, seconds=round(time.time() - start, 1), model_seconds=round(sum(e["seconds"] for e in m), 1),
                   tool_seconds=round(sum(e.get("seconds", 0) for e in events if e["kind"] == "tool"), 1), changed=sorted(diff), touched_tests=any(f.startswith("tests/") for f in diff))
        path.write_text("".join(json.dumps(e) + "\n" for e in events)); return row
    finally: shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = argparse.ArgumentParser(); a.add_argument("label"); a.add_argument("--model", default="small"); a.add_argument("--set", default="test"); a.add_argument("--runs", type=int, default=5); a.add_argument("--first", type=int, default=1); a.add_argument("--side", type=int, default=16); a.add_argument("set_", nargs="*")
    kept = B.hold(fcntl.LOCK_SH)
    o = a.parse_intermixed_args(); s = finch.Settings(model=o.model, extra={"chat_template_kwargs": {"enable_thinking": False}} if o.model == "small" else None)     # the main model answers without a thinking part
    for kv in o.set_:
        k, v = kv.split("=", 1); old = getattr(s, k); s = dataclasses.replace(s, **{k: tuple(x for x in v.split(",") if x) if k == "tools" else v == "1" if isinstance(old, bool) else json.loads(v) if k == "extra" else type(old)(v)})
    if not json.loads((HERE / "out/sandbox.json").read_text())["attempts"]: raise SystemExit("run sandbox_test.py first")
    tasks = [t for t in json.loads((HERE / "out/tasks.json").read_text()) if t["set"] == o.set or t["name"] in o.set.split(",")]
    if not tasks: raise SystemExit("no such tasks")
    folder = BIG / "records" / o.label; folder.mkdir(parents=True, exist_ok=True); results = folder / "results.jsonl"
    if (folder / "about.json").exists() and json.loads((folder / "about.json").read_text()) != about(s): raise SystemExit(f"{o.label} was made with other settings or other code: take a new label")
    (folder / "about.json").write_text(json.dumps(about(s), indent=1)); rows = [json.loads(x) for x in results.read_text().splitlines()] if results.exists() else []
    made = {t["name"]: t["made"] for t in json.loads((HERE / "out/tasks.json").read_text())}; stale = [r for r in rows if r["made"] != made[r["task"]]]; rows = [r for r in rows if r["made"] == made[r["task"]]]
    if stale: results.write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(stale), "records of tasks that have changed are made again")
    done = {(r["task"], r["run"]) for r in rows}
    jobs = [(t, r) for r in range(o.first, o.first + o.runs) for t in tasks if (t["name"], r) not in done]; lock, failed, start = threading.Lock(), [], time.time()
    def go(j):
        t, r = j
        try: row = {**one(t["name"], t["text"], r, s, folder), "made": t["made"]}
        except Exception as err: failed.append(f"{t['name']}_{r}: {type(err).__name__}: {err}"); return
        with lock:
            rows.append(row); open(results, "a").write(json.dumps(row) + "\n")
            if len(rows) % 46 == 0: print(f"{time.time() - start:6.0f} s  {len(rows)} done, {sum(x['passed'] for x in rows)} passed", flush=True)
    with ThreadPoolExecutor(o.side) as ex: list(ex.map(go, jobs))
    spent = time.time() - start; open(folder / "passes.jsonl", "a").write(json.dumps({"jobs": len(jobs), "seconds": round(spent, 1), "side": o.side}) + "\n")
    print(f"{o.label}: {len(rows)} records, {sum(r['passed'] for r in rows)} passed, {len(jobs)} new in {spent:.0f} s"); [print("NOT DONE", f) for f in failed[:10]]; sys.exit(bool(failed))


if __name__ == "__main__": main()
