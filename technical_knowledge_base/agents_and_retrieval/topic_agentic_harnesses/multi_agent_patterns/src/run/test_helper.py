"""Runs the printed program with written-out replies in place of the model: the helper's window must start with nothing but the standing text and the question, and only its answer may reach the first window. No model, no sandbox."""
import pathlib
seen = []
script = {"main": ["ask", "done: 5"], "helper": ["read", "the limit is 5"]}; at = {"main": 0, "helper": 0}
def model(messages, tools):
    who = "main" if messages[1] == "TASK" else "helper"; seen.append((who, list(messages), sorted(tools))); r = script[who][at[who]]; at[who] += 1; return r
def find_calls(reply): return {"ask": [("ask_helper", {"question": "what is the limit?"})], "read": [("read_file", {"path": "RULES.md"})]}.get(reply, [])
names = dict(STANDING_TEXT="S", TASK="TASK", model=model, find_calls=find_calls, read_file=lambda path: "LONG TEXT", run_command=None, edit_file=None)
exec((pathlib.Path(__file__).resolve().parent / "helper.py").read_text(), names)
assert names["answer"] == "done: 5"; assert seen[1] == ("helper", ["S", "what is the limit?"], ["read_file", "run_command"]), seen[1]; assert seen[2][1] == ["S", "what is the limit?", "read", "LONG TEXT"]; assert seen[3] == ("main", ["S", "TASK", "ask", "the limit is 5"], ["ask_helper", "edit_file", "read_file", "run_command"]), seen[3]
print("OK: the printed program gives the helper an empty window and passes on only its answer")
