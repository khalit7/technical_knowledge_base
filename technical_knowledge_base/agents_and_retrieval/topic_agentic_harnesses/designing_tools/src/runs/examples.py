"""Takes the quoted tries out of the records and writes examples.json. Runs in the scratch folder, where the records are; no model."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; REC = HERE / "records"; WORLD = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"
def tries(folder, name):
    ev = [json.loads(x) for x in open(folder / f"{name}.jsonl")]; out = []; last = None
    for e in ev:
        if e["kind"] == "model": last = e
        elif e["kind"] == "tool": out.append({"name": e["name"], "args": e["args"], "result": e["result"], "tokens_in": last["tokens_in"]})
    end = next(e for e in ev if e["kind"] == "end"); score = next((e for e in ev if e["kind"] == "score"), {})
    return {"calls": out, "last_in": last["tokens_in"], "why": end["why"], "passed": score.get("passed")}
short = lambda t, n=420: t if len(t) <= n else t[:n]
def slim(t, n=420, keep=None): t["calls"] = [{**c, "result": short(c["result"], n), "length": len(c["result"]), "end": c["result"][-60:], "args": {k: short(v, 600) for k, v in c["args"].items()}} for c in (t["calls"][:keep] if keep else t["calls"])]; return t
out = {"path_plain": slim(tries(WORLD, "order-list_3")), "path_list": slim(tries(REC / "test_list_a", "order-list_3")),
       "err": {s: slim(tries(REC / f"practice_{s}", "offer-once_2"), 900, 5) for s in ("terse", "plain", "helpful")},
       "sed": slim(tries(REC / "practice_shell", "card-with-hyphen_1"), 900, 11),
       "journal_whole": {n: slim(tries(WORLD, f"written-twice_{n}"), 300) for n in (1, 2, 3, 4, 5)}}
if (REC / "test_part/results.jsonl").exists(): out["journal_part"] = {n: slim(tries(REC / "test_part", f"written-twice_{n}"), 500) for n in (1, 2, 3, 4, 5) if (REC / f"test_part/written-twice_{n}.jsonl").exists()}
json.dump(out, open(HERE / "examples.json", "w"), indent=1)
# of the plain finch's 230 tries: solved with and without a call to a tool that does not exist
rows = [json.loads(x) for x in open(WORLD / "results.jsonl")]; m = {"with": [0, 0], "without": [0, 0]}
for r in rows:
    k = "with" if any(e["kind"] == "tool" and e["result"].startswith("Error: there is no tool") for e in map(json.loads, open(WORLD / f"{r['task']}_{r['run']}.jsonl"))) else "without"; m[k][0] += r["passed"]; m[k][1] += 1
out["asked for a missing tool"] = m; json.dump(out, open(HERE / "examples.json", "w"), indent=1); print(m)
