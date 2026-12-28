"""Lesson 5: exact copies in the pool and what the world's exact-dedup stage removed.
Over the pool's 200 WET files: each page's text hash, raw bytes (as lesson 1 counted) and normalised as the world's
pipeline/exact_dedup.py does (lower case, runs of spaces and newlines to one space); each page's fate in the WET recipe
(first_wet: URL filter, language ID, rule filters, then exact dedup on the rules' edited text). Then reruns the world's
exact_dedup() on the stage's input and checks it removes the same pages as ids/first_wet/exact_dedup.removed.parquet.
Writes lesson/out/l5_pool.json (counts) and $L5/work/l5_top.json (start of the most repeated texts, for masking by hand).
usage (world venv): DC_WORLD=~/kb_data/data/world nice -n 15 python l5_pool.py [procs=4]"""
import os, sys, json, hashlib, collections, time
from multiprocessing import Pool
from urllib.parse import urlsplit
import pyarrow.parquet as pq, pandas as pd
WSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"); sys.path.insert(0, WSRC)
import world
from pipeline.exact_dedup import text_hash, exact_dedup
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser("~/kb_data/data/l5")
procs = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def host(u):
    try: return urlsplit(u).hostname or ""
    except ValueError: return ""


def one(ix):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url", "text"]).to_pandas()
    fate = pd.read_parquet(world.path("ids", "first_wet", "per_warc", f"{ix:03d}.parquet"), columns=["doc", "stage"]).set_index("doc").stage
    assert len(fate) == len(t), ix
    out = []
    for d, u, x in zip(t.doc, t.url, t.text):
        out.append((int(d), bytes.fromhex(text_hash(x))[:16], hashlib.blake2b(x.encode(), digest_size=16).digest(), host(u), fate.get(d) or "reached exact dedup", len(x)))
    return out


t0 = time.time()
with Pool(procs) as p: rows = sum(p.map(one, range(200)), [])
print("hashed", len(rows), f"{time.time()-t0:.0f}s", flush=True)
norm = collections.Counter(r[1] for r in rows); raw = collections.Counter(r[2] for r in rows)
pages = len(rows)
res = {"pages": pages, "distinct_raw": len(raw), "pages_repeating_raw": sum(v for v in raw.values() if v > 1),
       "distinct_norm": len(norm), "pages_repeating_norm": sum(v for v in norm.values() if v > 1),
       "copies_norm": pages - len(norm), "texts_with_copies_norm": sum(1 for v in norm.values() if v > 1)}
# where do the copies go in the WET recipe? a copy = every page of a repeated text except the first (lowest id)
first = {}
fate_of_copies = collections.Counter(); fate_all = collections.Counter()
for d, hn, hr, h, fate, n in sorted(rows):
    fate_all[fate] += 1
    if hn in first: fate_of_copies[fate] += 1
    else: first[hn] = d
res["fate_all"] = dict(fate_all); res["fate_of_copies"] = dict(fate_of_copies)
# the most repeated texts: count, distinct hosts, fates
by = collections.defaultdict(list)
top = [h for h, _ in norm.most_common(12)]; topset = set(top)
for d, hn, hr, h, fate, n in rows:
    if hn in topset: by[hn].append((d, h, fate, n))
tops = []
for hn in top:
    g = by[hn]; tops.append({"pages": len(g), "hosts": len({h for _, h, _, _ in g}), "chars": g[0][3],
                             "fates": dict(collections.Counter(f for _, _, f, _ in g)), "first_doc": min(d for d, _, _, _ in g)})
# repeat-count distribution of texts
dist = collections.Counter()
for v in norm.values():
    k = "1" if v == 1 else "2" if v == 2 else "3-9" if v < 10 else "10-99" if v < 100 else "100-999" if v < 1000 else "1000+"
    dist[k] += v
res["pages_by_copies_of_their_text"] = dict(dist)
# the stage itself: rerun exact_dedup on its input (texts/first_wet, the rules' edited text) and compare
files = sorted(f for f in os.listdir(world.path("texts", "first_wet")) if f.endswith(".parquet") and int(f[:3]) < 200)
assert len(files) == 200
T = pd.concat([pd.read_parquet(world.path("texts", "first_wet", f)) for f in files]).sort_values("doc")
t1 = time.time(); kept, removed = exact_dedup(zip(T.doc.tolist(), T.text.tolist())); secs = time.time() - t1
ref = world.removed("first_wet", "exact_dedup")
assert sorted(d for d, _ in removed) == sorted(ref.doc.tolist()), "rerun differs from the world's stage"
groups = collections.Counter(r.split()[-1] for _, r in removed)
res["stage"] = {"input": len(T), "kept": len(kept), "removed": len(removed), "seconds_rerun": round(secs, 1),
                "groups": len(groups), "largest_groups": [[int(k), v + 1] for k, v in groups.most_common(10)],
                "group_sizes": dict(collections.Counter(min(v + 1, 10) for v in groups.values())),
                "chars_input": int(T.text.str.len().sum()), "chars_removed": int(T[T.doc.isin({d for d, _ in removed})].text.str.len().sum())}
json.dump(res, open(os.path.join(HERE, "out/l5_pool.json"), "w"), indent=1)
# texts of the top groups (pool-wide and stage-level) for masking by hand: kept outside the repo
want = {t["first_doc"] for t in tops} | {int(k) for k, _ in groups.most_common(10)}
txt = {}
for ix in sorted({d // 100000 for d in want}):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url", "text"]).to_pandas()
    for d, u, x in zip(t.doc, t.url, t.text):
        if d in want: txt[int(d)] = {"url": u, "text": x[:600]}
os.makedirs(os.path.join(L5, "work"), exist_ok=True)
json.dump({"pool_top": tops, "texts": txt}, open(os.path.join(L5, "work/l5_top.json"), "w"), indent=1)
print(json.dumps(res, indent=1)); print(f"{time.time()-t0:.0f}s")
