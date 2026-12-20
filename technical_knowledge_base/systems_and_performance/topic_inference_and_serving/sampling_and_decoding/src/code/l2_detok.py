"""l2_detok.py: incremental detokenization of a text with the 7B's tokenizer (revision a09a354), token by token.
For each token: its id, its bytes, what decoding it alone gives, and what the tokenizers library's DecodeStream (the
incremental decoder vLLM 0.35.0's FastIncrementalDetokenizer uses, v1/engine/detokenizer.py) emits after it.
CPU only:  <venv_fast>/bin/python l2_detok.py   -> ../out/l2_detok.json
"""
import json, os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from transformers import AutoTokenizer
from tokenizers.decoders import DecodeStream
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct", revision="a09a35458c702b33eeacc393d103063234e8bc28")
def bytes_to_unicode():   # GPT-2's byte-to-character table, which Qwen2.5's byte-level BPE uses
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("\u00a1"), ord("\u00ac") + 1)) + list(range(ord("\u00ae"), ord("\u00ff") + 1))
    cs, n = bs[:], 0
    for b in range(256):
        if b not in bs:
            bs.append(b); cs.append(256 + n); n += 1
    return dict(zip(bs, map(chr, cs)))
byte_dec = {v: k for k, v in bytes_to_unicode().items()}
out = {"note": "written by src/code/l2_detok.py", "texts": []}
for s in ["Polar bears \U0001F43B\u200d\u2744\ufe0f stay warm.", "\u5317\u6781\u718a"]:
    ids = tok.encode(s, add_special_tokens=False)
    ds = DecodeStream(skip_special_tokens=True)
    rows = []
    for i in ids:
        piece = tok.convert_ids_to_tokens(i)
        b = bytes(byte_dec[c] for c in piece)
        rows.append({"id": i, "bytes": b.hex(" "), "alone": tok.decode([i]), "stream": ds.step(tok._tokenizer, i)})
    out["texts"].append({"text": s, "utf8_bytes": len(s.encode()), "chars": len(s), "tokens": rows})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "l2_detok.json"), "w"),
          indent=1, ensure_ascii=False)
for t in out["texts"]:
    print(t["text"], [(r["id"], r["bytes"], r["alone"], r["stream"]) for r in t["tokens"]])
