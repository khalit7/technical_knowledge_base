"""Second count, after the first expert review: the ten tasks whose test we had taken out, refusals inside and outside stuck reviews, what became of the wrong "done"s. No model. Writes out2.json."""
import collections, json, pathlib, random, re
H = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"
meta = {t["name"]: t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == "test"}; quiet = {n for n, t in meta.items() if t.get("quiet")}
L = lambda d: {p.stem: json.loads(p.read_text()) for p in sorted((H / "records" / d).glob("*_*.json"))}
M, A, S, F = L("main_test"), L("all_test"), L("say_test"), L("first_test"); assert all(len(x) == 230 for x in (M, A, S, F))
def after(k, i):
    c = M[k]["begin"]
    for s in A[k]["ends"]["all"][:i]: c = s
    return c
out = {"quiet tasks": sorted(quiet)}
for name, f in (("the ten", lambda k: M[k]["task"] in quiet), ("the other", lambda k: M[k]["task"] not in quiet)):
    ks = [k for k in M if f(k)]; d = [k for k in ks if M[k]["begin"]["why"] == "finished"]
    out[name] = {"tasks": len({M[k]["task"] for k in ks}), "tries": len(ks), "done": len(d), "done and wrong": sum(not M[k]["begin"]["state"]["passed"] for k in d), "sent back": sum(bool(A[k]["ends"]["all"]) for k in ks), "solved at most 0..3": [sum(after(k, i)["state"]["passed"] for k in ks) for i in range(4)],
                 "kept, sent back": sum(bool(M[k]["ends"].get("kept")) for k in ks), "repaired": sorted(k for k in ks if not M[k]["begin"]["state"]["passed"] and after(k, 3)["state"]["passed"])}
w = [k for k in M if M[k]["begin"]["why"] == "finished" and not M[k]["begin"]["state"]["passed"]]
out["wrong done after three"] = collections.Counter("solved" if after(k, 3)["state"]["passed"] else "still done, wrong" if after(k, 3)["why"] == "finished" else "stopped at a limit" for k in w)
for name, R in (("look", M), ("say", S)):
    c = collections.Counter()
    for k, r in R.items():
        e = next((v for n, v in r["ends"].items() if n.startswith(name)), None)
        if not e: continue
        t = [x for x in e[0]["events"] if x["kind"] == "tool"]; q = [(x["name"], json.dumps(x["args"])) for x in t]; row = best = 1; pairs = []
        for i, x in enumerate(t):
            if x["name"] != "run_command": row = 1; continue
            c["refusals"] += 1
            if i + 1 < len(t): same = q[i] == q[i + 1]; pairs.append(same); row = row + 1 if same else 1; best = max(best, row)
        stuck = best >= 3; c["stuck reviews"] += stuck; c["in stuck, followed"] += len(pairs) * stuck; c["in stuck, same"] += sum(pairs) * stuck; c["outside, followed"] += len(pairs) * (not stuck); c["outside, same"] += sum(pairs) * (not stuck)
        c["opened a file"] += any(x["name"] == "read_file" for x in t); c["reviews"] += 1
        if not M[k]["begin"]["state"]["passed"] and e[0]["state"]["passed"]: c["repaired, " + e[0]["why"]] += 1
    out[name] = c
out["errors are not"] = {"commands that ran and failed": sum(x["name"] == "run_command" and bool(re.search(r"\[exit code [1-9-]", x["result"])) for r in M.values() for x in r["begin"]["events"] if x["kind"] == "tool")}
# is the failing test in the model's copy? names from the output against the tests of the task's first copy
B = pathlib.Path.home() / "kb_data/agents/world/tasks"; miss = [];
for k, r in A.items():
    e = r["ends"]["all"]
    if e:
        n = re.findall(r"^(?:FAIL|ERROR): (\w+)", e[0]["said"], re.M); have = "".join(p.read_text() for p in (B / r["task"] / "start/tests").glob("*.py")); m = [x for x in n if not re.search(rf"def {x}\b", have)]
        miss.append((k, n, m))
out["failing test not in the copy"] = [sum(bool(m) for _, _, m in miss), len(miss)]
random.seed(1); a = {}
for p in (pathlib.Path.home() / "kb_data/agents/world/records/loop_small").glob("*_*.jsonl"):
    s = [json.loads(x) for x in p.read_text().splitlines() if '"score"' in x][-1]; a.setdefault(p.stem.rsplit("_", 1)[0], []).append(bool(s["passed"]))
b = {}; [b.setdefault(r["task"], []).append(r["begin"]["state"]["passed"]) for r in M.values()]; obs = sum(map(sum, a.values())) - sum(map(sum, b.values())); hit = 0; N = 20000
for _ in range(N):
    d = 0
    for t in a: x = a[t] + b[t]; random.shuffle(x); d += sum(x[:5]) - sum(x[5:])
    hit += abs(d) >= obs
out["gap to lesson 0"] = {"tries": obs, "p, shuffled within tasks": hit / N}
(H / "out2.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
