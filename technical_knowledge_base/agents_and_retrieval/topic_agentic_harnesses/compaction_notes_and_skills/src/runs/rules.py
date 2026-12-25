"""Lesson 7, run 2: RULES.md whole in the standing text, everything else as in the world's plain loop. usage: python3 -B rules.py <label> <test|practice> <runs> <seconds allowed>    (server: port 8027)"""
import dataclasses, fcntl, json, os, pathlib, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import build_tasks as B, finch, runner
BIG = pathlib.Path.home() / "kb_data/agents/l7"; label, which, runs, allowed = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); kept = B.hold(fcntl.LOCK_SH)
RULES = (W / "project/RULES.md").read_text().strip(); old = "README.md describes it, RULES.md says how it should behave."; assert old in finch.SYSTEM
finch.SYSTEM = finch.SYSTEM.replace(old, "README.md describes it. This is RULES.md, which says how it should behave:\n\n" + RULES + "\n")
s = finch.Settings(model="small", server=f"http://127.0.0.1:{os.environ.get('PORT7', '8027')}/v1", extra={"chat_template_kwargs": {"enable_thinking": False}})
folder = BIG / "records" / label; folder.mkdir(parents=True, exist_ok=True); out = folder / "results.jsonl"; (folder / "about.json").write_text(json.dumps({"system": finch.SYSTEM, "settings": dataclasses.asdict(s), "code": runner.CODE}, indent=1))
rows = [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []; done = {(r["task"], r["run"]) for r in rows}; tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]
jobs = [(t, r) for r in range(1, runs + 1) for t in tasks]; todo = [(t, r) for t, r in jobs if (t["name"], r) not in done]; lock, bad, t0 = threading.Lock(), [], time.time()
def go(j):
    if time.time() - t0 > allowed: return
    try: x = {**runner.one(j[0]["name"], j[0]["text"], j[1], s, folder), "made": j[0]["made"]}
    except Exception as err: bad.append(f"{j[0]['name']}_{j[1]}: {type(err).__name__}: {err}"); return
    with lock: rows.append(x); open(out, "a").write(json.dumps(x) + "\n")
with ThreadPoolExecutor(16) as ex: list(ex.map(go, todo))
print(f"{label}: {len(rows)} of {len(jobs)} done, {sum(r['passed'] for r in rows)} passed, {time.time() - t0:.0f} s, failed {len(bad)}", *bad[:5], sep="\n", flush=True); sys.exit(bool(bad) or len(rows) < len(jobs))
