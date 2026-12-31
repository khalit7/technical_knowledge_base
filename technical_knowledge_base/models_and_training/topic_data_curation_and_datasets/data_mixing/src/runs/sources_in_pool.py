"""Lesson 11: 'sources' inside sparrow's FineWeb rows, by web domain of the page's URL: tokens and pages per group,
and the share of tokens each group has (its natural share). Output: ~/kb_data/data/l11/work/sources.json
usage: python sources_in_pool.py  (world venv; reads the world's curated FineWeb parquet and tok/fineweb.idx)"""
import json, os, re, sys
from collections import Counter
from urllib.parse import urlsplit
import numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world")))
import world
W = os.path.expanduser("~/kb_data/data/world")
starts = np.fromfile(f"{W}/tok/fineweb.idx", dtype=np.int64); lens = np.diff(starts)
warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
f = pq.ParquetFile(f"{W}/curated/fineweb_2024-30_000_00000.parquet")
hosts = []
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg, columns=["url", "file_path"]).to_pandas()
    for u, fp in zip(t.url, t.file_path):
        if fp.rsplit("/", 1)[-1] in warcs: hosts.append((urlsplit(u).hostname or "").lower())
assert len(hosts) == len(lens), (len(hosts), len(lens))
PAPER_HOSTS = {"arxiv.org", "ncbi.nlm.nih.gov", "pubmed.ncbi.nlm.nih.gov", "europepmc.org", "link.springer.com", "mdpi.com",
               "nature.com", "sciencedirect.com", "frontiersin.org", "journals.plos.org", "onlinelibrary.wiley.com", "tandfonline.com",
               "academic.oup.com", "researchgate.net", "jstor.org", "ieeexplore.ieee.org", "pubs.acs.org", "cambridge.org"}
GROUPS = {
  "wikipedia": lambda h: h.endswith("wikipedia.org"),
  "code_qa": lambda h: h in ("stackoverflow.com", "github.com", "gist.github.com") or h.endswith(".stackexchange.com") or h.endswith("github.io"),
  # papers: preprint servers, paper indexes and the large publishers' article sites (widened 2026-12-30 after the expert read)
  "papers": lambda h: re.sub(r"^www\.", "", h) in PAPER_HOSTS or h.endswith("biorxiv.org") or h.endswith("semanticscholar.org"),
  "books_lit": lambda h: h.endswith("gutenberg.org") or h.endswith("archive.org"),
}
tok = Counter(); pages = Counter(); total = int(lens.sum())
for h, n in zip(hosts, lens):
    g = next((k for k, fn in GROUPS.items() if fn(h)), "other web")
    tok[g] += int(n); pages[g] += 1
top = Counter()
for h, n in zip(hosts, lens): top[re.sub(r"^www\.", "", h)] += int(n)
out = {"total_tokens": total, "total_pages": len(lens), "groups": {g: {"tokens": tok[g], "pages": pages[g], "share": tok[g] / total} for g in tok},
       "top_hosts": top.most_common(25)}
json.dump(out, open(os.path.expanduser("~/kb_data/data/l11/work/sources.json"), "w"), indent=1)
print(json.dumps(out["groups"], indent=1)); print(out["top_hosts"][:25])
ph = Counter()
for h, n in zip(hosts, lens):
    if GROUPS["papers"](h): ph[re.sub(r"^www\\.", "", h)] += int(n)
print("paper hosts", ph.most_common())
