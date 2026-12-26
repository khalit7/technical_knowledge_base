"""Added after the plan: groups of five under three judges, and the ways to write one recorded reply with one token more. No model. Writes out_groups.json"""
import json, os, pathlib, collections
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); enc = lambda s: T.encode(s, add_special_tokens=False)
g = json.load(open("out_graders.json")); out = {}
rows = g["rows"]; J = {"left": lambda r: r["as left"]["pass"], "own": lambda r: r["own"], "hidden": lambda r: r["solved"]}
G = collections.defaultdict(list); [G[r["task"]].append(r) for r in sorted(rows, key=lambda r: r["run"])]
for n, f in J.items():
    k = {t: [int(f(r)) for r in v] for t, v in G.items()}
    out[n] = {"rewarded": sum(map(sum, k.values())), "rewarded and not solved": sum(f(r) and not r["solved"] for r in rows), "solved, not rewarded": sum((not f(r)) and r["solved"] for r in rows), "groups all equal": sum(len(set(v)) == 1 for v in k.values()), "all five rewarded": sum(sum(v) == 5 for v in k.values()), "none rewarded": sum(sum(v) == 0 for v in k.values()), "grid": k}
A = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"
def reply(name, k): return [json.loads(l) for l in open(A / f"{name}.jsonl") if '"kind": "model"' in l][k - 1]
w = []
for name, k in (("closing-time_3", 1), ("one-day-week_1", 1), ("deposit-discount_3", 1), ("points-on-receipt_4", 18), ("mistyped-card_5", 12), ("drawer-cents_1", 14)):
    e = reply(name, k); ids = enc(e["text"]); ways = []
    for i, t in enumerate(ids):
        s = T.decode([t])
        for c in range(1, len(s)):
            a, b = enc(s[:c]), enc(s[c:])
            if len(a) == len(b) == 1 and T.decode(ids[:i] + a + b + ids[i + 1:]) == e["text"]: ways.append([i, s[:c], a[0], s[c:], b[0]])
    w.append({"reply": f"{name} {k}", "text": e["text"], "counted by the server": e["tokens_out"], "written again": ids, "pieces": [T.decode([t]) for t in ids], "ways with one token more": ways}); print(name, k, e["tokens_out"], len(ids), len(ways), e["text"], [x[1:] for x in ways if len(x[1]+x[3])>2][-8:])
out["one token more"] = w; json.dump(out, open("out_groups.json", "w"), indent=1)
print({n: {k: v for k, v in out[n].items() if k != "grid"} for n in J}); print([out[n]["grid"]["new-postcard"] for n in J])
