"""Lesson 7, step 6: what the three classifiers (DCLM's published one, our OH-2.5 + ELI5, our Wikipedia) do on the pool.
Writes out/analysis.json: Spearman between scores, overlaps of their top-10% page sets (pages), the "marked by either, by both"
share (Nemotron-CC Table 8's measure), DCLM's published cut on our pool, score quantiles, median page length of each pick,
keep rate by top-level domain, and a histogram of each score (log10) for the figure."""
import os, json
import numpy as np, pandas as pd
from scipy.stats import spearmanr
OUT = os.path.expanduser("~/kb_data/data/l7/out")
p = pd.read_parquet(f"{OUT}/pool.parquet", columns=["doc", "ntok"]).merge(pd.read_parquet(f"{OUT}/scores.parquet"), on="doc")
p = p.merge(pd.read_parquet(f"{OUT}/urls.parquet"), on="doc")
N = len(p); K = round(N * 0.10)
def top(col):
    o = np.lexsort((p.doc.to_numpy(), -p[col].to_numpy())); m = np.zeros(N, bool); m[o[:K]] = True; return m
T = {c: top(c) for c in ("dclm", "ohe", "wiki")}
A = {"pages": N, "top10_pages": K, "spearman": {}, "jaccard_top10": {}, "both_of_either_top10": {}}
for a, b in (("dclm", "ohe"), ("dclm", "wiki"), ("ohe", "wiki")):
    A["spearman"][f"{a}_{b}"] = float(spearmanr(p[a], p[b]).statistic)
    inter = int((T[a] & T[b]).sum()); uni = int((T[a] | T[b]).sum())
    A["jaccard_top10"][f"{a}_{b}"] = dict(both=inter, either=uni, share=inter / uni)
rand_j = 0.1 * 0.1 / (0.1 + 0.1 - 0.01); A["jaccard_random_top10"] = rand_j
all3 = T["dclm"] & T["ohe"] & T["wiki"]; any3 = T["dclm"] | T["ohe"] | T["wiki"]
A["all_three"] = dict(both=int(all3.sum()), either=int(any3.sum()))
s = p.dclm.to_numpy()
A["dclm_cut_0_018112"] = dict(pages=int((s >= 0.018112).sum()), share=float((s >= 0.018112).mean()),
                             tokens=int(p.ntok[s >= 0.018112].sum()), tokens_share=float(p.ntok[s >= 0.018112].sum() / p.ntok.sum()))
A["quantiles"] = {c: {str(q): float(np.quantile(p[c], q)) for q in (0.5, 0.7, 0.9, 0.95, 0.99)} for c in ("dclm", "ohe", "wiki")}
A["share_above_half"] = {c: float((p[c] > 0.5).mean()) for c in ("dclm", "ohe", "wiki")}
A["median_ntok"] = {"pool": float(p.ntok.median()), **{c: float(p.ntok[T[c]].median()) for c in T}}
A["top10_tokens"] = {c: int(p.ntok[T[c]].sum()) for c in T}
p["tld"] = p.url.str.extract(r"https?://[^/:]*\.([a-z]+)(?:[:/]|$)")[0]
tl = {}
for c in T:
    g = pd.DataFrame({"tld": p.tld, "k": T[c]}).groupby("tld").k.agg(["size", "mean"])
    tl[c] = g
keep = [t for t in ("com", "org", "net", "uk", "au", "ca", "nz", "ie", "us", "in", "edu", "gov", "io") if t in tl["dclm"].index]
A["tld"] = {t: dict(pages=int(tl["dclm"].loc[t, "size"]), **{c: float(tl[c].loc[t, "mean"]) for c in T}) for t in keep}
# histogram of log10 score (DCLM's model and ours) with 40 bins from -6 to 0
bins = np.linspace(-6, 0, 41)
A["hist_log10"] = {"edges": bins.tolist(), **{c: np.histogram(np.log10(np.clip(p[c], 1e-6, 1)), bins)[0].tolist() for c in T}}
A["top10_cut"] = {c: float(np.sort(p[c].to_numpy())[::-1][K - 1]) for c in T}
json.dump(A, open(f"{OUT}/analysis.json", "w"), indent=1)
print(json.dumps({k: A[k] for k in ("spearman", "jaccard_top10", "all_three", "dclm_cut_0_018112", "median_ntok", "top10_tokens", "top10_cut", "share_above_half")}, indent=1))
for t in keep: print(t, A["tld"][t])
