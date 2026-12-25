"""Does it matter that the coder model ends on an empty call? Practice tasks, five runs each: ending there (prac_coder) against answering "The call was empty" (empty_answered_coder, made by empty_answer.py).
usage: python3 -B empty_compare.py    After empty_call.py; adds its counts to out/empty_call.json."""
import json, pathlib, statistics as st
import analyse
HERE = pathlib.Path(__file__).resolve().parent; a, b = analyse.load("prac_coder"), analyse.load("empty_answered_coder"); told = [r for r in b if any(json.loads(x)["kind"] == "told" for x in open(analyse.REC / "empty_answered_coder" / f"{r['task']}_{r['run']}.jsonl"))]
rate = lambda rows, t: st.mean(r["passed"] for r in rows if r["task"] == t); d = [rate(b, t) - rate(a, t) for t in sorted({r["task"] for r in a})]; o = json.loads((HERE / "out/empty_call.json").read_text())
o["answered, practice tasks"] = {"ends there": [sum(r["passed"] for r in a), len(a)], "answered": [sum(r["passed"] for r in b), len(b)], "runs that were told": len(told), "of these solved": sum(r["passed"] for r in told), "difference": round(st.mean(d), 3), "range": analyse.interval(d), "median calls": [st.median(r["calls"] for r in x) for x in (a, b)]}
o["tokens"] = {"151657": "<tool_call>", "151645": "the end mark <|im_end|>"}; (HERE / "out/empty_call.json").write_text(json.dumps(o, indent=1)); print(o["answered, practice tasks"])
