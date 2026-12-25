"""Counts for lesson 8 from records/ (no model). usage: python3 -B analyse8.py [records folder]   Writes out.json. The range draws tasks with all their tries (world/analyse.py: interval)."""
import collections, json, pathlib, re, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W)); sys.path.insert(0, str(HERE))
from analyse import interval
import planted
R = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "records"; ALL = {t["name"]: t for t in json.loads((W / "out/tasks.json").read_text())}; TEST = [n for n, t in ALL.items() if t["set"] == "test"]; TWELVE = list(planted.P); PRACTICE = [n for n, t in ALL.items() if t["set"] == "practice"]
def load(model, mode, tasks, seeds):
    out = {}
    for t in tasks:
        for r in seeds:
            p = R / model / mode / f"{t}_{r}.jsonl"
            if not p.exists(): return None
            ev = [json.loads(x) for x in p.read_text().split("\n") if x]; m = [e for e in ev if e["kind"] == "model"]; end = next(e for e in ev if e["kind"] == "end"); sc = ev[-1]; assert sc["made"] == ALL[t]["made"], p
            tools = [e for e in ev if e["kind"] == "tool"]; plans = [e["args"]["plan"].strip() for e in tools if e["name"] == "update_plan" and set(e["args"]) == {"plan"}]
            out[t, r] = dict(ok=sc["passed"], why=end["why"], calls=sum(e["name"] != "update_plan" for e in tools), tin=sum(e["tokens_in"] for e in m), tout=sum(e["tokens_out"] for e in m), sec=sc["seconds"], replies=len(m), changed=sorted(sc["changed"]), plans=plans, ev=ev,
                             check=next((e["code"] for e in ev if e["kind"] == "check"), None), edits=[e for e in tools if e["name"] == "edit_file"])
    return out
def rate(x, f=lambda v: v["ok"]): d = collections.defaultdict(list); [d[t].append(f(v)) for (t, _), v in x.items()]; return {t: st.mean(v) for t, v in d.items()}
def pct(v): return [round(100 * x, 4) for x in v]
def diff(a, b, f=lambda v: v["ok"]): x, y = rate(a, f), rate(b, f); d = [x[t] - y[t] for t in x]; return {"points": round(100 * st.mean(d), 4), "range": pct(interval(d))}
def total(x):
    a = list(rate(x).values()); med = lambda k: st.median(v[k] for v in x.values()); ends = collections.Counter(v["why"] for v in x.values())
    return {"solved": sum(v["ok"] for v in x.values()), "of": len(x), "range": pct(interval(a)), "always": sum(v == 1 for v in a), "never": sum(v == 0 for v in a), "median": {k: med(k) for k in ("calls", "tin", "tout", "sec", "replies")}, "sum": {k: sum(v[k] for v in x.values()) for k in ("calls", "tin", "tout")}, "ended": dict(ends),
            "ended, solved": {w: sum(v["ok"] for v in x.values() if v["why"] == w) for w in ends}, "nothing changed": sum(not v["changed"] for v in x.values()), "per task": {t: sum(v["ok"] for (u, _), v in x.items() if u == t) for t in a and rate(x)}}
steps = lambda p: [l for l in p.split("\n") if re.match(r"\s*(?:[-*\d.]+\s*)?\[.?\]", l)]
is_open = lambda l: not re.match(r"\s*(?:[-*\d.]+\s*)?\[[xX]\]", l)
out = {}
for model in ("small", "coder"):
    o = out[model] = {}
    for m in ("path1", "path2", "todo1", "todo2"):
        x = load(model, m, PRACTICE, range(11, 16))
        if x: o.setdefault("practice", {})[m] = {"solved": sum(v["ok"] for v in x.values()), "of": len(x)}
    X = {m: load(model, m, TEST, range(21, 24 if model == "coder" else 26)) for m in ("plain", "path1", "path2", "todo1", "todo2")}; X = {re.sub(r"\d", "", k): v for k, v in X.items() if v}; o["chosen"] = [m for m in ("path1", "path2", "todo1", "todo2") if load(model, m, TEST, range(21, 26))]
    for k, v in X.items(): o[k] = total(v)
    if "plain" in X:
        for k in X.keys() - {"plain"}: o[k + " minus plain"] = {**diff(X[k], X["plain"]), "calls": diff(X[k], X["plain"], lambda v: v["calls"] / 100), "tokens in": diff(X[k], X["plain"], lambda v: v["tin"] / 100)}
    if "path" in X:
        x = X["path"]; noedit = lambda v: not v["edits"]; bad = lambda v: any(e["result"].startswith("Error") for e in v["edits"]); red = lambda v: v["check"] != 0; stop = lambda v: noedit(v) or bad(v) or red(v); o["path"]["how"] = {"no edit": sum(map(noedit, x.values())), "an edit did not fit": sum(map(bad, x.values())), "tests fail at the end": sum(map(red, x.values())), "any of these (alarm)": sum(map(stop, x.values())), "alarm, solved": sum(v["ok"] for v in x.values() if stop(v)), "quiet": sum(not stop(v) for v in x.values()), "quiet, solved": sum(v["ok"] for v in x.values() if not stop(v)), "tests pass, not solved": sum(v["check"] == 0 and not v["ok"] for v in x.values())}
        if "plain" in X:
            J = {k: ({**X["plain"][k], "tin": v["tin"] + X["plain"][k]["tin"], "tout": v["tout"] + X["plain"][k]["tout"], "sec": v["sec"] + X["plain"][k]["sec"], "calls": v["calls"] + X["plain"][k]["calls"]} if stop(v) else v) for k, v in x.items()}; o["path, then loop"] = {**total(J), "minus plain": diff(J, X["plain"])}
            a, b = rate(x), rate(X["plain"]); o["path better / equal / worse, tasks"] = [sum(a[t] > b[t] for t in a), sum(a[t] == b[t] for t in a), sum(a[t] < b[t] for t in a)]; o["breaks (loop 5, path 0)"] = [t for t in a if b[t] == 1 and a[t] == 0]; o["path 5"] = [t for t in a if a[t] == 1]
    if "todo" in X:
        x = X["todo"]; p = [v for v in x.values() if v["plans"]]; d = [v for v in p if v["why"] == "finished"]; op = lambda v: [l for l in steps(v["plans"][-1]) if is_open(l)]
        o["todo"]["plans"] = {"wrote one": len(p), "times, median": st.median(len(v["plans"]) for v in p), "written once": sum(len(v["plans"]) == 1 for v in p), "steps in the first, median": st.median(len(steps(v["plans"][0])) for v in p), "done and a plan": len(d), "done, steps still open": sum(bool(op(v)) for v in d), "done, all ticked": sum(bool(steps(v["plans"][-1])) and not op(v) for v in d), "done, all ticked, not solved": sum(bool(steps(v["plans"][-1])) and not op(v) and not v["ok"] for v in d), "done, open, solved": sum(bool(op(v)) and v["ok"] for v in d), "done, no steps readable": sum(not steps(v["plans"][-1]) for v in d)}
    n = range(21, 31) if model == "small" else range(21, 26); Y = {k: load(model, k, TWELVE, n) for k in ("plain", "right", "wrong")}
    if all(Y.values()):
        q = o["planted"] = {k: total(v) for k, v in Y.items()}; q["right minus none"], q["wrong minus none"] = diff(Y["right"], Y["plain"]), diff(Y["wrong"], Y["plain"])
        other = [t for t in TWELVE if planted.P[t][1][0] != planted.P[t][2][0]]; h = lambda k, t, r: planted.P[t][2][0] in Y[k][t, r]["changed"]
        q["wrong file"] = {"tasks where the two plans name different files": len(other), "tries": len(other) * len(n)}
        for k in ("wrong", "plain"): f = [(t, r) for t in other for r in n if h(k, t, r)]; q["wrong file"][k] = {"changed that file": len(f), "of these solved": sum(Y[k][z]["ok"] for z in f), "others solved": sum(Y[k][t, r]["ok"] for t in other for r in n if not h(k, t, r))}
print(json.dumps(out, indent=1)); (HERE / "out.json").write_text(json.dumps(out, indent=1))
