"""Lesson 1, section 6: bytes per sparrow token of our page's own text against the lines a site repeats around it
(the page as section 8 shows it, masked; each line with its line break), and how sparrow's tokenizer cuts a line break
and a few menu words. Reads data/l1.json (make_l1.py) and the world's tokenizer.json; writes out/l1_kinds_bpt.json.
usage (world venv): python l1_kinds_bpt.py"""
import json, os
from tokenizers import Tokenizer
H = os.path.dirname(os.path.abspath(__file__))
T = Tokenizer.from_file(os.path.join(H, "../../../src/world/tokenizer.json"))
lines = json.load(open(os.path.join(H, "../data/l1.json")))["lines"]
agg = {}
for kind, t in lines:
    a = agg.setdefault("page text" if kind == "page text" else "other", [0, 0, 0])
    a[0] += len((t + "\n").encode()); a[1] += len(T.encode(t + "\n").ids); a[2] += 1
nl = {}   # the same lines without their line breaks: how much of the gap the breaks make
for kind, t in lines:
    a = nl.setdefault("page text" if kind == "page text" else "other", [0, 0])
    a[0] += len(t.encode()); a[1] += len(T.encode(t).ids)
out = {k: {"lines": c, "bytes": b, "tokens": n, "bytes_per_token": round(b / n, 3),
           "without_line_breaks_bytes_per_token": round(nl[k][0] / nl[k][1], 3)} for k, (b, n, c) in agg.items()}
out["examples"] = {t: T.encode(t).tokens for t in ["Home\n", "Contact Us\n", "Privacy Policy\n"]}
json.dump(out, open(os.path.join(H, "out/l1_kinds_bpt.json"), "w"), indent=1, ensure_ascii=False); print(out)
