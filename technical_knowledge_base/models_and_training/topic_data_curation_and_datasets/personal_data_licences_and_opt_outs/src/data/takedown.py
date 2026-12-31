"""A takedown as a join: the domains in the Torstar notice that FineWeb acted on in v1.3.0 (huggingface-legal/takedown-notices,
2025/2025-01-22-Torstar.md, fetched 2026-12-28 to refs/torstar.md), counted in the pool (WET pages of the 200 WARCs),
in first_wet (the first pipeline without quality, on WET text) and in FineWeb v1.4.0's rows for the same 200 WARCs.
A page matches when its host is a listed domain or ends with "." + a listed domain.
usage: world venv python takedown.py -> work/takedown.json"""
import os, re, sys, json, time
import pyarrow.parquet as pq
from urllib.parse import urlsplit
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
H = os.path.expanduser("~/kb_data/data/l10")
# every list item of the notice's Schedule "A" (361 domains; the first version matched only .com/.ca/.org/.net and missed 8)
doms = sorted(set(l.strip()[2:].strip().lower() for l in open(f"{H}/refs/torstar.md").read().split('## Schedule "A"')[1].splitlines() if l.strip().startswith("- ")))
doms = [d for d in doms if d not in ("huggingface.co", "github.com")]
D = set(doms)
def hit(u):
    h = (urlsplit(u).hostname or "").lower().rstrip(".")
    parts = h.split(".")
    return any(".".join(parts[i:]) in D for i in range(len(parts) - 1))
t0 = time.time()
pool, pool_hits = 0, []
for ix in range(200):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url"])
    for d, u in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        pool += 1
        if hit(u): pool_hits.append((d, u))
fw_docs = pq.read_table(f"{H}/work/first_wet_docs.parquet", columns=["doc", "url"]).to_pylist()
fw_hits = [r for r in fw_docs if hit(r["url"])]
warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet")); n_fw, fwr_hits = 0, []
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg, columns=["url", "file_path"]).to_pandas()
    for u, fp in zip(t.url, t.file_path):
        if fp.rsplit("/", 1)[-1] in warcs:
            n_fw += 1
            if hit(u): fwr_hits.append(u)
out = dict(domains=len(doms), pool_pages=pool, pool_hits=len(pool_hits), first_wet_pages=len(fw_docs), first_wet_hits=len(fw_hits),
           fineweb_rows=n_fw, fineweb_hits=len(fwr_hits), seconds=round(time.time() - t0, 1),
           pool_hit_hosts=sorted(set(urlsplit(u).hostname for _, u in pool_hits))[:50], first_wet_hit_docs=[r["doc"] for r in fw_hits])
json.dump(out, open(f"{H}/work/takedown.json", "w"), indent=1); print({k: v for k, v in out.items() if k not in ("pool_hit_hosts", "first_wet_hit_docs")}); print(out["pool_hit_hosts"][:20])
