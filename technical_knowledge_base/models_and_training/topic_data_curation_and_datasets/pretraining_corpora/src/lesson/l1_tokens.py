"""Lesson 1: counting tokens. Same text, three tokenizers; sparrow's bytes per token; the numbers behind bits per byte.

1. The example page (doc 11998): its WET text's first sentence split into tokens by sparrow's tokenizer (16,384
   entries), GPT-2's (50,257) and Qwen2.5's (151,665 with its added tokens); the whole page counted by each.
2. Held-out sample: English pages (top language en, URL filter passed) of pool WARCs 8 to 17, which the tokenizer
   never saw (it was trained on WARCs 0-7, 89-96, 177-184): bytes, words and tokens per tokenizer, in WET text and in
   the trafilatura text of the same pages (lesson 3's extraction).
3. Every English page of the pool (top language en, 2,417,482 pages) in sparrow tokens, exactly.
4. The C4 reference set (sparrow's main measure): its bytes and sparrow tokens, as eval.py counts them, so that a
   bits-per-byte value converts back to a loss per token.
Writes lesson/out/l1_tokens.json. usage (world venv): RAYON_NUM_THREADS=8 nice -n 15 python l1_tokens.py [--all]
"""
import json, os, resource, sys
resource.setrlimit(resource.RLIMIT_AS, (16 << 30, 16 << 30))   # fail loudly rather than eat the machine
import pyarrow.parquet as pq
from tokenizers import Tokenizer
W = os.path.expanduser(os.environ["DC_WORLD"])
HERE = os.path.dirname(os.path.abspath(__file__))
HF = os.path.expanduser("~/.cache/huggingface/hub")
TOKS = {"sparrow": Tokenizer.from_file(os.path.join(HERE, "../../../src/world/tokenizer.json")),
        "gpt2": Tokenizer.from_file(f"{HF}/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e/tokenizer.json"),
        "qwen2.5": Tokenizer.from_file(f"{HF}/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28/tokenizer.json")}
VOCAB = {k: t.get_vocab_size(with_added_tokens=True) for k, t in TOKS.items()}
out = {"vocab": VOCAB}

def per_page(name, texts, chunk=1000):
    """Tokens of each text, in batches of 1,000 (an Encoding object is heavy: batching everything used 40 GB)."""
    return [len(e.ids) for i in range(0, len(texts), chunk)
            for e in TOKS[name].encode_batch(texts[i:i + chunk], add_special_tokens=False)]

def ntok(name, texts):
    return sum(per_page(name, texts))

# 1. the example page
rec = json.load(open(os.path.join(HERE, "out/l1_record.json")))
page = rec["wet"]["text"]
first = "Meetings can often be a quicksand of administration rather than a hotbed of ideas about improving teaching."
assert first in page
out["example"] = {"sentence": first, "sentence_bytes": len(first.encode()), "sentence_words": len(first.split()),
                  "split": {k: [first.encode()[a:b].decode("utf-8", "replace") for a, b in t.encode(first, add_special_tokens=False).offsets]
                            for k, t in TOKS.items()},
                  "page_bytes": len(page.encode()), "page_words": len(page.split()),
                  "page_tokens": {k: ntok(k, [page]) for k in TOKS}}

# 2. the held-out sample, WET and trafilatura text of the same pages
SAMPLE = list(range(8, 18)); wet_t, tra_t, ruled = [], [], []
for ix in SAMPLE:
    ids = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage", "lang"]).to_pandas()
    en = set(ids[(ids.lang == "en") & (ids.stage != "url")].doc); ok = set(ids[ids.stage == ""].doc)
    wet = {d["doc"]: d["text"] for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in en}
    tra = {d["doc"]: d["text"] for d in pq.read_table(f"{W}/pool/warc/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in wet and d["text"]}
    for d in sorted(tra): wet_t.append(wet[d]); tra_t.append(tra[d]); ruled.append(d in ok)
s = {"warcs": SAMPLE, "pages": len(wet_t)}
for kind, texts in (("wet", wet_t), ("trafilatura", tra_t)):
    b = sum(len(x.encode()) for x in texts); w = sum(len(x.split()) for x in texts)
    s[kind] = {"bytes": b, "words": w, "tokens": {k: ntok(k, texts) for k in TOKS}}
    s[kind]["bytes_per_token"] = {k: round(b / v, 3) for k, v in s[kind]["tokens"].items()}
    s[kind]["tokens_per_word"] = {k: round(v / w, 3) for k, v in s[kind]["tokens"].items()}
# per page, sparrow, WET: the median page, the largest pages, and the pages that pass lesson 4's rule filters
import statistics
n = per_page("sparrow", wet_t); b = [len(x.encode()) for x in wet_t]
order = sorted(range(len(n)), key=lambda i: -n[i]); top = order[:len(n) // 100]
s["wet"]["sparrow_per_page"] = {
    "median_bytes_per_token": round(statistics.median(bb / max(nn, 1) for bb, nn in zip(b, n)), 3),
    "top1pct_pages": len(top), "top1pct_token_share": round(sum(n[i] for i in top) / sum(n), 4),
    "top1pct_bytes_per_token": round(sum(b[i] for i in top) / sum(n[i] for i in top), 3),
    "rest_bytes_per_token": round(sum(b[i] for i in order[len(top):]) / sum(n[i] for i in order[len(top):]), 3),
    "biggest": [{"tokens": n[i], "bytes": b[i]} for i in order[:3]],   # no text: these pages can name people
    "after_rules_pages": sum(ruled),
    "after_rules_bytes_per_token": round(sum(b[i] for i in range(len(n)) if ruled[i]) / sum(n[i] for i in range(len(n)) if ruled[i]), 3)}
out["sample"] = s

# 4. the C4 reference set, counted as eval.py counts it (bytes of each text; tokens predicted = tokens of the text)
c4 = pq.read_table(f"{W}/refs/c4_domains.parquet", columns=["text"]).column("text").to_pylist()
out["c4"] = {"docs": len(c4), "bytes": sum(len(t.encode()) for t in c4), "sparrow_tokens": ntok("sparrow", c4),
             "tokens": {k: ntok(k, c4) for k in TOKS}}
r = json.load(open(f"{W}/runs/fineweb_s0/result.json"))
out["c4"]["run"] = "fineweb_s0"; out["c4"]["bpb"] = r["final"]["bpb_c4_domains"]

# 3. every English page of the pool, sparrow tokens (slow: --all)
if "--all" in sys.argv:
    tot_p = tot_b = tot_t = 0
    for ix in range(200):
        ids = pq.read_table(f"{W}/ids/first_wet/per_warc/{ix:03d}.parquet", columns=["doc", "stage", "lang"]).to_pandas()
        en = set(ids[(ids.lang == "en") & (ids.stage != "url")].doc)
        texts = [d["text"] for d in pq.read_table(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "text"]).to_pylist() if d["doc"] in en]
        tot_p += len(texts); tot_b += sum(len(x.encode()) for x in texts); tot_t += ntok("sparrow", texts)
        print(ix, tot_p, tot_t, flush=True)
    out["pool_en"] = {"pages": tot_p, "bytes": tot_b, "sparrow_tokens": tot_t}
json.dump(out, open(os.path.join(HERE, "out/l1_tokens.json"), "w"), indent=1, ensure_ascii=True)
print(json.dumps({k: v for k, v in out.items() if k != "example"}, indent=1)); print(out["example"]["page_tokens"], out["example"]["split"]["sparrow"])
