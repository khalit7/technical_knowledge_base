"""Lesson 14, after review v2 (CPU): (1) the Q/A rewrites' diversity with the forced tags removed (every "Question:" and
"Answer:" tag, with or without ** around it, is deleted before measuring; same 1,000 pages, seed 14, same measures as
diversity.py); (2) the meta-line check of leftover_meta.py run on the Q/A outputs; (3) the per-run seed spread of each
bits-per-byte measure pooled over our three recipes (2 seeds each, 3 degrees of freedom), to compare held-out FineWeb
rows with C4. Writes work/qa_extra.json."""
import glob, json, os, re, statistics, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diversity import measure, L
TAG = re.compile(r"\**\s*\b(?:Question|Answer)\b\s*:\s*\**")
pool = pd.read_parquet(f"{L}/gen/pool.parquet")
med = pd.read_parquet(f"{L}/gen/medium_docs.parquet").set_index("doc").text
qa = pd.read_parquet(f"{L}/gen/qa_docs.parquet").set_index("doc").text
common = set(pool.doc) & set(med.index) & set(qa.index)
pick = np.random.default_rng(14).permutation(np.array(sorted(common)))[:1000]   # as diversity.py
out = {"qa_notag": measure([TAG.sub(" ", qa[d]) for d in pick])}
out["qa_notag"]["tags_removed_per_doc_mean"] = round(float(np.mean([len(TAG.findall(qa[d])) for d in pick])), 2)
# (2) meta first lines on Q/A
PRE = re.compile(r"^\s*(?:(?:sure|certainly|of course)[!,.]?\s*)?\**(?:here(?:'s| is| are)\b[^\n]{0,80}?|paraphrase[d]?(?: version)?|rephrased(?: version)?)\s*\**\s*:\s*\**\s*\n", re.I)
df = pd.concat([pd.read_parquet(f, columns=["output", "finish"]) for f in sorted(glob.glob(f"{L}/gen/qa/shard_*.parquet"))])
df = df[df.finish != "length"]
first = df.output[~df.output.str.match(PRE)].str.strip().str.split("\n").str[0]
ann = first.str.match(r"^(?:\**\s*)?(?:certainly|sure|here|paraphras)", case=False)
summ = first.str.match(r"^(?:the (?:paragraph|passage|text) (?:discusses|describes|is|talks)|this paragraph)", case=False)
notq = ~first.str.contains(r"question", case=False)
out["qa_meta"] = dict(segments_kept=int(len(df)), meta_first_line=int((ann | summ).sum()), announcement=int(ann.sum()), summary=int(summ.sum()),
                      first_line_without_question=int(notq.sum()))
# (3) pooled per-run spreads
runs = {}
for p in sorted(glob.glob(f"{L}/w/runs/*/result.json")):
    r = json.load(open(p)); runs[p.split("/")[-2]] = r["final"]
sp = {}
for m in ["bpb_c4_domains", "bpb_fw_heldout", "bpb_wikipedia", "bpb_fineweb_edu"]:
    ss, df_ = 0.0, 0
    for rec in ["l14_real", "l14_med", "l14_two"]:
        v = [runs[f"{rec}_s{s}"][m] for s in (0, 1)]
        ss += statistics.variance(v); df_ += 1
    sp[m] = dict(pooled_per_run=round((ss / df_) ** 0.5, 5), dof=df_)
out["pooled_spreads_3recipes"] = sp
json.dump(out, open(f"{L}/work/qa_extra.json", "w"), indent=1); print(json.dumps(out, indent=1))
