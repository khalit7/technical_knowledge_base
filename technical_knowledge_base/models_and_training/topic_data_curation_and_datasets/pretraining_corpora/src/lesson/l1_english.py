"""Lesson 1: the two English counts, and the token figures on the pages the pipeline keeps as English.
"Top guess English": lid.176's first guess is en (the world's per-page table, column lang), after the URL filter.
"Passes the language stage": English scores above 0.65 (pipeline/language.py), i.e. stage is not url, extract (no text at all) or language.
Writes lesson/out/l1_english.json: both counts over the pool; on the held-out sample (WARCs 8 to 17) the pages with
each condition and with trafilatura text, and sparrow's bytes per token on WET text of the passing pages (with the
share of the biggest 1%); with --all, sparrow tokens of every passing page of the pool.
usage (world venv): RAYON_NUM_THREADS=8 nice -n 15 python l1_english.py [--all]"""
import json, os, resource, sys
resource.setrlimit(resource.RLIMIT_AS, (16 << 30, 16 << 30))
import pyarrow.parquet as pq
from tokenizers import Tokenizer
W = os.path.expanduser(os.environ["DC_WORLD"])
HERE = os.path.dirname(os.path.abspath(__file__))
TOK = Tokenizer.from_file(os.path.join(HERE, "../../../src/world/tokenizer.json"))
def ntoks(texts, chunk=1000):
    return [len(e.ids) for i in range(0, len(texts), chunk) for e in TOK.encode_batch(texts[i:i + chunk], add_special_tokens=False)]
def table(ix):
    t = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage", "lang", "en_p"]).to_pandas()
    t = t[t.stage != "url"]
    return set(t[t.lang == "en"].doc), set(t[~t.stage.isin(["language", "extract"])].doc), set(t[(t.lang == "en") & (t.stage == "language")].doc)
out = {"top_en": 0, "passes_065": 0, "top_en_fails_065": 0, "passes_065_not_top_en": 0}
for ix in range(200):
    top, ok, fail = table(ix)
    out["top_en"] += len(top); out["passes_065"] += len(ok); out["top_en_fails_065"] += len(fail); out["passes_065_not_top_en"] += len(ok - top)
# the held-out sample
s = {"warcs": [8, 17], "top_en": 0, "top_en_with_trafilatura": 0, "passes_065": 0}; texts = []
for ix in range(8, 18):
    top, ok, _ = table(ix)
    tra = {d["doc"] for d in pq.read_table(f"{W}/pool/warc/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["text"]}
    s["top_en"] += len(top); s["top_en_with_trafilatura"] += len(top & tra); s["passes_065"] += len(ok)
    texts += [d["text"] for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in ok]
n = ntoks(texts); b = [len(x.encode()) for x in texts]; order = sorted(range(len(n)), key=lambda i: -n[i]); top1 = order[:len(n) // 100]
s.update({"wet_bytes": sum(b), "sparrow_tokens": sum(n), "bytes_per_token": round(sum(b) / sum(n), 3),
          "top1pct_token_share": round(sum(n[i] for i in top1) / sum(n), 4),
          "top1pct_bytes_per_token": round(sum(b[i] for i in top1) / sum(n[i] for i in top1), 3),
          "biggest_kb": round(b[order[0]] / 1e3)})
out["sample_065"] = s; print(json.dumps(out), flush=True)
if "--all" in sys.argv:
    tp = tb = tt = 0
    for ix in range(200):
        _, ok, _ = table(ix)
        t = [d["text"] for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in ok]
        tp += len(t); tb += sum(len(x.encode()) for x in t); tt += sum(ntoks(t)); print(ix, tp, tt, flush=True)
    out["pool_065"] = {"pages": tp, "bytes": tb, "sparrow_tokens": tt}
json.dump(out, open(os.path.join(HERE, "out/l1_english.json"), "w"), indent=1)
print(json.dumps(out))
