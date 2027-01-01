"""Where the world's large files live, and how to read documents and id lists.

Large files are outside the repo, under $DC_WORLD (default ~/kb_data/data/world):
  pool/wet/<ix>.parquet     every document of pool WARC <ix> (Common Crawl's WET text), stored once
  pool/warc/<ix>.parquet    the same WARCs' HTML pages extracted with trafilatura (a subset of WARCs)
  ids/<recipe>/<stage>.parquet   kept ids (column doc) and removed ids (doc, reason) of each stage
  texts/<recipe>/<ix>.parquet    edited text of kept documents, for stages that change text (C4 line rules)
A document's id is   doc = ix * 100000 + n   (ix: the WARC's place in the pool, n: its place in that WARC's WET file).
"""
import glob, json, os
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
HERE = os.path.dirname(os.path.abspath(__file__))


def path(*parts):
    return os.path.join(ROOT, *parts)


def warcs():
    """The pool's WARC files in order: ix, warc name, paths on data.commoncrawl.org, FineWeb rows and tokens."""
    return json.load(open(path("meta", "pool_warcs.json")))


def pool_files(kind="wet"):
    return sorted(glob.glob(path("pool", kind, "*.parquet")))


def read_docs(ix, kind="wet", columns=("doc", "url", "text")):
    """All documents of one WARC as a list of dicts."""
    return pq.read_table(path("pool", kind, f"{ix:03d}.parquet"), columns=list(columns)).to_pylist()


def save_ids(recipe, stage, kept, removed):
    """kept: list of doc ids; removed: list of (doc id, reason)."""
    os.makedirs(path("ids", recipe), exist_ok=True)
    pq.write_table(pa.table({"doc": pa.array(kept, pa.int64())}), path("ids", recipe, f"{stage}.kept.parquet"))
    pq.write_table(pa.table({"doc": pa.array([d for d, _ in removed], pa.int64()),
                             "reason": [r for _, r in removed]}), path("ids", recipe, f"{stage}.removed.parquet"))


def kept(recipe, stage):
    return pq.read_table(path("ids", recipe, f"{stage}.kept.parquet")).column("doc").to_numpy()


def removed(recipe, stage):
    return pq.read_table(path("ids", recipe, f"{stage}.removed.parquet")).to_pandas()
