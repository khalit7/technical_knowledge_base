"""Everything the lesson counts, from the world's recorded runs (label loop_small: Qwen3.5-4B, 46 tasks, five runs each). usage: python3 -B make.py   writes out.json. No model.
A record has no clock times, only how long each reply and each tool took; one thing happens after the other, so the start of a step is the sum of all steps before it."""
import collections, json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent; REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"
rows = [json.loads(l) for l in open(REC / "results.jsonl")]; ev = lambda name: [json.loads(l) for l in open(REC / f"{name}.jsonl")]
PRICE = {"input": 4, "write": 5, "read": 0.2, "output": 20}       # Claude Opus 5.6, dollars for a million tokens, read on 25 December 2026
LOG = 15991                                                       # tokens of the log's text (l13/tok.py, the model's own tokenizer)
usd = lambda **k: sum(PRICE[p] * n for p, n in k.items()) / 1e6

# --- the followed run ---
def spans(name):
    out, t, reply, call = [], 0.0, 0, 0
    for e in ev(name)[1:]:
        if e["kind"] == "model": reply += 1; s = {"k": "m", "n": reply, "in": e["tokens_in"], "cached": e["tokens_cached"], "out": e["tokens_out"], "says": re.sub(r"<tool_call>.*", "", e["text"], flags=re.S).strip()}
        elif e["kind"] == "tool": call += 1; s = {"k": "t", "n": call, "name": e["name"], "args": e["args"], "result": e["result"]}
        else: continue
        out.append({**s, "t": round(t, 2), "s": e["seconds"]}); t += e["seconds"]
    return out, round(t, 2)
S, T = spans("april-journal_2"); m = [s for s in S if s["k"] == "m"]; c = [s for s in S if s["k"] == "t"]; tin, cached, tout = (sum(s[k] for s in m) for k in ("in", "cached", "out")); new = tin - cached
long = sorted(m, key=lambda s: -s["s"])[:4]
money = {"without a cache": usd(input=tin, output=tout), "with a cache": usd(write=new, read=cached, output=tout), "written to the cache": usd(write=new), "read from the cache": usd(read=cached), "output": usd(output=tout)}
run = {"seconds": T, "replies": len(m), "calls": len(c), "model seconds": round(sum(s["s"] for s in m), 1), "tool seconds": round(sum(s["s"] for s in c), 2), "four longest replies": {"which": sorted(s["n"] for s in long), "seconds": round(sum(s["s"] for s in long), 1), "tokens out": sum(s["out"] for s in long)},
       "tokens in": tin, "cached": cached, "new": new, "tokens out": tout, "money": money, "added over all 60 spans": 2 * tin,
       "the log": {"tokens": LOG, "sent": len(m) - 1, "tokens sent": LOG * (len(m) - 1), "share of tokens in": LOG * (len(m) - 1) / tin, "dollars": usd(write=LOG, read=LOG * (len(m) - 2)), "share of dollars": usd(write=LOG, read=LOG * (len(m) - 2)) / money["with a cache"]}}
after = next(s for s in S[next(i for i, s in enumerate(S) if s["k"] == "t" and s["n"] == 27):] if s["k"] == "m"); run["cache lost during the 5 minutes before the last edit"] = {"tokens": after["cached"], "dollars more": after["cached"] * (PRICE["write"] - PRICE["read"]) / 1e6}
hand = {"tokens": 100_000, "turns": 20, "without a cache": usd(input=2_000_000), "with a cache": usd(write=100_000, read=1_900_000)}

# --- all 230 tries: which signs in a trace point to a failed one? ---
signs, tries, missing, askers = collections.OrderedDict(), [], collections.Counter(), 0
for r in rows:
    t = [e for e in ev(f"{r['task']}_{r['run']}") if e["kind"] == "tool"]
    gone = [e["name"] for e in t if e["result"].startswith("Error: there is no tool")]; missing.update(gone); askers += bool(gone)
    tries.append({**r, "red": any(e["result"].startswith("Error") or re.search(r"\[exit code [1-9]", e["result"]) for e in t), "unknown": sum(e["result"].startswith("Error: there is no tool") for e in t)})
top = lambda k: {(r["task"], r["run"]) for r in sorted(tries, key=lambda r: -r[k])[:23]}; dear, slow = top("tokens_in"), top("seconds")
for name, f in (("all tries", lambda r: True), ("has at least one error or failed command", lambda r: r["red"]), ("was stopped by a limit", lambda r: r["why"] != "finished"), ("changed no file", lambda r: not r["changed"]), ("changed a test", lambda r: r["touched_tests"]),
                ("the 23 that read most tokens", lambda r: (r["task"], r["run"]) in dear), ("the 23 slowest", lambda r: (r["task"], r["run"]) in slow), ("says it is done", lambda r: r["why"] == "finished"), ("no sign: done, no error, changed a file but no test", lambda r: r["why"] == "finished" and not r["red"] and r["changed"] and not r["touched_tests"])):
    g = [r for r in tries if f(r)]; signs[name] = {"tries": len(g), "failed": sum(not r["passed"] for r in g), "failed without a word": sum(not r["passed"] and r["why"] == "finished" for r in g)}
W = json.loads((HERE / "twenty.json").read_text())["read"]
def steps(run):      # number of a tool call -> its place in the trace: the run itself is span 1, then replies and calls in their order
    k = [e["kind"] for e in ev(run)[1:] if e["kind"] in ("model", "tool")]; return [None] + [i + 2 for i, x in enumerate(k) if x == "tool"]
def red(run): return [i + 1 for i, e in enumerate([e for e in ev(run) if e["kind"] == "tool"]) if e["result"].startswith("Error") or re.search(r"\[exit code [1-9]", e["result"])]
for w in W: q = steps(w["run"]); w["from"], w["to"], w["red"] = q[w["started"]], w["shown"] and q[w["shown"]], red(w["run"])
assert {w["run"] for w in W} == {r["record"] for r in json.loads((HERE.parents[2] / "src/world/out/failures.json").read_text())["read"]} and len(W) == 20
shown = [w for w in W if w["shown"]]; twenty = {"read": 20, "shown later": len(shown), "never shown": 20 - len(shown), "steps between": {w["run"]: w["to"] - w["from"] for w in shown}, "in steps": [[w["run"], w["from"], w["to"]] for w in W], "runs with an error or failed command": sum(bool(w["red"]) for w in W), "shown by an error or failed command": sum(w["shown"] in w["red"] for w in shown), "said it was done": sum(ev(w["run"])[-2]["why"] == "finished" for w in W), "never shown and said done": sum(ev(w["run"])[-2]["why"] == "finished" for w in W if not w["shown"])}
size = lambda e, keep: len(json.dumps({k: v for k, v in e.items() if keep or k in ("kind", "tokens_in", "tokens_cached", "tokens_out", "seconds")}).encode())
full = sum(size(e, True) for r in rows for e in ev(f"{r['task']}_{r['run']}") if e["kind"] in ("model", "tool")); bare = sum(size(e, False) for r in rows for e in ev(f"{r['task']}_{r['run']}") if e["kind"] in ("model", "tool"))
out = {"run": run, "hand": hand, "signs": signs, "twenty": twenty, "calls for a tool that does not exist": sum(r["unknown"] for r in tries), "missing tools": dict(missing), "runs that asked for a missing tool": askers, "bytes of the 230 traces": {"with the texts": full, "only numbers": bare}, "all 230": {k: sum(r[k] for r in rows) for k in ("tokens_in", "tokens_cached", "tokens_out")}}
(HERE / "out.json").write_text(json.dumps(out, indent=1) + "\n"); (HERE / "spans.json").write_text(json.dumps(S, indent=0) + "\n"); print(json.dumps(out, indent=1))
