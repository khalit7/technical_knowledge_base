"""Counts over the records, no model. usage: python3 -B count3.py <practice|test>   Writes out_<set>.json. Also used by choose.py."""
import collections, json, pathlib, random, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent; WORLD = pathlib.Path.home() / "kb_data/agents/world/records"
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"
TASKS = {t["name"]: t for t in json.loads((W / "out/tasks.json").read_text())}
FOLDER = lambda which, s: (WORLD / {"practice": "prac_small", "test": "loop_small"}[which]) if s == "world" else HERE / "records" / f"{which}_{s}"
def load(which, s):
    names = [n for n, t in TASKS.items() if t["set"] == which]; d = FOLDER(which, s)
    rows = [json.loads(x) for x in open(d / "results.jsonl")]
    if s == "world": rows = [r for r in rows if r["run"] <= 5]
    if collections.Counter(r["task"] for r in rows) != {n: 5 for n in names} or any(r["made"] != TASKS[r["task"]]["made"] for r in rows): raise SystemExit(f"{which} {s}: records missing or old")
    for r in rows: r["ev"] = [json.loads(x) for x in open(d / f"{r['task']}_{r['run']}.jsonl")]
    return rows
def fault(e):
    if e["name"] != "run_command" or e["result"].startswith("Error: there is no tool") or "needs exactly these arguments" in e["result"][:60]: return e.get("fault") or e["result"].startswith("Error")
    return e.get("fault")
def interval(v, n=10000):
    r = random.Random(0); k = len(v); s = sorted(sum(r.choices(v, k=k)) / k for _ in range(n)); return [s[int(n * .025)], s[int(n * .975)]]
def summary(rows):
    c = collections.Counter(); names = collections.Counter(); used = collections.Counter(); med = lambda k: st.median(r[k] for r in rows)
    for r in rows:
        t = [e for e in r["ev"] if e["kind"] == "tool"]; tools = r["ev"][0]["settings"]["tools"]
        for i, e in enumerate(t):
            c["calls"] += 1; used[e["name"]] += 1; said = e.get("said") or e["result"]; nxt = t[i + 1] if i + 1 < len(t) else None
            if e["name"] not in tools: c["no such tool"] += 1; names[e["name"]] += 1
            elif "there is no file" in said[:30] or "FileNotFoundError" in said[:30]: c["no such file"] += e["name"] != "run_command"
            elif e["name"] == "edit_file" and said.startswith("Error: old"): c["refused edits"] += 1; c["refused edits with line numbers in old"] += bool(__import__("re").match(r"\s*\d+\| ", e["args"].get("old", "")))
            elif fault(e): c["other errors"] += 1
            if fault(e): c["errors"] += 1; c["errors with a next call"] += nxt is not None; c["next call also an error"] += bool(nxt and fault(nxt)); c["next call the same again"] += bool(nxt and nxt["name"] == e["name"] and nxt["args"] == e["args"])
            c["results cut"] += "\n[cut here: " in e["result"]
        c["tries with a call to a missing tool"] += any(e["name"] not in tools for e in t); c["window full"] += r["why"] == "window full"; c["30 calls"] += r["why"] == "too many calls"; c["finished"] += r["why"] == "finished"; c["finished, not solved"] += r["why"] == "finished" and not r["passed"]
    return dict(solved=sum(r["passed"] for r in rows), of=len(rows), middle={k: med(k) for k in ("calls", "replies", "tokens_in", "tokens_out", "model_seconds", "seconds")}, all_tokens_in=sum(r["tokens_in"] for r in rows), all_tokens_out=sum(r["tokens_out"] for r in rows),
                first_prompt=st.median(next(e["tokens_in"] for e in r["ev"] if e["kind"] == "model") for r in rows), counts=dict(c), used=dict(used.most_common()), missing_tools=dict(names.most_common()), by_kind={k: [sum(r["passed"] for r in rows if TASKS[r["task"]]["kind"] == k), sum(TASKS[r["task"]]["kind"] == k for r in rows)] for k in sorted({TASKS[r["task"]]["kind"] for r in rows})})
def per_task(rows, f): d = collections.defaultdict(list); [d[r["task"]].append(f(r)) for r in rows]; return {k: sum(v) / len(v) for k, v in d.items()}
def compare(a, b):
    x, y = per_task(a, lambda r: r["passed"]), per_task(b, lambda r: r["passed"]); d = [x[t] - y[t] for t in sorted(x)]
    p, q = per_task(a, lambda r: r["tokens_in"]), per_task(b, lambda r: r["tokens_in"]); T = sorted(p); rnd = random.Random(0); ratios = []
    for _ in range(10000): s = rnd.choices(T, k=len(T)); ratios.append(sum(p[t] for t in s) / sum(q[t] for t in s))
    ratios.sort(); return dict(points=100 * sum(d) / len(d), range=[100 * v for v in interval(d)], tokens_ratio=sum(p.values()) / sum(q.values()), tokens_range=[ratios[250], ratios[9750]])
if __name__ == "__main__":
    which = sys.argv[1]; base = "plain" if which == "practice" else "world"; sets = [base] + [s for s in ("plain", "list_a", "list_b", "shell", "part", "terse", "helpful", "bare", "full") if (FOLDER(which, s) / "results.jsonl").exists() and s != base]
    R = {s: load(which, s) for s in sets}; own = "plain" if "plain" in R else base   # test: "against plain" is against the plain runs of the same batch (runs 6 to 10); the world's runs and both together stand beside it
    out = {s: {**summary(R[s]), **({"against plain": compare(R[s], R[own])} if s not in (own, base) else {"against world": compare(R[s], R[base])} if s != base else {}), **({"against world": compare(R[s], R[base]), "against both": compare(R[s], R[base] + R[own])} if which == "test" and s not in (own, base) else {})} for s in sets}
    json.dump(out, open(HERE / f"out_{which}.json", "w"), indent=1)
    for s, v in out.items():
        a = v.get("against plain"); print({k: [round(x, 1) for x in (w["points"], *w["range"], w["tokens_ratio"], *w["tokens_range"])] for k in ("against world", "against both") if (w := v.get(k))}) if which == "test" else None; print(f"{s:8} {v['solved']:3}/{v['of']} " + (f"{a['points']:+.1f} [{a['range'][0]:.0f}, {a['range'][1]:.0f}] tokens x{a['tokens_ratio']:.2f} [{a['tokens_range'][0]:.2f}, {a['tokens_range'][1]:.2f}]" if a else ""), v["middle"], "all in", v["all_tokens_in"], "first", v["first_prompt"], v["counts"], v["missing_tools"], v["used"], v["by_kind"])
