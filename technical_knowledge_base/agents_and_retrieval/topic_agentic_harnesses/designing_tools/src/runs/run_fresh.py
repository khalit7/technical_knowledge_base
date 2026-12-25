"""usage: python3 -B run3.py <set-up> <practice|test> [first run] [how many runs, else 5]   Five runs a task, 12 side by side, two set-ups at once, scored by the world's runner. Writes records/<set>_<set-up>/. Can be started again."""
import dataclasses, fcntl, hashlib, json, pathlib, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import tools3
import finch, runner, build_tasks as B
setup, which = sys.argv[1:3]; first = int((sys.argv + ["1"])[3]); many = int((sys.argv + ["1", "5"])[4]) if len(sys.argv) > 4 else 5; PORT = 8019
kept = B.hold(fcntl.LOCK_SH)
s = finch.Settings(model="small", tools=tools3.use(setup), server=f"http://127.0.0.1:{PORT}/v1", extra={"chat_template_kwargs": {"enable_thinking": False}})
folder = tools3.HERE / "records" / f"fresh_{setup}"; folder.mkdir(parents=True, exist_ok=True); results = folder / "results.jsonl"
about = {"setup": setup, "settings": json.loads(json.dumps(dataclasses.asdict(s))), "world": runner.CODE, "tools3": hashlib.sha256(b"".join((tools3.HERE / f).read_bytes() for f in ("tools3.py", "hands3.py"))).hexdigest()[:12], "tools": [finch.TOOLS[t] for t in s.tools]}
if (folder / "about.json").exists() and json.loads((folder / "about.json").read_text()) != about: raise SystemExit("made with other settings or code: move the folder away")
(folder / "about.json").write_text(json.dumps(about, indent=1))
tasks = [t for t in json.loads((tools3.W / "out/tasks.json").read_text()) if t["set"] == which]
done = {(r["task"], r["run"]) for r in map(json.loads, results.read_text().splitlines())} if results.exists() else set()
jobs = [(t, r) for r in range(first, first + many) for t in tasks if (t["name"], r) not in done]; lock = threading.Lock(); failed = []; start = time.time()
def go(j):
    t, r = j
    try: row = {**runner.one(t["name"], t["text"], r, s, folder), "made": t["made"]}
    except Exception as err: failed.append(f"{t['name']}_{r}: {type(err).__name__}: {err}"); return
    with lock: open(results, "a").write(json.dumps(row) + "\n")
with ThreadPoolExecutor(12) as ex: list(ex.map(go, jobs))
rows = [json.loads(x) for x in results.read_text().splitlines()] if results.exists() else []
print(f"fresh_{setup}: {len(rows)} records, {sum(r['passed'] for r in rows)} solved, {len(jobs)} new in {time.time() - start:.0f} s", flush=True)
if failed or len({(r["task"], r["run"]) for r in rows if first <= r["run"] < first + many}) != many * len(tasks): print("NOT DONE", failed[:5]); sys.exit(1)
