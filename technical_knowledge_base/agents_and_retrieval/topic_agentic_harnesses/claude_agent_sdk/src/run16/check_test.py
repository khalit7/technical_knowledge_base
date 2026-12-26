"""checked.py with the stand-in for the model, which says "Done." before it has done anything. Writes OUT/checked.json"""
import json, shutil
from stand import MEND, OUT, room, run
tmp, p = room(); q, seen = run("checked.py", [["Done."], MEND[1], ["Repaired."]], tmp, p, OUT / "checked.wire")
never = room(); q2, seen2 = run("checked.py", [["Done."]] * 9, never[0], never[1], OUT / "checked2.wire")
gone = room(); q3, seen3 = run("checked.py", [[["mcp__kiosk__run_command", {"command": "rm tests/test_money.py tests/test_till.py"}]], ["Done."], ["Done."], ["Done."]], gone[0], gone[1], OUT / "checked3.wire"); shutil.rmtree(gone[0])
limit = room(); q4, seen4 = run("checked.py", [["Done."]] * 9, limit[0], limit[1], OUT / "checked4.wire", {"max_budget_usd": 0.000001}); shutil.rmtree(limit[0])
last = [m for m in seen[1]["messages"] if m["role"] == "user"][-1]["content"]
json.dump({"printed": q.stdout, "errors": q.stderr[-500:], "replies": len(seen), "sent_back_with": last if isinstance(last, str) else "".join(b.get("text", "") for b in last), "changed": "02}" in (p / "kiosk/money.py").read_text(), "tests_removed": {"printed": q3.stdout, "replies": len(seen3)}, "limit": {"printed": q4.stdout, "errors": q4.stderr[-300:], "replies": len(seen4)}, "never": {"printed": q2.stdout, "replies": len(seen2)}}, open(OUT / "checked.json", "w"), indent=1)
shutil.rmtree(tmp); shutil.rmtree(never[0]); print(open(OUT / "checked.json").read()[:3000])
