"""The opening's page, in its two forms, and the WARC-0 counts beside it. Chosen by hand from find_examples.py's
candidates (harmless, no personal data in the lines shown). Writes examples.json.
usage: python examples.py   (world venv; $DC_WORLD or ~/kb_data/data/world)"""
import json, os
import pyarrow.parquet as pq, pyarrow.compute as pc
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
DOC, IX = 4159, 0
wet = pq.read_table(f"{W}/pool/wet/{IX:03d}.parquet", columns=["doc", "url", "warc", "text"]).to_pylist()
page = [p for p in wet if p["doc"] == DOC][0]
fw = pq.read_table(f"{W}/curated/fineweb_2024-30_000_00000.parquet", columns=["url", "file_path", "text"])
fw = fw.filter(pc.ends_with(fw.column("file_path"), page["warc"] + ".warc.gz"))
fw_text = dict(zip(fw.column("url").to_pylist(), fw.column("text").to_pylist()))
rem = {}
for st in ["url", "language", "rules", "exact_dedup", "minhash"]:
    r = pq.read_table(f"{W}/ids/first_wet/{st}.removed.parquet").to_pandas(); r = r[(r.doc // 100000) == IX]
    rem.update({d: (st, why) for d, why in zip(r.doc, r.reason)})
kept = set(pq.read_table(f"{W}/ids/first_wet/minhash.kept.parquet").column("doc").to_numpy().tolist())
fw_kept_ours_rules = sum(1 for p in wet if p["url"] in fw_text and rem.get(p["doc"], ("",))[0] == "rules")
ours_kept_not_fw = sum(1 for p in wet if p["doc"] in kept and p["url"] not in fw_text)
both = sum(1 for p in wet if p["doc"] in kept and p["url"] in fw_text)
clean = lambda s: s.replace("\ue811", "").strip()
wet_lines = [clean(l) for l in page["text"].split("\n")]
out = dict(doc=DOC, warc_ix=IX, url_domain=page["url"].split("/")[2], removed_at=rem[DOC][0], reason=rem[DOC][1],
           wet_lines=len(wet_lines), wet_chars=len(page["text"]), wet_head=wet_lines[:14],
           fw_lines=len(fw_text[page["url"]].split("\n")), fw_head=fw_text[page["url"]].split("\n")[:2],
           warc0=dict(wet_pages=len(wet), fineweb_rows=len(fw_text), fineweb_kept_ours_removed_by_rules=fw_kept_ours_rules,
                      ours_kept_not_fineweb=ours_kept_not_fw, both=both))
json.dump(out, open(os.path.join(HERE, "examples.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
