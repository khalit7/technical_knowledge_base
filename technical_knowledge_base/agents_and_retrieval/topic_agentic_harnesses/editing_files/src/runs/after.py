"""Looked at after the planned counts of run A: with and without the check taken together; what happens after a break. usage: python3 -B after.py   Writes out_after.json. No model."""
import collections, json, pathlib, random, statistics as st
rows = [json.loads(l) for l in open("results_test.jsonl")]; tasks = sorted({r["task"] for r in rows}); F = ("whole", "exact", "patch", "shell"); out = {}
def interval(v, n=10000):
    r = random.Random(0); k = len(v); s = sorted(sum(r.choices(v, k=k)) / k for _ in range(n)); return [100 * s[int(n * .025)], 100 * s[int(n * .975)]]
per = {f: {t: st.mean(r["passed"] for r in rows if r["task"] == t and r["arm"].split("_")[0] == f) for t in tasks} for f in F}
out["both"] = {f: sum(r["passed"] for r in rows if r["arm"].split("_")[0] == f) for f in F}
out["both_minus_exact"] = {f: [100 * st.mean(per[f][t] - per["exact"][t] for t in tasks), *interval([per[f][t] - per["exact"][t] for t in tasks])] for f in F if f != "exact"}
allc = lambda c: {t: st.mean(r["passed"] for r in rows if r["task"] == t and r["arm"].endswith("_check") == c) for t in tasks}
a, b = allc(True), allc(False); out["check_all"] = [sum(r["passed"] for r in rows if r["arm"].endswith("_check") == c) for c in (True, False)] + [100 * st.mean(a[t] - b[t] for t in tasks), *interval([a[t] - b[t] for t in tasks])]
out["breaks"] = {}; seen = []
for arm in [f + c for f in F for c in ("", "_check")]:
    gaps, never, nb = [], 0, 0
    for r in [r for r in rows if r["arm"] == arm]:
        ev = [json.loads(l) for l in open(pathlib.Path("records") / arm / f"{r['task']}_{r['run']}.jsonl")]; ev = [e for e in ev if e["kind"] in ("tool", "model")]
        open_ = {}
        calls = 0
        for i, e in enumerate(ev):
            if e["kind"] == "model": calls += 1; continue
            for p, c in (e.get("changed") or {}).items():
                if c["error"] and not c["error_before"]: open_[p] = calls; nb += 1; seen.append(dict(arm=arm, task=r["task"], run=r["run"], at=i, name=e["name"], path=p, error=c["error"], args=e["args"], result=e["result"][:700], passed=r["passed"]))
                elif p in open_ and not c["error"]: gaps.append(calls - open_.pop(p))
        never += len(open_)
    out["breaks"][arm] = dict(breaks=nb, replies_until_readable=sorted(gaps), never=never)
json.dump(out, open("out_after.json", "w"), indent=1); json.dump(seen, open("breaks_seen.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "breaks"})); 
for k, v in out["breaks"].items(): print(k, v)
for c in ("", "_check"):
    g = sum((out["breaks"][f + c]["replies_until_readable"] for f in F), []); print("check" if c else "plain", len(g), collections.Counter(g), "median", st.median(g), "never", sum(out["breaks"][f + c]["never"] for f in F))
for s in seen:
    if s["name"] != "run_command": print("\n==", s["arm"], s["task"], s["run"], s["path"], s["error"], s["passed"]); print(json.dumps(s["args"])[:900])
