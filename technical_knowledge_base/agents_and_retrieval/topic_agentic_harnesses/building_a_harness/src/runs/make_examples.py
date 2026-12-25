"""Cuts the texts and figures of the page out of the recordings. usage: python3 -B make_examples.py   -> examples.json (no model)"""
import html, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; e = lambda s: html.escape(s, quote=False)
rec = lambda mode, name: [json.loads(x) for x in open(H / "records" / mode / f"{name}.jsonl")]
def demo(name): t = (H / "demos" / f"{name}.txt").read_text().strip().split("\n"); return json.loads(t[-1])
def short(t, a=5, b=0, w=110):
    L = [x if len(x) <= w else x[:w] + " ..." for x in t.strip().split("\n")]
    return "\n".join(L if len(L) <= a + b + 1 else L[:a] + [f"[... {len(L) - a - b} more lines ...]"] + (L[-b:] if b else []))
def words(n, a):
    v = a.get("path") or a.get("command") or ""; return f"{n} {v}".strip()
# section 1: one run, lap by lap
R = rec("long", "closing-time_11"); M = [{"k": "s", "who": "standing text", "text": short(R[0]["messages"][0]["content"], 4), "short": "how to work, what is allowed"}, {"k": "u", "who": "task", "text": R[0]["messages"][1]["content"], "short": "the customer at 18:00"}]
S = [{"head": "Before the first lap", "say": "The program has put two messages in the list. Nothing has been asked yet.", "shown": 2, "from": 0, "tokens": 0}]; laps = [x for x in R if x["kind"] == "model"]; tools = [x for x in R if x["kind"] == "tool"]; i = 0
SAY = ["The model asks for the rules. The program reads the file.", "The model asks for the code. The program reads the file.", "The model asks for an edit. The program changes the file.", "The model tries the repair in a folder that does not exist. The program returns the error.", "The model asks again without that folder. The program returns the answer.", "No call in the reply: the program leaves the loop."]
assert len(laps) == 6 and len(tools) == 5
for k, m in enumerate(laps):
    at = len(M); last = k == len(laps) - 1
    M.append({"k": "m", "who": "the model writes", "text": m["text"].strip(), "short": m["text"].strip() if last else words(tools[k]["name"], tools[k]["args"])[:60]})
    if not last: r = tools[k]["result"]; M.append({"k": "r", "who": "result, added by the program", "text": short(r, 7, 2) if len(r) > 700 else r.strip(), "short": short(r, 1, 0, 60).split("\n")[0]})
    S.append({"head": f"Lap {k + 1}" + (": the way out" if last else ""), "say": SAY[k], "shown": len(M), "from": at, "tokens": m["tokens_in"], **({"end": 1} if last else {})})
T = {"LAPFIRST": f"{laps[0]['tokens_in']:,}", "LAPLAST": f"{laps[-1]['tokens_in']:,}", "LAPSUM": f"{sum(x['tokens_in'] for x in laps):,}"}
import importlib.util, sys; src = (H / "run.py").read_text(); T["SAY1"] = re.search(r'"say1": "(.*?)",\n', src).group(1)
cards, tracks = {}, {}
# start: lesson 1's program with three tools
O = demo("one_21"); cards["ONE"] = [("", "1. The model writes", O["first"].strip()), (" p", "2. The program carries it out and adds the result", short("\n".join(O["results"]), 6)), ("", "3. The model writes again", O["second"].strip()), (" x", "4. The program", "ends.")]; T["ONEREAD"] = "the shop's rules"
# section 2: two agreements about the end, and a silence that was none
last = lambda mode, name: [x for x in rec(mode, name) if x["kind"] == "model"][-1]["text"].strip()
F = last("finish", "closing-time_11"); say, call = F.split("<tool_call>"); call = "<tool_call>" + call; rep = re.search(r"<parameter=report>\n(.*?)\n</parameter>", call, re.S).group(1); first = rep.split(". ")[0] + "."
cards["ENDINGS"] = [("", "Silence means done: the last reply", last("long", "closing-time_11")), ("", "Declared finish: the end of the last reply", call.replace(rep, first + " [...]")), (" x", "Silence that was not meant: a whole reply", last("long", "points-before-shelf_14"))]
# section 3: a claim
D = rec("long", "dear-one-free_12"); dt = [x for x in D if x["kind"] == "tool"]; assert len({x["state"] for x in D if "state" in x}) == 1
cards["CLAIM"] = [(" u", "Task", D[0]["messages"][1]["content"]), (" p", "What finch did", "\n".join(f"{n}  {words(x['name'], x['args'])}" for n, x in enumerate(dt, 1)) + "\n   Ran 7 tests: OK"), ("", "Its last reply", D[-1]["reply"].strip()), (" x", "The project", "Not one file has changed. The hidden test fails.")]; assert "Ran 7 tests" in dt[-1]["result"]
# section 5: round in circles
C = [x for x in rec("long", "not-rounded_13") if x["kind"] == "tool"]; key = [json.dumps(x["args"]) for x in C]; assert len(C) == 60 and len({x["state"] for x in C}) == 1; new = [k not in key[:i] for i, k in enumerate(key)]; assert not any(new[46:]) and new[45] and len(set(key[45:51])) == 1 and len(set(key[51:])) == 1
cmd = lambda n: f"<code>{e(C[n - 1]['args'].get('command') or 'read_file ' + C[n - 1]['args']['path'])}</code>"; row = lambda a, k, n, s: (a, k, cmd(n) + "<br>" + s)
tracks["CIRCLE"] = [row("1", "--c5", 1, "the journal, as far as the tool shows it"), row("3", "--c5", 3, "nothing found"), ("4 to 45", "--c5", f"42 more calls, {sum(not x for x in new[3:45])} of them exact repeats; most look for a third digit after the point"), row("46", "--c5", 46, "nothing found"), ("47 to 51", "--bad", "the same call five times again"), row("52 to 60", "--bad", 52, "the same nine times, first made as call " + str(key.index(key[51]) + 1) + ": nothing found"), ("", "--mute", "The program: 60 calls made, the end.")]
# sections 7 and 8: two runs of the printed program
def run_track(name, end, rows):
    d = demo(name); t = [x for x in d["log"] if x["kind"] == "tool"]; out = []
    for n, x in enumerate(t, 1): out.append((n, "--c1", f"<code>{e(short(words(x['name'], x['args']), w=44).split(chr(10))[0])}</code>" + (("<br>" + rows[n]) if n in rows else "")))
    return out + [("", "--good" if "world" in d["end"] else "--mute", f"<b>{e(d['end'])}</b><br>{end.format(s=d['seconds'])}")], d
tracks["WORLD"], w = run_track("v2/world_21", "after {s:g} seconds", {1: "The test: fails.", 2: "The test: passes."}); assert len(tracks["WORLD"]) == 3 and w["seconds"] == 2.9
tracks["PERSON"], q = run_track("v2/person_21", "after {s:g} seconds; one file changed: kiosk/till.py", {}); assert len(tracks["PERSON"]) == 16 and q["changed"] == ["kiosk/till.py"]
qt = [x for x in q["log"] if x["kind"] == "tool"]; assert [x["name"] for x in qt].count("edit_file") == 1 and qt[11]["name"] == "edit_file" and "Changed kiosk/till.py" in qt[11]["result"]
tracks["PERSON"] = [("1 to 11", "--c1", "reads the texts, the code and the tests; runs some tests"), tracks["PERSON"][11], ("13 to 15", "--c1", "runs the tests again, tries its change"), tracks["PERSON"][15]]
json.dump({"lap": {"messages": M, "steps": S}, "cards": cards, "tracks": tracks, "texts": T}, open(H / "examples.json", "w"), indent=1, ensure_ascii=False); print({k: v for k, v in T.items()}, len(M))
