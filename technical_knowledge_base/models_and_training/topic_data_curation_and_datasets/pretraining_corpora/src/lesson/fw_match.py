"""Can every FineWeb row of the pool's 200 WARC files be matched to one of our WET pages? FineWeb's id is the
WARC record id of the response; our WET table keeps the same id (WARC-Refers-To). Also: which of the matched
rows are in our WET pages, per WARC. Run with the world's venv: python fw_match.py <world folder>"""
import sys, os, json
import pyarrow.parquet as pq
W = sys.argv[1]
pool = json.load(open(os.path.join(W, "meta/pool_warcs.json")))[:200]   # the pool: the first 200 of the 353
fw = pq.read_table(os.path.join(W, "curated/fineweb_2024-30_000_00000.parquet"), columns=["id", "file_path"])
by = {}
for i, fp in zip(fw.column("id").to_pylist(), fw.column("file_path").to_pylist()):
    by.setdefault(fp.split("/")[-1].replace(".warc.gz", ""), set()).add(i)
rows = matched = 0; miss = {}; warc_checked = warc_found = 0
for p in pool:
    ids = by.get(p["warc"], set())
    wet = set(pq.read_table(os.path.join(W, f"pool/wet/{p['ix']:03d}.parquet"), columns=["record_id"]).column(0).to_pylist())
    rows += len(ids); m = len(ids & wet); matched += m
    if m != len(ids):
        miss[p["ix"]] = len(ids) - m
        f = os.path.join(W, f"pool/warc/{p['ix']:03d}.parquet")   # WARC-side tables (trafilatura text), where built
        if os.path.exists(f):
            have = set(pq.read_table(f, columns=["record_id"]).column(0).to_pylist())
            warc_checked += len(ids - wet); warc_found += len((ids - wet) & have)
per = [len(by.get(p["warc"], ())) for p in pool]
out = {"warcs": len(pool), "rows_per_warc_min": min(per), "rows_per_warc_max": max(per), "warc_tables_built": sum(os.path.exists(os.path.join(W, f"pool/warc/{p['ix']:03d}.parquet")) for p in pool), "fineweb_rows": rows, "matched_to_wet_pages": matched, "unmatched_by_warc": miss, "unmatched_in_built_warc_tables": warc_checked, "of_them_found_there": warc_found}
print(out)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/fw_match.json"), "w"), indent=1)
