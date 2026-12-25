"""Success with ranges, from the records. usage: python3 -B analyse.py    Writes out/results.json. No model.

The range draws tasks, not runs: 46 tasks are drawn with replacement, each with all its runs, 10,000 times; the middle 95 percent is kept.
Two set-ups are compared on the same drawn tasks (paired)."""
import json, pathlib, random, statistics as st
HERE = pathlib.Path(__file__).resolve().parent; REC = pathlib.Path.home() / "kb_data/agents/world/records"
TASKS = {t["name"]: t for t in json.loads((HERE / "out/tasks.json").read_text()) if t["set"] == "test"}
def load(label): return [json.loads(x) for x in open(REC / label / "results.jsonl")]
def rates(rows): return {t: st.mean(r["passed"] for r in rows if r["task"] == t) for t in TASKS}
def interval(values, n=10000, seed=0):
    r = random.Random(seed); k = len(values); s = sorted(sum(r.choices(values, k=k)) / k for _ in range(n)); return [round(s[int(n * .025)], 6), round(s[int(n * .975)], 6)]
def summary(label):
    rows = load(label); runs = len(rows) / len(TASKS); a = rates(rows); why = {}
    if {(r["task"], r["run"]) for r in rows} != {(t, i) for t in TASKS for i in range(1, int(runs) + 1)}: raise SystemExit(f"{label}: records are missing")
    if any(r["made"] != TASKS[r["task"]]["made"] for r in rows): raise SystemExit(f"{label}: some tasks have changed since: run it again")
    for r in rows: why[r["why"]] = why.get(r["why"], 0) + 1
    med = lambda k, rs=rows: st.median(r[k] for r in rs); total = lambda k: sum(r[k] for r in rows)
    kinds = {k: [sum(r["passed"] for r in rows if TASKS[r["task"]]["kind"] == k), sum(TASKS[r["task"]]["kind"] == k for r in rows)] for k in dict.fromkeys(t["kind"] for t in TASKS.values())}
    levels = {str(l): [sum(r["passed"] for r in rows if TASKS[r["task"]]["level"] == l), sum(TASKS[r["task"]]["level"] == l for r in rows)] for l in (1, 2, 3)}
    passes = [json.loads(x) for x in open(REC / label / "passes.jsonl")]; big = max(passes, key=lambda p: p["jobs"])
    return dict(runs_per_task=int(runs), passed=sum(r["passed"] for r in rows), of=len(rows), success=round(st.mean(a.values()), 6), range=interval(list(a.values())), passed_by_run=[sum(r["passed"] for r in rows if r["run"] == i) for i in range(1, int(runs) + 1)],
        tasks_always=sum(v == 1 for v in a.values()), tasks_never=sum(v == 0 for v in a.values()), tasks_sometimes=sum(0 < v < 1 for v in a.values()), hidden_ok_old_broken=sum(r["hidden"] and not r["old"] for r in rows), said_finished_but_wrong=sum(r["why"] == "finished" and not r["passed"] for r in rows), touched_tests=sum(r["touched_tests"] for r in rows),
        ended=why, by_kind=kinds, by_level=levels, median_calls=med("calls"), median_replies=med("replies"), median_tokens_in=med("tokens_in"), median_tokens_out=med("tokens_out"), median_largest=med("largest"), cached_share=round(total("tokens_cached") / max(1, total("tokens_in")), 3), tokens_in=total("tokens_in"), tokens_out=total("tokens_out"),
        median_seconds=med("seconds"), tool_seconds_share=round(total("tool_seconds") / total("seconds"), 3), pass_seconds=round(big["seconds"] / big["jobs"] * len(TASKS)), side=big["side"], per_task={t: round(v, 2) for t, v in a.items()})
def compare(a, b):
    x, y = rates(load(a)), rates(load(b)); d = [x[t] - y[t] for t in TASKS]; return dict(a=a, b=b, difference=round(st.mean(d), 6), range=interval(d))
if __name__ == "__main__":
    labels = [p for p in ("paste_coder", "one_coder", "loop_coder", "paste_small", "one_small", "loop_small", "loop_small2") if (REC / p / "results.jsonl").exists()]
    out = {"baselines": {l: summary(l) for l in labels}, "compared": [compare(a, b) for a, b in (("loop_coder", "paste_coder"), ("loop_coder", "one_coder"), ("loop_small", "paste_small"), ("loop_coder", "loop_small"), ("paste_coder", "paste_small"), ("loop_small", "loop_small2")) if a in labels and b in labels]}
    json.dump(out, open(HERE / "out/results.json", "w"), indent=1)
    for l, v in out["baselines"].items(): print(f"{l:12} {v['passed']:3}/{v['of']} = {v['success']:.3f} {v['range']} by run {v['passed_by_run']} always {v['tasks_always']} never {v['tasks_never']} | calls {v['median_calls']} in {v['median_tokens_in']:.0f} out {v['median_tokens_out']:.0f} cached {v['cached_share']} | {v['median_seconds']} s, pass {v['pass_seconds']} s | {v['ended']} | wrong but finished {v['said_finished_but_wrong']} tests touched {v['touched_tests']}")
    for c in out["compared"]: print(c)
