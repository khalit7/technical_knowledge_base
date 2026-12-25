"""Lesson 6: finch on the tasks with one thing changed, scored as in the world.
usage: python3 -B run6.py <label> <test|practice> <runs> <seconds allowed> [cap=N] [pad=1] [note=1]     (server: serve6.sh, port 8026)
Records in records/<label>/, one line per try in results.jsonl. Can be started again: what is done is skipped."""
import dataclasses, json, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import abilities, finch, runner
HERE = pathlib.Path(__file__).resolve().parent
label, which, runs, allowed = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); more = dict(a.split("=") for a in sys.argv[5:])
s = finch.Settings(model="small", server="http://127.0.0.1:8026/v1", most_result=int(more.get("cap", 20000)), extra={"chat_template_kwargs": {"enable_thinking": False}})
if more.get("pad"):
    PAD = (HERE / "pad.txt").read_text(); real = abilities.Abilities.first_messages
    abilities.Abilities.first_messages = lambda self, system, task: real(self, system + PAD, task)
if more.get("note"):      # a cut result says how to get the rest (added after the first look at cap2000; see plan.md)
    act = finch.act
    def with_note(name, args, project, s):
        d = act(name, args, project, s); m = re.search(r"\n\[cut here: (\d+) more characters\]", d["result"])
        if m:
            shown = d["result"][:m.start()].count("\n") + 1
            how = f"This was up to line {shown}. To read on, call run_command with: sed -n '{shown},{shown + 40}p' {args['path']}" if name == "read_file" else "To see another part, run the command again with | tail, | grep or | sed -n '41,80p' behind it"
            d["result"] = d["result"][:m.start()] + f"\n[cut here: {m[1]} more characters. {how}]" + d["result"][m.end():]
        return d
    finch.act = with_note
folder = HERE / "records" / label; folder.mkdir(parents=True, exist_ok=True); out = folder / "results.jsonl"
(folder / "about.json").write_text(json.dumps({"settings": dataclasses.asdict(s), "more": more, "code": runner.CODE}, indent=1))
rows = [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []; done = {(r["task"], r["run"]) for r in rows}
tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]
jobs = [(t, r) for r in range(1, runs + 1) for t in tasks if (t["name"], r) not in done]; lock = threading.Lock(); bad = []; t0 = time.time()
def go(j):
    if time.time() - t0 > allowed: return
    t, r = j
    try: row = {**runner.one(t["name"], t["text"], r, s, folder), "made": t["made"]}
    except Exception as err: bad.append(f"{t['name']}_{r}: {type(err).__name__}: {err}"); return
    with lock: rows.append(row); open(out, "a").write(json.dumps(row) + "\n")
with ThreadPoolExecutor(16) as ex: list(ex.map(go, jobs))
(folder / "passes.txt").open("a").write(f"{len(jobs)} jobs {time.time() - t0:.0f} s\n")
print(f"{label}: {len(rows)} of {runs * len(tasks)} done, {sum(r['passed'] for r in rows)} passed, {time.time() - t0:.0f} s, failed {len(bad)}", *bad[:5], sep="\n"); sys.exit(bool(bad) or len(rows) < runs * len(tasks))
