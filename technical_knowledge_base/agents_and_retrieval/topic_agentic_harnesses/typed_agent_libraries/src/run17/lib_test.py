"""Runs the printed programs on the tiny task, with the recorded replies in the place of the model, or with a real server: usage lib_test.py [address]"""
import json, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path[:0] = [str(HERE), str(WORLD)]
import sandbox as S
from proxy import Proxy, scripted
T = json.loads((WORLD / "out/tiny.json").read_text()); R = T["replies"]; fin = {"file": "kiosk/money.py", "cause": "The cents had no leading zero.", "solved": True}; out = {}
for name in ("lib.py", "report.py", "after.py"):
    log = None; address = sys.argv[1] if sys.argv[1:] else None
    if not address:
        p = Proxy(); address, log = p.new("t", scripted(lambda k, b: {"calls": [(c["name"], c["args"]) for c in R[k]["calls"]]} if k < 3 else {"calls": [("final_result", {**fin, "file": "kiosk/cash.py"} if k == 3 and name == "report.py" else fin)]} if b.get("tool_choice") == "required" else {"text": R[3]["text"]}))
    project = S.copy_project(WORLD / "project", tempfile.mkdtemp(prefix="finch_")); f = project / "kiosk/money.py"; f.write_text(f.read_text().replace("{rest:02}", "{rest}").replace("{rest:02d}", "{rest}")); before = f.read_text()
    d = subprocess.run([sys.executable, "-B", str(HERE / name), str(project), T["task"]["text"], address], env={"PYTHONPATH": f"{HERE}:{WORLD}", "PATH": "/usr/bin", "HOME": "/tmp", "XDG_RUNTIME_DIR": __import__("os").environ["XDG_RUNTIME_DIR"], "DBUS_SESSION_BUS_ADDRESS": __import__("os").environ.get("DBUS_SESSION_BUS_ADDRESS", "")}, capture_output=True, text=True)
    out[name] = {"printed": d.stdout, "errors": d.stderr[-1500:], "exit": d.returncode, "line": [x for x in f.read_text().split("\n") if "{rest" in x], "repaired": f.read_text() != before, **({"requests": len(log), "last to the model": log[-1]["request"]["messages"][-1]} if log else {})}; shutil.rmtree(project.parent)
print(json.dumps(out, indent=1)); (HERE.parent / "runs17" / ("printed_real.json" if sys.argv[1:] else "printed.json")).write_text(json.dumps(out, indent=1)); assert all(o["repaired"] and o["exit"] == 0 for o in out.values())
