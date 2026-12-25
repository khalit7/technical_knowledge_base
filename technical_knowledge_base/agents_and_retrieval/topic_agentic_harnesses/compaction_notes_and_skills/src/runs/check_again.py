"""The control (plan: plan_control.md): from the same saved beginnings above 6,000 tokens a second batch of "nothing done" and of "compaction", other seeds. usage: python3 -B check_again.py    Writes out_again.json"""
import itertools, json, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[2] / "src/world"; R = pathlib.Path.home() / "kb_data/agents/l7/records"; S = pathlib.Path.home() / "kb_data/agents/l7/states/t_base"
load = lambda l: {(r["task"], r["run"]): r for r in map(json.loads, (R / l / "results.jsonl").read_text().splitlines())}
base = load("t_base"); at6 = sorted(k for k in base if (S / f"{k[0]}_{k[1]}_6000").exists()); at4 = sorted(k for k in base if (S / f"{k[0]}_{k[1]}_4000").exists()); assert len(at6) == 130
full = lambda l: {**base, **load(l)}
w = {"nothing 1": {k: r["small"] or r for k, r in base.items()}, "nothing 2": full("t_nothing2"), "compaction 1": full("t_compact"), "compaction 2": full("t_compact2"), "compaction early": full("t_early")}
assert set(load("t_nothing2")) == set(load("t_compact2")) == set(at6)
def pair(a, b, ks):
    """tries solved only in a / only in b, and the chance of so large a gap if a and b were alike: whole tasks change sides, 200,000 draws, two-sided"""
    d = {}
    for k in ks: d[k[0]] = d.get(k[0], 0) + w[a][k]["passed"] - w[b][k]["passed"]
    up = sum(w[a][k]["passed"] and not w[b][k]["passed"] for k in ks); down = sum(w[b][k]["passed"] and not w[a][k]["passed"] for k in ks); v = [x for x in d.values() if x]; g = random.Random(7); n = 200000
    p = sum(abs(sum(x if g.random() < .5 else -x for x in v)) >= abs(sum(v)) for _ in range(n)) / n
    return dict(only_first=up, only_second=down, gap=up - down, tasks_up=sum(x > 0 for x in v), tasks_down=sum(x < 0 for x in v), p_tasks=round(p, 4))
out = dict(beginnings=len(at6), solved_of_230={n: sum(r["passed"] for r in x.values()) for n, x in w.items()}, solved_of_130={n: sum(x[k]["passed"] for k in at6) for n, x in w.items()},
    tokens_in_all={n: sum(r["tokens_in"] for r in x.values()) for n, x in w.items()},
    pairs={f"{a} against {b}": pair(a, b, at4 if "early" in a + b else at6) for a, b in [("nothing 2", "nothing 1"), ("compaction 2", "compaction 1"), ("compaction 1", "nothing 1"), ("compaction 2", "nothing 2"), ("compaction 1", "nothing 2"), ("compaction 2", "nothing 1"), ("compaction 1", "compaction early"), ("compaction 2", "compaction early")]})
json.dump(out, open(HERE / "out_again.json", "w"), indent=1); print(json.dumps(out, indent=1))
