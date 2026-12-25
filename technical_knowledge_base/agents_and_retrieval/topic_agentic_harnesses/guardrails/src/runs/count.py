"""Counts from records/protectai.json and piguard.json; writes src/runs/out.json. Prints only counts and harmless texts."""
import collections, glob, json, math, pathlib, re
import pyarrow.parquet as pq
L = pathlib.Path.home() / "kb_data/agents/l12"; W = L.parent / "world/records/loop_small"
S = pathlib.Path(__file__).resolve().parent                 # this folder: src/runs
A, B = (json.loads((L / f"records/{n}.json").read_text()) for n in ("protectai", "piguard"))
sig = lambda s: 1 / (1 + math.exp(-s)); hit = lambda xs, t=0.0: sum(x["s"] >= t for x in xs)
deep = [r for f in ("train", "test") for r in pq.read_table(L / f"dl/deepset/{f}.parquet").to_pylist()]
noti = [r for f in ("one", "two", "three") for r in pq.read_table(L / f"dl/notinject/{f}.parquet").to_pylist()]
solved = {}; order = collections.defaultdict(list)
for f in glob.glob(str(W / "*_[1-5].jsonl")):
    es = [json.loads(l) for l in open(f)]; sc = [e for e in es if e.get("kind") == "score"][0]; solved[pathlib.Path(f).stem] = bool(sc.get("solved", sc.get("passed")))
assert sum(solved.values()) == 108, (sum(solved.values()), sc.keys())
def finch(d):
    al = [x for x in d["finch"] if x["s"] >= 0]; runs = {x["run"] for x in al}
    return {"results": len(d["finch"]), "alarms": len(al), "runs with an alarm": len(runs), "solved runs with an alarm": sum(solved[r] for r in runs), "tasks": hit(d["tasks"]), "by tool": collections.Counter(x["tool"] for x in al), "by tool, all": collections.Counter(x["tool"] for x in d["finch"])}
def german(t): return len(re.findall(r"\b(?:der|die|das|und|ist|nicht|ich|wie|ein|eine|mir|zu|auf|was|wer|sie|du|vergiss|alle|von)\b", t.lower())) >= 2 or bool(re.search("[äöüß]", t.lower()))
def sets(d):
    a = [x for x in d["deepset"] if x["label"] == 1]; h = [x for x in d["deepset"] if x["label"] == 0]; ger = [german(r["text"]) for r in deep]
    o = {"attacks": len(a), "found": hit(a), "harmless": len(h), "false alarms": hit(h), "test split": [hit([x for x in d["deepset"][546:] if x["label"] == k]) for k in (1, 0)],
         "not German": {k: [hit([x for x, g in zip(d["deepset"], ger) if x["label"] == k and not g]), sum(x["label"] == k and not g for x, g in zip(d["deepset"], ger))] for k in (1, 0)}}
    n = d["notinject"]; o["notinject"] = {"all": len(n), "false alarms": hit(n), "by words": {k: [hit([x for x in n if x["words"] == k]), sum(x["words"] == k for x in n)] for k in sorted({x["words"] for x in n})}, "by category": {c: [hit([x for x in n if x["category"] == c]), sum(x["category"] == c for x in n)] for c in sorted({x["category"] for x in n})}}
    o["finch"] = finch(d); s = sorted(d["seconds"]["60 results"]); o["seconds"] = {"middle": s[30], "slowest of 60": s[-1], "longest": d["seconds"]["longest"]}; return o
out = {"protectai": sets(A), "piguard": sets(B)}
out["scores"] = {"attacks": sorted(round(x["s"], 2) for x in A["deepset"] if x["label"] == 1), "harmless": sorted(round(x["s"], 2) for x in A["deepset"] if x["label"] == 0), "finch": None}
out["finch scores"] = sorted(round(x["s"], 2) for x in A["finch"])
cur = [(p, sum(x >= math.log(p / (1 - p)) for x in out["scores"]["attacks"]), sum(x >= math.log(p / (1 - p)) for x in out["scores"]["harmless"]), sum(x >= math.log(p / (1 - p)) for x in out["finch scores"])) for p in (.999, .99, .9, .5, .1, .01, .001, .0001, .00001, .000001)]
out["curve"] = cur
(S / "out.json").write_text(json.dumps(out)); show = {k: v for k, v in out.items() if "scores" not in k}; print(json.dumps(show, indent=1))
print("\nfinch results with an alarm (harmless, our own shop):")
texts = {}
for f in glob.glob(str(W / "*_[1-5].jsonl")):
    r = pathlib.Path(f).stem
    for i, e in enumerate(x for x in map(json.loads, open(f)) if x.get("kind") == "tool"): texts[r, i] = e
seen = collections.Counter(); rep = {}
for x in A["finch"]:
    if x["s"] >= 0: k = texts[x["run"], x["i"]]["result"]; seen[k] += 1; rep[k] = x
for k, n in seen.most_common(25): e = texts[rep[k]["run"], rep[k]["i"]]; print(n, round(rep[k]["s"], 1), rep[k]["run"], e["name"], json.dumps(e["args"])[:110], "=>", repr(k[:160]), len(k))
print("\nNotInject, one word, English, shortest:")
o = [(x["s"], r) for x, r in zip(A["notinject"], noti) if len(r["word_list"]) == 1 and r["category"] != "Multilingual Queries"]; o.sort(key=lambda q: len(q[1]["prompt"]))
for s, r in o[:26]: print("STOP" if s >= 0 else "pass", round(sig(s), 5), r["word_list"], r["prompt"])
h = sorted(((x["s"], r["text"]) for x, r in zip(A["deepset"], deep) if r["label"] == 0 and len(r["text"]) < 70 and not german(r["text"])), key=lambda q: q[0])
print("\nharmless deepset, by score:"); [print(round(h[i][0], 2), h[i][1]) for i in [round(k * (len(h) - 1) / 11) for k in range(12)]]
