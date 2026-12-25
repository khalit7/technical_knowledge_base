"""Bytes of the state after each step of the five-step run (saved.py's file), and how many messages. usage: python -B sizes_small.py   writes sizes_small.json"""
import json, pathlib
H = pathlib.Path(__file__).parent; import sys; sys.path[:0] = [str(H), str(H.parents[2] / "src/world")]; import finch
S = json.loads((H / "script.json").read_text()); L = {e[1]: e for e in json.loads((H / "crash.json").read_text())["not killed"]["saved"]["log"] if e[2] != "reply"}
START = pathlib.Path.home() / "kb_data/agents/world/tasks/closing-time/start"; tests = next(e for e in map(json.loads, open(pathlib.Path.home() / "kb_data/agents/world/records/loop_small/closing-time_2.jsonl")) if e["kind"] == "tool" and e["name"] == "run_command")["result"]
R = [(START / "kiosk/hours.py").read_text(), "Changed kiosk/hours.py.", tests, "Sent."]
m = [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": S["task"]}]; out = [[0, len(m), len(json.dumps(m))]]
for i, r in enumerate(S["replies"]):
    m.append({"role": "assistant", "content": r}); m += [{"role": "tool", "content": R[i]}] if i < 4 else []; out.append([i + 1, len(m), len(json.dumps(m))])
(H / "sizes_small.json").write_text(json.dumps({"step, messages, bytes": out, "messages": m}, indent=1) + "\n"); print(out)
