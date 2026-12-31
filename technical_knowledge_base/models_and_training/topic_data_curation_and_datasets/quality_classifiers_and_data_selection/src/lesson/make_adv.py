"""Lesson 7: carry the old page and the root's Quality lab into this page, unchanged in content.
Reads src/old/parts/ (the October 2026 page, kept for provenance) and the root's src/parts/33_* (the Quality lab; read only).
Writes:
  parts/04_qc_css.html        the old Reading tab's styles, rescoped from #t-read to #t-adv
  parts/36_tab_adv_old.html   the old sections lesson 7 took over (qc-s0, s1, s2, s3, s5, s10, s12), every id unchanged
  parts/37_tab_adv_l8.html    the old sections lesson 8 takes over (qc-s4, s6, s7, s8, s9, s11, s13) and the root's rd-s5;
                              closes the Advanced tab
  parts/4x_*.js               the old scripts, drawing when the Advanced tab opens (RD.onRender -> RD.onRenderAdv)
  parts/38_tab_qual_*.html, parts/5x_js_q_*.js   the root's Quality lab: sections q-s1..q-s6 and q-s9..q-s11 (q-s7, q-s8 go to
                              lesson 8 and are left out); its scripts unchanged except for guards on the two left-out sections
Every top-level block of the old Reading parts is assigned to the old section whose id it contains; nothing is dropped
except the old tab wrapper, the old section nav and the old tab's closing tag (asserted)."""
import os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); P = os.path.join(SRC, "parts"); OLD = os.path.join(SRC, "old", "parts")
ROOT = os.path.normpath(os.path.join(SRC, "..", "..", "src", "parts"))
L7 = ["qc-s0", "qc-s1", "qc-s2", "qc-s3", "qc-s5", "qc-s10", "qc-s12"]
L8 = ["qc-s4", "qc-s6", "qc-s7", "qc-s8", "qc-s9", "qc-s11", "qc-s13"]

def blocks(html):
    """Split into contiguous segments, one per top-level element; loose text at depth 0 stays with the segment before it."""
    starts, depth = [], 0
    for m in re.finditer(r"<(/?)(div|section|details)\b[^>]*>", html):
        if m.group(1) == "":
            if depth == 0: starts.append(m.start())
            depth += 1
        else: depth -= 1
    assert depth == 0, "unbalanced"
    if not starts: return [html]
    cuts = [0] + starts[1:] + [len(html)]
    return [html[a:b] for a, b in zip(cuts, cuts[1:])]

css, body = None, []
for f in sorted(glob.glob(os.path.join(OLD, "20_read_*.html"))):
    h = open(f).read()
    if f.endswith("20_read_a.html"):
        i = h.index("<style>"); j = h.index("</style>") + len("</style>")
        css = h[i:j]; h = h[h.index('<div class="tab" id="t-read" role="tabpanel">') + len('<div class="tab" id="t-read" role="tabpanel">'):]
        h = h.replace(css, "")
        n0 = h.index('<nav class="nav" id="rd-nav">'); n1 = h.index("</nav>", n0) + len("</nav>"); h = h[:n0] + h[n1:]
    if f.endswith("20_read_z.html"): continue
    bl = blocks(h)
    assert "".join(bl) == h
    body += bl
sec = {}
order = []
for b in body:
    ids = re.findall(r'<section id="(qc-s\d+)"', b)
    if ids:
        key = ids[0]; assert len(set(ids)) == 1, ids
    else:
        key = order[-1]          # a block with no section of its own belongs to the section before it
    if key not in sec: sec[key] = []; order.append(key)
    sec[key].append(b)
assert sorted(sec) == sorted(L7 + L8), sorted(sec)
css = css.replace("#t-read", "#t-adv").replace("<style>", '<style id="qc-old-css">')
open(os.path.join(P, "04_qc_css.html"), "w").write(css + "\n")

NOTE7 = ('<h2 id="adv-old">The October 2026 page: one WARC file, measured on a laptop</h2>\n'
         '<p class="ql-from">These are the sections of the old version of this page that lesson 7 took over, kept whole with their '
         'figures and labs. They were measured in October 2026 on one WARC file of the same crawl (run0: 2,617 documents after a '
         'FineWeb-style pipeline on text extracted from HTML), on an Apple M1 Pro CPU; the hand labels were made by Claude (one '
         'reader, the agent that built the page); the old working folder was wiped on 2026-10-15, so these values are recorded, '
         'not rerunnable. Section numbers and figure numbers inside refer to the old page.</p>\n')
NOTE8 = ('<h2 id="adv-l8">Taken over by lesson 8: LLM-graded quality, perplexity and data selection</h2>\n'
         '<p class="ql-from">The old page\'s other sections, kept unchanged with their ids until lesson 8 (LLM-graded quality, '
         'perplexity and data selection) is published and carries them. Same provenance as above: one WARC file, October 2026, '
         'M1 Pro, labels by Claude.</p>\n')
open(os.path.join(P, "36_tab_adv_old.html"), "w").write(NOTE7 + "\n".join("\n".join(sec[k]) for k in L7) + "\n")
rd = open(os.path.join(ROOT, "20_read_b.html")).read()
a = rd.index('<section id="rd-s5">'); b = rd.index("</section>", a) + len("</section>")
rd5 = rd[a:b].replace('<section id="rd-s5">', '<section id="rd-s5"><p class="ql-from">Copied from the course root\'s section 5 (October 2026); its section numbers refer to the root.</p>', 1)
# 2026-12-31: lesson 8 published and owns these sections (qc-s11 is lesson 2's A7); one pointer line replaces them
L8_NOTE = ('<h2 id="adv-l8">Moved to lesson 8</h2>\n'
           '<p>The old page\'s sections on LLM-graded classifiers, perplexity filters, importance resampling (DSIR), gradient-based '
           'selection, selection by model size, its closed reference material and the root\'s section on quality models now live in lesson 8, '
           '{{LLM-graded quality, perplexity and data selection|n:4475c17b0d0d814a9741f1dcd93cc301}}; how DCLM judges a selection method is lesson 2\'s A7, '
           '{{How do you know one dataset is better?|n:4445c17b0d0d81259031c9d35f752bce}}.</p>\n')
open(os.path.join(P, "37_tab_adv_l8.html"), "w").write(L8_NOTE + "</div>\n")

# old scripts: draw when the Advanced tab opens
JS = {"22_qc_rd1.js": "41_qc_rd1.js", "23_qc_rd2.js": "42_qc_rd2.js", "24_qc_figs.js": "43_qc_figs.js", "31_qc_tr.js": "44_qc_tr.js",
      "32_qc_th.js": "45_qc_th.js", "33_qc_bi.js": "46_qc_bi.js", "34_js_sc_ft.js": "47_js_sc_ft.js", "35_js_sc_ref.js": "48_js_sc_ref.js",
      "36_js_sc_th.js": "49_js_sc_th.js"}
for a_, b_ in JS.items():
    s = open(os.path.join(OLD, a_)).read()
    s = s.replace("RD.onRender(", "RD.onRenderAdv(").replace("RD.onResize(", "RD.onResizeAdv(").replace("'#t-read .pr'", "'#t-adv .pr'")
    assert "t-read" not in s, a_
    open(os.path.join(P, b_), "w").write("// copied from the old page's " + a_ + " (October 2026) by src/lesson/make_adv.py; draws in the Advanced tab\n" + s)

# the root's Quality lab, q-s7 and q-s8 left out
def cut_sections(h, ids):
    for i in ids:
        m = re.search(r'<section[^>]*id="' + i + r'"', h)
        if not m: continue
        a = m.start(); b = h.index("</section>", a) + len("</section>"); h = h[:a] + h[b:]
    return h
for f in sorted(glob.glob(os.path.join(ROOT, "33_tab_qual_*.html"))):
    h = open(f).read()
    h = cut_sections(h, ["q-s7", "q-s8"])
    h = re.sub(r'<a href="#q-s[78]">[^<]*</a>', "", h)
    open(os.path.join(P, "38" + os.path.basename(f)[2:]), "w").write(h)
for f in sorted(glob.glob(os.path.join(ROOT, "33_js_q_*.js"))):
    s = open(f).read()
    open(os.path.join(P, "5" + os.path.basename(f)[1:]), "w").write("// copied from the course root's src/parts/" + os.path.basename(f) + " by src/lesson/make_adv.py\n" + s)
print({k: len(v) for k, v in sec.items()})
