"""What does num_turns count, and where does max_turns cut? A stand-in for the model writes four replies; in the second set one reply holds three calls. Writes OUT/turns.json"""
import json, shutil
from stand import MEND, OUT, room, run
READ = ["mcp__kiosk__read_file", {"path": "kiosk/money.py"}]
one, many = MEND, [[READ, ["mcp__kiosk__read_file", {"path": "RULES.md"}], ["mcp__kiosk__read_file", {"path": "README.md"}]], MEND[1], MEND[2], MEND[3]]
out = {}
for name, script in (("one call in each reply", one), ("three calls in the first reply", many)):
    for most in (31, 4, 3, 2, 1):
        tmp, p = room(); wire = OUT / "turns.wire"; q, seen = run("mend.py", script, tmp, p, wire, {"max_turns": most})
        lines = [json.loads(json.loads(x)["line"]) for x in open(wire) if '"dir": "out"' in x]; r = next(e for e in lines if e.get("type") == "result")
        calls = sum(e.get("type") == "control_request" and e["request"].get("message", {}).get("method") == "tools/call" for e in lines)
        out[f"{name}, max_turns={most}"] = {"replies": len(seen), "calls": calls, "num_turns": r["num_turns"], "subtype": r["subtype"], "is_error": r["is_error"], "exit": q.returncode, "changed": "02}" in (p / "kiosk/money.py").read_text(), "raised": q.stderr.strip().split("\n")[-1][:200]}
        shutil.rmtree(tmp)
json.dump(out, open(OUT / "turns.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
