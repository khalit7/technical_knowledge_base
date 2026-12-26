"""One recorded session with a real model. usage: call.py LABEL...   A label that exists is not made again. Budget: 20 sessions, 6 dollars."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path.insert(0, str(WORLD)); sys.dont_write_bytecode = True
import sandbox
L16 = pathlib.Path.home() / "kb_data/agents/l16"; RAW = L16 / "raw"; START = pathlib.Path.home() / "kb_data/agents/world/tasks/five-cents/start"
TASK = next(t["text"] for t in json.loads((WORLD / "out/tasks.json").read_text()) if t["name"] == "five-cents")
SETUPS = {"mend": ("mend.py", {}), "bare": ("bare.py", {}), "edits": ("bare.py", {"permission_mode": "acceptEdits"}), "turns": ("mend.py", {"max_turns": 2}), "money": ("mend.py", {"max_budget_usd": 0.01})}
def result(f): return next((e for e in (json.loads(json.loads(x)["line"]) for x in open(f) if '"dir": "out"' in x) if e.get("type") == "result"), {})
def spent(): return sum(result(f).get("total_cost_usd", 0.5) for f in RAW.glob("*.wire"))
for label in sys.argv[1:]:
    program, more = SETUPS[label.rstrip("0123456789")]; wire = RAW / f"{label}.wire"
    if wire.exists(): print(label, "exists"); continue
    made = len(list(RAW.glob("*.wire")))
    if made >= 20 or spent() > 5.5: raise SystemExit(f"budget: {made} sessions, {spent():.2f} dollars")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = sandbox.copy_project(START, tmp)
    env = {k: os.environ[k] for k in ("HOME", "PATH", "LANG", "CLAUDE_CONFIG_DIR", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}
    env |= {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_SKIP_PROMPT_HISTORY": "1", "WIRE_LOG": str(wire), "OPTIONS": json.dumps(more)}
    q = subprocess.run([sys.executable, "-B", str(HERE / "record.py"), program, str(p), TASK], cwd=p, env=env, capture_output=True, text=True, timeout=300)
    t = sandbox.run(["python3", "-m", "unittest"], p); diff = subprocess.run(["diff", "-ruN", str(START), str(p)], capture_output=True, text=True).stdout.replace(str(START), "a").replace(str(p), "b")
    r = result(wire); (RAW / f"{label}.meta.json").write_text(json.dumps({"label": label, "program": program, "options": more, "task": TASK, "printed": q.stdout, "errors": q.stderr[-3000:], "code": q.returncode, "tests": t["output"][-400:], "tests_code": t["code"], "diff": diff, "work": str(p)}, indent=1))
    line = f"{time.strftime('%H:%M')} {label}: {r.get('subtype')} is_error {r.get('is_error')} turns {r.get('num_turns')} cost {r.get('total_cost_usd', 0):.4f} refused {len(r.get('permission_denials', []))} tests {'pass' if t['code'] == 0 else 'fail'} changed {bool(diff)} exit {q.returncode}; so far {len(list(RAW.glob('*.wire')))} sessions, {spent():.2f} dollars"
    print(line); open(L16 / "PROGRESS.md", "a").write(line + "\n"); shutil.rmtree(tmp)
