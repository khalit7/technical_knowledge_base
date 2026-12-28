"""Lesson 4, step 4: every count the page prints about what language ID and each rule family remove.
Reads $L4/fates/*.parquet (fates.py), $L4/texts/c4/*.parquet, $L4/recipes.json (build_recipes.py) and, when present,
$L4/label_out.jsonl (label.py). Writes src/data/counts.json. Run with the world venv:
  L4=~/kb_data/data/l4/w DC_WORLD=$L4 python analyse.py"""
import json, math, os, sys
from collections import Counter
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
from pipeline.rules import duplicates, c4_lines
from datatrove.data import Document
from datatrove.pipeline.filters import C4QualityFilter
from datatrove.utils.text import TERMINAL_PUNCTUATION, split_into_words

L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
IX = range(0, 41)
f = pd.concat([pd.read_parquet(os.path.join(L4, "fates", f"{ix:03d}.parquet")) for ix in IX], ignore_index=True)
out = {"warcs": [0, 40], "n_warcs": len(IX)}
pct = lambda a, b: round(100 * a / b, 1)

# ---- the pages that reach language ID (after the URL filter and extraction)
out["pages"] = int(len(f)); out["tokens"] = int(f.tok.sum())
out["top_lang"] = [[k, int(v)] for k, v in f.lang.value_counts().head(10).items()]
out["n_labels"] = int(f.lang.nunique())
en_top = f[f.lang == "en"]; en = f[f.en_p > 0.65]
out["en_top"] = dict(pages=int(len(en_top)), tokens=int(en_top.tok.sum()))
out["en_065"] = dict(pages=int(len(en)), tokens=int(en.tok.sum()))
band = f[(f.lang == "en") & (f.en_p <= 0.65)]
out["band"] = dict(pages=int(len(band)), tokens=int(band.tok.sum()), median_chars=int(band.chars.median()),
                   median_chars_kept=int(en.chars.median()))
out["en_exactly_065"] = int((f.en_p == 0.65).sum())
# English score histogram (all pages; 20 bins of 0.05) and pages under 100 characters
h, _ = np.histogram(f.en_p, bins=np.linspace(0, 1, 21)); out["en_hist"] = h.tolist()
short = f[f.chars < 100]
out["short"] = dict(pages=int(len(short)), en_top=int((short.lang == "en").sum()), kept=int((short.en_p > 0.65).sum()))
for thr in (0.3, 0.5, 0.65, 0.8, 0.9, 0.99):
    out.setdefault("thresholds", []).append([thr, int((f.en_p > thr).sum()), int(f[f.en_p > thr].tok.sum())])

# ---- the rule families on English pages: first to fire (chain order) and alone
first = np.where(en.grep != "", "gopher_rep", np.where(en.gq != "", "gopher_q", np.where(en.c4 != "", "c4",
                 np.where(en.fw != "", "fineweb", "kept"))))
en = en.assign(first=first)
T = int(en.tok.sum()); N = len(en)
chain = {}
for g in ["gopher_rep", "gopher_q", "c4", "fineweb", "kept"]:
    s = en[en["first"] == g]
    chain[g] = dict(pages=int(len(s)), tokens=int(s.tok.sum()), reasons=[[k, int(v)] for k, v in
                    Counter(s[{"gopher_rep": "grep", "gopher_q": "gq", "c4": "c4", "fineweb": "fw"}[g]] if g != "kept" else []).most_common(6)])
k = en[en["first"].isin(["fineweb", "kept"])]          # pages C4 kept: tokens its line edits removed
chain["c4_line_edits_tokens"] = int((k.tok - k.c4_tok).sum())
kept = en[en["first"] == "kept"]; chain["kept"]["tokens_after_edits"] = int(kept.c4_tok.sum())
out["chain"] = chain; out["chain_total"] = dict(pages=N, tokens=T)
alone = {
    "gopher_rep": en.grep != "", "gopher_q": en.gq != "", "gopher": (en.grep != "") | (en.gq != ""),
    "c4": en.c4 != "", "fineweb": en.fw_alone != "", "c4_strict": en.c4s != "", "tp_pages": en.tp_tok == 0}
out["alone"] = {}
for g, m in alone.items():
    s = en[m]; out["alone"][g] = dict(pages=int(len(s)), tokens=int(s.tok.sum()), pct_pages=pct(len(s), N), pct_tokens=pct(s.tok.sum(), T))
c4k = en[en.c4 == ""]; out["alone"]["c4"]["line_tokens"] = int((c4k.tok - c4k.c4_tok).sum())
out["alone"]["c4"]["pct_tokens_with_lines"] = pct(out["alone"]["c4"]["tokens"] + out["alone"]["c4"]["line_tokens"], T)
tpk = en[en.tp_tok > 0]; out["alone"]["tp_pages"]["line_tokens"] = int((tpk.tok - tpk.tp_tok).sum())
out["alone"]["tp_pages"]["pct_tokens_with_lines"] = pct(out["alone"]["tp_pages"]["tokens"] + out["alone"]["tp_pages"]["line_tokens"], T)
c4sk = en[en.c4s == ""]; out["alone"]["c4_strict"]["pct_tokens_with_lines"] = pct(en[en.c4s != ""].tok.sum() + (c4sk.tok - c4sk.c4s_tok).sum(), T)

# ---- paper numbers against library defaults
def c4_paper(text):
    d = Document(text=text, id="x"); r = C4QualityFilter(filter_no_terminal_punct=False, min_num_sentences=3, min_words_per_line=5).filter(d)
    return r is True
gp = en[(en.grep == "") & (en.gq == "")]
lid_texts = {}
for ix in IX:
    t = pd.read_parquet(os.path.join(L4, "texts", "lid", f"{ix:03d}.parquet"))
    want = set(gp.doc[gp.doc // 100000 == ix])
    lid_texts.update({d: x for d, x in zip(t.doc, t.text) if d in want})
paper_keep = {d: c4_paper(lid_texts[d]) for d in gp.doc}
lib_keep = dict(zip(gp.doc, gp.c4 == ""))
out["c4_swap"] = dict(pages=int(len(gp)), lib_kept=int(sum(lib_keep.values())), paper_kept=int(sum(paper_keep.values())),
                      paper_only=int(sum(paper_keep[d] and not lib_keep[d] for d in gp.doc)),
                      lib_only=int(sum(lib_keep[d] and not paper_keep[d] for d in gp.doc)))
dup = en[(en.grep == "") & (en.gq == "") & (en.c4 == "") & (en.fw == "fineweb: characters in duplicate lines")]   # first failure in the chain
c4t = {}
for ix in IX:
    t = pd.read_parquet(os.path.join(L4, "texts", "c4", f"{ix:03d}.parquet"))
    want = set(dup.doc[dup.doc // 100000 == ix]); c4t.update({d: x for d, x in zip(t.doc, t.text) if d in want})
def fw_rest(text):   # the FineWeb rules after the duplicated-line one, unchanged
    return text.count("\n") / len(split_into_words(text)) > 0.3
saved = [d for d in dup.doc if duplicates([l for l in c4t[d].split("\n") if l.strip()])[1] / len(c4t[d].replace("\n", "")) <= 0.1 and not fw_rest(c4t[d])]
out["fw_dup"] = dict(dropped_at_001=int(len(dup)), tokens_at_001=int(dup.tok.sum()), kept_at_01=len(saved),
                     tokens_kept_at_01=int(en[en.doc.isin(saved)].c4_tok.sum()))
W = os.path.expanduser("~/kb_data/data/world")
pw = pd.concat([pd.read_parquet(os.path.join(W, "ids", "first", "per_warc", f"{ix:03d}.parquet"), columns=["stage", "reason"]) for ix in IX])
out["url"] = dict(html_pages=int(len(pw)), removed=int((pw.stage == "url").sum()), extract_removed=int((pw.stage == "extract").sum()),
                  reasons=[[k, int(v)] for k, v in pw[pw.stage == "url"].reason.value_counts().items()])
out["recipes"] = json.load(open(os.path.join(L4, "recipes.json"))) if os.path.exists(os.path.join(L4, "recipes.json")) else None

# ---- labels: wrong-drop shares (Wilson 95%) and the rule-invention histograms
lab = os.path.join(L4, "label_out.jsonl")
if os.path.exists(lab):
    L = pd.DataFrame([json.loads(l) for l in open(lab)])
    def wilson(k, n, z=1.96):
        if n == 0: return [0, 0]
        p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
        return [round((c - r) / d, 3), round((c + r) / d, 3)]
    out["labels"] = {}
    for g, s in L.groupby("group"):
        n = int(s.verdict.notna().sum()); good = int((s.verdict == "GOOD").sum())
        out["labels"][g] = dict(n=n, good=good, junk=n - good, unparsed=int(s.verdict.isna().sum()), good_share=round(good / n, 3) if n else None,
                                ci=wilson(good, n))
    def stats(text):   # as fates.py computes them, on the C4-edited text
        lines = [l for l in text.split("\n") if l.strip()]
        if not lines: return dict(st_punct=0.0, st_short=1.0, st_dup=0.0, st_nl=0.0, st_digit=0.0, st_upper=0.0)
        words = split_into_words(text); letters = sum(c.isalpha() for c in text) or 1
        return dict(st_punct=sum(l.endswith(tuple(TERMINAL_PUNCTUATION)) for l in lines) / len(lines),
                    st_short=sum(len(l) <= 30 for l in lines) / len(lines),
                    st_dup=duplicates(lines)[1] / max(1, len(text.replace("\n", ""))),
                    st_nl=text.count("\n") / max(1, len(words)),
                    st_digit=sum(c.isdigit() for c in text) / max(1, len(text)),
                    st_upper=sum(c.isupper() for c in text) / letters)
    md = set(L[L.group == "method"].doc); mt = {}
    for ix in sorted({d // 100000 for d in md}):
        t = pd.read_parquet(os.path.join(L4, "texts", "c4", f"{ix:03d}.parquet")); mt.update({d: x for d, x in zip(t.doc, t.text) if d in md})
    S = pd.DataFrame([dict(doc=d, **stats(x)) for d, x in mt.items()])
    m = L[(L.group == "method") & L.verdict.notna()].merge(S, on="doc").merge(en[["doc", "fw"]], on="doc")
    bins = dict(st_punct=np.linspace(0, 1, 21), st_short=np.linspace(0, 1, 21), st_dup=np.linspace(0, 0.2, 21),
                st_nl=np.linspace(0, 0.5, 21), st_digit=np.linspace(0, 0.3, 21), st_upper=np.linspace(0, 0.3, 21))
    out["method"] = dict(n=int(len(m)), good=int((m.verdict == "GOOD").sum()), junk=int((m.verdict == "JUNK").sum()), hist={})
    for st, b in bins.items():
        g = np.histogram(m[m.verdict == "GOOD"][st].clip(b[0], b[-1]), bins=b)[0].tolist()
        j = np.histogram(m[m.verdict == "JUNK"][st].clip(b[0], b[-1]), bins=b)[0].tolist()
        out["method"]["hist"][st] = dict(edges=[round(x, 3) for x in b], good=g, junk=j)
    out["method"]["fw_dropped"] = dict(good=int(((m.fw != "") & (m.verdict == "GOOD")).sum()), junk=int(((m.fw != "") & (m.verdict == "JUNK")).sum()))
json.dump(out, open(os.path.join(HERE, "..", "data", "counts.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("pages", "en_top", "en_065", "band", "chain_total", "alone", "c4_swap", "fw_dup")}, indent=1))
