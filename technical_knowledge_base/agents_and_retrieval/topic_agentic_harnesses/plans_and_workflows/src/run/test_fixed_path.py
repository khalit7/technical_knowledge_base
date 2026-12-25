"""Runs the printed fixed_path with the recorded replies in place of the model, and compares every message, tool and result with the record. usage: python3 -B test_fixed_path.py <record.jsonl>  (no model, no sandbox: tools give the recorded results)"""
import json, pathlib, re, sys
ev = [json.loads(x) for x in open(sys.argv[1])]; first = ev[0]["messages"]; replies = [e for e in ev if e["kind"] == "model"]; tools = [e for e in ev if e["kind"] == "tool"]; seen, used = [], []
content = first[1]["content"]; i, j = content.index("\n\nThe files of the project:"), content.index("\n\nStep 1:"); TASK, FILES, ONE = content[:i], content[i:j], content[j:]
TWO = "Step 2: make the change now, with edit_file. You have one reply: put all changes in it."
def model(messages, tools): seen.append((list(messages), tools)); return replies[len(seen) - 1]["text"]
def carry_out(reply):
    calls = re.findall(r"<function=([^>\n]+)>", reply); out = []
    for name in calls: e = tools[len(used)]; assert e["name"] == name; used.append(e); out.append(e["result"])
    return out
names = dict(STANDING_TEXT=first[0]["content"], LIST_OF_FILES=FILES, STEP_1=ONE, STEP_2=TWO, model=model, carry_out=carry_out, run_tests=lambda: next(e for e in ev if e["kind"] == "check")["code"] == 0)
exec((pathlib.Path(__file__).resolve().parent / "fixed_path.py").read_text(), names); ok = names["fixed_path"](TASK)
r1 = [e["result"] for e in tools if e["step"] == "find"]
assert seen[0] == ([first[0]["content"], content], ["read_file"]), "step 1"; assert seen[1] == ([first[0]["content"], content, replies[0]["text"], *r1, TWO], ["edit_file"]), "step 2"; assert len(used) == len(tools)
print("the printed path makes the recorded messages; tests passed:", ok)
