"""Lesson 1: sparrow's bytes per token on one set of pages in both texts: pages of WARCs 8 to 17 above the 0.65
English threshold (language stage passed on WET text) that also have trafilatura text. Writes lesson/out/l1_tra065.json.
usage (world venv): RAYON_NUM_THREADS=8 nice -n 15 python l1_tra065.py"""
import os, json, resource
resource.setrlimit(resource.RLIMIT_AS, (16 << 30, 16 << 30))
import pyarrow.parquet as pq
from tokenizers import Tokenizer
W = os.path.expanduser(os.environ["DC_WORLD"]); HERE = os.path.dirname(os.path.abspath(__file__))
TOK = Tokenizer.from_file(os.path.join(HERE, "../../../src/world/tokenizer.json"))
def ntok(texts, chunk=1000):
    return sum(len(e.ids) for i in range(0, len(texts), chunk) for e in TOK.encode_batch(texts[i:i + chunk], add_special_tokens=False))
wet_t, tra_t = [], []
for ix in range(8, 18):
    t = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage"]).to_pandas()
    ok = set(t[~t.stage.isin(["url", "extract", "language"])].doc)
    tra = {d["doc"]: d["text"] for d in pq.read_table(f"{W}/pool/warc/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in ok and d["text"]}
    for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist():
        if d["doc"] in tra: wet_t.append(d["text"]); tra_t.append(tra[d["doc"]])
out = {"warcs": [8, 17], "pages": len(wet_t)}
for k, T in (("wet", wet_t), ("trafilatura", tra_t)):
    b = sum(len(x.encode()) for x in T); n = ntok(T); out[k] = {"bytes": b, "sparrow_tokens": n, "bytes_per_token": round(b / n, 3)}
print(out); json.dump(out, open(os.path.join(HERE, "out/l1_tra065.json"), "w"), indent=1)
