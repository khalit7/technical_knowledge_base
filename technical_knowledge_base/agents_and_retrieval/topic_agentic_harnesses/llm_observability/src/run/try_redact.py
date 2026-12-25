"""Three rules on one trace with made-up personal data. The trace is a recorded run of finch (points-for-deposit, run 3) with eleven invented items put in where such things
stand in real life; the persons and values do not exist (example.com, a phone number from the range kept for films, a made-up key). usage: python3 -B try_redact.py   writes redact.json"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import redact
events = [json.loads(l) for l in open(pathlib.Path.home() / "kb_data/agents/world/records/loop_small/points-for-deposit_3.jsonl")]
WHAT = {"name": "Mara Lindqvist", "e-mail": "mara.lindqvist@example.com", "phone number": "+44 7700 900123", "member card": "KM48213", "remark about her health": "she is diabetic", "access key": "sk-demo-4f9a2c71e6b80d35",
        "password": "winter2026", "home folder": "/home/mlindqvist", "login name in a file list": "-rw-rw-r-- 1 mlindqvist", "file named after her": "mara_lindqvist.csv", "first name in the reply": "Mara's points"}
task = events[0]["messages"][-1]["content"] + " It was Mara Lindqvist (card KM48213, mara.lindqvist@example.com, +44 7700 900123). Please be quick, she is diabetic and buys here every day."
spans, t = [{"id": 1, "parent": None, "name": "invoke_agent finch", "start": 0, "task": task}], 0.0
def add(name, seconds, **facts):
    global t; spans.append({"id": len(spans) + 1, "parent": 1, "name": name, "start": round(t, 3), **facts, "end": round(t + seconds, 3)}); t += seconds
for e in events[1:]:
    if e["kind"] == "model": add("chat small", e["seconds"], **{k: e[k] for k in ("tokens_in", "tokens_cached", "tokens_out")})
    elif e["kind"] == "tool":
        r = e["result"]
        if e["args"].get("command", "").startswith("ls "): r = r.replace(" 1 1000 1000 ", " 1 mlindqvist mlindqvist "); assert "mlindqvist" in r
        if "No such file" in r: r = r.replace("'kiosk/kiosk.py'", "'/home/mlindqvist/kiosk/kiosk/kiosk.py'"); assert "/home" in r
        add("execute_tool " + e["name"], e["seconds"], args=e["args"], result=r)
add("execute_tool read_file", 0.02, args={"path": ".env"}, result="API_KEY=sk-demo-4f9a2c71e6b80d35\nDATABASE=postgres://kiosk:winter2026@db/shop\n")
add("execute_tool read_file", 0.02, args={"path": "data/members/mara_lindqvist.csv"}, result="date,points\n2026-12-20,3\n")
spans[0].update(last="Mara's points are right now. " + events[-2]["reply"], end=round(t, 3))
text = lambda ss: json.dumps(ss, ensure_ascii=False); left = lambda ss: [k for k, v in WHAT.items() if v in text(ss)]
assert left(spans) == list(WHAT), left(spans)
rules = {"nothing": lambda s: s, "without the prompt": redact.without_the_prompt, "patterns": redact.mask, "allow-list": redact.allowed_only}
out = {"items": list(WHAT), "spans": len(spans)}
for n, f in rules.items(): ss = [f(s) for s in spans]; out[n] = {"left": left(ss), "bytes": len(text(ss).encode())}
strict = [{k: v for k, v in redact.allowed_only(s).items() if k != "path"} for s in spans]; out["allow-list without the path"] = {"left": left(strict), "bytes": len(text(strict).encode())}
ex = next(s for s in spans if ".env" in str(s.get("args"))); out["one span"] = {n: f(ex) for n, f in rules.items()}; out["task"] = task; out["task masked"] = redact.mask(task)
(HERE / "redact.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n"); print(json.dumps(out, indent=1, ensure_ascii=False))
