"""aider's own matcher (editblock_coder.py, main, 25 Dec 2026) on the three refused calls that fit without the spaces at both ends. Its functions run in the sandbox. usage: python3 -B aider_three.py"""
import ast, json, pathlib, shutil, tempfile
import run_a as R, run_c as C
src = open("dl/editblock_coder.py").read(); keep = [ast.get_source_segment(src, n) for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name in ("prep", "perfect_or_whitespace", "perfect_replace", "replace_most_similar_chunk", "try_dotdotdots", "replace_part_with_missing_leading_whitespace", "match_but_for_leading_whitespace", "replace_closest_edit_distance")]
RUN = "import re,json,math,sys\nfrom difflib import SequenceMatcher\n" + "\n\n".join(keep) + "\nd=json.load(sys.stdin); print(json.dumps(replace_most_similar_chunk(d['text'],d['old'],d['new'])))"
for r in json.load(open("out_replay_exact.json")):
    if "after" not in r: continue
    c = [c for c in C.cases(r["arm"]) if (c["task"], c["run"], c["at"]) == (r["task"], r["run"], r["at"])][0]; tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = R.S.copy_project(R.B.BIG / "tasks" / r["task"] / "start", tmp)
    for n, t in c["files"].items():
        if t is not None: (p / n).write_text(t)
    text = (p / r["path"]).read_text(); out = json.loads(R.S.run(["python3", "-c", RUN], p, stdin=json.dumps({"text": text, "old": r["old"] + "\n", "new": r["new"] + "\n"}))["output"]); days = tests = None
    ask = "from kiosk.hours import parse_hours; print(sorted(parse_hours('Mon-Fri 08:00-18:00; Sat 09:00-13:00')))"; before = R.S.run(["python3", "-m", "unittest"], p)["output"].strip().split("\n")[-1]
    if out:
        (p / r["path"]).write_text(out)
        if r["task"] == "weekend-hours": days = R.S.run(["python3", "-c", ask], p)["output"].strip()
        tests = R.S.run(["python3", "-m", "unittest"], p)["output"].strip().split("\n")[-1]
    print(r["arm"], r["task"], r["run"], "| aider:", "accepted" if out else "refused", days, "| tests before:", before, "after:", tests); shutil.rmtree(tmp)
