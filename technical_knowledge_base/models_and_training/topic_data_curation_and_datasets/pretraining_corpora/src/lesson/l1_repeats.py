"""Lesson 1: does one crawl capture the same address twice? Counts, over the pool's 200 WET files, the pages whose URL
appears more than once in the pool, and the pages whose text is byte-for-byte the same as another page's.
Writes lesson/out/l1_repeats.json. usage (world venv): nice -n 15 python l1_repeats.py"""
import os, json, hashlib, collections
import pyarrow.parquet as pq
W = os.path.expanduser(os.environ["DC_WORLD"]); HERE = os.path.dirname(os.path.abspath(__file__))
urls = collections.Counter(); texts = collections.Counter(); pages = 0
for ix in range(200):
    t = pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["url", "text"])
    for u, x in zip(t.column("url").to_pylist(), t.column("text").to_pylist()):
        pages += 1; urls[u] += 1; texts[hashlib.blake2b(x.encode(), digest_size=16).digest()] += 1
out = {"pages": pages, "distinct_urls": len(urls), "urls_seen_twice_or_more": sum(1 for v in urls.values() if v > 1),
       "pages_with_a_repeated_url": sum(v for v in urls.values() if v > 1), "max_captures_of_one_url": max(urls.values()),
       "distinct_texts": len(texts), "pages_whose_text_repeats": sum(v for v in texts.values() if v > 1),
       "most_repeated_text_pages": texts.most_common(1)[0][1]}
first = {}   # the start of the most repeated text (a bot-check screen, no personal data)
top = texts.most_common(1)[0][0]
for ix in range(200):
    for x in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["text"]).column(0).to_pylist():
        if hashlib.blake2b(x.encode(), digest_size=16).digest() == top: first = x[:60]; break
    if first: break
out["most_repeated_text_start"] = first
print(out); json.dump(out, open(os.path.join(HERE, "out/l1_repeats.json"), "w"), indent=1)
