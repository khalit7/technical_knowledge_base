"""Run the per-page stages (URL filter, extraction check, language ID, rules) on one WARC of the pool.
Writes ids/<recipe>/per_warc/<ix>.parquet: one row per document with the stage that removed it ("" if kept),
the reason, language scores, and texts/<recipe>/<ix>.parquet with the edited text of every kept page.
usage: run_per_warc.py <ix> [<ix> ...]   (trafilatura text, recipe "first"; DC_KIND=wet for the WET text, recipe "first_wet")"""
import os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import world
from pipeline.url_filter import load_lists, url_filter
from pipeline.extract import extract_filter
from pipeline.language import load_lid, identify
from pipeline.rules import rules

KIND = os.environ.get("DC_KIND", "warc"); RECIPE = "first" if KIND == "warc" else "first_wet"
L, lid = load_lists(), load_lid()
for ix in map(int, sys.argv[1:]):
    out = world.path("ids", RECIPE, "per_warc", f"{ix:03d}.parquet")
    if os.path.exists(out): continue
    t0 = time.time(); rows, texts = [], []
    for d in world.read_docs(ix, KIND):
        r = dict(doc=d["doc"], stage="", reason="", lang="", lang_p=0.0, en_p=0.0, chars=len(d["text"]))
        ok, why = url_filter(d["url"], L)
        if not ok: r.update(stage="url", reason=why); rows.append(r); continue
        ok, why = extract_filter(d["text"])
        if not ok: r.update(stage="extract", reason=why); rows.append(r); continue
        r["lang"], r["lang_p"], r["en_p"] = identify(d["text"], lid)
        if r["en_p"] <= 0.65:
            r.update(stage="language", reason=f"not English ({r['lang']} {r['lang_p']:.2f})" if r["lang"] != "en" else f"English only {r['en_p']:.2f}")
            rows.append(r); continue
        text, why = rules(d["text"])
        if text is None: r.update(stage="rules", reason=why); rows.append(r); continue
        rows.append(r); texts.append(dict(doc=d["doc"], text=text))
    os.makedirs(os.path.dirname(out), exist_ok=True); os.makedirs(world.path("texts", RECIPE), exist_ok=True)
    pq.write_table(pa.Table.from_pylist(texts, schema=pa.schema([("doc", pa.int64()), ("text", pa.string())])),
                   world.path("texts", RECIPE, f"{ix:03d}.parquet"), compression="zstd")
    pq.write_table(pa.Table.from_pylist(rows), out + ".part"); os.replace(out + ".part", out)
    print(f"{ix} docs {len(rows)} kept {len(texts)} {time.time() - t0:.0f}s", flush=True)
