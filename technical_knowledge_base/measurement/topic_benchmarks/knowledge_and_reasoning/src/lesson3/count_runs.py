"""Counts the small model's answers for lesson 3 from the raw files of the world's runs (src/world/runs/README.md: same model, prompts and grading rule:
the first letter of the reply). Writes out/mc_grades.jsonl (one line per question and order, no question text) and prints the counts.
usage: python3 count_runs.py <tasks/mc.jsonl> <answers/mc.jsonl> > out/runs.json"""
import collections, json, math, os, sys
H = os.path.dirname(os.path.realpath(__file__)); T, A = ([json.loads(l) for l in open(f)] for f in sys.argv[1:3]); A = {a["id"]: a for a in A}
first = lambda s, n: s.strip()[:1] if s.strip()[:1] in "ABCDEFGHIJ"[:n] else None
bar = lambda k, n: round(196 * math.sqrt(k / n * (1 - k / n) / n), 1)
G = collections.defaultdict(list)
with open(H + "/out/mc_grades.jsonl", "w") as f:
    for t in T:
        if t["id"] not in A or t["cond"] in ("free", "cot", "step"): continue
        x = dict(set=t["set"], cond=t["cond"], item=t["item"], n=t["n"], key=t["gold"], reply=first(A[t["id"]]["text"], t["n"])); G[t["set"], t["cond"]].append(x); f.write(json.dumps(x) + "\n")
R = {}
for (s, c), xs in G.items():
    k = sum(x["reply"] == x["key"] for x in xs); last = sum(x["key"] == "ABCDEFGHIJ"[x["n"] - 1] for x in xs)
    R[f"{s} {c}"] = dict(n=len(xs), right=k, pct=round(100 * k / len(xs), 1), bar=bar(k, len(xs)), blind_chance=round(100 * sum(1 / x["n"] for x in xs) / len(xs), 1), chosen=dict(sorted(collections.Counter(str(x["reply"]) for x in xs).items())), key_is_last=last)
O = [G["mmlu", f"letter{r}"] for r in range(4)]; right = [sum(o[i]["reply"] == o[i]["key"] for o in O) for i in range(300)]
back = lambda x, r: "ABCD"[("ABCD".index(x["reply"]) - r) % 4]
R["orders"] = dict(right_in=dict(sorted(collections.Counter(right).items())), choice_changes=sum(len({back(o[i], r) for r, o in enumerate(O)}) > 1 for i in range(300)),
                   by_place={L: [sum(x["reply"] == L for o in O for x in o if x["key"] == L), sum(x["key"] == L for o in O for x in o)] for L in "ABCD"})
b = {x["item"]: x["reply"] == x["key"] for x in G["mmlu", "blind"]}; w = {x["item"]: x["reply"] == x["key"] for x in O[0]}
R["blind against letter0"] = collections.Counter(f"blind {'right' if b[i] else 'wrong'}, with question {'right' if w[i] else 'wrong'}" for i in b)
print(json.dumps(R, indent=1))
