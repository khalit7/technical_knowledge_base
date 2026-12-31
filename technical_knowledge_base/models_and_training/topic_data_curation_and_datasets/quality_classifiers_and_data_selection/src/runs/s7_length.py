"""Why kept pages are long though the score is a mean: top-10% rate of our OH-2.5 + ELI5 classifier by page length,
and how often the clutter words it punishes most occur per page (a 20,000-page sample). Writes out/length.json."""
import json, pandas as pd
import os
OUT = os.path.expanduser("~/kb_data/data/l7/out")
s = pd.read_parquet(f"{OUT}/scores.parquet"); p = pd.read_parquet(f"{OUT}/pool.parquet", columns=["doc", "text", "ntok"])
B = [0, 200, 400, 800, 1600, 3200, 10**9]
m = s.merge(p[["doc", "ntok"]], on="doc"); q = m.ohe.quantile(0.9); m["b"] = pd.cut(m.ntok, B)
top = m.groupby("b", observed=True).ohe.apply(lambda x: float((x >= q).mean()))
W = {"©", "Copyright", "Skip", "Home"}
x = p.sample(20000, random_state=0); w = x.text.str.split()
x["c"] = w.map(lambda t: sum(v in W for v in t)); x["nw"] = w.map(len); x["b"] = pd.cut(x.ntok, B)
g = x.groupby("b", observed=True).agg(c=("c", "mean"), nw=("nw", "mean"))
res = {str(k): dict(top10_rate=top[k], clutter_per_page=float(g.c[k]), clutter_per_1000_words=float(1000 * g.c[k] / g.nw[k])) for k in top.index}
json.dump(res, open(f"{OUT}/length.json", "w"), indent=1); print(json.dumps(res, indent=1))
