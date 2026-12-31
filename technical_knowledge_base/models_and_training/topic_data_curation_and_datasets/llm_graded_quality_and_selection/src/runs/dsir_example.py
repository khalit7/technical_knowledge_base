"""Candidates for the DSIR worked example: eligible pages of 100-140 words, kept by DSIR, highest and lowest log weight per word.
Prints them; with DOC=<id> writes out/dsir_example.json (the page's first words, each word and bigram with its bucket and value)."""
import os, sys, json, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(__file__)); from dsir import TOK, NB
import hashlib
OUT = os.path.expanduser("~/kb_data/data/l8/out")
d = pd.read_parquet(os.path.join(OUT, "dsir.parquet")); ld = np.load(os.path.join(OUT, "dsir_logdiff.npy"))
pool = pq.read_table(os.path.join(OUT, "pool.parquet"), columns=["doc", "text"]).to_pandas().set_index("doc")
kept = set(pd.read_parquet(os.path.join(OUT, "sel_l8_dsir.parquet")).doc)
h = lambda g: int(hashlib.sha256(g.encode()).hexdigest(), 16) % NB
if "DOC" not in os.environ:
    c = d[(d.words >= 100) & (d.words <= 140)].copy(); c["pw"] = c.logw / c.words
    c["kept"] = c.doc.isin(kept)
    for lab, part in (("kept, high per word", c[c.kept].nlargest(8, "pw")), ("not kept, low per word", c[~c.kept].nsmallest(4, "pw"))):
        print("=====", lab)
        for r in part.itertuples(): print(r.doc, r.words, round(r.logw, 1), "|", pool.text[r.doc][:300].replace("\n", " / "), "\n")
else:
    doc = int(os.environ["DOC"]); t = pool.text[doc]; w = TOK.findall(t.lower())
    items = [(g, h(g), float(ld[h(g)])) for g in w] + [(a + " " + b, h(a + " " + b), float(ld[h(a + " " + b)])) for a, b in zip(w, w[1:])]
    tot = sum(v for _, _, v in items); r = d.set_index("doc").loc[doc]
    assert abs(tot - r.logw) < 1e-6 * max(1, abs(tot)), (tot, r.logw)
    first = w[:12]
    json.dump(dict(doc=doc, words=len(w), logw=tot, first_words=first,
                   first_items=[[g, b, round(v, 3)] for g, b, v in items[:12]] + [[g, b, round(v, 3)] for g, b, v in items[len(w):len(w) + 11]],
                   most_target=[[g, round(v, 3)] for g, _, v in sorted(set(items), key=lambda x: -x[2])[:6]],
                   most_pool=[[g, round(v, 3)] for g, _, v in sorted(set(items), key=lambda x: x[2])[:6]],
                   n_items=len(items), n_pos=sum(v > 0 for _, _, v in items), kept=doc in kept, text=t),
              open(os.path.join(OUT, f"dsir_example_{doc}.json"), "w"), indent=1)
    print("ok", len(w), tot)
