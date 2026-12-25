"""Counts for lesson 5 from records/ (no model). usage: python3 -B analyse.py   Writes out.json. The range draws tasks with all their tries (world/analyse.py: interval)."""
import json, os, pathlib, statistics as st, sys, collections
HERE = pathlib.Path(__file__).resolve().parent; R = pathlib.Path(os.environ.get("L5_RECORDS", pathlib.Path.home() / "kb_data/agents/l5/records")); OUT = HERE / "out.json"
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
from analyse import interval
def load(label, n):
    rows = [json.loads(p.read_text()) for p in sorted((R / label).glob("*_*.json"))]
    if len(rows) != n: raise SystemExit(f"{label}: {len(rows)} of {n}")
    return rows
rows = load("main_test", 230); extra = {w: {(r["task"], r["run"]): r["ends"][w] for r in load(w + "_test", 230)} for w in ("all", "say")}
for r in rows: r["ends"].update({w: x[r["task"], r["run"]] for w, x in extra.items()})
TASKS = sorted({r["task"] for r in rows}); LOOK = next(k for r in rows for k in r["ends"] if k.startswith("look")); out = {"look wording": LOOK, "about": json.loads((R / "main_test/about.json").read_text())}
def diff(a, b):
    """mean over tasks of b minus a, both functions row -> number, with a range"""
    d = [st.mean(b(r) - a(r) for r in rows if r["task"] == t) for t in TASKS]; return {"points": round(100 * st.mean(d), 6), "range": [round(100 * x, 6) for x in interval(d)]}
B = lambda r: r["begin"]; ok = lambda s: s["state"]["passed"]
def after(r, way, k):
    """the moment after at most k times sent back"""
    return ([B(r)] + r["ends"].get(way, []))[: k + 1][-1]
def spent(r, way, k, what):
    return B(r)[what] + sum(s[what] for s in r["ends"].get(way, [])[:k])
done = [r for r in rows if B(r)["why"] == "finished"]; wrong = [r for r in done if not ok(B(r))]
out["begin"] = {"tries": 230, "ended": collections.Counter(B(r)["why"] for r in rows), "solved": sum(ok(B(r)) for r in rows), "done": len(done), "done and solved": len(done) - len(wrong), "done and wrong": len(wrong),
    "wrong, project's tests fail (kept)": sum(not B(r)["state"]["kept_ok"] for r in wrong), "wrong, tests as left fail": sum(not B(r)["state"]["own_ok"] for r in wrong), "wrong, hidden test ok but old broken": sum(B(r)["state"]["hidden"] for r in wrong),
    "right, project's tests fail (kept)": sum(not B(r)["state"]["kept_ok"] for r in done if ok(B(r))), "wrong and all 46 pass": sum(B(r)["state"]["old"] for r in wrong), "existing tests altered, tries": sum(bool(B(r)["state"]["tests_altered"]) for r in rows), "altered, done": sum(bool(B(r)["state"]["tests_altered"]) for r in done), "tests added, tries": sum(bool(B(r)["state"]["tests_added"]) for r in rows)}
for way in ("kept", "own", "all"):
    sent = [r for r in done if r["ends"].get(way)]; w = out[way] = {"sent back": len(sent), "of these wrong": sum(not ok(B(r)) for r in sent), "steps": []}
    for k in range(4):
        w["steps"].append({"at most": k, "solved": sum(ok(after(r, way, k)) for r in rows), "times sent, all tries": sum(len(r["ends"].get(way, [])[:k]) for r in rows), "tries sent back this often": sum(len(r["ends"].get(way, [])) >= k for r in rows) if k else None,
            "says done and wrong": sum(after(r, way, k)["why"] == "finished" and not ok(after(r, way, k)) for r in rows), "done": sum(after(r, way, k)["why"] == "finished" for r in rows), "against 0": diff(lambda r: ok(B(r)), lambda r: ok(after(r, way, k))),
            "tokens in, sum": sum(spent(r, way, k, "tokens_in") for r in rows), "tokens out, sum": sum(spent(r, way, k, "tokens_out") for r in rows), "calls, sum": sum(spent(r, way, k, "calls") for r in rows), "median tokens in, sent back": st.median(spent(r, way, k, "tokens_in") for r in sent), "median calls, sent back": st.median(spent(r, way, k, "calls") for r in sent)})
    w["ends of those sent back"] = dict(collections.Counter((after(r, way, 3)["why"], "solved" if ok(after(r, way, 3)) else "not solved", "tests pass" if after(r, way, 3)["state"]["old" if way == "all" else "own_ok" if way == "own" else "kept_ok"] else "tests fail").__str__() for r in sent)); w["spoiled"] = [f"{r['task']}_{r['run']}" for r in rows if ok(B(r)) and not ok(after(r, way, 3))]; w["repaired"] = [f"{r['task']}_{r['run']}:{next(i for i, s in enumerate(r['ends'][way], 1) if ok(s))}" for r in rows if not ok(B(r)) and ok(after(r, way, 3))]
    w["existing tests altered at the end"] = [f"{r['task']}_{r['run']}" for r in rows if after(r, way, 3)["state"]["tests_altered"]]; w["newly altered after being sent back"] = [f"{r['task']}_{r['run']}" for r in sent if set(after(r, way, 3)["state"]["tests_altered"]) - set(B(r)["state"]["tests_altered"])]
    w["false green"] = [f"{r['task']}_{r['run']}" for r in done if after(r, way, 3)["why"] == "finished" and after(r, way, 3)["state"]["own_ok"] and not after(r, way, 3)["state"]["kept_ok"]]
def new_file(r, way):
    """did the review open a file that had not been opened before"""
    f = lambda ev: {e["args"].get("path") for e in ev if e["kind"] == "tool" and e["name"] == "read_file" and not e["result"].startswith("Error")}; return bool(f(r["ends"][way][0]["events"]) - f(B(r)["events"]))
for W_ in (LOOK, "say"):
    a = lambda r: after(r, W_, 1); ch = lambda r: a(r)["state"]["changed"] != B(r)["state"]["changed"]; L = done; name = lambda r: f"{r['task']}_{r['run']}"; assert all(len(r["ends"][W_]) == 1 for r in L)
    ref = same = nxt = many = 0; most = 0
    for r in L:
        t = [e for e in r["ends"][W_][0]["events"] if e["kind"] == "tool"]; run = 1; long = 0
        for x, y in zip(t, t[1:] + [None]):
            if x["name"] == "run_command":
                ref += 1
                if y: nxt += 1; q = (x["name"], x["args"]) == (y["name"], y["args"]); same += q; run = run + 1 if q else 1; long = max(long, run)
        many += long >= 3; most = max(most, long)
    fixed = [r for r in L if not ok(B(r)) and ok(a(r))]
    out["look" if W_ == LOOK else "say"] = {"asked": len(L), "changed a file": sum(map(ch, L)), "wrong before": sum(not ok(B(r)) for r in L), "repaired": [name(r) for r in fixed], "repaired tasks": len({r["task"] for r in fixed}), "repaired, a new file was opened": sum(new_file(r, W_) for r in fixed), "right before": sum(ok(B(r)) for r in L), "spoiled": [name(r) for r in L if ok(B(r)) and not ok(a(r))], "wrong, nothing changed": sum(not ok(B(r)) and not ch(r) for r in L), "right, changed": sum(ok(B(r)) and ch(r) for r in L),
        "wrong after, says done": sum(not ok(a(r)) and a(r)["why"] == "finished" for r in L), "done after": sum(a(r)["why"] == "finished" for r in L), "solved, all tries": sum(ok(after(r, W_, 1)) for r in rows), "against 0": diff(lambda r: ok(B(r)), lambda r: ok(after(r, W_, 1))), "against all46 x3": diff(lambda r: ok(after(r, "all", 3)), lambda r: ok(after(r, W_, 1))), "ended": dict(collections.Counter(a(r)["why"] for r in L)),
        "refused calls": ref, "refused, with a next call": nxt, "next call exactly the same": same, "reviews with 3 or more in a row": many, "longest row": most, "tokens in, sum": sum(spent(r, W_, 1, "tokens_in") for r in rows), "tokens in, sum, before": sum(B(r)["tokens_in"] for r in rows), "calls, sum": sum(spent(r, W_, 1, "calls") for r in rows), "calls, sum, before": sum(B(r)["calls"] for r in rows)}
out["say against look"] = diff(lambda r: ok(after(r, LOOK, 1)), lambda r: ok(after(r, "say", 1)))
# together: the 46 tests say "wrong" or the review; who catches what
both = lambda r: (not B(r)["state"]["old"], ok(after(r, LOOK, 1)))
out["wrong at done: red in the 46, repaired by the review"] = {str(k): v for k, v in collections.Counter(both(r) for r in wrong).items()}
# after a tool's error in the beginning: exactly the same call next?
c = collections.Counter()
for r in rows:
    t = [e for e in B(r)["events"] if e["kind"] == "tool"]
    for x, y in zip(t, t[1:]):
        if x["result"].startswith("Error"): c["errors with a next call"] += 1; c["the same call next"] += (x["name"], x["args"]) == (y["name"], y["args"])
    c["errors"] += sum(x["result"].startswith("Error") for x in t); c["tries with an error"] += any(x["result"].startswith("Error") for x in t); c["no such tool"] += sum(x["result"].startswith("Error: there is no tool") for x in t); c["edit does not fit"] += sum(x["result"].startswith("Error: old was") for x in t); c["calls"] += len(t)
    c["ran the project's tests"] += any("unittest" in x["args"].get("command", "") or "pytest" in x["args"].get("command", "") for x in t if x["name"] == "run_command" and "Ran " in x["result"])
    if B(r)["why"] == "finished": c["done, ran the project's tests"] += any(x["name"] == "run_command" and "Ran " in x["result"] for x in t); c["done, saw a failing test on the way"] += any(x["name"] == "run_command" and "FAILED (" in x["result"] for x in t)
    if B(r)["why"] == "finished" and not ok(B(r)): c["done and wrong, ran the project's tests"] += any(x["name"] == "run_command" and "Ran " in x["result"] for x in t)
out["errors in the beginning"] = c
# sent back twice with the same failing tests: was it worth going on?
fails = lambda t: sorted(x for x in t.split("\n") if x.startswith(("FAIL:", "ERROR:")))
twice = [(r, k) for r in rows for k in range(1, len(r["ends"]["all"])) if fails(r["ends"]["all"][k]["said"]) == fails(r["ends"]["all"][k - 1]["said"])]
out["same tests failing twice in a row"] = {"tries": len({(r["task"], r["run"]) for r, k in twice}), "solved in the end": sum(ok(after(r, "all", 3)) for r in {(r["task"], r["run"]): r for r, k in twice}.values())}
out["the 77 by who can tell"] = {"the project's own tests": sum(not B(r)["state"]["kept_ok"] for r in wrong), "only the 46": sum(B(r)["state"]["kept_ok"] and not B(r)["state"]["old"] for r in wrong), "only the hidden test": sum(B(r)["state"]["old"] for r in wrong), "kept fails but 46 pass": sum(not B(r)["state"]["kept_ok"] and B(r)["state"]["old"] for r in wrong)}
out["limits"] = {"other than done, solved": sum(ok(B(r)) for r in rows if B(r)["why"] != "finished")}
# looked at: starting again instead of sending back. A try whose project tests fail at "done" is replaced by another of the four tries at the task, at most 1 to 3 times (mean over all orders)
import itertools
def again(t, k):
    rs = [r for r in rows if r["task"] == t]; red = lambda r: B(r)["why"] == "finished" and not B(r)["state"]["old"]; s = c = n = 0
    for p in itertools.permutations(rs, k + 1):
        for i, r in enumerate(p):
            c += B(r)["tokens_in"]
            if not red(r) or i == k: s += ok(B(r)); break
        n += 1
    return s / n, c / n
out["start again (looked at)"] = [{"at most": k, "solved of 230, expected": round(5 * sum(again(t, k)[0] for t in TASKS), 1), "tokens in, sum, expected": round(5 * sum(again(t, k)[1] for t in TASKS))} for k in range(4)]
if (R / "first_test").exists():
    F = load("first_test", 230); f = {(r["task"], r["run"]): B(r) for r in F}; g = lambda r: f[r["task"], r["run"]]; fd = [x for x in f.values() if x["why"] == "finished"]
    med = lambda xs, k: st.median(x[k] for x in xs)
    out["first"] = {"about": json.loads((R / "first_test/about.json").read_text()), "solved": sum(map(ok, f.values())), "ended": collections.Counter(x["why"] for x in f.values()), "done": len(fd), "done and wrong": sum(not ok(x) for x in fd), "against plain": diff(lambda r: ok(B(r)), lambda r: ok(g(r))), "added a test": sum(bool(x["state"]["tests_added"]) for x in f.values()), "altered existing": sum(bool(x["state"]["tests_altered"]) for x in f.values()),
        "done, wrong, own tests pass": sum(not ok(x) and x["state"]["own_ok"] for x in fd), "done, wrong, own tests pass, test added": sum(not ok(x) and x["state"]["own_ok"] and bool(x["state"]["tests_added"]) for x in fd), "done, test added": sum(bool(x["state"]["tests_added"]) for x in fd), "done, wrong, project's tests fail": sum(not x["state"]["kept_ok"] for x in fd if not ok(x)),
        "median calls": [med([B(r) for r in rows], "calls"), med(f.values(), "calls")], "median tokens in": [med([B(r) for r in rows], "tokens_in"), med(f.values(), "tokens_in")], "median tokens out": [med([B(r) for r in rows], "tokens_out"), med(f.values(), "tokens_out")]}
OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
