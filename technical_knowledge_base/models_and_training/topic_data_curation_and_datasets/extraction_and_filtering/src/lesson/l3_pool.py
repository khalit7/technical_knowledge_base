"""Lesson 3: the three texts of the same WARCs through the same stages 1 to 4, counted.

For the WARCs listed in ~/kb_data/data/l3/S.json (those with all three texts), reads the per-WARC stage results:
  WET          $DC_WORLD/ids/first_wet/per_warc/<ix>.parquet   (the world's run_per_warc.py, DC_KIND=wet)
  trafilatura  $DC_WORLD/ids/first/per_warc/<ix>.parquet       (the world's run_per_warc.py)
  resiliparse  ~/kb_data/data/l3/shadow_resi/ids/first/per_warc/<ix>.parquet  (the same script on our resiliparse text)
and writes out/l3_pool.json: pages in, removed at each stage, kept, kept bytes; the overlap of the kept page sets;
FineWeb's rows of the same WARCs (matched by WARC record id) and the stage each text's pipeline removed them at;
the same for WARC 0 alone; token counts of the three recipes (~/kb_data/data/l3/recipes.json, from make_recipes.py).
usage (world venv): python l3_pool.py"""
import collections, json, os, re
import pyarrow.parquet as pq, pyarrow.compute as pc
W = os.path.expanduser("~/kb_data/data/world"); L3 = os.path.expanduser("~/kb_data/data/l3")
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f"{L3}/S.json"))["warcs"]
SRC = {"wet": f"{W}/ids/first_wet/per_warc", "traf": f"{W}/ids/first/per_warc", "resi": f"{L3}/shadow_resi/ids/first/per_warc"}
TXT = {"wet": f"{W}/texts/first_wet", "traf": f"{W}/texts/first", "resi": f"{L3}/shadow_resi/texts/first"}
STAGES = ["url", "extract", "language", "rules"]
names = json.load(open(f"{W}/meta/pool_warcs.json"))
fates, funnel, kbytes, reasons = {}, {}, {}, {}
for k in SRC:
    fates[k] = {}; f = collections.Counter(); b = 0
    for ix in S:
        t = pq.read_table(f"{SRC[k]}/{ix:03d}.parquet", columns=["doc", "stage", "reason"]).to_pydict()
        for d, s, r in zip(t["doc"], t["stage"], t["reason"]): fates[k][d] = s; f[s or "kept"] += 1; reasons.setdefault(k, {})[d] = r
        tx = pq.read_table(f"{TXT[k]}/{ix:03d}.parquet", columns=["text"]).column(0)
        b += int(pc.sum(pc.binary_length(pc.cast(tx, "binary"))).as_py() or 0)
    f["in"] = sum(f[s] for s in STAGES + ["kept"])
    funnel[k] = {s: f[s] for s in ["in"] + STAGES + ["kept"]}; kbytes[k] = b
    assert funnel[k]["in"] == len(fates[k])
kept = {k: {d for d, s in fates[k].items() if s == ""} for k in SRC}
def venn(sets):
    a, b, c = sets["wet"], sets["traf"], sets["resi"]
    return {"only_wet": len(a - b - c), "only_traf": len(b - a - c), "only_resi": len(c - a - b),
            "wet_traf": len((a & b) - c), "wet_resi": len((a & c) - b), "traf_resi": len((b & c) - a), "all3": len(a & b & c),
            "union": len(a | b | c)}
# FineWeb rows of the same WARCs, matched by record id to our doc ids
want = {names[ix]["warc"] + ".warc.gz": ix for ix in S}
rid2doc = {}
for ix in S:
    t = pq.read_table(f"{W}/pool/warc/{ix:03d}.parquet", columns=["record_id", "doc"]).to_pydict()
    rid2doc.update(zip(t["record_id"], t["doc"]))
fw = collections.defaultdict(list); unmatched = 0
f = pq.ParquetFile(f"{W}/curated/fineweb_2024-30_000_00000.parquet")
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg, columns=["id", "file_path"]).to_pydict()
    for rid, fp in zip(t["id"], t["file_path"]):
        ix = want.get(fp.rsplit("/", 1)[-1])
        if ix is None: continue
        d = rid2doc.get(rid)
        if d is None: unmatched += 1
        else: fw[ix].append(d)
def fw_fate(ixs):
    docs = [d for ix in ixs for d in fw[ix]]
    out = {"rows": len(docs)}
    for k in SRC:
        c = collections.Counter(fates[k].get(d, "missing") or "kept" for d in docs); out[k] = dict(c)
        # the rule that removed FineWeb's rows at the rule stage (the first rule to fire), most frequent first
        rr = collections.Counter(re.sub(r"[0-9.]+", "#", reasons[k][d]).split(" (")[0] for d in docs if fates[k].get(d) == "rules")
        out[k + "_rule_reasons"] = rr.most_common(6)
    return out
recipes = json.load(open(f"{L3}/recipes.json")) if os.path.exists(f"{L3}/recipes.json") else {}
out = dict(warcs=S, n_warcs=len(S), funnel=funnel, kept_bytes=kbytes, overlap=venn(kept),
           fineweb=dict(all=fw_fate(S), warc0=fw_fate([0]) if 0 in S else None, unmatched=unmatched), recipes=recipes)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(out, open(os.path.join(HERE, "out", "l3_pool.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
