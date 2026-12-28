"""Lesson 5: the exact-dedup stage of the WET recipe in detail.
(1) Of the pages the stage removed, how many were already copies in Common Crawl's raw WET text (same normalised text as
an earlier page of the stage's input) and how many became copies only after lesson 4's rule filters edited lines out.
(2) How many removed pages are byte for byte the same as the page kept for them, and how many differ only in case or spacing.
(3) The pages of the lesson's walk-through (doc ids given in L5_WALK), with their normalised start and hash.
Reads one WARC at a time (the raw WET text of the whole pool does not fit in memory).
Writes lesson/out/l5_stage_detail.json. usage (world venv): [L5_WALK=id,id,...] nice -n 15 python l5_stage_detail.py"""
import os, sys, json, hashlib, collections
import pandas as pd
WSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"); sys.path.insert(0, WSRC)
from pipeline.exact_dedup import text_hash
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.expanduser("~/kb_data/data/world")
WALK = [int(x) for x in os.environ.get("L5_WALK", "").split(",") if x]
rows, walk = [], {}
for ix in range(200):
    t = pd.read_parquet(f"{W}/texts/first_wet/{ix:03d}.parquet")
    r = pd.read_parquet(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "url", "text"]).set_index("doc")
    for d, x in zip(t.doc, t.text):
        raw = r.text[d]
        rows.append((int(d), text_hash(x), text_hash(raw), hashlib.sha1(x.encode()).digest(), r.url[d].split("/")[2] if "//" in r.url[d] else ""))
        if d in WALK:
            walk[int(d)] = {"doc": int(d), "url": r.url[d], "start": x[:100], "norm": " ".join(x.lower().split())[:100],
                            "hash": text_hash(x), "chars": len(x), "edited": x != raw}
rows.sort()
removed = pd.read_parquet(f"{W}/ids/first_wet/exact_dedup.removed.parquet")
first_e, first_r, raw_of = {}, {}, {}; res = collections.Counter(); groups = collections.defaultdict(list); bytes_of = {}
for d, he, hr, hb, host in rows:
    bytes_of[d] = (hb, host); raw_of[d] = hr
    if he in first_e:
        res["removed"] += 1
        res["removed_raw_copy" if hr in first_r else "removed_after_edits"] += 1      # raw text equals SOME earlier page's
        res["removed_raw_same_as_kept" if hr == raw_of[first_e[he]] else "removed_differs_from_kept_raw"] += 1   # against the page kept for it (review 2026-12-28)
        groups[first_e[he]].append(d)
    else: first_e[he] = d
    first_r.setdefault(hr, d)
assert res["removed"] == len(removed) and sorted(d for v in groups.values() for d in v) == sorted(removed.doc.tolist())
res["removed_same_bytes_as_kept"] = sum(1 for k, v in groups.items() for d in v if bytes_of[d][0] == bytes_of[k][0])
out = dict(res)
top = sorted(groups.items(), key=lambda kv: -len(kv[1]))[:12]
out["groups_top"] = [{"kept": int(k), "host_kept": bytes_of[k][1], "copies_removed": len(v), "hosts": len({bytes_of[d][1] for d in v + [k]})} for k, v in top]
out["walk"] = [walk[d] for d in WALK if d in walk]
json.dump(out, open(os.path.join(HERE, "out/l5_stage_detail.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:4000])
