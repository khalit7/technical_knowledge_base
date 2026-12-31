"""The compliant recipe l10_comp: the world's tok/first_wet (the first pipeline without quality, on WET text) minus every
document whose site's July 2024 robots.txt disallowed its URL to one of Fan et al.'s 14 names (work/robots_docs.parquet,
column out), in the same order. Writes $L10/w/tok/l10_comp.bin/.idx and work/recipe_comp.json. The document order of
tok/first_wet.idx is the order of work/first_wet_docs.parquet (asserted by hosts.py), so the join is row by row.
usage: world venv python recipe_comp.py"""
import os, json
import numpy as np, pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data/l10"); SRC = os.path.expanduser("~/kb_data/data/world/tok/first_wet"); DST = f"{H}/w/tok/l10_comp"
docs = pq.read_table(f"{H}/work/first_wet_docs.parquet", columns=["doc", "tokens"]).to_pandas()
lab = pq.read_table(f"{H}/work/robots_docs.parquet", columns=["doc", "out"]).to_pandas()
assert (docs.doc.values == lab.doc.values).all(), "order differs"
starts = np.fromfile(SRC + ".idx", dtype=np.int64); data = np.memmap(SRC + ".bin", dtype=np.uint16, mode="r")
assert len(starts) - 1 == len(docs) and (np.diff(starts) == docs.tokens.values).all()
keep = ~lab.out.values
idx = [0]
with open(DST + ".bin.part", "wb") as f:
    for i in np.nonzero(keep)[0]:
        piece = np.asarray(data[starts[i]:starts[i + 1]]); piece.tofile(f); idx.append(idx[-1] + len(piece))
np.array(idx, np.int64).tofile(DST + ".idx"); os.replace(DST + ".bin.part", DST + ".bin")
info = dict(recipe="l10_comp", docs=int(keep.sum()), tokens=int(idx[-1]), removed_docs=int((~keep).sum()),
            removed_tokens=int(docs.tokens.values[~keep].sum()), source_tokens=int(starts[-1]), epochs_at_160M=round(159973376 / idx[-1], 3))
json.dump(info, open(f"{H}/work/recipe_comp.json", "w"), indent=1); print(info)
