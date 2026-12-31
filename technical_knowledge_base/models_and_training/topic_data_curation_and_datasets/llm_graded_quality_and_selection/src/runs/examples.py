"""Candidates for the page's examples (printed for a person to choose; nothing is chosen here):
  grades: short graded pages at each grade with the labeller's reply;
  ppl: pages of each perplexity band;
  open: pages where the selectors disagree (kept by one, dropped by another).
usage: examples.py grades|ppl|open [n]"""
import os, sys, numpy as np, pandas as pd, glob
OUT = os.path.expanduser("~/kb_data/data/l8/out"); WD = os.path.expanduser("~/kb_data/data/world")
what = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
pool = pd.read_parquet(os.path.join(OUT, "pool.parquet"))
short = lambda t, k=500: t[:k].replace("\n", " / ")
if what == "grades":
    g = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(OUT, "grades", "*.parquet")))]).merge(pool, on="doc")
    g = g[(g.tokens < 260) & (g.tokens > 80)]
    for s in range(6):
        for r in g[g.score == s].sample(min(n, (g.score == s).sum()), random_state=1).itertuples():
            print(f"=== grade {s} doc {r.doc} tok {r.tokens}\n{short(r.text, 600)}\n--- reply: {r.reply.strip()[:700]}\n")
elif what == "ppl":
    p = pd.read_parquet(os.path.join(OUT, "ppl.parquet")).merge(pool, on="doc"); p["ppl"] = np.exp(p.loss)
    for k in ("l8_ppl_low", "l8_ppl_mid", "l8_ppl_high"):
        s = set(pd.read_parquet(os.path.join(OUT, f"sel_{k}.parquet")).doc); q = p[p.doc.isin(s) & (p.tokens < 300)]
        for r in q.sample(min(n, len(q)), random_state=1).itertuples(): print(f"=== {k} doc {r.doc} ppl {r.ppl:.1f} tok {r.tokens}\n{short(r.text)}\n")
elif what == "open":
    kept = {k: set(pd.read_parquet(os.path.join(OUT, f"sel_{k}.parquet")).doc) for k in ("l8_edu", "l8_ppl_low", "l8_ppl_mid", "l8_dsir")}
    import pyarrow.parquet as pq
    kept["fasttext"] = set(pq.read_table(os.path.join(WD, "ids/first_wet/quality.kept.parquet")).column("doc").to_pylist())
    st = pd.read_parquet(os.path.join(OUT, "student.parquet")); pp = pd.read_parquet(os.path.join(OUT, "ppl.parquet"))
    d = pool[(pool.tokens > 120) & (pool.tokens < 260)].merge(st, on="doc").merge(pp, on="doc")
    for k in kept: d[k] = d.doc.isin(kept[k])
    a = d[d.l8_edu & ~d.fasttext & ~d.l8_ppl_low].sample(n, random_state=2); b = d[d.fasttext & ~d.l8_edu & d.l8_ppl_low].sample(min(n, (d.fasttext & ~d.l8_edu & d.l8_ppl_low).sum()), random_state=2)
    c = d[~d.l8_edu & ~d.fasttext & d.l8_dsir].sample(n, random_state=2)
    for lab, part in (("LLM yes, fastText no, low-ppl no", a), ("fastText yes, LLM no, low-ppl yes", b), ("DSIR yes, LLM no, fastText no", c)):
        for r in part.itertuples():
            print(f"=== {lab} doc {r.doc} tok {r.tokens} student {r.edu_student:.2f} ppl {np.exp(r.loss):.1f} kept: " + ",".join(k for k in kept if getattr(r, k)) + f"\n{short(r.text, 600)}\n")
