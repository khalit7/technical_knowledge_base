"""Lesson 1: the pages found in a WARC file but missing from its WET file (doc = ix*100000 + 50000 + k), in the WARC
tables the world has built so far (pool/warc/*.parquet; the extraction runs are still adding files): how many, the
largest k, and how many have no extracted text either. Writes lesson/out/l1_missing.json. usage (world venv)."""
import os, glob, json
import pyarrow.parquet as pq
W = os.path.expanduser(os.environ["DC_WORLD"]); HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(f"{W}/pool/warc/*.parquet")); n = mx = empty = w0 = w0_empty = 0
for f in files:
    for r in pq.read_table(f, columns=["doc", "text"]).to_pylist():
        k = r["doc"] % 100000
        if k >= 50000:
            n += 1; mx = max(mx, k - 50000); empty += not r["text"]
            if r["doc"] < 100000: w0 += 1; w0_empty += not r["text"]
out = {"warc_tables": len(files), "pages_missing_from_wet": n, "largest_k": mx, "of_them_with_no_extracted_text": empty,
       "warc0_missing_from_wet": w0, "warc0_with_no_extracted_text": w0_empty}
print(out); json.dump(out, open(os.path.join(HERE, "out/l1_missing.json"), "w"), indent=1)
