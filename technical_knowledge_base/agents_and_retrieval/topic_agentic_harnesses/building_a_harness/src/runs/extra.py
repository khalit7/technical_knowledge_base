"""More counts for the text. usage: python3 -B extra.py -> out_extra.json"""
import collections, json, statistics as st, sys
sys.argv = ["count.py", "test"]; src = open("count.py").read(); src = src[:src.index("out = {}; T = {}")]; exec(src)
T = {m: {k: Try(k, e) for k, e in load(m).items()} for m in ("long", "say1", "finish")}; L = T["long"]; o = {}
w = json.loads((W / "out/numbers.json").read_text()) if (W / "out/numbers.json").exists() else {}
old = {(r["task"], r["run"]): r["passed"] for r in map(json.loads, open(pathlib.Path.home() / "kb_data/agents/world/records/loop_small/results.jsonl"))}
a = {k: x.cut(30)[0] for k, x in L.items()}; b = {(t, r): old[t, r - 10] for t, r in L}
o["lesson 0 minus here at 30 calls"] = dict(old=sum(b.values()), here=sum(a.values()), **diff(b, a))
for m, X in T.items():
    X = X.values(); end = [x for x in X if x.how in ("model", "declared")]
    o[m] = dict(ended_by_model=len(end), wrong=sum(not x.ok[-1] for x in end), ended_within_10=sum(x.n - (x.why == 'declared') <= 10 for x in end), of_these_wrong=sum(x.n - (x.why == 'declared') <= 10 and not x.ok[-1] for x in end), last_reply_cut=sum(x.models[-1]['finish'] == 'length' for x in X), cut_window=sum(x.models[-1]['finish'] == 'length' and x.models[-1]['tokens_in'] + x.models[-1]['tokens_out'] >= 32768 for x in X), no_change_at_end=sum(x.states[0] == x.states[-1] for x in end), tokens_in=sum(m["tokens_in"] for x in X for m in x.models), tokens_out=sum(m["tokens_out"] for x in X for m in x.models), last_tests=sum(any("unittest" in str(e["args"]) or "pytest" in str(e["args"]) for e in x.tools) for x in end), seconds=st.median(x.models[-1]["at"] for x in X))
X = list(L.values()); by = lambda lo, hi: [sum(m["tokens_in"] for m in x.models) for x in X if lo <= x.n <= hi]
o["tokens read by tries with about n calls"] = {f"{a}-{b}": [len(by(a, b)), st.median(by(a, b))] for a, b in ((8, 12), (18, 22), (27, 33), (36, 44), (50, 60))}
x60 = sorted((sum(m["tokens_in"] for m in x.models), x.n, x.models[-1]["at"], "_".join(map(str, x.key))) for x in X if x.n >= 25); o["cheapest and dearest from 25 calls"] = [x60[0], x60[-1]]
o["first reply"] = st.median(x.models[0]["tokens_in"] for x in X); o["window tries calls"] = q = sorted(x.n for x in X if x.how == "window")
o["repeat, by kind"] = collections.Counter(e["name"] + (" error" if e["result"].startswith("Error") or "exit code" in e["result"] and "[exit code 0]" not in e["result"] else "") for x in X for e, r in zip(x.tools, x.rep) if r > 1).most_common(8)
S = T["say1"]; o["say: after a note, the next call is again a repeat"] = [sum(1 for x in S.values() for e, f in zip(x.tools, x.tools[1:]) if e.get("said") and f.get("said")), sum(1 for x in S.values() for e, f in zip(x.tools, x.tools[1:]) if e.get("said"))]
ln = [x for x in X]; o["long: after a repeat, the next call is again a repeat"] = [sum(1 for x in ln for e, f in zip(x.rep, x.rep[1:]) if e > 1 and f > 1), sum(1 for x in ln for e in x.rep[:-1] if e > 1)]
o["same call five times or more"] = {m: [("_".join(map(str, k)), max(x.rep)) for k, x in T[m].items() if max(x.rep, default=0) >= 5] for m in T}
o["visible tests fail at start"] = sorted({k[0] for k, x in L.items() if not x.own[0]}); y = [x for x in X if not x.own[0]]
o["those tasks: first moment the visible tests pass"] = dict(tries=len(y), pass_some=sum(any(x.own) for x in y), solved_then=sum(x.ok[x.own.index(True)] for x in y if any(x.own)), solved_end=sum(x.ok[-1] for x in y), tokens=[sum(sum(m["tokens_in"] for m, b in zip(x.models, x.before) if b < x.own.index(True)) for x in y if any(x.own)), sum(sum(m["tokens_in"] for m in x.models) for x in y if any(x.own))])
o["still wrong after n calls and going on"] = {n: [sum(x.n > n and not x.ok[n] for x in X), sum(x.n > n and not x.ok[n] and x.ok[-1] for x in X)] for n in (10, 20, 30, 40)}
o["tries never ended by model within 60"] = sum(x.how not in ("model",) for x in X)
json.dump(o, open("out_extra.json", "w"), indent=1)
for k, v in o.items(): print(k, json.dumps(v))
