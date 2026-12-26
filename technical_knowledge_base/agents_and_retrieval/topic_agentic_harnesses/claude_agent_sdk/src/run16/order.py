"""Seven calls from a script, and who is asked about each: asked.py, with the stand-in for the model. Writes OUT/order.json"""
import json, shutil
from stand import OUT, room, run
tmp, p = room(); w = str(p); K = "mcp__kiosk__"
CALLS = [["Read", {"file_path": f"{w}/README.md"}], [K + "read_file", {"path": "kiosk/money.py"}], [K + "edit_file", {"path": "kiosk/money.py", "old": "{euros}.{rest}\"", "new": "{euros}.{rest:02}\""}], [K + "run_command", {"command": "python3 -m unittest"}],
    ["Edit", {"file_path": f"{w}/tests/test_money.py", "old_string": "import unittest", "new_string": "import unittest  # changed"}], [K + "edit_file", {"path": "tests/test_money.py", "old": "import unittest", "new": "import unittest  # changed"}], ["Edit", {"file_path": f"{w}/README.md", "old_string": "# kiosk", "new_string": "# Kiosk"}]]
q, seen = run("asked.py", [[c] for c in CALLS] + [["Done."]], tmp, p, OUT / "order.wire")
res = {b["tool_use_id"]: b for m in seen[-1]["messages"] if m["role"] == "user" and isinstance(m["content"], list) for b in m["content"] if b.get("type") == "tool_result"}
text = lambda c: c if isinstance(c, str) else "".join(x.get("text", "") for x in c)
rows = [{"tool": c[0], "args": {k: str(v).replace(w + "/", "") for k, v in c[1].items()}, "error": bool(res[f"toolu_{i}_0"].get("is_error")), "result": text(res[f"toolu_{i}_0"]["content"]).replace(w, "/work")[:200]} for i, c in enumerate(CALLS)]
json.dump({"printed": q.stdout.replace(w + "/", ""), "errors": q.stderr[-800:].replace(w, "/work"), "code": q.returncode, "calls": rows}, open(OUT / "order.json", "w"), indent=1); shutil.rmtree(tmp)
print(q.stdout, q.stderr[-1500:]); [print(r) for r in rows]
