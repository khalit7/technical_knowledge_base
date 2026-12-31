"""Lesson 9: read the pool scan (scan.py's output) and write
  out/scan_summary.json   pages and words scanned; per collection and rule: flagged pages, pairs, items, by test;
                          the fate in the WET pipeline of every flagged pool page; the pairs themselves
  gen/pairs_to_label.json every pair flagged by a rule, with an excerpt of the page around the longest match (for gen.py)
Rules (an item counts as found in a page when):
  13-gram  GPT-3: the page shares a 13-gram with the item                     (longest >= 13)
  tulu     Tulu 3: more than 50% of the item's tokens lie in shared 8-grams   (cov8 > 0.5)
  longest  ConTAM-style longest match: one shared run covers at least half the item, and at least 8 tokens"""
import sys, os, json, re, glob, unicodedata
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as I, world
L9 = os.path.expanduser("~/kb_data/data/l9"); OUT = f"{L9}/out"; os.makedirs(OUT, exist_ok=True)
ITEMS = I.items(); TOK = [I.norm(x["text"]) for x in ITEMS]
RULES = {"13-gram": lambda d: d.longest >= 13, "tulu": lambda d: d.cov8 > 0.5,
         "longest": lambda d: d.longest >= np.maximum(8, d.item_len / 2)}


def load(kind):
    fs = sorted(glob.glob(f"{L9}/scan/{kind}_*.parquet"))
    meta = [json.load(open(f[:-8] + ".json")) for f in fs]
    d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    d["item_len"] = [len(TOK[i]) for i in d["item"]]
    return d, dict(parts=len(fs), pages=sum(m["pages"] for m in meta), words=sum(m["words"] for m in meta))


def words_with_offsets(text):
    out = []
    for m in re.finditer(r"[^\W_]+", text):
        t = unicodedata.normalize("NFKD", m.group(0).lower()); t = "".join(c for c in t if not unicodedata.combining(c))
        for w in re.findall(r"[a-z0-9]+", t): out.append((w, m.start(), m.end()))
    return out


def best_span(text, item):
    """char span of the page covering the longest run of item tokens found consecutively in the page"""
    ws = words_with_offsets(text); w = [x[0] for x in ws]; it = TOK[item]
    best = (0, 0, 0)
    pos = {}
    for q in range(len(it) - 7): pos.setdefault(tuple(it[q:q + 8]), []).append(q)
    for p in range(len(w) - 7):
        for q in pos.get(tuple(w[p:p + 8]), []):
            r = 8
            while p + r < len(w) and q + r < len(it) and w[p + r] == it[q + r]: r += 1
            if r > best[0]: best = (r, p, q)
    r, p, q = best
    if r == 0: return None
    return ws[p][1], ws[p + r - 1][2]


def page_text(kind, doc):
    if kind == "wet":
        ix = int(doc) // 100000
        t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "text"], filters=[("doc", "=", int(doc))]).to_pylist()
        return t[0]["text"]
    if kind == "first_wet":
        ix = int(doc) // 100000
        return pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), filters=[("doc", "=", int(doc))]).to_pylist()[0]["text"]
    rg, n = map(int, doc.split(":"))
    f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet"))
    return f.read_row_group(rg, columns=["text"]).column(0)[n].as_py()


def fate(docs):
    """stage of the WET pipeline at which each pool page left, or 'kept' (in the recipe sparrow trains on)"""
    out = {}
    for st in ["url", "language", "rules", "exact_dedup", "minhash"]:
        rem = set(world.removed("first_wet", st).doc.tolist())
        for d in docs:
            if d not in out and d in rem: out[d] = st
    kept = set(world.kept("first_wet", "minhash").tolist())
    for d in docs:
        if d not in out: out[d] = "kept" if d in kept else "not reached"
    return out


if __name__ == "__main__":
    S, pairs = {}, []
    for kind in ["wet", "first_wet", "fineweb"]:
        if not glob.glob(f"{L9}/scan/{kind}_*.json"): continue
        d, meta = load(kind); S[kind] = dict(meta, pairs_any8=int(len(d)), pages_any8=int(d.doc.nunique()), rules={})
        flag = np.zeros(len(d), bool)
        for r, f in RULES.items():
            m = f(d).to_numpy(); flag |= m
            S[kind]["rules"][r] = dict(pages=int(d[m].doc.nunique()), pairs=int(m.sum()), items=int(d[m]["item"].nunique()),
                                       pages_by_test=d[m].groupby("test").doc.nunique().to_dict(), items_by_test=d[m].groupby("test")["item"].nunique().to_dict())
        S[kind]["any_rule"] = dict(pages=int(d[flag].doc.nunique()), pairs=int(flag.sum()), items=int(d[flag]["item"].nunique()))
        f = d[flag].copy(); f["kind"] = kind
        for r, fn in RULES.items(): f["rule_" + r] = fn(f)
        pairs.append(f)
    P = pd.concat(pairs, ignore_index=True)
    if "wet" in S:
        fw = fate([int(x) for x in P[P.kind == "wet"].doc.unique()])
        P["fate"] = [fw.get(int(x)) if k == "wet" else "" for k, x in zip(P.kind, P.doc)]
        S["wet"]["fate_of_flagged_pages"] = pd.Series({int(x): fw[int(x)] for x in P[P.kind == "wet"].doc.unique()}).value_counts().to_dict()
    rows = []
    for i, r in enumerate(P.itertuples()):
        t = page_text(r.kind, r.doc); sp = best_span(t, r.item)
        a, b = sp if sp else (0, 0)
        ex = t[max(0, a - 400):b + 400]
        rows.append(dict(id=i, kind=r.kind, doc=r.doc, url=r.url, item=int(r.item), test=r.test, k=int(r.k), n8=int(r.n8), cov8=float(r.cov8),
                         longest=int(r.longest), item_len=int(r.item_len), doc_tokens=int(r.doc_tokens), fate=P.loc[r.Index, "fate"] if "fate" in P else "",
                         rules=[x for x in RULES if P.loc[r.Index, "rule_" + x]],
                         item_text=ITEMS[r.item]["question"] + "\nAnswer: " + ITEMS[r.item]["answer"], excerpt=ex, span=[a - max(0, a - 400), b - max(0, a - 400)]))
    json.dump(rows, open(f"{L9}/gen/pairs_to_label.json", "w"), ensure_ascii=False, indent=0)
    S["pairs"] = len(rows)
    json.dump(S, open(f"{OUT}/scan_summary.json", "w"), indent=1)
    print(json.dumps({k: (v if k == "pairs" else {kk: vv for kk, vv in v.items() if kk != "rules"}) for k, v in S.items()}, indent=1))
    for k, v in S.items():
        if k != "pairs": print(k, json.dumps(v["rules"]))
