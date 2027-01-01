"""The reference sets for bits per byte, cleaned of any overlap with the pool.
A reference document is dropped when its URL is a pool URL, or when its normalised text has the same hash as a
pool document (WET or trafilatura text, before or after the rules). Then documents are taken in a seeded random
order until 3.5 MB of UTF-8 text. Writes refs/<name>.parquet and meta/refs_overlap.json."""
import json, random, sys
import pandas as pd, pyarrow.parquet as pq
import world
from pipeline.exact_dedup import text_hash

CAP = 3_500_000
urls, hashes = set(), set()
for f in world.pool_files("wet"):
    t = pq.read_table(f, columns=["url", "text"]).to_pandas(); urls.update(t.url); hashes.update(map(text_hash, t.text))
for kind in ["warc"]:
    for f in world.pool_files(kind):
        t = pq.read_table(f, columns=["url", "text"]).to_pandas(); urls.update(t.url); hashes.update(map(text_hash, t.text))
import glob
for f in glob.glob(world.path("texts", "*", "*.parquet")):
    hashes.update(map(text_hash, pq.read_table(f, columns=["text"]).column(0).to_pylist()))
norm = lambda u: u.split("://", 1)[-1].removeprefix("www.").rstrip("/")
nurls = {norm(u) for u in urls}
report = {}
for name, src in [("c4_domains", "c4_domains"), ("wikipedia", "wikipedia"), ("fineweb_edu", "fineweb_edu_2024_10")]:
    d = pd.read_parquet(world.path("refs", "raw", src + ".parquet"))
    d = d[d.text.str.strip().str.len() > 0]
    by_url = d.url.map(lambda u: norm(u) in nurls); by_hash = d.text.map(lambda t: text_hash(t) in hashes)
    clean = d[~(by_url | by_hash)]
    idx = list(range(len(clean))); random.Random(0).shuffle(idx)
    take, n = [], 0
    for i in idx:
        if n >= CAP: break
        take.append(i); n += len(clean.text.iloc[i].encode())
    out = clean.iloc[sorted(take)][["url", "text"]]
    out.to_parquet(world.path("refs", name + ".parquet"))
    report[name] = dict(rows_raw=len(d), url_overlap=int(by_url.sum()), text_overlap=int(by_hash.sum()), kept_docs=len(out), bytes=n)
    print(name, report[name], flush=True)
json.dump(report, open(world.path("meta", "refs_overlap.json"), "w"), indent=1)
