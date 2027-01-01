"""Lesson 1: the pool in numbers, counted from the world's files (no model, CPU only).

For each of the pool's 200 WARCs: pages in the WET file, pages the URL filter removes, the language the world's
language identifier gives each page (fastText lid.176, lesson 4), and UTF-8 bytes and whitespace words of the WET text.
Writes lesson/out/l1_counts.json. usage (world venv): nice -n 15 python l1_counts.py [processes, default 8]
"""
import collections, json, os, sys
from multiprocessing import Pool
import pyarrow.parquet as pq, pyarrow.compute as pc
W = os.path.expanduser(os.environ["DC_WORLD"])
HERE = os.path.dirname(os.path.abspath(__file__))

def one(ix):
    t = pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"])
    ids = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage", "lang"]).to_pandas()
    assert len(ids) == t.num_rows and (ids.doc.values == t.column("doc").to_numpy()).all(), ix
    nbytes = pc.binary_length(pc.cast(t.column("text"), "binary")).to_numpy()
    words = pc.list_value_length(pc.utf8_split_whitespace(t.column("text"))).to_numpy()
    r = {"pages": int(t.num_rows), "bytes": int(nbytes.sum()), "words": int(words.sum()),
         "url_removed": int((ids.stage == "url").sum()), "lang": collections.defaultdict(lambda: [0, 0, 0])}
    for lang, b, w, st in zip(ids.lang.values, nbytes, words, ids.stage.values):
        if st == "url": continue
        x = r["lang"][lang or "none"]; x[0] += 1; x[1] += int(b); x[2] += int(w)
    r["lang"] = dict(r["lang"])
    return ix, r

if __name__ == "__main__":
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p:
        res = dict(p.map(one, range(200)))
    tot = {k: sum(res[i][k] for i in res) for k in ("pages", "bytes", "words", "url_removed")}
    lang = collections.defaultdict(lambda: [0, 0, 0])
    for i in res:
        for l, v in res[i]["lang"].items():
            for j in range(3): lang[l][j] += v[j]
    after = sum(v[0] for v in lang.values()); assert after == tot["pages"] - tot["url_removed"]
    out = {"warcs": len(res), **tot, "after_url": after, "languages": len(lang),
           "lang": sorted(([l, *v] for l, v in lang.items()), key=lambda x: -x[1]),
           "per_warc_pages": [res[i]["pages"] for i in range(200)]}
    json.dump(out, open(os.path.join(HERE, "out", "l1_counts.json"), "w"), indent=0)
    print({k: v for k, v in out.items() if k not in ("lang", "per_warc_pages")}); print(out["lang"][:12])
