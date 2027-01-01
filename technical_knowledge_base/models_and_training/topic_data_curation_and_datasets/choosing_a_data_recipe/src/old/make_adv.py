"""parts/30_tab_adv_b.html (Advanced A3 to A7) and parts/39_tab_more.html (Further reading), from the older pages' parts
copied by port.py into old/snips (git HEAD, 2026-12-31). Also data/old_worth.html for A2 (the root's rd-worth table).
Each unit keeps its source id; headings renumbered A3 to A7; stale facts updated with dates (listed in src/README.md).
usage: python3 src/old/make_adv.py (after port.py)"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "snips"); SRC = os.path.join(H, ".."); P = os.path.join(SRC, "parts")
rd = lambda f: open(os.path.join(S, f)).read()


def cut(s, start, end):
    i = s.index(start); j = s.index(end, i) + len(end); return s[i:j]


def sub(s, old, new):
    assert old in s, old[:60]; return s.replace(old, new)


# A2: the worth table only (root section 1's card)
w = cut(rd("root_20_read_a.html"), '<div class="rd-card" id="rd-worth">', "</p>\n</div>")
# review round 1 (2027-01-01): the root's MMLU sentence misquoted DCLM (Table 4 is 1B and Core only; 35% to 44% is the abstract's
# range across filtering models at 7B)
w = sub(w, "at 7B the filter alone moved MMLU from 35% to 44% (DCLM, Table 4)",
        "at 7B the choice of filtering model alone spanned 35% to 44% on MMLU (DCLM, abstract)")
open(os.path.join(SRC, "data", "old_worth.html"), "w").write(w)

assert w.count("<section") == 0 and w.rstrip().endswith("</div>"), "worth cut"
# A3: the lineage section of pretraining_corpora (Fig. 1 scene, the four generations, the other corpora, the tables)
d = rd("pc_read_d.html")
sec = cut(d, '<div class="s3sp">', "</section>\n</div></div>")
sec = sub(sec, "<h2>3. The lineage: four generations from one crawl</h2>", "<h2>A3. The four generations, in detail</h2>")
sec = sub(sec, "the tree after the section draws all @@lin_n@@, and a tap on a row opens its full card.", "the Reading tab's Fig. 3 draws every corpus, and a tap on a row opens its full card.")
sec = sub(sec, "; the hero's first bar.", ".")
sec = sub(sec, " (section 7).</p>", ".</p>")
sec = sub(sec, "Nemotron-CC v2 and v2.1 (5.9T) extends Nemotron-CC", "Nemotron-CC v2 and v2.1 (5.9T; in v2.1, 93.6% of the new tokens are rewrites, derived from its card 2026-12-28) extends Nemotron-CC")
sec = sub(sec, "(section 6)", "(Reading, section 3)").replace("(section 7)", "(lesson 10)")
rest = d[d.index('<details class="dp"><summary>The other corpora'):]
rest = rest[:rest.rindex("</div>")]  # drop the wrapper's closing div of #pc-s3b
a3 = sec + "\n" + rest + "\n"
a3 += ('<p class="small">Dolma 3.5 (added 2026-12-31): the Dolma 3.5 pool (created 2026-03-25, last change 2026-07-10) holds "nearly 10 trillion tokens" '
       'with no mixing or upsampling, a crawl cutoff of November 2025, PDFs re-OCR\'d with olmOCR 2, and code grown from 137B to 1,351B tokens; '
       'FinePhrase (2026-03-31) rewrites FineWeb-Edu four ways, 486.4B tokens. Both sit in the Reading tab\'s table and tree.</p>\n')

# A4: measured samples (pretraining_corpora section 8)
i = rd("pc_read_i.html")
a4 = cut(i, '<div class="s3sp"><div class="s3L">\n<section id="pc-s8">', "</div></div></div></div>")
a4 = sub(a4, "<h2>8. Measured here: @@ms_n@@ corpus samples on the same metrics</h2>", "<h2>A4. Measured on a laptop: @@ms_n@@ corpus samples on the same metrics (October 2026)</h2>")
# A5: post-training rows (root section 9)
c = rd("root_20_read_c.html")
a5 = cut(c, '<section id="rd-s9">', "</section>")
a5 = sub(a5, "<h2>9. Post-training data: instructions, preferences, checkers and environments</h2>", "<h2>A5. Post-training data: what one example is, stage by stage</h2>")
a5 = re.sub(r'<div class="deepnote">.*?</div>\n', "", a5, flags=re.S)
# A6, A7: what to use (October 2026) and the checks and interview rehearsal (pretraining_corpora sections 9 and 10, root's rd-iq)
a6 = cut(i, '<section id="pc-s9">', "</section>")
a6 = sub(a6, "<h2>9. What to use, by budget and goal (October 2026)</h2>", "<h2>A6. What to use, by budget and goal: the first version's table (October 2026)</h2>")
a6 = sub(a6, "There is no best corpus, only a best corpus for a budget, a goal and a licence.", "Section 5 of the Reading tab is the current chooser; this is the first version's longer table, kept for its sizes and named recipes (Nemotron-CC v2.1 and Dolma 3.5 came later: Reading, section 3).")
a7 = cut(i, '<section id="pc-s10">', "</section>")
a7 = sub(a7, "<h2>Depth: quick checks and interview rehearsal</h2>", "<h2>A7. Quick checks and interview rehearsal</h2>")
a7 = sub(a7, "(section 2)", "(the first version's lineage section)")
iq = cut(rd("root_20_read_e.html"), '<details class="mist" id="rd-iq">', "</div></details>")
a7 = a7.replace("</section>", iq + "\n</section>")
def bal(x):
    x = re.sub(r"<script.*?</script>", "", x, flags=re.S)
    return len(re.findall(r"<div\b", x)) - len(re.findall(r"</div>", x))
for nm, u in [("a3", a3), ("a4", a4), ("a5", a5), ("a6", a6), ("a7", a7)]:
    assert bal(u) == 0, (nm, bal(u))
open(os.path.join(P, "30_tab_adv_b.html"), "w").write(
    "<!-- written by src/old/make_adv.py from git HEAD copies (old/snips); sources: pretraining_corpora pc-s3, pc-s8, pc-s9, pc-s10; root rd-s9, rd-iq -->\n"
    + a3 + "\n" + a4 + "\n" + a5 + "\n" + a6 + "\n" + a7 + "\n</div>\n")

# Further reading: this page's tabs, the course, then the older pages' outside sources and tools
L = json.load(open(os.path.join(SRC, "data", "lessons.json")))
m = rd("root_39_tab_more.html"); pm = rd("pc_more.html")
start_here = cut(m, "<h3>Start here (outside)</h3>", "</div>\n\n")
papers = cut(m, "<h3>Papers by section</h3>", "</div>\n\n")
prim = cut(pm, "<h3>Primary sources, best first</h3>", "</div>\n</div>\n</div>")
prim = prim[:prim.rindex("</div>")]  # drop the closing div of #s-more
less = "".join(f'<div class="sp"><div class="n">[[L{n}|Lesson {n}: {t}]]</div></div>\n' if L[n][0] else
               f'<div class="sp"><div class="n">Lesson {n}: {t}</div><p>In review; linked when published.</p></div>\n'
               for n, (nid, t) in ((k, v) for k, v in L.items() if not k.startswith("_")))
more = f"""<div class="tab" id="t-more" role="tabpanel" hidden>
<section id="s-more">
<h2 style="margin-top:14px">Further reading</h2>
<p class="lead">This page's tabs, the course's lessons in order, and the outside sources the course's first version chose, with their dates. Outside sources are marked <b>self-reported</b> (the makers evaluating their own dataset or method) or <b>third-party</b> where it matters. Links as checked on 2026-10-14 for the first version.</p>
<h3>This page</h3>
<div class="grid">
<div class="sp"><div class="n">{{{{Advanced|#t-adv}}}}</div><p>The bake-off in full; what each stage bought at scale; the four generations; corpus samples measured; post-training rows; the first version's what-to-use table; interview rehearsal.</p></div>
<div class="sp"><div class="n">{{{{Tool map|#t-map}}}}</div><p>Every tool and corpus of data curation with its licence and status; a picker; the lineage by year; one input through two pipelines; storage. Versions re-read 2026-12-31.</p></div>
<div class="sp"><div class="n">{{{{Corpus comparer|#t-pccmp}}}}</div><p>Corpus samples measured on seven metrics, with failing rules and short excerpts (October 2026).</p></div>
<div class="sp"><div class="n">{{{{What to train on|#t-pcpick}}}}</div><p>A starting mix for a size, budget, goal and licence, with an epochs check and the nearest published recipe.</p></div>
</div>
<h3>The course, in order</h3>
<div class="grid">
{less}</div>
{start_here}
{papers}
{prim}
</section>
</div>
"""
assert bal(more) == 0, ("more", bal(more))
open(os.path.join(P, "39_tab_more.html"), "w").write(more)
print("adv and more written")
