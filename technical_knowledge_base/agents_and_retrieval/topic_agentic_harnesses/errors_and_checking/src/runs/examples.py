"""Cuts the pieces shown on the page out of the records, word for word, and writes examples.json. No model."""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; R = H / "records"; W = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"
J = lambda d, n: json.loads((R / d / (n + ".json")).read_text()); world = lambda n: [json.loads(x) for x in (W / (n + ".jsonl")).read_text().splitlines()]
def one(xs): xs = list(xs); assert len(xs) >= 1; return xs[0]
bill = world("lost-cent_4"); bill = one(x["reply"] for x in bill if x["kind"] == "end")
look = J("main_test", "drawer-cents_11")["ends"]["look2"][0]["events"]; no = [x["result"] for x in look if x["kind"] == "tool" and x["name"] == "run_command"]; asks = [x["text"] for x in look if x["kind"] == "model" and "run_command" in x["text"]]
assert len(set(no)) == 1 and len({re.search(r"<tool_call>.*", t, re.S)[0].strip() for t in asks}) == 1
h = world("hour-totals_2"); ed = [x["args"] for x in h if x["kind"] == "tool" and x["name"] == "edit_file"]; runs = [x for x in h if x["kind"] == "tool" and x["name"] == "run_command"]
line = lambda t, w: one(l for l in t.split("\n") if w in l).strip()
trial = [r for r in runs if "Expected" in r["result"]]
c = J("main_test", "bundle-and-percent_15"); ce = [x["args"] for x in c["begin"]["events"] if x["kind"] == "tool" and x["name"] == "edit_file" and x["args"]["path"].startswith("tests/")][0]; why = one(x["text"] for x in c["begin"]["events"] if x["kind"] == "model" and "old (incorrect)" in x["text"])
al = J("all_test", "bundle-and-percent_15")["ends"]["all"]
f = J("main_test", "float-on-receipt_11"); fa = J("all_test", "float-on-receipt_11")["ends"]["all"]; assert len(fa) == 1
fe = [x["args"] for x in f["begin"]["events"] if x["kind"] == "tool" and x["name"] == "edit_file"][0]; ge = [x["args"] for x in fa[0]["events"] if x["kind"] == "tool" and x["name"] == "edit_file"][0]
tl = [x for x in fa[0]["events"] if x["kind"] == "tool"][-1]["result"]; t0 = [x for x in f["begin"]["events"] if x["kind"] == "tool"]
out = {"bill": bill, "stuck": {"ask": asks[0].split("<tool_call>")[0].strip() + "\n" + re.search(r"<tool_call>.*", asks[0], re.S)[0], "ask2": asks[1].strip(), "no": no[0], "times": len(no)},
       "hour": {"first": line(ed[0]["new"], "!= day"), "trial": line(trial[0]["args"]["command"], "result = hour_totals"), "mark": "datetime(2026, 3, 14)", "saw": trial[0]["result"].split("[exit")[0].strip(), "repair": line(ed[1]["new"], "!= day.date()"), "then": "\n".join(trial[-1]["result"].split("\n")[:2])},
       "changed": {"before": line(ce["old"], "assertEqual"), "gone": '("Snacks", {"0230": 32})', "after": line(ce["new"], "assertEqual"), "why": one(l for l in why.split("\n") if "old (incorrect)" in l), "program": "\n".join([al[0]["said"].split("\n")[0], "...", line(al[0]["said"], "AssertionError"), "...", line(al[0]["said"], "FAILED")]), "sent": len(al), "said": [a["events"][-1]["text"] for a in al]},
       "back": {"task": f["text"], "edit1": [line(fe["old"], "return f"), line(fe["new"], "return f")], "example": t0[2]["result"].split("\n")[0], "own1": [line(t0[-1]["result"], "Ran "), "OK"], "done1": f["begin"]["events"][-1]["text"], "said": fa[0]["said"], "edit2": [line(ge["old"], "return cents"), line(ge["new"], "return divide")], "own2": [line(tl, "Ran "), "OK"], "done2": fa[0]["events"][-1]["text"], "calls": [f["begin"]["calls"], fa[0]["calls"]], "solved": fa[0]["state"]["passed"]}}
o = json.loads((H / "out.json").read_text()); F = o["first"]; q = lambda v: int(abs(v) + .5) * (1 if v >= 0 else -1); a = F["against plain"]; m = F["median tokens in"]
out["first_text"] = F["about"]["text"]
out["first_check"] = [["the request", F["about"]["text"]], ["tests added", f"a test was added in {F['added a test']} of 230 tries"], ["done with a test", f"In {F['done, test added']} tries the model did add a test and said"], ["wrong with its own test", f"In {F['done, wrong, own tests pass, test added']} of the {F['done, test added']} the result was wrong, although all tests passed"],
    ["solved", f"solved tries: {F['solved']}, and {o['begin']['solved']} without"], ["range", f"from our 46, is {q(a['range'][0])} to {q(a['range'][1])}"], ["tokens", f"{m[1]:,.0f} tokens and not {m[0]:,.0f}"], ["altered", f"in {F['altered existing']} tries, and not in {o['begin']['existing tests altered, tries']}"]]
assert "\nOK" in t0[-1]["result"] and "\nOK" in tl
(H / "examples.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(json.dumps(out, indent=1, ensure_ascii=False))
