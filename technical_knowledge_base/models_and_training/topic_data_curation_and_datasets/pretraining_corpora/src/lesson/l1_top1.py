"""Lesson 1: the 1% of sample pages with the most sparrow tokens (WET text, first-guess English pages of WARCs 8 to 17
that also have trafilatura text, as in l1_tokens.py): how many of them pass the 0.65 English threshold (the language
stage), and the same for the other 99%. Writes lesson/out/l1_top1.json.
usage (world venv): DC_WORLD=<world> RAYON_NUM_THREADS=8 nice -n 15 python l1_top1.py"""
import os, json, resource
resource.setrlimit(resource.RLIMIT_AS, (16 << 30, 16 << 30))
import pyarrow.parquet as pq
from tokenizers import Tokenizer
W = os.path.expanduser(os.environ["DC_WORLD"]); HERE = os.path.dirname(os.path.abspath(__file__))
TOK = Tokenizer.from_file(os.path.join(HERE, "../../../src/world/tokenizer.json"))
wet_t, passes = [], []
for ix in range(8, 18):
    ids = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage", "lang"]).to_pandas()
    en = set(ids[(ids.lang == "en") & (ids.stage != "url")].doc)
    ok = set(ids[~ids.stage.isin(["url", "extract", "language"])].doc)
    wet = {d["doc"]: d["text"] for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in en}
    tra = {d["doc"] for d in pq.read_table(f"{W}/pool/warc/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in wet and d["text"]}
    for d in sorted(tra): wet_t.append(wet[d]); passes.append(d in ok)
n = [len(e.ids) for i in range(0, len(wet_t), 1000) for e in TOK.encode_batch(wet_t[i:i + 1000], add_special_tokens=False)]
order = sorted(range(len(n)), key=lambda i: -n[i]); k = len(n) // 100; top, rest = order[:k], order[k:]
out = {"pages": len(n), "top1_pages": k, "top1_pass_065": sum(passes[i] for i in top),
       "rest_pages": len(rest), "rest_pass_065": sum(passes[i] for i in rest)}
print(out); json.dump(out, open(os.path.join(HERE, "out/l1_top1.json"), "w"), indent=1)
