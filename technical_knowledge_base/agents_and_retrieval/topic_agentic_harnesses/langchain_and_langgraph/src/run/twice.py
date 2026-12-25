"""Is an edit safe to repeat? Counts, over finch's 230 recorded runs (loop_small), the edits that would be done a second time; does one of them twice. usage: python -B twice.py   writes twice.json"""
import json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import finch, sandbox
R = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; edits = again = same = 0; runs = set(); real = set(); S = finch.Settings()
for f in sorted(R.glob("*_*.jsonl")):
    for e in map(json.loads, open(f)):
        if e["kind"] == "tool" and e["name"] == "edit_file" and e["result"].startswith("Changed"):
            edits += 1
            if e["args"]["new"].count(e["args"]["old"]) == 1: again += 1; runs.add(f.stem); same += e["args"]["new"] == e["args"]["old"]; real |= {f.stem} if e["args"]["new"] != e["args"]["old"] else set()      # the old text is still there once: the edit would be done again
ev = [e for e in map(json.loads, open(R / "last-bottle_4.jsonl")) if e["kind"] == "tool" and e["name"] == "edit_file" and e["result"].startswith("Changed")]
def after(twice):
    p = sandbox.copy_project(pathlib.Path.home() / "kb_data/agents/world/tasks/last-bottle/start")
    said = [finch.act("edit_file", e["args"], p, S)["result"] for e in ev for _ in range(2 if twice and e is ev[-1] else 1)]
    out = finch.act("run_command", {"command": "python3 -m unittest 2>&1 | tail -4"}, p, S)["result"]; code = (p / "kiosk/basket.py").read_text(); shutil.rmtree(p.parent); return {"edits": said, "tests": out, "code": code[code.index("    def remove"):][:700] if "    def remove" in code else code[-900:]}
out = {"edits done": edits, "would be done a second time": again, "in runs": len(runs), "of these, old and new are the same text": same, "would change the file again": again - same, "would change it again, in runs": len(real), "example": {"run": "last-bottle_4", "args": ev[-1]["args"], "once": after(False), "twice": after(True)}}
(HERE / "twice.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
