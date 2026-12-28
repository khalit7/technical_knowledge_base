"""Copies the older pages' units this lesson took over into its parts (run once, 2026-12-28; rerun only to refresh).
Source: git HEAD of the course at 8af9c10ea, unpacked read-only in ~/kb_data/data/l6/old (never the live folders, which
lesson 5's author is rebuilding). What is copied, with its source id:
  deduplication/ Reading: rd-mh (3, MinHash and LSH: stg-mh, rd-var, Band designer, 2,000 families, real tool),
    rd-uf (4, union-find: stg-uf, 31 clusters, components at scale), rd-sim (5, SimHash), rd-sem (8, semantic dedup),
    rd-scale (9, dedup at scale: calculator incl. MinHash memory, published costs)   -> parts/36_tab_adv_*.html (Advanced)
  root Dedup lab tab (t-dedup, dd-s0 to dd-s10)                                       -> parts/38_tab_dd_*.html
  their scripts and data                                                              -> parts/4*_js_*.js
Edits: headings renumbered A1 to A5; pointers to sections of the old page that went to lesson 5 reworded; '#t-read' scopes
of the old scripts changed to the tab that now holds them; the root lab's links to tabs this page lacks made plain text."""
import os, re, shutil
OLD = os.path.expanduser("~/kb_data/data/l6/old/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets")
DP, RT = OLD + "/deduplication/src/parts", OLD + "/src/parts"
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "parts")
NOTE = ('<p class="nm-old">From the older deduplication page (built 2026-10 and 2026-11): its running example is one WARC file of the '
        'same crawl (run0: datatrove 0.10.1 with FineWeb\'s settings, 20,991 responses, 2,692 documents after filters), measured on an '
        'Apple M1 Pro; its labels were made by one agent reader (Claude). Counts transfer; timings do not.</p>')


def rd(f): return open(os.path.join(DP, f)).read()


def fix(s):
    s = s.replace("(rehydration, section 10)", "(rehydration, this lesson's section 7)")
    s = s.replace("does not; section 10)", "does not; the Dedup lab tab's table of settings that need more hashes)")
    assert "section 10" not in s, "an older pointer to section 10 is left"
    # review round 1 (2026-12-28): the older page's arithmetic and dates
    s = s.replace("112 GB for 10<sup>9</sup> documents", "896 GB for 10<sup>9</sup> documents")
    s = s.replace("112 hashes: 112 GB per 10<sup>9</sup> documents", "112 hashes: 896 GB per 10<sup>9</sup> documents")
    s = s.replace("Lee et al. 2021", "Lee et al. 2022").replace("Lee et al. (2021)", "Lee et al. (2022)")
    s = s.replace("in the {{Method comparer|#t-cmp}}", "in lesson 5's Method comparer tab ({{Exact deduplication: hashes of documents and lines|n:3f95c17b0d0d8171ac17e43ab5ea276f}})").replace("(root lab)", "(Dedup lab tab)")
    s = s.replace("root lab", "Dedup lab tab").replace("run with <code>sh src/scripts/run_pending.sh d4-fwedu50k</code>", "run with the older page's <code>src/scripts/run_pending.sh d4-fwedu50k</code>")
    return s


heads = {"20_read_d.html": ("3. MinHash and LSH: near copies without comparing pairs", "A1. The older page's MinHash and LSH walk-through, on two forum pages"),
         "20_read_e.html": ("4. From pairs to clusters: union-find, chaining, and which copy to keep", "A2. Union-find step by step: the older page's 25-page cookie-banner cluster"),
         "20_read_f.html": ("5. SimHash: one 64-bit fingerprint per document", "A3. SimHash: one 64-bit fingerprint per document"),
         "20_read_i.html": ("8. Semantic dedup: SemDeDup and D4", "A4. Semantic dedup: SemDeDup and D4"),
         "20_read_j.html": ("9. Dedup at scale: what has to fit in one machine", "A5. Dedup at scale: what has to fit in one machine")}
EXT = ["Extends sections 3 and 4 (MinHash, LSH banding): the same mechanism on another pair, with a 3D figure, the estimate's spread at three signature sizes, a band designer with presets from six pipelines, and the real tool.",
       "Extends section 5 (union-find clusters): every union of a 25-page cluster replayed, the check against the kept page, and how components are found at scale.",
       "Extends section 4: SimHash, the other classic near-duplicate fingerprint, measured against MinHash.",
       "Extends the closing section (what near-dup cannot see): finding paraphrases with an encoder.",
       "Extends the stage run once: what each method has to hold in memory at a billion pages, and published costs."]
for k, (f, (a, b)) in enumerate(heads.items()):
    s = rd(f); assert a in s, f
    s = fix(s.replace(a, b))
    s = s.replace("<h2>" + b + "</h2>", "<h2>" + b + "</h2>\n" + '<p class="nm-from">' + EXT[k] + "</p>\n" + NOTE, 1)
    open(os.path.join(P, f"36_tab_adv_{'bcdef'[k]}.html"), "w").write(s)
# Method comparer tab: not copied (lesson 5's t-cmp owns it; review round 1, 2026-12-28)
# root Dedup lab tab
for f in sorted(os.listdir(RT)):
    if f.startswith("32_tab_dd_"):
        s = open(os.path.join(RT, f)).read()
        s = s.replace("{{Rule lab|#t-pipe}}", "the root page's Pipeline lab").replace("{{Quality lab|#t-qual}}", "the root page's Quality lab")
        s = re.sub(r"\{\{([^|{}]+)\|#t-(pipe|qual)\}\}", r"\1 (on the course root, Topic: data-curation-and-datasets)", s)
        s = re.sub(r"\{\{([^|{}]+)\|#t-read\}\}", r"{{\1|n:3f95c17b0d0d8171ac17e43ab5ea276f}}", s)
        L5 = "n:3f95c17b0d0d8171ac17e43ab5ea276f"
        for a, b in [
            ("(the Reading tab's {{section 1|" + L5 + "}} table and {{Deduplication|" + L5 + "}}, section 1, have the evidence)",
             "(lesson 5, {{Exact deduplication: hashes of documents and lines|" + L5 + "}}, has the evidence)"),
            ("{{Deduplication|" + L5 + "}}, section 3, explains the four steps (shingles, Jaccard, the min-hash trick, bands and rows) with a stepper and draws the S-curve in its Band designer; the Reading tab's {{section 4|" + L5 + "}} defines them in a line.",
             "This lesson's Reading tab, sections 1 to 4, explains the four steps (shingles, Jaccard, the min-hash trick, bands and rows), and Advanced A1 draws the S-curve in its Band designer."),
            ("is taught on {{Deduplication|" + L5 + "}}, section 3, whose Band designer draws",
             "is taught in this lesson's section 4; Advanced A1's Band designer draws"),
            ("({{Deduplication|" + L5 + "}}, section 1, has the numbers; the Reading tab's {{section 4|" + L5 + "}} says what they do and do not show)",
             "(this lesson's section 7 has the numbers and what they do and do not show)"),
            ("The {{deduplication child page|" + L5 + "}} extends this lab.",
             "Lesson 5, {{Exact deduplication: hashes of documents and lines|" + L5 + "}}, and this lesson's Advanced tab extend this lab.")]:
            s = s.replace(a, b)
        s = s.replace("Scripts and outputs: <code>src/dedup/</code>.", "Scripts and outputs: the course root's <code>src/dedup/</code>.")
        assert "|" + L5 + "}}" not in s or "Exact deduplication" in s, f
        if f == "32_tab_dd_a.html":
            s = s.replace("</style>", "</style>\n" + NOTE.replace("From the older deduplication page", "From the course root's Dedup lab"), 1)
        open(os.path.join(P, f.replace("32_tab_dd_", "38_tab_dd_")), "w").write(s)
# scripts: the older dedup page's data and helpers, its 3D renderer scenes, the root lab's scripts
js = {"22_js_data.js": "40_js_dp_data.js", "23_js_dp_util.js": "41_js_dp_util.js", "31_js_mh.js": "43_js_dp_mh.js",
      "32_js_band.js": "44_js_dp_band.js", "33_js_uf.js": "45_js_dp_uf.js",
      "41_js_sc_mh.js": "47_js_sc_mh.js", "42_js_sc_uf.js": "48_js_sc_uf.js"}
for a, b in js.items():
    s = rd(a).replace("U.onTab('t-read'", "U.onTab('t-adv'")
    open(os.path.join(P, b), "w").write(s)
# Dedup lab: only sections dd-s2, dd-s3, dd-s6 and dd-s9 stay here (lead, 2026-12-28); the others are lesson 5's
KEEP = {"dd-s2", "dd-s3", "dd-s6", "dd-s9"}
for f in sorted(os.listdir(P)):
    if f.startswith("38_tab_dd_"):
        s = open(os.path.join(P, f)).read()
        tail = re.search(r'<div class="deepnote">.*?Scripts and outputs:.*?</p>', s, flags=re.S)
        s = s.replace("This lab runs every deduplication method a pretraining pipeline uses on the page's running example",
                      "This lab (its near-duplicate sections: MinHash on every pair, the clusters it found, semantic dedup and the source; exact hashes, suffix arrays, Bloom filters, crawls and cost are lesson 5's) ran the deduplication methods on the root's running example")
        s = re.sub(r'<section id="(dd-s\d+)".*?</section>\s*', lambda m: m.group(0) if m.group(1) in KEEP else "", s, flags=re.S)
        s = re.sub(r'<a href="#(dd-s\d+)">[^<]*</a>', lambda m: m.group(0) if m.group(1) in KEEP else "", s)
        if tail: s = s.replace("</div>", tail.group(0) + "\n</div>", 1) if s.strip() == "</div>" else s
        open(os.path.join(P, f), "w").write(s)
for f in sorted(os.listdir(RT)):
    if f.startswith("32_js_dd_") and f not in ("32_js_dd_2glance.js", "32_js_dd_4sa.js"):
        s = open(os.path.join(RT, f)).read()
        if f == "32_js_dd_5bloom.js":   # keep its preamble and the semantic block only
            lines = s.split("\n"); a = next(i for i, l in enumerate(lines) if "// ---- toy Bloom" in l)
            b = next(i for i, l in enumerate(lines) if "// ---- semantic" in l); c = next(i for i, l in enumerate(lines) if "// ---- across files" in l)
            s = "\n".join(lines[:a] + lines[b:c] + ["})();", ""]).replace("Bloom filter toy and measured false positives; semantic dedup; across crawls; cost calculator", "semantic dedup (the Bloom, across-crawl and cost blocks are lesson 5's)")
        open(os.path.join(P, f.replace("32_js_dd_", "49_js_dd_")), "w").write(s)
for f in ("49_js_dd_2glance.js", "49_js_dd_4sa.js"):
    if os.path.exists(os.path.join(P, f)): os.remove(os.path.join(P, f))
shutil.copy(DP + "/02_style.html", os.path.join(P, "04_dp_old_css.html"))
print("copied")
