"""Lesson 5's memorization experiment: two training sets of the same size, read once each, that differ only in copies.
From the WET recipe's token file (first_wet: stages 1 and 3 to 6 on WET text, so no exact or near copies left), pick 500
pages of 150 to 500 tokens (seed 5) in five groups of 100: never read (G0), and read 1, 10, 30 and 100 times (G1, G10,
G30, G100).
  l5_dedup : every page once: G1, G10, G30 and G100 once each, plus random other pages (filler) up to 160M tokens
  l5_copies: G1 once, G10 10 times, G30 30 times, G100 100 times (each copy a separate document), plus the first part of
             the same filler, up to the same size
G0 is in neither. Both are a little over the 159,973,377 tokens a run reads, so each run reads about one pass; how many
times each page was really read is recomputed from tokens.stream()'s order for seeds 0 and 1 and saved.
Writes $DC_WORLD/tok/l5_{dedup,copies}.{bin,idx} and lesson/out/l5_memo_build.json; canaries in $DC_WORLD/canaries.npz.
usage (world venv): DC_WORLD=~/kb_data/data/l5/w nice -n 15 python l5_memo_build.py"""
import os, sys, json
import numpy as np, pyarrow.parquet as pq
WSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"); sys.path.insert(0, WSRC)
import world
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.expanduser("~/kb_data/data/world/tok/first_wet")
N_READ = 4882 * 32 * 1024 + 1                 # what train.py asks tokens.stream() for
data = np.memmap(SRC + ".bin", dtype=np.uint16, mode="r"); starts = np.fromfile(SRC + ".idx", dtype=np.int64)
lens = np.diff(starts); n_docs = len(lens)
# doc ids of first_wet's documents, in the token file's order (recipes.py: WARC order, then text-file order)
import pandas as pd
kept = set(pd.read_parquet(os.path.expanduser("~/kb_data/data/world/ids/first_wet/minhash.kept.parquet")).doc.tolist())
ids = []
for ix in range(200):
    t = pq.read_table(os.path.expanduser(f"~/kb_data/data/world/texts/first_wet/{ix:03d}.parquet"), columns=["doc"]).column(0).to_pylist()
    ids += [d for d in t if d in kept]
assert len(ids) == n_docs, (len(ids), n_docs)
rng = np.random.default_rng(5)
cand = np.flatnonzero((lens >= 150) & (lens <= 500))
can = rng.choice(cand, 500, replace=False)
groups = {"G0": can[:100], "G1": can[100:200], "G10": can[200:300], "G30": can[300:400], "G100": can[400:]}
reps = {"G1": 1, "G10": 10, "G30": 30, "G100": 100}
filler = np.setdiff1d(rng.permutation(n_docs), can, assume_unique=True)
filler = filler[rng.permutation(len(filler))]


def build(name, copies):
    doc_list = [d for g, r in reps.items() for d in groups[g] for _ in range(copies[g])]
    have = int(lens[doc_list].sum()); k = 0
    while have < N_READ + 20000:                 # a little over one pass, so the run reads about one pass
        have += int(lens[filler[k]]); k += 1
    doc_list += filler[:k].tolist()
    out = world.path("tok", name)
    with open(out + ".bin.part", "wb") as f:
        for d in doc_list: np.asarray(data[starts[d]:starts[d + 1]]).tofile(f)
    st = np.concatenate([[0], np.cumsum(lens[doc_list])]).astype(np.int64); st.tofile(out + ".idx")
    os.replace(out + ".bin.part", out + ".bin")
    assert os.path.getsize(out + ".bin") // 2 == st[-1]
    # replay tokens.stream(): which documents does a run with this data seed read, and how far?
    reads = {}
    for seed in (0, 1):
        r = np.random.default_rng(seed); seen = np.zeros(len(doc_list), np.int64); got = 0
        while got < N_READ:
            for i in r.permutation(len(doc_list)):
                got += lens[doc_list[i]]; seen[i] += 1
                if got >= N_READ: break
        src = np.asarray(doc_list)
        reads[seed] = {g: [int(seen[src == d].sum()) for d in groups[g]] for g in groups}
    return {"tokens": int(st[-1]), "docs": len(doc_list), "filler_docs": k, "filler_tokens": int(lens[filler[:k]].sum()),
            "epochs": round(N_READ / st[-1], 4),
            "reads": {s: {g: {"min": min(v), "max": max(v), "mean": float(np.mean(v))} for g, v in rr.items()} for s, rr in reads.items()},
            "_reads": reads}


res = {"n_read": N_READ, "source": "first_wet", "source_docs": n_docs, "source_tokens": int(starts[-1]),
       "groups": {g: {"pages": len(v), "tokens": int(lens[v].sum()), "mean_tokens": float(lens[v].mean())} for g, v in groups.items()}}
res["l5_dedup"] = build("l5_dedup", {"G1": 1, "G10": 1, "G30": 1, "G100": 1})
res["l5_copies"] = build("l5_copies", reps)
reads = {k: res[k].pop("_reads") for k in ("l5_dedup", "l5_copies")}
np.savez(world.path("canaries.npz"), **{g: v for g, v in groups.items()}, **{g + "_doc": np.asarray([ids[i] for i in v]) for g, v in groups.items()})
json.dump(reads, open(world.path("reads.json"), "w"))
json.dump(res, open(os.path.join(HERE, "out/l5_memo_build.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
