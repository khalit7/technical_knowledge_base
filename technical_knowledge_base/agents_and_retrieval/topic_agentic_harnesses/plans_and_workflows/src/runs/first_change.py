"""How the free loop solved its tries: was its first change already right? (section 2; found by looking after the runs, not planned)
Plays every recorded try of records/small/plain (seeds 21 to 25) again in the sandbox, call by call, without a model. A try is scored with the hidden tests
after the first REPLY that has an accepted change (edit_file answered "Changed"), and again at its end. usage: nice -n 15 python3 -B first_change.py <records folder>   writes first_change.json"""
import json, pathlib, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import build_tasks as B, finch, runner, sandbox as S
BIG = pathlib.Path.home() / "kb_data/agents/world/tasks"; R = pathlib.Path(sys.argv[1]) / "small/plain"
def play(p):
    task, seed = p.stem.rsplit("_", 1); ev = [json.loads(x) for x in p.read_text().split("\n") if x]; st = finch.Settings(**{**ev[0]["settings"], "tools": tuple(ev[0]["settings"]["tools"])})
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); o = dict(task=task, seed=int(seed), solved=ev[-1]["passed"], first=None, others=0, calls_before=0, edits_after=0, command_between=False, by_command=False)
    try:
        w = S.copy_project(BIG / task / "start", tmp); i = 1; reply = -1; command = False
        while i < len(ev) and ev[i]["kind"] != "end":
            assert ev[i]["kind"] == "model", (p, i); i += 1; new = False
            while ev[i]["kind"] == "tool":
                e = ev[i]; i += 1; r = finch.act(e["name"], e["args"], w, st)["result"]; o["others"] += r != e["result"]
                edit = e["name"] == "edit_file" and r.startswith("Changed")
                if o["first"] is None: new |= edit; o["calls_before"] += not new
                elif edit: o["edits_after"] += 1; o["command_between"] |= command
                elif e["name"] == "run_command": command = True
                if o["first"] is None and not new and runner.changes(BIG / task / "start", w): o["by_command"] = True
            if new: o["first"] = B.hidden(w, task)["passed"]
        o["end"] = B.hidden(w, task)["passed"]
    finally: shutil.rmtree(tmp, ignore_errors=True)
    return o
if __name__ == "__main__":
    fs = sorted(R.glob("*_2[1-5].jsonl")); assert len(fs) == 230
    with ThreadPoolExecutor(4) as ex: rows = list(ex.map(play, fs))
    s = [r for r in rows if r["solved"]]; late = [r for r in s if not r["first"]]
    o = {"tries": 230, "solved": len(s), "replay ends as recorded": sum(r["end"] == r["solved"] for r in rows), "results that differ in the replay": sum(r["others"] for r in rows), "no change with edit_file": sum(r["first"] is None for r in rows),
         "first change right": sum(bool(r["first"]) for r in rows), "first change right, solved": sum(bool(r["first"]) for r in s), "first change right, not solved in the end": sum(bool(r["first"]) and not r["solved"] for r in rows),
         "solved only by a later change": len(late), "of these with a command between": sum(r["command_between"] for r in late), "of these without any edit_file": sum(r["first"] is None for r in late), "something changed by a command before the first edit": sum(r["by_command"] for r in rows),
         "calls before the first change, median": sorted(r["calls_before"] for r in rows if r["first"] is not None)[sum(r["first"] is not None for r in rows) // 2], "rows": rows}
    (H / "first_change.json").write_text(json.dumps(o)); print(json.dumps({k: v for k, v in o.items() if k != "rows"}, indent=1))
