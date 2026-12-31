"""Why a rank correlation of 0.78 fits only 33% shared top picks: Spearman over all pages and over the pages
either DCLM's or our OH-2.5 + ELI5 classifier puts in its top 10%. Writes out/rank.json."""
import json, os, pandas as pd
from scipy.stats import spearmanr
OUT = os.path.expanduser("~/kb_data/data/l7/out")
s = pd.read_parquet(f"{OUT}/scores.parquet")
u = s[(s.dclm >= s.dclm.quantile(0.9)) | (s.ohe >= s.ohe.quantile(0.9))]
res = dict(all=float(spearmanr(s.dclm, s.ohe).correlation), union_top10_pages=len(u), union_top10=float(spearmanr(u.dclm, u.ohe).correlation))
json.dump(res, open(f"{OUT}/rank.json", "w"), indent=1); print(res)
