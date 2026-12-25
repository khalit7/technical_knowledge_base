"""The call of section 7 with the 4 missing spaces put back: is the new text itself harmful? Runs in the world's sandbox. usage: python3 -B spaces_right.py"""
import json, pathlib, re, shutil, tempfile
import run_a as R
for r in json.load(open("out_replay_exact.json")):
    if r["task"] != "weekend-hours" or "after" not in r or r["arm"] != "exact": continue
    new = [c for c in __import__("run_c").cases("exact") if (c["task"], c["run"], c["at"]) == (r["task"], r["run"], r["at"])][0]
    pad = lambda t: "\n".join("    " + l if l.strip() else l for l in t.strip("\n").split("\n"))
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = R.S.copy_project(R.B.BIG / "tasks/weekend-hours/start", tmp); f = p / r["path"]; t = f.read_text(); print("before the edit fails:", re.findall(r"(?m)^FAIL: (\w+)", R.S.run(["python3", "-m", "unittest"], p)["output"])); assert t.count(pad(new["old"])) == 1
    f.write_text(t.replace(pad(new["old"]), pad(new["new"])))
    ask = "from kiosk.hours import parse_hours; print({d: len(s) for d, s in parse_hours('Mon-Fri 08:00-18:00; Sat 09:00-13:00').items()})"
    print("with 8 spaces:", R.S.run(["python3", "-c", ask], p)["output"].strip(), "| tests:", R.S.run(["python3", "-m", "unittest"], p)["output"].strip().split("\n")[-1]); shutil.rmtree(tmp)
