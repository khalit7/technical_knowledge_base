"""Prints records for reading. usage: python3 -B show.py <label> [<task>_<run>] [characters per part]     Without a record: one line per task."""
import collections, json, pathlib, sys
F = pathlib.Path.home() / "kb_data/agents/world/records" / sys.argv[1]
if len(sys.argv) < 3:
    c = collections.defaultdict(list)
    for x in open(F / "results.jsonl"): x = json.loads(x); c[x["task"]].append(x)
    for t, v in sorted(c.items(), key=lambda z: -sum(x["passed"] for x in z[1])): print(f"{sum(x['passed'] for x in v)}/{len(v)} {t:22}", " ".join(f"{x['calls']}{'' if x['why'] == 'finished' else ' ' + x['why']}" for x in v))
    a = [x for v in c.values() for x in v]; print(sum(x["passed"] for x in a), "of", len(a))
else:
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    for x in open(F / f"{sys.argv[2]}.jsonl"):
        e = json.loads(x); k = e["kind"]
        if k == "start": print("TASK", e["messages"][-1]["content"][:n])
        if k == "model": print(f"\nMODEL {e['tokens_in']} in ({e['tokens_cached']} cached) {e['tokens_out']} out {e['finish']}\n{e['text'][:2 * n]}")
        if k == "tool": print(f"RESULT {e['name']}: {e['result'][:n]}" + (f" ... {e['result'][-n // 2:]}" if len(e["result"]) > 1.5 * n else ""))
        if k == "check": print("CHECK", e["result"][-n:])
        if k == "end": print("\nEND", e["why"])
        if k == "score": print("SCORE", e["passed"], "hidden", e["hidden"], "old", e["old"]); [print(d[:4 * n]) for d in e["changed"].values()]
