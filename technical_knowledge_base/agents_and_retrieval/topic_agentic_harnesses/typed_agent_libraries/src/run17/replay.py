"""Was a lost try ever right on its way? Replays the recorded calls of the lost tries of rep_tool and say_forced (seeds 76 to 85) in the course's sandbox, without a model; the hidden tests run after every change of a Python file.
usage: nice python3 -B replay.py     Writes runs17/replay.json. Idea and first count: the expert's review of 26 December 2026."""
import collections, hashlib, json, os, pathlib, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path[:0] = [str(WORLD)]
import build_tasks as B, finch, runner, sandbox as S
R = pathlib.Path(os.environ.get("RECORDS17") or pathlib.Path.home() / "kb_data/agents/l17/records"); s = finch.Settings(model="small")
def state(p): return hashlib.sha256(b"".join(str(f.relative_to(p)).encode() + f.read_bytes() for f in sorted(p.rglob("*.py")) if f.is_file())).hexdigest()
def one(p):
    d = json.loads(p.read_text()); r = d["row"]; tmp = pathlib.Path(tempfile.mkdtemp(prefix="rp_"))
    try:
        start = runner.BIG / "tasks" / r["task"] / "start"; project = S.copy_project(start, tmp); last = state(project); right = []; tools = d["record"][-1]["tools"]
        for t in tools:
            finch.act(t["name"], t["args"], project, s); now = state(project)
            if now != last: last = now; right.append(B.hidden(project, r["task"])["passed"])
        return {"setup": r["setup"], "task": r["task"], "seed": r["seed"], "why": r["why"], "changes": len(right), "ever_right": any(right), "edit_calls": sum(t["name"] == "edit_file" for t in tools), "same_files_at_the_end": sorted(runner.changes(start, project)) == r["changed"]}
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    jobs = [p for u in ("rep_tool", "say_forced") for p in sorted((R / u).glob("*.json")) if (lambda r: r["seed"] >= 76 and not r["passed"])(json.loads(p.read_text())["row"])]
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, jobs))
    total = {"lost": len(out), "ever_right": sum(x["ever_right"] for x in out), "no_edit_call": sum(not x["edit_calls"] for x in out), "no_change": sum(not x["changes"] for x in out), "ended": dict(collections.Counter(x["why"] for x in out)), "same_files_at_the_end": sum(x["same_files_at_the_end"] for x in out)}
    (HERE.parent / "runs17/replay.json").write_text(json.dumps({"total": total, "tries": out}, indent=1) + "\n"); print(total)
