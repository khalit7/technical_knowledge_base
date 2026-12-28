"""Lesson 5: line-level exact dedup on what the world's exact-dedup stage kept (WET recipe, 226,419 pages, the rules'
edited text). A line is one line of a page with spaces trimmed at both ends; empty lines are left alone. In id order,
the first page to hold a line keeps it; every later copy of that line is deleted from its page.
Writes lesson/out/l5_lines.json and $L5/work/l5_lines_examples.json (pages to choose examples from, not for the page).
usage (world venv): nice -n 15 python l5_lines.py"""
import os, sys, json, collections, random
import pandas as pd
WSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"); sys.path.insert(0, WSRC)
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.expanduser("~/kb_data/data/world"); L5 = os.path.expanduser("~/kb_data/data/l5")
kept = set(pd.read_parquet(f"{W}/ids/first_wet/exact_dedup.kept.parquet").doc.tolist())
T = pd.concat([pd.read_parquet(f"{W}/texts/first_wet/{ix:03d}.parquet") for ix in range(200)]).sort_values("doc")
T = T[T.doc.isin(kept)]; assert len(T) == len(kept) == 226419
U = pd.concat([pd.read_parquet(f"{W}/pool/wet/{ix:03d}.parquet", columns=["doc", "url"]) for ix in range(200)]).set_index("doc").url
seen, count = set(), collections.Counter()
lines_total = lines_removed = chars_total = chars_removed = long_removed = 0
docs_touched = docs_half = docs_short = docs_empty = 0
cand = []
for doc, text in zip(T.doc, T.text):
    ls = text.split("\n"); keep, gone = [], []
    for l in ls:
        s = l.strip()
        if not s: keep.append(l); continue
        lines_total += 1; chars_total += len(s); count[s] += 1
        if s in seen:
            gone.append(s); lines_removed += 1; chars_removed += len(s); long_removed += len(s.split()) >= 10
        else: seen.add(s); keep.append(l)
    if gone:
        docs_touched += 1
        left = "\n".join(keep); share = 1 - sum(len(x.strip()) for x in keep) / max(1, sum(len(x.strip()) for x in ls))
        docs_half += share >= 0.5; docs_short += len(left.split()) < 50; docs_empty += not left.strip()
        if random.Random(doc).random() < 0.01: cand.append({"doc": int(doc), "url": U[doc], "share": round(share, 3), "gone": gone[:30], "text": text[:3000]})
top = [[l[:120], c] for l, c in count.most_common(25)]
res = {"pages": len(T), "lines": lines_total, "lines_removed": lines_removed, "chars": chars_total, "chars_removed": chars_removed,
       "share_chars_removed": chars_removed / chars_total, "long_lines_removed": long_removed,
       "pages_touched": docs_touched, "pages_lost_half": docs_half, "pages_under_50_words_after": docs_short, "pages_emptied": docs_empty,
       "distinct_lines": len(count), "lines_repeated_distinct": sum(1 for c in count.values() if c > 1), "top_lines": top}
json.dump(res, open(os.path.join(HERE, "out/l5_lines.json"), "w"), indent=1)
json.dump(cand, open(os.path.join(L5, "work/l5_lines_examples.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "top_lines"}, indent=1)); print(top[:15])
