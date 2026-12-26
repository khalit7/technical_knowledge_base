"""One call, Edit on money.py, under four settings; what needs no yes; and which refusals the hook does not hear of. asked.py with other options and the stand-in for the model. Writes OUT/modes.json"""
import json, pathlib, shutil
from stand import OUT, START, room, run
B = {"tools": ["Read", "Edit"], "allowed_tools": [], "disallowed_tools": [], "can_use_tool": None}
MONEY = ["Edit", {"file_path": "$W/kiosk/money.py", "old_string": "{euros}.{rest}", "new_string": "{euros}.{rest:02}"}]; TEST = ["Edit", {"file_path": "$W/tests/test_money.py", "old_string": "import unittest", "new_string": "import unittest  # x"}]
LINE = {"tools": ["Read", "Edit"], "allowed_tools": ["Edit(/**)"], "disallowed_tools": ["Edit(/tests/**)"], "permission_mode": "dontAsk"}   # the whole line of section 4
OUTSIDE = ["Edit", {"file_path": "$T/outside.txt", "old_string": "outside", "new_string": "x"}]
CASES = {"the line: README.md": (["Read", {"file_path": "$W/README.md"}], LINE), "the line: money.py": (MONEY, LINE), "the line: tests": (TEST, LINE), "the line: outside": (OUTSIDE, LINE), "program B": (MONEY, {}), "acceptEdits": (MONEY, {"permission_mode": "acceptEdits"}), "Edit allowed, dontAsk": (MONEY, {"allowed_tools": ["Edit"], "permission_mode": "dontAsk"}), "Edit not allowed, dontAsk": (MONEY, {"permission_mode": "dontAsk"}),
    "read in the folder, dontAsk": (["Read", {"file_path": "$W/README.md"}], {"permission_mode": "dontAsk"}), "read outside, dontAsk": (["Read", {"file_path": "$T/outside.txt"}], {"permission_mode": "dontAsk"}), "read outside, Read allowed, dontAsk": (["Read", {"file_path": "$T/outside.txt"}], {"allowed_tools": ["Read"], "permission_mode": "dontAsk"}),
    "Bash that only reads, dontAsk": (["Bash", {"command": "ls", "description": "list"}], {"tools": ["Read", "Bash"], "permission_mode": "dontAsk"}),
    "rule Edit(/tests/**)": (TEST, {"disallowed_tools": ["Edit(/tests/**)"]}), "rule Read(/tests/**)": (["Read", {"file_path": "$W/tests/test_till.py"}], {"disallowed_tools": ["Read(/tests/**)"]}), "old text not in the file": (["Edit", {"file_path": "$W/kiosk/money.py", "old_string": "not there", "new_string": "x"}], {"permission_mode": "acceptEdits"}),
    "rule Bash(echo *)": (["Bash", {"command": "echo hello", "description": "say hello"}], {"tools": ["Read", "Edit", "Bash"], "disallowed_tools": ["Bash(echo *)"]})}
out = {}
for name, (call, more) in CASES.items():
    tmp, p = room(); (tmp / "outside.txt").write_text("a file outside\n"); call = json.loads(json.dumps(call).replace("$W", str(p)).replace("$T", str(tmp))); look = [["Read", {"file_path": f"{p}/{f}"}] for f in ("kiosk/money.py", "tests/test_money.py")]; extra = [["Read", {"file_path": f"{tmp}/outside.txt"}]] if "outside.txt" in str(call) and call[0] == "Edit" else []
    if extra: more = {**more, "allowed_tools": more["allowed_tools"] + ["Read"]}      # so that the refusal below is not "not read yet"
    q, seen = run("asked.py", [look + extra, [call], ["Done."]], tmp, p, OUT / "modes.wire", {**B, **more}); b = next(b for m in seen[-1]["messages"] if m["role"] == "user" and isinstance(m["content"], list) for b in m["content"] if b.get("tool_use_id") == "toolu_1_0")
    c = b["content"]; c = c if isinstance(c, str) else "".join(x.get("text", "") for x in c); heard = sum(l.startswith("hook") for l in q.stdout.split("\n")) - 2 - len(extra)
    out[name] = {"options": {**B, **more}, "hook_told": heard == 1, "refused": bool(b.get("is_error")), "result": c.replace(str(p), "/work").replace(str(tmp), "/run")[:200], "money_changed": (p / "kiosk/money.py").read_text() != (START / "kiosk/money.py").read_text(), "ended": q.stdout.strip().split("\n")[-1]}
    shutil.rmtree(tmp); print(name, "|", {k: v for k, v in out[name].items() if k != "options"})
json.dump(out, open(OUT / "modes.json", "w"), indent=1)
