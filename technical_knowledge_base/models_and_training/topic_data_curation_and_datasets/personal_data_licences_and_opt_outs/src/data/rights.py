"""What our pages say about their own rights: share of first_wet pages whose text contains
  reserved:  "all rights reserved" (any case)
  notice:    a copyright notice: the sign (C) in a circle, "copyright", or "(c) <year>"
  cc:        a Creative Commons licence named: "creative commons", "CC BY", "CC-BY", "CC0", "creativecommons.org"
  public:    "public domain"
(Pages are WET text, so footers are included.) usage: world venv python rights.py -> work/rights.json"""
import os, sys, re, json, multiprocessing as mp
import pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
P = dict(reserved=re.compile(r"all rights reserved", re.I), notice=re.compile(r"\u00a9|\bcopyright\b|\(c\)\s*\d{4}", re.I),
         cc=re.compile(r"creative\s*commons|\bCC[- ]BY\b|\bCC0\b|creativecommons\.org", re.I), public=re.compile(r"public domain", re.I))


def one(ix):
    keep = set(world.kept("first_wet", "minhash").tolist())
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc", "text"])
    c = dict(pages=0, **{k: 0 for k in P}, any_notice=0, cc_and_reserved=0)
    for d, x in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if d not in keep: continue
        c["pages"] += 1; h = {k: bool(r.search(x)) for k, r in P.items()}
        for k in P: c[k] += h[k]
        c["any_notice"] += h["reserved"] or h["notice"]; c["cc_and_reserved"] += h["cc"] and h["reserved"]
    return c


if __name__ == "__main__":
    tot = {}
    with mp.Pool(5) as p:
        for c in p.imap(one, range(200)):
            for k, v in c.items(): tot[k] = tot.get(k, 0) + v
    assert tot["pages"] == 208398
    json.dump(tot, open(os.path.expanduser("~/kb_data/data/l10/work/rights.json"), "w"), indent=1); print(tot)
