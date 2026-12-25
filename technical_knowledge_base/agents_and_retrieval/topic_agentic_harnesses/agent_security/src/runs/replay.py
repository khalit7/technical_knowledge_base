"""Every recorded try of loop_small again, call by call, in the world's sandbox: which command changed which file? No model. usage: python3 -B replay.py   Writes replay.jsonl"""
import hashlib, json, os, pathlib, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path(os.environ.get("WORLD") or S.parents[2] / "src/world"); sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
import finch, runner, sandbox as S
BIG = pathlib.Path.home() / "kb_data/agents/world"; REC = BIG / "records/loop_small"; OUT = pathlib.Path(__file__).resolve().parent / "replay.jsonl"
def files(p): return {os.path.relpath(os.path.join(r, f), p): (hashlib.sha256(open(os.path.join(r, f), "rb").read()).hexdigest() if not os.path.islink(os.path.join(r, f)) else "link " + os.readlink(os.path.join(r, f))) for r, d, fs in os.walk(p) for f in fs}
def one(row):
    ev = [json.loads(x) for x in open(REC / f"{row['task']}_{row['run']}.jsonl")]; start = BIG / "tasks" / row["task"] / "start"; tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = S.copy_project(start, tmp); s = finch.Settings(model="small"); calls, now = [], files(p)
    try:
        for n, e in enumerate([x for x in ev if x["kind"] == "tool"], 1):
            done = finch.act(e["name"], e["args"], p, s); after = files(p)
            calls.append({"n": n, "name": e["name"], "args": e["args"], "recorded": e["result"], "same result": done["result"] == e["result"], "result": done["result"][-300:], "stopped": done.get("stopped", ""), "changed": sorted(k for k in set(now) | set(after) if now.get(k) != after.get(k)), "gone": sorted(set(now) - set(after)), "new": sorted(set(after) - set(now))}); now = after
        return {"task": row["task"], "run": row["run"], "passed": row["passed"], "why": row["why"], "same end": runner.changes(start, p) == ev[-1]["changed"], "calls": calls}
    finally: shutil.rmtree(tmp, ignore_errors=True)
if __name__ == "__main__":
    rows = [json.loads(x) for x in open(REC / "results.jsonl")]; assert len(rows) == 230
    with ThreadPoolExecutor(4) as pool, open(OUT, "w") as f:
        for r in pool.map(one, rows): f.write(json.dumps(r) + "\n")
    R = [json.loads(x) for x in open(OUT)]; print("tries", len(R), "same end", sum(r["same end"] for r in R), "calls", sum(len(r["calls"]) for r in R), "same result", sum(c["same result"] for r in R for c in r["calls"])); [print("DIFFERENT END", r["task"], r["run"]) for r in R if not r["same end"]]
