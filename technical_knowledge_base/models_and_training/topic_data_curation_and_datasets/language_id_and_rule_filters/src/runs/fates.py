"""Lesson 4, step 1: every page's fate under each rule family, one WARC at a time (trafilatura text of the pool).
Uses the world's pipeline code unchanged (src/world/pipeline/rules.py, language scores already computed by
run_per_warc.py) and datatrove's C4QualityFilter for the C4 variants the world does not run.

For each page that passed the URL filter and extraction, writes one row to $L4/fates/<ix>.parquet:
  doc, chars, tok (sparrow tokens of the text), lang, lang_p, en_p (the world's language scores),
  grep, gq      Gopher repetition / Gopher quality reason on the page's text ("" = passes)
  c4, c4_tok    C4 without terminal punctuation (the world's c4_lines): reason, tokens left after its line edits
  fw, fw_alone  FineWeb's rules on the C4-edited text (as the pipeline runs them) / on the unedited text
  c4s, c4s_tok  C4 as in the T5 paper, with the terminal-punctuation line rule (datatrove's defaults)
  tp_tok        tokens left when ONLY the terminal-punctuation line rule runs (0: nothing left, page dropped)
  st_*          statistics for the rule-invention section, on the C4-edited text. As run, these columns were kept only in
                the WARCs whose first row had them (Table.from_pylist takes its columns from the first row); analyse.py
                recomputes them from the c4 texts for the pages it uses.
and per recipe the texts it would train on ($L4/texts/<recipe>/<ix>.parquet), before dedup:
  none  every page (any language)          lid   English above 0.65
  gopher  lid + both Gopher families        c4   gopher + C4 without terminal punctuation (edited text)
  all   c4 + FineWeb's rules (= the world's stages 1 to 4)   tp   lid + terminal-punctuation lines only
usage: L4=~/kb_data/data/l4/w DC_WORLD=$L4 python fates.py <ix> [<ix> ...]"""
import os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
import world
from pipeline.rules import gopher_repetition, gopher_quality, c4_lines, fineweb_quality, duplicates
from datatrove.data import Document
from datatrove.pipeline.filters import C4QualityFilter
from datatrove.utils.text import TERMINAL_PUNCTUATION, split_into_words
import tokenizer as TK

WORLD = os.path.expanduser("~/kb_data/data/world")
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
RECIPES = ["none", "lid", "gopher", "c4", "all", "tp"]
strict = C4QualityFilter()                                   # T5's C4: terminal punctuation on, datatrove's defaults
tp_only = C4QualityFilter(filter_no_terminal_punct=True, remove_citations=False, min_num_sentences=-1,
                          min_words_per_line=-1, max_word_length=-1, filter_lorem_ipsum=False, filter_javascript=False,
                          filter_curly_bracket=False, filter_policy=False)
tok = TK.load()
ntok = lambda texts: [len(e.ids) for e in tok.encode_batch(texts)] if texts else []


def c4_variant(f, text):
    d = Document(text=text, id="x"); r = f.filter(d)
    return ("", d.text) if r is True else (r[1] if isinstance(r, tuple) else "removed", "")


def stats(text):
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines: return dict(st_punct=0.0, st_short=1.0, st_dup=0.0, st_nl=0.0, st_digit=0.0, st_upper=0.0)
    words = split_into_words(text); letters = sum(c.isalpha() for c in text) or 1
    return dict(st_punct=sum(l.endswith(tuple(TERMINAL_PUNCTUATION)) for l in lines) / len(lines),
                st_short=sum(len(l) <= 30 for l in lines) / len(lines),
                st_dup=duplicates(lines)[1] / max(1, len(text.replace("\n", ""))),
                st_nl=text.count("\n") / max(1, len(words)),
                st_digit=sum(c.isdigit() for c in text) / max(1, len(text)),
                st_upper=sum(c.isupper() for c in text) / letters)


for ix in map(int, sys.argv[1:]):
    out = os.path.join(L4, "fates", f"{ix:03d}.parquet")
    if os.path.exists(out): continue
    t0 = time.time()
    per = pq.read_table(os.path.join(WORLD, "ids", "first", "per_warc", f"{ix:03d}.parquet")).to_pandas().set_index("doc")
    docs = world.read_docs(ix, "warc", ("doc", "text"))
    rows, texts = [], {r: [] for r in RECIPES}
    for d in docs:
        doc, text = d["doc"], d["text"]
        f = per.loc[doc]
        if f.stage in ("url", "extract"): continue
        r = dict(doc=doc, chars=len(text), lang=f.lang, lang_p=float(f.lang_p), en_p=float(f.en_p), grep="", gq="", c4="",
                 c4_text="", fw="", fw_alone="", c4s="", c4s_text="", tp_text="")
        texts["none"].append((doc, text))
        if r["en_p"] > 0.65:
            texts["lid"].append((doc, text))
            r["grep"] = gopher_repetition(text) or ""
            r["gq"] = gopher_quality(text) or ""
            edited, why = c4_lines(text); r["c4"] = why or ""; r["c4_text"] = edited or ""
            if edited is not None: r["fw"] = fineweb_quality(edited) or ""; r.update(stats(edited))
            r["fw_alone"] = fineweb_quality(text) or ""
            r["c4s"], r["c4s_text"] = c4_variant(strict, text)
            _, r["tp_text"] = c4_variant(tp_only, text)
            if r["tp_text"].strip(): texts["tp"].append((doc, r["tp_text"]))
            if not (r["grep"] or r["gq"]):
                texts["gopher"].append((doc, text))
                if not r["c4"]:
                    texts["c4"].append((doc, edited))
                    if not r["fw"]: texts["all"].append((doc, edited))
            # the world's own verdict must match ours for the full chain
            assert (f.stage == "") == bool(not (r["grep"] or r["gq"] or r["c4"] or r["fw"])), (ix, doc, f.stage, f.reason)
        rows.append(r)
    for r, n, n4, ns, nt in zip(rows, ntok([x["text"] for x in docs if per.loc[x["doc"]].stage not in ("url", "extract")]),
                                ntok([r["c4_text"] for r in rows]), ntok([r["c4s_text"] for r in rows]), ntok([r["tp_text"] for r in rows])):
        r["tok"], r["c4_tok"], r["c4s_tok"], r["tp_tok"] = n, n4 if r["c4_text"] else 0, ns if r["c4s_text"] else 0, nt if r["tp_text"].strip() else 0
        for k in ("c4_text", "c4s_text", "tp_text"): del r[k]
    for name in RECIPES:
        os.makedirs(os.path.join(L4, "texts", name), exist_ok=True)
        pq.write_table(pa.table({"doc": pa.array([d for d, _ in texts[name]], pa.int64()), "text": [t for _, t in texts[name]]}),
                       os.path.join(L4, "texts", name, f"{ix:03d}.parquet"), compression="zstd")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows), out + ".part"); os.replace(out + ".part", out)
    print(ix, "pages", len(rows), {k: len(v) for k, v in texts.items()}, f"{time.time() - t0:.0f}s", flush=True)
