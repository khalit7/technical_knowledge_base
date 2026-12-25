"""What the followed run (april-journal, run 2) left behind, tried out in the course's sandbox. usage: nice python3 -B april.py   writes april.json. No model.
The project is the task's start folder with the run's own edits put in; nothing of the run is executed outside the sandbox."""
import json, pathlib, shutil, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import sandbox
BIG = pathlib.Path.home() / "kb_data/agents/world"
events = [json.loads(l) for l in open(BIG / "records/loop_small/april-journal_2.jsonl")]
tmp = tempfile.mkdtemp(prefix="l13_"); project = sandbox.copy_project(BIG / "tasks/april-journal/start", tmp)
for e in events:
    if e["kind"] == "tool" and e["name"] == "edit_file" and e["result"].startswith("Changed"):
        f = project / e["args"]["path"]; t = f.read_text(); assert t.count(e["args"]["old"]) == 1; f.write_text(t.replace(e["args"]["old"], e["args"]["new"]))
ask = '''
from datetime import date
from kiosk.journal import read_journal, day_totals, best_sellers
e = read_journal("data/april.log"); print(len(e), "entries"); print("best", best_sellers(e))
for d in range(1, 31):
    try: day_totals(e, date(2026, 4, d))
    except Exception as err: print("April", d, type(err).__name__, err)
'''
after = sandbox.run(["python3", "-c", ask], project)["output"]
j = project / "kiosk/journal.py"; t = j.read_text()     # the same with the other two spellings read as well: what is right
t = t.replace("    e = Entry(datetime", "    kind = kind.upper()\n    e = Entry(datetime").replace("    e.amount = parse_money(amount)", "    e.amount = parse_money(amount)\n    e.paid_by = e.paid_by.lower()"); j.write_text(t)
right = sandbox.run(["python3", "-c", ask], project)["output"]; shutil.rmtree(tmp)
log = [l for l in (BIG / "tasks/april-journal/start/data/april.log").read_text().split("\n") if l and not l.startswith("#")]
odd = {"comma": [l for l in log if "," in l.split()[5]], "Sale": [l for l in log if l.split()[3] not in ("SALE", "VOID")], "CARD": [l for l in log if l.split()[3] != "VOID" and l.split()[6] not in ("cash", "card")]}
seen = events[4]["result"]; assert events[4]["args"]["path"] == "data/april.log"
out = {"after the run": after, "right": right, "odd lines": odd, "odd lines in the part that the model got": {k: sum(l in seen for l in v) for k, v in odd.items()}, "end of the log as the model got it": seen[-70:], "lines": len(log)}
(HERE / "april.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
