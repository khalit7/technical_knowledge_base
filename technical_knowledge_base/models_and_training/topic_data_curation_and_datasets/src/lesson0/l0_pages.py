"""Pages of the raw pool (WARC 0 of the pool) and what the first pipeline did with each: the opening of lesson 0.
The raw pool is recipes.raw_texts: a random 6% of each WARC's trafilatura pages (numpy default_rng(0), WARCs in pool order);
WARC 0 is the first, so the first draws pick its pages. Fates: ids/first/per_warc/000.parquet (stages 1 to 4) and the
global stages' removed lists (exact_dedup, minhash). Text: short excerpts, e-mails and phone numbers masked.
usage (world venv, DC_WORLD set): python lesson0/l0_pages.py candidates | build   (build writes lesson0/l0_pages.json from CHOSEN)"""
import json, re, sys
from pathlib import Path
import numpy as np, pyarrow.parquet as pq
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'world'))
import world
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"); PHONE = re.compile(r"\+?\d[\d ()-]{7,}\d")
def mask(t): return PHONE.sub("[phone]", EMAIL.sub("[e-mail]", t))
def domain(u): return re.sub(r"^www\.", "", u.split("/")[2])
CHOSEN = [756, 1382, 16971, 6100, 11429]   # read by a person 2027-01-01: harmless, no personal data (only the domain shown)

def raw_pool_warc0():
    t = pq.read_table(world.path("pool", "warc", "000.parquet")).to_pandas()
    pick = np.random.default_rng(0).random(len(t)) < 0.06
    t = t[pick]
    return t[t.text.str.strip() != ""]

def fates():
    st = pq.read_table(world.path("ids", "first", "per_warc", "000.parquet")).to_pandas().set_index("doc")
    rm = {}
    for s in ("exact_dedup", "minhash", "quality"):
        r = pq.read_table(world.path("ids", "first", f"{s}.removed.parquet")).to_pandas()
        for d in r.doc[r.doc < 100000]: rm[int(d)] = s
    return st, rm

def fate(doc, st, rm):
    s = st.loc[doc]
    if s.stage: return s.stage, s.reason
    if doc in rm: return rm[doc], {"exact_dedup": "same text as a kept page", "minhash": "near duplicate of a kept page", "quality": "not in the quality top 10%"}[rm[doc]]
    return "kept", "kept by every stage"

if __name__ == "__main__":
    raw = raw_pool_warc0(); st, rm = fates()
    if sys.argv[1] == "candidates":
        from collections import Counter
        c = Counter(fate(int(d), st, rm)[0] for d in raw.doc); print(len(raw), "raw-pool pages in WARC 0", dict(c))
        for d, u, t in zip(raw.doc, raw.url, raw.text):
            f, why = fate(int(d), st, rm)
            if len(t) < 80: continue
            print(f"{int(d)}\t{f}\t{why}\t{domain(u)}\t{len(t)}\t{mask(t[:160])!r}")
    if sys.argv[1] == "build":
        from collections import Counter
        counts = dict(Counter(fate(int(d), st, rm)[0] for d in raw.doc))
        out = []
        for d in CHOSEN:
            r = raw[raw.doc == d].iloc[0]; f, why = fate(int(d), st, rm)
            lines = [mask(l.strip()) for l in r.text.splitlines() if l.strip()][:4]
            lines = [l if len(l) <= 150 else l[:150].rsplit(" ", 1)[0] + " ..." for l in lines]
            out.append({"doc": int(d), "domain": domain(r.url), "chars": len(r.text), "lines": lines, "stage": f, "reason": why,
                        "lang": st.loc[d].lang, "en_p": round(float(st.loc[d].en_p), 2)})
        (HERE / "l0_pages.json").write_text(json.dumps({"warc0_raw_pool_pages": len(raw), "fates": counts, "pages": out}, indent=1, ensure_ascii=False) + "\n"); print(len(out), "pages written")
