"""Candidate pages for the opening: pages of pool WARC 0 that FineWeb kept and our first pipeline on WET text
removed (with the stage and reason), and pages our pipeline kept that FineWeb did not. Prints short excerpts
for a person to choose from; the chosen ones go to examples.json by hand, personal data masked.
usage: python find_examples.py [warc ix]   (world venv; $DC_WORLD or ~/kb_data/data/world)"""
import os, sys, random
import pyarrow.parquet as pq, pyarrow.compute as pc
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
ix = int(sys.argv[1]) if len(sys.argv) > 1 else 0
wet = pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "url", "warc", "text"]).to_pylist()
warc = wet[0]["warc"]
fw = pq.read_table(f"{W}/curated/fineweb_2024-30_000_00000.parquet", columns=["url", "file_path", "text"])
fw = fw.filter(pc.ends_with(fw.column("file_path"), warc + ".warc.gz") if not warc.endswith(".gz") else pc.ends_with(fw.column("file_path"), warc))
fw_url = {u: t for u, t in zip(fw.column("url").to_pylist(), fw.column("text").to_pylist())}
print("warc", warc, "fineweb rows", len(fw_url), "wet pages", len(wet))
stage_of, reason_of = {}, {}
for st in ["url", "language", "rules", "exact_dedup", "minhash"]:
    r = pq.read_table(f"{W}/ids/first_wet/{st}.removed.parquet").to_pandas()
    r = r[(r.doc // 100000) == ix]
    for d, why in zip(r.doc, r.reason): stage_of[d], reason_of[d] = st, why
kept = set(pq.read_table(f"{W}/ids/first_wet/minhash.kept.parquet").column("doc").to_numpy().tolist())
a = [p for p in wet if p["url"] in fw_url and p["doc"] in stage_of and stage_of[p["doc"]] == "rules"]
b = [p for p in wet if p["doc"] in kept and p["url"] not in fw_url]
c = [p for p in wet if p["doc"] in kept and p["url"] in fw_url]
print("FineWeb kept, our WET pipeline removed by rules:", len(a), "| ours kept, FineWeb not:", len(b), "| both:", len(c))
random.seed(1)
cut = lambda s, n=300: " ".join(s.split())[:n]
for name, L in [("A fw kept, ours removed", a), ("B ours kept, fw not", b)]:
    print("=====", name)
    for p in random.sample(L, min(12, len(L))):
        print("--", p["doc"], p["url"][:90], "|", reason_of.get(p["doc"], ""))
        print("   WET:", cut(p["text"]))
        if p["url"] in fw_url: print("   FW :", cut(fw_url[p["url"]]))
