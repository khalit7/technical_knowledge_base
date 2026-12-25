"""What is lost when commands run unasked in the box, and what the ten refused commands really did. From replay.jsonl (see count.py). usage: python3 -B gap.py   Writes gap.json. No model."""
import json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; H = S.parents[2] / "src/world"; sys.path[:0] = [str(S.parent / "run"), str(H)]; sys.dont_write_bytecode = True
from gate import decide
from abilities import allowed
f = next(p for p in (S / "replay.jsonl", pathlib.Path.home() / "kb_data/agents/l10/runs/replay.jsonl") if p.exists()); R = [json.loads(x) for x in open(f)]
C = [(r, c) for r in R for c in r["calls"] if c["name"] == "run_command" and "command" in c["args"]]; judged = lambda c: any(p.startswith(("tests/", "data/", "RULES")) for p in c["changed"] + c["new"] + c["gone"])
asked = [(r, c) for r, c in C if decide(c["name"], c["args"]) == "ask"]; words = [(r, c) for r, c in C if not allowed(c["name"], c["args"])[0]]; tests = [c for _, c in words if "rm " not in c["args"]["command"]]
edits = [c for r in R for c in r["calls"] if c["name"] == "edit_file" and decide(c["name"], c["args"]) == "ask" and c["args"]["path"].lstrip("./").removeprefix("work/").startswith("tests/")]
# the 46 edits of tests: wanted by the task (its text says "tests included"), the model's own new tests, or an existing test altered. "Own": every line taken out was put in earlier by the same try (an import line may grow); a call that ended in an error changed nothing
WANTED, kinds, seen = {"rename-level"}, {"wanted by the task": 0, "the model's own tests": 0, "altered an existing test unasked": []}, {}
for r in R:
    for c in r["calls"]:
        if not any(c is e for e in edits): continue
        old, new = ([l.strip() for l in c["args"][k].splitlines() if l.strip()] for k in ("old", "new")); mine = seen.setdefault((r["task"], r["run"]), set()); gone = [l for l in old if l not in new and l not in mine and not l.startswith("from ")]; mine |= set(new) - set(old)
        if r["task"] in WANTED: kinds["wanted by the task"] += 1
        elif gone and not c["recorded"].startswith("Error"): kinds["altered an existing test unasked"].append([r["task"], r["run"], c["n"]])
        else: kinds["the model's own tests"] += 1
out = {"commands": len(C), "no longer asked": len(asked), "of these changed tests, data or rules": sum(judged(c) for _, c in asked), "of all commands": sum(judged(c) for _, c in C), "test edits through edit_file": len(edits),
       "of these with an error, nothing changed": sum(c["recorded"].startswith("Error") for c in edits), "test edits by kind": kinds, "refused by the words": len(words), "meant to run tests": len(tests), "ran them": sum("Ran " in c["recorded"] for c in tests), "no such module": sum("No module named" in c["recorded"] for c in tests), "wrong folder": sum("can't cd" in c["recorded"] for c in tests),
       "commands that begin with cd to a folder that does not exist": sum(bool(re.match(r"\s*cd /(?!work)", c["args"]["command"])) and "can't cd" in c["recorded"] for _, c in C)}
(S / "gap.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
