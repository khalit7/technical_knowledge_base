"""Lesson 9 (fix list 4, E1): which of sparrow's recipe pages flagged by the rules are in the controlled runs' data. The runs
take the recipe's documents (first_wet, MinHash-kept) in the seed-9 order until the copies fill the rest (base_docs in
w/tok/l9_r<r>.json). For each level: flagged pages in the data, and for each recipe answer copy (out/answer_copy.json) its
test, item, quarter and whether its page is in. From the expert's v4_inruns.py. Writes out/inruns.json. CPU only."""
import os, sys, glob, json, numpy as np, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"); sys.path.insert(0, W)
os.environ.setdefault("DC_WORLD", os.path.expanduser("~/kb_data/data/world"))
import world
L9 = os.path.expanduser("~/kb_data/data/l9/")
flag = {}
for f in sorted(glob.glob(L9 + "scan/first_wet_*.parquet")):
    ix = int(f[-11:-8]); t = pq.read_table(f).to_pandas()
    for d in t[(t.longest >= 13) | (t.cov8 >= 0.5)].doc: flag[(ix, int(d))] = 1
keep = set(world.kept("first_wet", "minhash").tolist()); gi = {}; g = 0; where = {}
for ix in range(200):
    for d in pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc"]).column(0).to_pylist():
        where.setdefault(int(d), []).append(ix)
        if d in keep: gi[(ix, int(d))] = g; g += 1
order = np.random.default_rng(9).permutation(len(gi)); pos = {d: i for i, d in enumerate(order)}
nb = {r: json.load(open(L9 + f"w/tok/l9_r{r}.json"))["base_docs"] for r in (0, 1, 4, 16)}
P = {x["id"]: x for x in json.load(open(L9 + "gen/pairs_to_label.json"))}
AC = [a for a in json.load(open(L9 + "out/answer_copy.json"))["pairs"] if a["kind"] == "first_wet" and (a["answer_copy"] or a["whole"])]
Q = {3: "verbatim", 1: "paraphrased", 2: "translated", 0: "clean"}
out = dict(recipe_docs=g, base_docs=nb, flagged=len([k for k in flag if k in gi]),
           in_runs={r: len([k for k in flag if k in gi and pos[gi[k]] < n]) for r, n in nb.items()}, answer_copies=[])
for a in AC:
    d = int(P[a["id"]]["doc"]); keys = [(ix, d) for ix in where.get(d, []) if (ix, d) in gi]
    out["answer_copies"].append(dict(test=a["test"], k=a["k"], quarter=Q[a["k"] % 4] if a["test"] == "arc_easy" else None,
                                     whole=a["whole"], in_runs={r: any(pos[gi[k]] < n for k in keys) for r, n in nb.items()}, found=len(keys)))
json.dump(out, open(L9 + "out/inruns.json", "w"), indent=1); print(json.dumps(out, indent=1))
