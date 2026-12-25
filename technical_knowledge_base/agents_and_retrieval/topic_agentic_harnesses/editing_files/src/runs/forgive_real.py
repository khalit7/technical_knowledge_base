"""The two refused calls of weekend-hours that a matcher without spaces at both ends of a line would accept: carried out, then kiosk's tests in the sandbox. usage: python3 -B forgive_real.py"""
import json, pathlib, shutil, tempfile
import run_a as R
for r in json.load(open("out_replay_exact.json")):
    if r["task"] != "weekend-hours" or "after" not in r: continue
    c = [c for c in __import__("run_c").cases(r["arm"]) if (c["task"], c["run"], c["at"]) == (r["task"], r["run"], r["at"])][0]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = R.S.copy_project(R.B.BIG / "tasks/weekend-hours/start", tmp)
    for n, t in c["files"].items():
        if t is not None: (p / n).write_text(t)
    f = p / r["path"]; L, W = f.read_text().split("\n"), r["old"].strip("\n").split("\n"); at = [i for i in range(len(L)) if [x.strip() for x in L[i:i + len(W)]] == [x.strip() for x in W]]; assert len(at) == 1
    ask = "from kiosk.hours import parse_hours; print({d: len(s) for d, s in parse_hours('Mon-Fri 08:00-18:00; Sat 09:00-13:00').items()})"
    print(r["arm"], "before:", R.S.run(["python3", "-c", ask], p)["output"].strip()); f.write_text("\n".join(L[:at[0]] + r["new"].strip("\n").split("\n") + L[at[0] + len(W):]))
    print("after:", R.S.run(["python3", "-c", ask], p)["output"].strip(), "| tests:", R.S.run(["python3", "-m", "unittest"], p)["output"].strip().split("\n")[-1]); shutil.rmtree(tmp)
