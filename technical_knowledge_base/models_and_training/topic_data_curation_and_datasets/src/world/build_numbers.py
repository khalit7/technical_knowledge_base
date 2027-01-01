"""Collect every canonical number of the world into numbers.json and the browser's world_data.js.
Each number says which script and output it comes from. usage: build_numbers.py [--partial]"""
import json, os, re, sys, glob, hashlib, subprocess
import numpy as np, pandas as pd, pyarrow.parquet as pq
import world

PARTIAL = "--partial" in sys.argv
POOL = range(200)
N = {"_about": "Canonical numbers of the data curation world. Quote these, never memory. 'from' names the script that made each block.",
     "pool": {}, "pipeline": {}, "tokenizer": {}, "sparrow": {}, "recipes": {}, "runs": {}, "checks": {}, "labeller": {}, "sources": {}}

# ---------------------------------------------------------------- the pool
W = world.warcs()[:200]
have = [ix for ix in POOL if os.path.exists(world.path("ids", "first", "per_warc", f"{ix:03d}.parquet"))]
assert PARTIAL or len(have) == 200, f"{len(have)} of 200 WARCs processed"
per = {r: pd.concat([pd.read_parquet(world.path("ids", r, "per_warc", f"{ix:03d}.parquet")) for ix in have
                     if os.path.exists(world.path("ids", r, "per_warc", f"{ix:03d}.parquet"))]) for r in ("first", "first_wet")}
N["pool"] = {"from": "scripts/ingest_wet.py, scripts/extract_warc.py (in $DC_WORLD/scripts), meta/pool_warcs.json",
             "crawl": "CC-MAIN-2024-30", "warcs": len(have), "warc_ix": "0..199 of FineWeb v1.4.0 parquet data/CC-MAIN-2024-30/000_00000.parquet (353 WARCs, in its row order)",
             "html_pages": int(len(per["first"])), "wet_pages": int(len(per["first_wet"])),
             "extracted_chars_trafilatura": int(per["first"].chars.sum()), "wet_chars": int(per["first_wet"].chars.sum()),
             "fineweb_rows": int(sum(w["fineweb_rows"] for w in W if w["ix"] in have)), "fineweb_gpt2_tokens": int(sum(w["fineweb_tokens"] for w in W if w["ix"] in have))}

# ---------------------------------------------------------------- the funnel
LABEL = {"url": "1. URL filter", "extract": "2. Extraction", "language": "3. Language ID", "rules": "4. Rule filters",
         "exact_dedup": "5. Exact dedup", "minhash": "6. MinHash dedup", "quality": "7. Quality top 10%"}
def funnel(recipe):
    st = [{"stage": "pages", "label": "0. HTML pages" if recipe == "first" else "0. WET pages", "kept": None, "removed": 0}]
    p = per[recipe]; alive = len(p); st[0]["kept"] = alive
    for s in ["url", "extract", "language", "rules"]:
        g = p[p.stage == s]; alive -= len(g)
        rs = g.reason.str.replace(r" \(.*\)$", "", regex=True).str.replace(r"^not English$", "not English", regex=True)
        if s == "language": rs = g.reason.str.extract(r"^(not English \(\w+|English only)")[0].str.replace(r"not English \((\w+)", r"top language \1", regex=True).str.replace("English only", "English, score at most 0.65")
        top = rs.value_counts()
        st.append({"stage": s, "label": LABEL[s], "kept": int(alive), "removed": int(len(g)), "reasons": [[r, int(c)] for r, c in top.head(5).items()], "other": int(top.iloc[5:].sum())})
    for s in ["exact_dedup", "minhash", "quality"]:
        f = world.path("ids", recipe, f"{s}.kept.parquet")
        if not os.path.exists(f): break
        k, r = world.kept(recipe, s), world.removed(recipe, s)
        why = r.reason.str.replace(r" \d+(\.\d+)?", "", regex=True).value_counts()
        st.append({"stage": s, "label": LABEL[s], "kept": int(len(k)), "removed": int(len(r)), "reasons": [[x, int(c)] for x, c in why.head(3).items()], "other": int(why.iloc[3:].sum())})
    return st
N["pipeline"]["first"] = funnel("first"); N["pipeline"]["first_wet"] = funnel("first_wet")
N["pipeline"]["from"] = "pipeline/run_per_warc.py then pipeline/run_global.py"
for f in glob.glob(world.path("meta", "datatrove_compare_*.json")):
    N["checks"]["datatrove_" + os.path.basename(f)[18:-5]] = {k: v for k, v in json.load(open(f)).items() if k != "crosstab"}
for f in glob.glob(world.path("meta", "datatrove_minhash_compare_*.json")):
    N["checks"]["datatrove_minhash_" + os.path.basename(f)[26:-5]] = dict(json.load(open(f)), note="datatrove MinhashDedup (5-grams, 14 bands of 8) against ours on the exact-dedup survivors of the first 20 WARCs (WET text); they differ in hash functions and word splitting, so borderline pairs differ")

# FineWeb's rows against our first pipeline, page by page (joined on WARC-Record-ID)
def fineweb_join():
    ids = set()
    f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet")); warcs = {w["warc"] + ".warc.gz" for w in W if w["ix"] in have}
    for rg in range(f.metadata.num_row_groups):
        t = f.read_row_group(rg, columns=["id", "file_path"]).to_pandas()
        ids.update(t.id[t.file_path.str.rsplit("/", n=1).str[-1].isin(warcs)])
    m = pd.concat([pd.read_parquet(world.path("pool", "warc", f"{ix:03d}.parquet"), columns=["doc", "record_id"]) for ix in have])
    m = m[m.record_id.isin(ids)]
    out = {"fineweb_rows": len(ids), "found_in_our_html_pages": int(len(m))}
    p = per["first"].set_index("doc")
    st = p.loc[m.doc, "stage"]
    out["kept_by_our_per_page_stages"] = int((st == "").sum()); out["removed_by"] = {k: int(v) for k, v in st[st != ""].value_counts().items()}
    for s in ["exact_dedup", "minhash", "quality"]:
        fk = world.path("ids", "first", f"{s}.kept.parquet")
        if os.path.exists(fk): out[f"kept_after_{s}"] = int(np.isin(m.doc.to_numpy(), world.kept("first", s)).sum())
    ours = int((per["first"].stage == "").sum()); out["our_pages_after_rules"] = ours
    return out
N["checks"]["fineweb_page_by_page"] = fineweb_join()

# ---------------------------------------------------------------- tokens, tokenizer, sparrow, runs
import tokenizer as TK
N["tokenizer"] = {"from": "tokenizer.py", "vocab": 16384, "sha256": hashlib.sha256(open(TK.FILE, "rb").read()).hexdigest(),
                  "sample": TK.SAMPLE, "eot_id": TK.EOT}
for name in ["raw", "first", "first_noqual", "fineweb", "first_wet", "raw_wet", "first_wet_q", "first_r", "first_wet_r"]:
    b = world.path("tok", name + ".bin")
    if os.path.exists(b):
        idx = np.fromfile(world.path("tok", name + ".idx"), dtype=np.int64)
        N["recipes"][name] = {"tokens": int(os.path.getsize(b) // 2), "docs": int(len(idx) - 1), "epochs_at_160M": round(160e6 / (os.path.getsize(b) // 2), 2)}
runs = {}
for f in sorted(glob.glob(world.path("runs", "*", "result.json"))):
    r = json.load(open(f))
    if r["name"].startswith(("pilot", "det_")): continue
    runs[r["name"]] = {k: r[k] for k in ("recipe", "seed", "tokens", "steps", "epochs", "train_seconds", "total_seconds", "weights", "final")}
N["runs"] = runs
an = world.path("meta", "analysis.json")
if os.path.exists(an): N["analysis"] = json.load(open(an))
if os.path.exists(world.path("meta", "labeller_measure_wet.json")): N["labeller_on_wet_text"] = json.load(open(world.path("meta", "labeller_measure_wet.json")))
for f, key in [("labeller_measure.json", "labeller"), ("refs_overlap.json", "refs_overlap"), ("refs_sources.json", "refs_sources"), ("edu_source.json", "fineweb_edu")]:
    p = world.path("meta", f)
    if os.path.exists(p): N["labeller" if key == "labeller" else "sources"].__setitem__(key, json.load(open(p))) if key != "labeller" else N.__setitem__("labeller", json.load(open(p)))
json.dump(N, open(os.path.join(world.HERE, "numbers.json"), "w"), indent=1)
print("numbers.json written", len(json.dumps(N)) // 1024, "KB")

# ---------------------------------------------------------------- world_data.js for the browser
RECIPE_LOOK = {"raw": ("raw pool", "--c4"), "first": ("first pipeline", "--c1"), "first_noqual": ("first pipeline, no quality filter", "--c5"),
               "fineweb": ("FineWeb rows", "--c6"), "first_wet": ("first pipeline on WET text", "--mute"),
               # controls and WET variants (names in words, README "Names"; 2026-12-31)
               "first_wet_q": ("first pipeline on WET, quality top 10%", "--mute"), "raw_wet": ("raw pool on WET text", "--mute"),
               "first_r": ("random pages, size of first pipeline", "--mute"), "first_wet_r": ("random WET pages, size of WET top 10%", "--mute")}
assert all(r in RECIPE_LOOK for r in N["recipes"]), [r for r in N["recipes"] if r not in RECIPE_LOOK]   # no raw code reaches a reader
import eval as E
KEPT_TESTS = N.get("analysis", {}).get("kept_tests", [])
KEEP_METRICS = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu"] + [f"{t}_{k}" for t in KEPT_TESTS for k in ("acc", "pc", "cp")]
REF_LABEL = {"c4_domains": "C4, 100 domains", "wikipedia": "Wikipedia", "fineweb_edu": "FineWeb-Edu, another crawl"}
TEST_LABEL = {"hellaswag": "HellaSwag", "arc_easy": "ARC-Easy", "piqa": "PIQA", "sciq": "SciQ", "lambada": "LAMBADA", "winogrande": "Winogrande", "copa": "COPA"}
chance = N.get("analysis", {}).get("chance", {})
def mlook(m):
    if m.startswith("bpb_"): return {"label": "bits per byte on " + REF_LABEL[m[4:]], "better": "lower", "digits": 3}
    t, kind = m.rsplit("_", 1)
    d = {"label": TEST_LABEL[t] + {"acc": " accuracy", "pc": " probability of the right answer", "cp": " probability per character of the right answer"}[kind], "better": "higher", "digits": 3}
    if kind in ("acc", "pc") and t in chance: d["chance"] = chance[t]
    return d
DD = {"funnel": {}, "docs": {}, "runs": {}, "metrics": {m: mlook(m) for m in KEEP_METRICS}}
for r, note in [("first", "Pages of the pool's 200 WARCs (trafilatura's text). Bars to scale with the pages at the start."),
                ("first_wet", "The same stages on Common Crawl's WET text of the same 200 WARCs.")]:
    DD["funnel"][r] = {"stages": N["pipeline"][r], "note": note}
ex = world.path("meta", "examples.json")
if os.path.exists(ex):
    DD["docs"] = {k: {kk: v[kk] for kk in ("title", "where", "lines", "note")} for k, v in json.load(open(ex)).items()}
for name, r in sorted(runs.items()):
    if name != f"{r['recipe']}_s{r['seed']}": continue
    full = json.load(open(world.path("runs", name, "result.json")))
    lab, col = RECIPE_LOOK[r["recipe"]]
    DD["runs"].setdefault(r["recipe"], {"label": lab, "color": col, "seeds": []})["seeds"].append({
        "seed": r["seed"], "final": {m: round(r["final"][m], 4) for m in KEEP_METRICS},
        "evals": [dict({m: round(e[m], 4) for m in KEEP_METRICS}, tokens=e["tokens"]) for e in full["evals"]],
        "losses": [[s * full["batch_tokens"], l] for s, l in full["losses"][1::2]]})
js = "// Data of the data curation world (src/world/README.md), written by build_numbers.py. Do not edit by hand.\n" + \
     "window.DCW_DATA=" + json.dumps(DD, separators=(",", ":")) + ";\n"
open(os.path.join(world.HERE, "world_data.js"), "w").write(js)
print("world_data.js", len(js) // 1024, "KB")
