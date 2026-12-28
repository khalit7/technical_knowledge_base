"""Lesson 4: list candidate example pages (printed for the author to read and choose; nothing is written).
usage: L4=... python candidates.py <kind> [n]   kinds: clear short code mixed maths, and rule groups from label_out.jsonl:
       lab:<group>:<GOOD|JUNK>"""
import json, os, sys
import numpy as np, pandas as pd
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
IX = range(0, 12)          # the first 12 WARCs are enough to find candidates
kind = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
f = pd.concat([pd.read_parquet(os.path.join(L4, "fates", f"{ix:03d}.parquet")) for ix in range(41)])
texts = {}
def text(d):
    ix = int(d) // 100000
    if ix not in texts:
        t = pd.read_parquet(os.path.join(L4, "texts", "none", f"{ix:03d}.parquet")); texts[ix] = dict(zip(t.doc, t.text))
    return texts[ix][d]
rng = np.random.default_rng(1)
if kind.startswith("lab:"):
    _, g, v = kind.split(":")
    L = [json.loads(l) for l in open(os.path.join(L4, "label_out.jsonl"))]
    docs = [r["doc"] for r in L if r["group"] == g and r["verdict"] == v]
    replies = {r["doc"]: r["reply"] for r in L if r["group"] == g}
    sel = f[f.doc.isin(docs)]
else:
    small = f[f.doc // 100000 < 12]
    sel = {"clear": small[(small.en_p > 0.99) & (small.chars.between(300, 900))],
           "short": small[(small.chars < 120) & (small.lang == "en") & (small.en_p <= 0.65)],
           "code": small[small.doc.isin([d for d in small.doc if False])],
           "mixed": small[(small.en_p.between(0.2, 0.6)) & (small.chars.between(200, 1500))],
           "notprose": small[(small.lang == "en") & (small.en_p.between(0.3, 0.65)) & (small.chars.between(200, 1500))]}.get(kind)
    replies = {}
    if kind in ("code", "maths"):
        pat = ["{", "();", "def ", "#include", "import "] if kind == "code" else ["\\frac", "\\sum", "$$", "\\begin{", "= \\"]
        cand = small[small.chars.between(200, 3000)]
        sel = cand[[sum(text(d).count(p) for p in pat) >= 3 for d in cand.doc]]
sel = sel.sample(min(n, len(sel)), random_state=1) if len(sel) else sel
for r in sel.itertuples():
    t = text(r.doc)
    print(f"=== doc {r.doc} lang {r.lang} {r.lang_p:.3f} en {r.en_p:.3f} chars {r.chars} grep[{r.grep}] gq[{r.gq}] c4[{r.c4}] fw[{r.fw}] tp_tok {r.tp_tok}")
    if r.doc in replies: print("LABELLER:", replies[r.doc][:160])
    print(t[:700].replace("\n", " | ")); print()
