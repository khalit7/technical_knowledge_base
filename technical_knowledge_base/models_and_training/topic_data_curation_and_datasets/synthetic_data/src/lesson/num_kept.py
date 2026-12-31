"""Lesson 14: share of a page's numbers and names that reappear in our Medium and Q/A rewrites (Qwen2.5-1.5B-Instruct),
counted exactly as the older page's scripts/analyze_rephrase.py counts them (NUM and CAP regexes, pooled over pages),
on the same 1,000 pool pages as diversity.py (seed 14), whole pages after cleaning. Also the median length ratio
(rewrite words / page words) with analyze_rephrase.py's word regex. CPU only.  usage: nice -n 15 python -B num_kept.py
Main figure: numbers of the source's KEPT segments only (segments whose output reached the 1,024-token cap are dropped
from the rewrite, so their numbers cannot reappear); whole-page figures are kept beside it.  Writes work/num_kept.json."""
import glob, json, os, re, statistics
import numpy as np, pandas as pd
L = os.path.expanduser(os.environ.get("L14_WORK", "~/kb_data/data/l14"))
W = re.compile(r"[A-Za-z]+(?:'[a-z]+)?|[0-9]+(?:[.,][0-9]+)?")
NUM = re.compile(r"\b\d+(?:[.,]\d+)?\b"); CAP = re.compile(r"(?<=[a-z,;] )[A-Z][a-z]+")

def main():
    pool = pd.read_parquet(f"{L}/gen/pool.parquet").set_index("doc").text
    st = {k: pd.read_parquet(f"{L}/gen/{k}_docs.parquet").set_index("doc").text for k in ("medium", "qa")}
    common = set(pool.index)
    for s in st.values(): common &= set(s.index)
    pick = np.random.default_rng(14).permutation(np.array(sorted(common)))[:1000]
    res = {"sample": {"docs": len(pick), "seed": 14, "model": "Qwen2.5-1.5B-Instruct"}, "styles": {}}
    seg = pd.read_parquet(f"{L}/gen/segments.parquet")
    for k, s in st.items():
        g = pd.concat([pd.read_parquet(f, columns=["doc", "seg", "finish"]) for f in sorted(glob.glob(f"{L}/gen/{k}/shard_*.parquet"))])
        kept = set(map(tuple, g[g.finish != "length"][["doc", "seg"]].values.tolist()))
        sk = seg[[(d, q) in kept for d, q in zip(seg.doc, seg.seg)]]
        kept_src = sk.sort_values(["doc", "seg"]).groupby("doc").text.apply(lambda x: "\n".join(x))
        knk = knt = 0
        for d in pick:
            sn = set(NUM.findall(kept_src.get(d, ""))); knt += len(sn); knk += sum(1 for x in sn if x in s[d])
        nk = nt = ck = ct = 0; lr = []
        for d in pick:
            src, out = pool[d], s[d]
            sn = set(NUM.findall(src)); nt += len(sn); nk += sum(1 for x in sn if x in out)
            sc = set(CAP.findall(src)); ct += len(sc); ck += sum(1 for x in sc if x in out)
            lr.append(len(W.findall(out)) / max(1, len(W.findall(src))))
        res["styles"][k] = dict(num_kept_kept_segments=round(knk / max(1, knt), 3), numbers_kept_segments=knt, num_kept=round(nk / max(1, nt), 3), numbers=nt, names_kept=round(ck / max(1, ct), 3), names=ct,
                                len_ratio=round(statistics.median(lr), 3))
    print(res); json.dump(res, open(f"{L}/work/num_kept.json", "w"), indent=1)

if __name__ == "__main__":
    main()
