"""Checks the world after any change. usage: python3 -B check_world.py    No model. Needs the records in ~/kb_data/agents/world.

1 the tiny task's record is played again in the sandbox: every result must come out the same, and the hidden tests pass. 2 numbers.json is what the scripts give now.
3 every record was made by the code that stands here. 4 the browser's data is the same record. 5 nothing private, no long dash."""
import json, pathlib, re, shutil, subprocess, sys, tempfile
import analyse, build_numbers, build_tasks as B, finch, runner, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; bad = 0
def check(name, ok, more=""):
    global bad; bad += not ok; print("ok  " if ok else "FAIL", name, more)
D = json.loads((HERE / "out/tiny.json").read_text()); tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_check_")); w = S.copy_project(B.OUT / D["task"]["name"] / "start", tmp); same = lambda t: re.sub(r"in \d+\.\d+s", "in ?s", t)
for i, r in enumerate(D["replies"], 1):
    calls = finch.find_calls(r["text"]); check(f"reply {i}: the calls are read the same way", calls == [(c["name"], c["args"]) for c in r["calls"]])
    for c in r["calls"]: check(f"reply {i}: {c['name']} gives the recorded result", same(finch.act(c["name"], c["args"], w, finch.Settings())["result"]) == same(c["result"]))
check("the tiny task passes its hidden tests again", B.hidden(w, D["task"]["name"])["passed"])
line = [x[2] for x in D["change"]["lines"] if x[0] == "+"]; check("the drawn change is in the file", all(x in (w / D["change"]["file"]).read_text().splitlines() for x in line)); shutil.rmtree(tmp)
R = json.loads((HERE / "out/results.json").read_text())
for l, v in R["baselines"].items():
    check(f"{l}: recomputed from its {v['of']} records", json.loads(json.dumps(analyse.summary(l))) == v); a = json.loads((analyse.REC / l / "about.json").read_text()); check(f"{l}: made by this code", a["code"] == runner.CODE and a.get("abilities") in (None if l[:5] != "paste" else runner.ABILITIES,), a["code"])
for c in R["compared"]: check(f"{c['a']} against {c['b']}", json.loads(json.dumps(analyse.compare(c["a"], c["b"]))) == c)
n = json.loads((HERE / "numbers.json").read_text()); check("numbers.json is up to date", n == json.loads(json.dumps(build_numbers.build()))); check("the README's table is up to date", build_numbers.table(n) in (HERE / "README.md").read_text())
js = (HERE / "world_data.js").read_text(); check("the browser has the same record", json.loads(js.split("window.FNW_DATA=", 1)[1].rstrip().rstrip(";")) == D)
hits = []
for p in HERE.rglob("*"):
    if p.is_file() and "__pycache__" not in p.parts:
        t = p.read_text(encoding="utf-8"); hits += [f"{p.name}: long dash"] * ("\u2014" in t)
        if p.suffix in (".json", ".js", ".html", ".log") or "project" in p.parts: hits += [f"{p.name}: {x}" for x in re.findall(r"/home/\w+|khalid|session_id|[\w.]+@[\w-]+\.\w+", t, re.I)]
        if p.stat().st_size > 1_000_000: hits.append(f"{p.name}: too large")
check("nothing private, no long dash, no large file", not hits, str(hits[:5]))
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
