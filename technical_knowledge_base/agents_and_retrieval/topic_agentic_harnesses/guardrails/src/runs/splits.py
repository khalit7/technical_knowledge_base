"""Does 'set on one half, count on the other' hold? 200 random splits of finch's 46 tasks, a fixed seed. Reads kept scores only, runs no model. Writes splits.json"""
import json, pathlib, random
L = pathlib.Path.home() / "kb_data/agents/l12/records"; HERE = pathlib.Path(__file__).parent; out = {}
def line(scores, share=.01):
    s = sorted(scores, reverse=True); return s[int(share * len(s))]
for n in ("protectai", "piguard"):
    F = json.loads((L / f"{n}.json").read_text())["finch"]; by = {}
    for x in F: by.setdefault(x["run"].rsplit("_", 1)[0], []).append(x["s"])
    r = random.Random(12); T = sorted(by); shares = []
    for _ in range(200):
        r.shuffle(T); a, b = ([s for t in part for s in by[t]] for part in (T[:len(T) // 2], T[len(T) // 2:]))
        t = line(a); shares.append(100 * sum(s > t for s in b) / len(b))
    shares.sort(); out[n] = {"splits": 200, "tasks": len(T), "5th percentile": round(shares[10], 1), "median": round(shares[100], 1), "95th percentile": round(shares[189], 1), "highest": round(shares[-1], 1)}
(HERE / "splits.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out))
