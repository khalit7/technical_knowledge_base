"""Would choosing between two models per task help? The two models that finch ran with (Qwen3.5-4B, Qwen3-Coder-30B in 4 bits), 46 test tasks, five tries each, from the world's records. No new runs.
usage: python3 -B which.py    writes which.json
A router that knows which model is better at each task: it learns this from some tries and is judged on the others (every way to split the five tries of each model 3 to 2). "Looking at the answers": the better model by all five tries, judged on the same five, which counts luck as skill."""
import itertools, json, pathlib
N = json.load(open(pathlib.Path(__file__).resolve().parents[2].parent / "src/world/numbers.json"))["baselines"]; HERE = pathlib.Path(__file__).resolve().parent
REC = pathlib.Path.home() / "kb_data/agents/world/records"
def score(lab, task, k): return bool([e for e in map(json.loads, open(REC / lab / f"{task}_{k}.jsonl")) if e["kind"] == "score"][0]["passed"])
tasks = sorted({p.name.rsplit("_", 1)[0] for p in (REC / "loop_small").glob("*_1.jsonl")}); assert len(tasks) == 46
P = {m: {t: [score(l, t, k) for k in range(1, 6)] for t in tasks} for m, l in (("small", "loop_small"), ("coder", "loop_coder"))}
tot = {m: sum(map(sum, P[m].values())) for m in P}; assert tot == {"small": 108, "coder": 97}, tot
split = list(itertools.combinations(range(5), 3)); got = {"small": 0, "coder": 0, "knows the task": 0}
for a in split:
    rest = [k for k in range(5) if k not in a]
    for t in tasks:
        s, c = (sum(P[m][t][k] for k in a) for m in ("small", "coder")); g = {m: sum(P[m][t][k] for k in rest) for m in P}
        for m in P: got[m] += g[m]
        got["knows the task"] += g["small"] if s > c else g["coder"] if c > s else sum(g.values()) / 2
of = len(split) * 46 * 2; out = {"solved of 230": tot, "judged on other tries, share": {k: round(v / of, 4) for k, v in got.items()}, "judged on other tries, of 92": {k: round(v / of * 92, 1) for k, v in got.items()}, "judged on other tries, of 230": {k: round(v / of * 230, 1) for k, v in got.items()}, "looking at the answers, of 230": sum(max(sum(P["small"][t]), sum(P["coder"][t])) for t in tasks),
       "tasks where small is better": sum(sum(P["small"][t]) > sum(P["coder"][t]) for t in tasks), "coder is better": sum(sum(P["small"][t]) < sum(P["coder"][t]) for t in tasks), "equal": sum(sum(P["small"][t]) == sum(P["coder"][t]) for t in tasks)}
(HERE / "which.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
