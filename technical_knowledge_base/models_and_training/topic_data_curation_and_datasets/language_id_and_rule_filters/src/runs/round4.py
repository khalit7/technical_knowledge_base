"""Lesson 4, review round 4: three counts for the page. Writes src/data/round4.json. Run with the world venv:
  L4=~/kb_data/data/l4/w python round4.py
1. Braces alone: pages C4's line rules (datatrove, as FineWeb ran them) remove for "{" when run right after language ID.
2. FineWeb's duplicated-line statistic on the pages FineWeb's rules read in the chain (C4-edited text): its mean,
   and the pages and tokens above 0.01 (the code) and above 0.1 (the paper), the statistic taken alone.
3. Boundaries: pages whose verdict on FineWeb's three rules differs between the paper's wording (<= 0.12, >= 0.67 of lines
   shorter than 30 characters, >= 0.1) and the code's (< 0.12, > 0.67 of lines of 30 characters or fewer, > 0.01 left aside)."""
import json, os
import pandas as pd
from datatrove.pipeline.filters.c4_filters import CITATION_REGEX
from datatrove.pipeline.filters.gopher_repetition_filter import find_duplicates
from datatrove.utils.text import TERMINAL_PUNCTUATION
HERE = os.path.dirname(os.path.abspath(__file__))
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
IX = range(0, 41)
f = pd.concat([pd.read_parquet(os.path.join(L4, "fates", f"{ix:03d}.parquet")) for ix in IX], ignore_index=True)
en = f[f.en_p > 0.65]
def c4_early(text):   # datatrove C4QualityFilter's line loop, FineWeb's settings, up to the first page-level return
    for line in text.splitlines():
        line = line.strip(); words = line.split()
        if any(len(w) > 1000 for w in words): continue
        line = CITATION_REGEX.sub("", line)
        if len(words) < 3: continue
        low = line.lower()
        if "lorem ipsum" in low: return "lorem"
        if "javascript" in low: continue
        if "{" in line: return "brace"
    return ""
brace = 0
for ix in IX:
    t = pd.read_parquet(os.path.join(L4, "texts", "lid", f"{ix:03d}.parquet"))
    brace += sum(c4_early(x) == "brace" for x in t.text)
read = en[(en.grep == "") & (en.gq == "") & (en.c4 == "")]
tok = dict(zip(read.doc, read.c4_tok)); rows = []
stop = tuple(TERMINAL_PUNCTUATION)
for ix in IX:
    t = pd.read_parquet(os.path.join(L4, "texts", "c4", f"{ix:03d}.parquet"))
    for d, x in zip(t.doc, t.text):
        if d not in tok: continue
        lines = [l for l in x.split("\n") if l.strip()]
        if not lines: continue
        dup = find_duplicates(lines)[1] / max(1, len(x.replace("\n", "")))
        p = sum(l.endswith(stop) for l in lines) / len(lines)
        s_code = sum(len(l) <= 30 for l in lines) / len(lines); s_paper = sum(len(l) < 30 for l in lines) / len(lines)
        code = p < 0.12 or s_code > 0.67; paper = p <= 0.12 or s_paper >= 0.67
        rows.append((d, tok[d], dup, code != paper))
r = pd.DataFrame(rows, columns=["doc", "tok", "dup", "bdiff"])
T = r.tok.sum()
out = dict(brace_alone=int(brace), fw_read_pages=int(len(r)), fw_read_tokens=int(T), dup_mean=round(float(r.dup.mean()), 4),
           dup_under_001_pages=int((r.dup <= 0.01).sum()),
           above_001=dict(pages=int((r.dup > 0.01).sum()), pct_tokens=round(100 * r[r.dup > 0.01].tok.sum() / T, 1)),
           above_01=dict(pages=int((r.dup > 0.1).sum()), pct_tokens=round(100 * r[r.dup > 0.1].tok.sum() / T, 1)),
           boundary_differs=int(r.bdiff.sum()))
json.dump(out, open(os.path.join(HERE, "..", "data", "round4.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
