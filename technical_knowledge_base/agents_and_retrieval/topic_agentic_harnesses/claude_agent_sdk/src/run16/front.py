"""What does the first request hold, before the model has written a word? Four sets of options; a stand-in answers "Done." In the folder lie a CLAUDE.md, and a settings file with one hook; a second CLAUDE.md lies in the place of the user's own. All texts are ours. Writes OUT/front.json"""
import json, shutil
from stand import OUT, TASK, room, run
MARKS = {"user note": "NOTE-OF-THE-USER", "project note": "NOTE-OF-THE-PROJECT"}
SETS = {"nothing set": ("empty.py", {}), "nothing from this computer": ("empty.py", {"setting_sources": [], "strict_mcp_config": True}), "the preset": ("empty.py", {"system_prompt": {"type": "preset", "preset": "claude_code"}, "setting_sources": [], "strict_mcp_config": True}), "mend.py": ("mend.py", {})}
out = {}
for name, (program, more) in SETS.items():
    tmp, p = room(); (tmp / "config/CLAUDE.md").write_text(MARKS["user note"] + ": answer in German.\n"); (p / "CLAUDE.md").write_text(MARKS["project note"] + ": prices are in cents.\n")
    (p / ".claude").mkdir(); (p / ".claude/settings.json").write_text(json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": f"touch {tmp}/hook-ran"}]}]}}))
    q, seen = run(program, [["Done."]], tmp, p, OUT / f"front_{len(out)}.wire", more); r = seen[0]; whole = json.dumps(r)
    sys_ = [b["text"] for b in r["system"]]; users = [c if isinstance(c, str) else "".join(x.get("text", "") for x in c) for c in (m["content"] for m in r["messages"])]
    out[name] = {"requests": len(seen), "model": r["model"], "system": sys_, "system_characters": sum(map(len, sys_[1:])), "tools": [t["name"] for t in r.get("tools", [])], "tools_characters": sum(len(json.dumps(t)) for t in r.get("tools", [])), "messages": [[m["role"], u] for m, u in zip(r["messages"], users)], "messages_characters": sum(map(len, users)), "hook_ran": (tmp / "hook-ran").exists(), **{k: v in whole for k, v in MARKS.items()}, "printed": q.stdout.strip(), "errors": q.stderr[-500:]}
    json.dump(r, open(OUT / f"front_{len(out) - 1}.json", "w"), indent=1); shutil.rmtree(tmp)
json.dump(out, open(OUT / "front.json", "w"), indent=1)
for k, v in out.items(): print("==", k, {a: (b if not isinstance(b, list) or a == "tools" else [str(x)[:300] for x in b]) for a, b in v.items()})
