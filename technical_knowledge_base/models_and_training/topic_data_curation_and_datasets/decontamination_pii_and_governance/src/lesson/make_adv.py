"""Lesson 9: carry the old page (October 2026) into this page's Advanced tab, unchanged in content.
Reads src/old/parts/ (the old page's parts, kept for provenance). Writes:
  parts/04_dg_css.html        the old Reading tab's styles, rescoped from #t-read to #t-adv
  parts/36_tab_adv_old.html   the old sections lesson 9 took over (dg-s0 to dg-s6, dg-dp), every id unchanged
  parts/37_tab_adv_l10.html   the old sections lesson 10 takes over (dg-s7 personal data, dg-s8 opt-outs, dg-s9 records),
                              unchanged, under a heading naming lesson 10; closes the Advanced tab
  parts/4x_*.js               the old scripts, drawing when the Advanced tab opens (RD.onRender -> RD.onRenderAdv)
Every top-level block of the old Reading parts is assigned to the old section whose id it contains (a block without one
belongs to the section before it); nothing is dropped except the old tab wrapper, the old section nav and the old tab's
closing tag (asserted by rebuilding the text)."""
import os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); P = os.path.join(SRC, "parts"); OLD = os.path.join(SRC, "old", "parts")
L9 = ["dg-s0", "dg-s1", "dg-s2", "dg-s3", "dg-s4", "dg-s5", "dg-s6", "dg-dp"]
L10 = ["dg-s7", "dg-s8", "dg-s9"]


def blocks(html):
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
    bl = blocks(h); assert "".join(bl) == h
    body += bl
sec, order = {}, []
for b in body:
    ids = re.findall(r'<section id="(dg-(?:s\d+|dp))"', b)
    if ids:
        assert len(set(ids)) == 1, ids; key = ids[0]
    else:
        key = order[-1]
    if key not in sec: sec[key] = []; order.append(key)
    sec[key].append(b)
assert sorted(sec) == sorted(L9 + L10), sorted(sec)
css = css.replace("#t-read", "#t-adv").replace("<style>", '<style id="dg-old-css">')
open(os.path.join(P, "04_dg_css.html"), "w").write(css + "\n")
NOTE9 = ('<h2 id="adv-old">The October 2026 page: one WARC file, seven benchmarks, measured on a laptop</h2>\n'
         '<p class="l9-from">These are the sections of the old version of this page that this lesson took over, kept whole with their '
         'figures, 3D stages and closed boxes. They were measured in October 2026 on an Apple M1 Pro CPU (two runs on its GPU), '
         'against seven benchmarks (MMLU, HellaSwag, ARC-Easy, ARC-Challenge, GSM8K, MATH-500, HumanEval) and an older running '
         'example: one WARC file of the same crawl (run0), 50,000-row samples of FineWeb, FineWeb-Edu and DCLM, Nemotron-CC samples, '
         'two whole FineWeb files and four post-training samples (Tulu 3 SFT, UltraFeedback, all of Tulu 3\'s RLVR prompts, '
         'Cosmopedia). The labels of flagged pairs are old labels, one agent reader (Claude, the agent that built the page), not '
         'people and not the course\'s local model. Section and figure numbers inside refer to the old page.</p>\n')
NOTE10 = ('<h2 id="adv-l10">Taken over by lesson 10: personal data, opt-outs and records</h2>\n'
          '<p class="l9-from">The old page\'s sections on personal data, opt-outs and provenance, kept unchanged with their ids until '
          'lesson 10 (Personal data, toxicity, licences and opt-outs) is published and carries them. Same provenance as above: '
          'October 2026, M1 Pro, one WARC file; the PII detectors ran on a synthetic, hand-written set. Not legal advice.</p>\n')
open(os.path.join(P, "36_tab_adv_old.html"), "w").write(NOTE9 + "\n".join("\n".join(sec[k]) for k in L9) + "\n")
open(os.path.join(P, "37_tab_adv_l10.html"), "w").write(NOTE10 + "\n".join("\n".join(sec[k]) for k in L10) + "\n</div>\n")
JS = {"22_js_dg_rd.js": "41_dg_rd.js", "23_js_dg_rd2.js": "42_dg_rd2.js", "24_js_dg_vis.js": "43_dg_vis.js", "26_js_sc_ng.js": "44_js_sc_ng.js",
      "27_js_sc_fld.js": "45_js_sc_fld.js", "28_js_sc_emb.js": "46_js_sc_emb.js", "32_js_dgpii.js": "47_js_dgpii.js", "33_js_dgprov.js": "48_js_dgprov.js"}
for a_, b_ in JS.items():
    s = open(os.path.join(OLD, a_)).read()
    s = s.replace("RD.onRender(", "RD.onRenderAdv(").replace("RD.onResize(", "RD.onResizeAdv(").replace("#t-read", "#t-adv")
    assert "t-read" not in s, a_
    open(os.path.join(P, b_), "w").write("// copied from the old page's " + a_ + " (October 2026) by src/lesson/make_adv.py; draws in the Advanced tab\n" + s)
print({k: len(v) for k, v in sec.items()})
