"""numbers.json: every number a lesson may quote, each block with the script that made it. usage: python3 -B build_numbers.py    Also writes the table of results into README.md. Run analyse.py first."""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent; get = lambda f: json.loads((HERE / "out" / f).read_text())
def build():
    tasks, tiny, res, cl = get("tasks.json"), get("tiny.json"), get("results.json"), get("claude.json"); test = [t for t in tasks if t["set"] == "test"]; count = lambda k: {str(v): sum(t[k] == v for t in test) for v in dict.fromkeys(t[k] for t in test)}
    lines = lambda pat: sum(len(p.read_text().splitlines()) for p in (HERE / "project").glob(pat))
    f20 = get("failures.json"); kinds = {k: sum(r["kind"] == k for r in f20["read"]) for k in dict.fromkeys(r["kind"] for r in f20["read"])}
    loops = [l for l in res["baselines"] if l in ("loop_small", "loop_coder", "paste_small", "paste_coder")]; by_claude = {r["task"] for r in cl["runs"] if r["passed"]}
    nobody = [t["name"] for t in test if all(res["baselines"][l]["per_task"][t["name"]] == 0 for l in loops)]
    return {
        "models": {"script": "written by hand from the model pages and serve.sh", **get("models.json")},
        "project": {"script": "build_tasks.py", "files": len([p for p in (HERE / "project/kiosk").glob("*.py") if p.name != "__init__.py"]), "lines of code": lines("kiosk/*.py"), "lines of tests": lines("tests/*.py"), "visible tests": 46, "lines in the journal": lines("data/journal.log")},
        "tasks": {"script": "build_tasks.py", "test": len(test), "practice": len(tasks) - len(test), "test by kind": count("kind"), "test by level": count("level"), "visible tests fail at the start": sum(t["visible_failing"] > 0 for t in test)},
        "sandbox": {"script": "sandbox_test.py", **get("sandbox.json")["limits"], "checks passed": sum(a["held"] for a in get("sandbox.json")["attempts"])},
        "finch": {"script": "finch.py", "lines": len((HERE / "finch.py").read_text().splitlines()), "lines of the tools": len((HERE / "hands.py").read_text().splitlines()), "most tool calls": 30, "most characters of a result": 20000, "window": 32768, "temperature": 0.7},
        "tiny task": {"script": "make_data.py", "model": tiny["model"], "run": tiny["run"], "replies": len(tiny["replies"]), "calls": [c["name"] for r in tiny["replies"] for c in r["calls"]], "tokens in": [r["tokens_in"] for r in tiny["replies"]], "tokens cached": [r["tokens_cached"] for r in tiny["replies"]], "tokens out": [r["tokens_out"] for r in tiny["replies"]],
            "tokens in, summed": sum(r["tokens_in"] for r in tiny["replies"]), "tokens out, summed": sum(r["tokens_out"] for r in tiny["replies"]), "standing text": tiny["system"]["tokens"], "tool descriptions": tiny["tools_tokens"], "task": tiny["task"]["tokens"]},
        "baselines": {"script": "baselines.sh, analyse.py", **res["baselines"]}, "compared": {"script": "analyse.py", "pairs": res["compared"]},
        "repeat": {"script": "repeat.sh, repeat.py", **get("repeat.json")}, "failures read by hand": {"script": "failed.py, then read", "label": f20["label"], "read": len(f20["read"]), "by kind": kinds},
        "never solved": {"script": "build_numbers.py", "by small or coder, with the loop or without tools": nobody, "of these solved by Claude": [t for t in nobody if t in by_claude], "of these not tried with Claude": [t for t in nobody if t not in {r["task"] for r in cl["runs"]}]},
        "habits": {"script": "habits.py", **get("habits.json")}, "empty call": {"script": "empty_call.py, empty_compare.py", **get("empty_call.json")},
        "claude": {"script": "claude_run.py", "model": cl["runs"][0]["model"], "runs": len(cl["runs"]), "passed": sum(r["passed"] for r in cl["runs"]), "per task": {r["task"]: {k: r[k] for k in ("passed", "calls", "tokens_in", "tokens_cached", "tokens_out", "seconds")} for r in cl["runs"]}}}
NAMES = {"paste": "no tools, the code in the message, one reply", "one": "one tool call", "loop": "the plain loop"}
def table(n):
    out = ["| Set-up | Model | Passed | Success | Range | Tasks always / never | Calls | Tokens in / out | Seconds |", "|---|---|---|---|---|---|---|---|---|"]
    for l, v in n["baselines"].items():
        if l != "script": a, m = l.split("_"); out.append(f"| {NAMES[a]} | {m} | {v['passed']} of {v['of']} | {100 * v['success']:.0f}% | {100 * v['range'][0]:.0f} to {100 * v['range'][1]:.0f}% | {v['tasks_always']} / {v['tasks_never']} | {v['median_calls']:g} | {v['median_tokens_in']:,.0f} / {v['median_tokens_out']:,.0f} | {v['median_seconds']:g} |")
    return "\n".join(out)
if __name__ == "__main__":
    n = build(); (HERE / "numbers.json").write_text(json.dumps(n, indent=1) + "\n"); p = HERE / "README.md"
    if p.exists(): p.write_text(re.sub(r"(<!-- table -->\n).*?(\n<!-- end -->)", lambda m: m[1] + table(n) + m[2], p.read_text(), flags=re.S))
    print(table(n)); print("numbers.json written")
