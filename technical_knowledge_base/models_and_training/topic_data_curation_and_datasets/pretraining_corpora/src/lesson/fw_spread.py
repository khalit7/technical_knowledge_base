"""Are FineWeb's rows for the pool's 200 WARC files all in 000_00000.parquet? Reads only the file_path column of
other FineWeb files of CC-MAIN-2024-30 (same revision; small range requests) and counts their rows that come from a
pool WARC, and lists how many files the crawl has.
usage (world venv): python fw_spread.py <world folder> <first file> <last file>"""
import sys, json, os
from huggingface_hub import HfFileSystem
import pyarrow.parquet as pq
W, A, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
REV = "9bb295ddab0e05d785b879661af7260fed5140fc"
pool = {x["file_path"] for x in json.load(open(os.path.join(W, "meta/fw_000_00000_layout.json")))["warcs"][:200]}
fs = HfFileSystem(); base = f"datasets/HuggingFaceFW/fineweb@{REV}/data/CC-MAIN-2024-30"
out = {"revision": REV, "files_in_crawl": len([x for x in fs.ls(base, detail=False) if x.endswith(".parquet")]), "files": []}
print(out, flush=True)
for i in range(A, B + 1):
    f = pq.ParquetFile(fs.open(f"{base}/000_{i:05d}.parquet", block_size=64 << 10)); rows = hit = 0; warcs = set()
    for rg in range(f.metadata.num_row_groups):
        for fp in f.read_row_group(rg, columns=["file_path"]).column(0).to_pylist():
            rows += 1; warcs.add(fp); hit += fp in pool
    out["files"].append({"file": f"000_{i:05d}.parquet", "rows": rows, "warcs": len(warcs), "rows_from_pool_warcs": hit}); print(out["files"][-1], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/fw_spread.json"), "w"), indent=1)
