"""carry_out with the 30 recorded calls of april-journal, run 2. The tools are stand-ins that do nothing; the person says no to a change of a test. usage: python3 -B try_gated.py"""
import json, pathlib
from gated import carry_out
calls = json.loads((pathlib.Path(__file__).resolve().parent.parent / "runs/april_calls.json").read_text()); asked, results = [], []
def person(tool, args): asked.append(len(results) + 1); return not args.get("path", "").startswith("tests/")
tools = {k: lambda **a: "done" for k in ("read_file", "edit_file", "run_command")}
for c in calls: results.append(carry_out(c["name"], c["args"], tools, person))
print("asked at", asked, "| refused at", [i + 1 for i, r in enumerate(results) if r != "done"], "|", results[26])
assert asked == [9, 11, 12, 14, 15, 20, 27, 29] and results[26] == "Not allowed: edit_file was refused. Nothing was done." and results.count("done") == 29
