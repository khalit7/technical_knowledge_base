"""Tokens written for one change that went in, refused calls included. usage: ~/kb_data/inference/venv_fast/bin/python -B cost.py   Writes out_cost.json
All calls of the set-up's own tool (accepted, refused or without effect) plus the commands that changed a file of the project, divided by the calls that changed a file. Commands that were meant to change something and did not are left out: a lower bound for commands."""
import collections, json, pathlib, re
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); rows = [json.loads(l) for l in open("results_test.jsonl")]; out = {}
for arm, tool in (("whole", "write_file"), ("exact", "edit_file"), ("patch", "apply_patch"), ("shell", None)):
    c = collections.Counter()
    for r in rows:
        if r["arm"] != arm: continue
        pieces = []
        for e in map(json.loads, open(pathlib.Path("records") / arm / f"{r['task']}_{r['run']}.jsonl")):
            if e["kind"] == "model": pieces = re.findall(r"<function=.*?(?:</function>|\Z)", e["text"], re.S)
            if e["kind"] != "tool": continue
            n = len(T.encode(pieces.pop(0) if pieces else "", add_special_tokens=False)); ch = bool(e.get("changed"))
            if e["name"] == tool: c["tool tokens"] += n; c["tool calls"] += 1; c["tool changes"] += ch; c["refused tokens"] += n * e["result"].startswith("Error")
            elif e["name"] == "run_command" and ch: c["command tokens"] += n; c["command changes"] += 1
    c["changes"] = c["tool changes"] + c["command changes"]; out[arm] = {**c, "tokens per change": (c["tool tokens"] + c["command tokens"]) / c["changes"]}; print(arm, out[arm])
json.dump(out, open("out_cost.json", "w"), indent=1)
