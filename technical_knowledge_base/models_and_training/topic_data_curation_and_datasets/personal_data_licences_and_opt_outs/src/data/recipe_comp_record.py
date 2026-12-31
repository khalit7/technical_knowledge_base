"""For the record, after the bare-CR fix (2026-12-31): the compliant recipe's kept ids and size from the corrected flags,
beside the recipe the two runs used (work/recipe_comp.json, built from the flags before the fix). Writes no token file.
usage: venv/bin/python recipe_comp_record.py -> work/l10_comp_ids_corrected.parquet, work/recipe_comp_corrected.json"""
import os, json
import pyarrow as pa, pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data/l10")
d = pq.read_table(f"{H}/work/robots_docs.parquet", columns=["doc", "tokens", "out", "cls"]).to_pandas()
v1 = pq.read_table(f"{H}/work/robots_docs_v1.parquet", columns=["doc", "out"]).to_pandas()
assert (d.doc.values == v1.doc.values).all()
keep = d[~d.out]; pq.write_table(pa.table({"doc": keep.doc.values}), f"{H}/work/l10_comp_ids_corrected.parquet")
run = json.load(open(f"{H}/work/recipe_comp.json"))
diff = d[d.out != v1.out]
summ = dict(docs=len(keep), tokens=int(keep.tokens.sum()), runs_recipe_docs=run["docs"], runs_recipe_tokens=run["tokens"],
            pages_runs_held_extra=int(((~v1.out) & d.out).sum()), tokens_runs_held_extra=int(d.tokens[(~v1.out) & d.out].sum()),
            pages_runs_lacked=int((v1.out & ~d.out).sum()))
json.dump(summ, open(f"{H}/work/recipe_comp_corrected.json", "w"), indent=1); print(summ)
