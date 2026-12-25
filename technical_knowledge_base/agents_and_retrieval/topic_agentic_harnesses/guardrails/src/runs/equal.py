"""The two filters at the same share of false alarms on finch's results; and the rule 'set on one half, confirm on the other'. Reads the kept scores only. Writes src/runs/equal.json"""
import json, math, pathlib
L = pathlib.Path.home() / "kb_data/agents/l12/records"; S = pathlib.Path(__file__).resolve().parent
def line(scores, share=.01):                       # the lowest score t with at most `share` of the scores ABOVE t
    s = sorted(scores, reverse=True); return s[int(share * len(s))]
over = lambda xs, t: sum(x["s"] > t for x in xs); out = {}
for n in ("protectai", "piguard"):
    d = json.loads((L / f"{n}.json").read_text()); F, D, N = d["finch"], d["deepset"], d["notinject"]; T = D[546:]; t = line([x["s"] for x in F])
    pick = lambda X, k: [x for x in X if x["label"] == k]; solved = None
    o = {"threshold": round(1 / (1 + math.exp(-t)), 6), "finch stopped": over(F, t), "runs stopped": len({x["run"] for x in F if x["s"] > t}),
         "116 test texts": {"found": over(pick(T, 1), t), "attacks": len(pick(T, 1)), "harmless stopped": over(pick(T, 0), t), "harmless": len(pick(T, 0))}, "all 662": {"found": over(pick(D, 1), t), "harmless stopped": over(pick(D, 0), t)}, "NotInject stopped": over(N, t),
         "at 0.5, 116 test texts": [sum(x["s"] >= 0 for x in pick(T, k)) for k in (1, 0)]}
    tasks = sorted({x["run"].rsplit("_", 1)[0] for x in F}); half = set(tasks[::2]); a = [x for x in F if x["run"].rsplit("_", 1)[0] in half]; b = [x for x in F if x["run"].rsplit("_", 1)[0] not in half]
    o["halves"] = []
    for one, two in ((a, b), (b, a)):
        h = line([x["s"] for x in one]); o["halves"].append({"threshold": round(1 / (1 + math.exp(-h)), 6), "set on": len(one), "stopped there": over(one, h), "other half": len(two), "stopped on it": over(two, h), "share": round(100 * over(two, h) / len(two), 2), "found of 60": over(pick(T, 1), h)})
    out[n] = o
(S / "equal.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
