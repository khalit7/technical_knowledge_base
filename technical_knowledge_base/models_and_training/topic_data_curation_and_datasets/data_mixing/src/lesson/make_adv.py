"""Lesson 11: carry the old page (October 2026) and the root's Mixing lab into this page, unchanged in content.
Reads src/old/parts/ (the old page's Reading parts and the scripts that drew them, kept for provenance) and the course
root's src/parts/34_* (the Mixing lab; read only). Writes:
  parts/04_mx2_css.html        the old Reading tab's styles (global, as before)
  parts/31_tab_adv_old.html    the old sections lesson 11 took over (mx2-s0, s1, s1b, s2, s2b, s4, s8), ids unchanged, minus
                               the three visuals that moved into the Reading tab (Fig. 1 stg-pile with its step list, the
                               temperature and UniMax card with its prediction, the effective-data card with its prediction)
  parts/32_tab_adv_l12.html    the old sections lesson 12 takes over (mx2-s3, s5)
  parts/33_tab_adv_l13.html    the old sections lesson 13 takes over (mx2-s6, s7)
  parts/4x_*.js                the old scripts, drawing when the Advanced tab opens (RD.onRender -> RD.onRenderAdv)
  parts/38_tab_mix_*.html, parts/5x_js_mx_*.js   the root's Mixing lab: sections mx-s0, mx-s1, mx-s5 (the others go to
                               lessons 12, 13 and 20 and are left out); its scripts unchanged
Every top-level block of the old Reading parts is assigned to the old section whose id it contains; nothing is dropped
except the old tab wrapper, the old section nav and the old tab's closing tag (asserted)."""
import os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); P = os.path.join(SRC, "parts"); OLD = os.path.join(SRC, "old", "parts")
ROOT = os.path.normpath(os.path.join(SRC, "..", "..", "src", "parts"))
L11 = ["mx2-s0", "mx2-s1", "mx2-s2", "mx2-s4", "mx2-s8"]
L12 = ["mx2-s3", "mx2-s5"]
L13 = ["mx2-s6", "mx2-s7"]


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


def cut(h, a, b=None, repl=""):
    """Remove the element that starts with marker a (balanced on its tag), or, with b, the text from a to the end of the next b."""
    assert h.count(a) == 1, a
    i = h.index(a)
    if b is not None:
        j = h.index(b, i) + len(b)
    else:
        tag = re.match(r"<(\w+)", a).group(1); depth = 0
        for m in re.finditer(r"<(/?)" + tag + r"\b[^>]*>", h[i:]):
            depth += -1 if m.group(1) else 1
            if depth == 0: j = i + m.end(); break
    return h[:i] + repl + h[j:]


def sub1(h, a, b):
    assert h.count(a) == 1, a
    return h.replace(a, b)


src = ""
for f in sorted(glob.glob(os.path.join(OLD, "20_read_*.html"))):
    h = open(f).read()
    if f.endswith("20_read_a.html"):
        i = h.index("<style>"); j = h.index("</style>") + len("</style>")
        open(os.path.join(P, "04_mx2_css.html"), "w").write(h[i:j].replace("<style>", '<style id="mx2-old-css">') + "\n")
        h = h[j:]
        h = sub1(h, '<div class="tab" id="t-read">', "")
        n0 = h.index('<nav class="nav" id="rd-nav">'); n1 = h.index("</nav>", n0) + len("</nav>"); h = h[:n0] + h[n1:]
    if f.endswith("20_read_e.html"):
        h = h.rstrip(); assert h.endswith("</div>"); h = h[:-len("</div>")] + "\n"     # the old tab's closing tag
    src += h

MOVED = '<p class="mx2-moved">{}</p>'
# 1. Fig. 1 (stg-pile) and its step list moved to Reading sections 1 and 2
src = sub1(src, '<div class="s3sp"><div class="s3R"><div id="stg-pile"></div></div><div class="s3L">\n<section id="mx2-s1">', '<div><div>\n<section id="mx2-s1">')
src = cut(src, '<p class="sxh">Fig. 1 · The Pile', '</ol>', MOVED.format("Fig. 1 (The Pile's hand weights, pile by pile, a 3D stage with five steps) is now in the {{Reading tab|#t-read}}, sections 1 and 2."))
# 2. the temperature and UniMax card and its prediction moved to Reading section 3
src = sub1(src, '<div class="s3sp"><div class="s3L"><section id="mx2-s1b">', '<div><div><section id="mx2-s1b">')
src = cut(src, '<div class="mx2-pred" data-ans="b"><div class="q">Predict, then move the slider to 3.33', None, MOVED.format("The prediction (Wikipedia read about 6.35 times at τ = 3.33) and the temperature and UniMax sliders are now in the {{Reading tab|#t-read}}, section 3."))
src = cut(src, '<div class="s3R"><div class="s3side"><div class="card" id="mx2-temp">')
# 3. the effective-data card and its prediction moved to Reading section 4
src = sub1(src, '<div class="s3sp"><div class="s3L"><section id="mx2-s2b">', '<div><div><section id="mx2-s2b">')
src = cut(src, '<div class="mx2-pred" data-ans="c"><div class="q">Predict: you can double', None, MOVED.format("The prediction (doubling a 50B-token maths set from 2 to 4 epochs gives about 1.9 times the effective data) and the effective-data slider are now in the {{Reading tab|#t-read}}, section 4."))
src = cut(src, '<div class="s3R"><div class="s3side"><div class="card" id="mx2-rep">')

bl = blocks(src)
assert "".join(bl) == src
sec, order = {}, []
for b in bl:
    ids = re.findall(r'<section id="(mx2-s\d)', b)
    if ids: key = ids[0]
    elif not order: key = "mx2-s0"
    else: key = order[-1]            # a block with no section of its own belongs to the section before it
    if key not in sec: sec[key] = []; order.append(key)
    sec[key].append(b)
assert sorted(sec) == sorted(L11 + L12 + L13), sorted(sec)

H11 = ('<h2 id="adv-old">The October 2026 page: mixing with The Pile as the running example</h2>\n'
       '<p class="ms-from">The sections of the older version of this page that lesson 11 took over, kept whole with their figures, '
       'except the three visuals that moved into the Reading tab (each place is marked). Data as of October 2026. They were written then with '
       "The Pile's 22 components as the running example; numbers are published (a paper's own table), derived (computed from "
       'published inputs in <code>src/recompute.py</code>) or measured on an Apple M1 Pro, as each label says. Section and figure '
       'numbers inside refer to the old page.</p>\n')
H12 = ('<h2 id="adv-l12">For lesson 12, Choosing weights with small proxy runs; stages and annealing</h2>\n'
       '<p class="ms-from">The old page\'s sections on choosing weights with proxy models (DoReMi, Data Mixing Laws, RegMix, the '
       'check against simple baselines) and on curricula, stages and mid-training, kept unchanged with their figures, ids and '
       'measured runs (DoReMi on five pools, Apple M1 Pro, October 2026) until lesson 12 is published and carries them.</p>\n')
H13 = ('<h2 id="adv-l13">For lesson 13, Continued pretraining: adding a domain without forgetting</h2>\n'
       '<p class="ms-from">The old page\'s sections on continued pretraining (forgetting, replay and the re-warmed peak, schedules, '
       'the CMR and D-CPT laws, what labs did, the checklist), kept unchanged with their figures, ids and the replay toy (nine '
       'runs, Apple M1 Pro, October 2026) until lesson 13 is published and carries them. The {{CPT recipes compared|#t-rcp}} tab '
       'goes with them.</p>\n')
open(os.path.join(P, "31_tab_adv_old.html"), "w").write(H11 + "\n".join("\n".join(sec[k]) for k in L11) + "\n")
open(os.path.join(P, "32_tab_adv_l12.html"), "w").write(H12 + "\n".join("\n".join(sec[k]) for k in L12) + "\n")
open(os.path.join(P, "33_tab_adv_l13.html"), "w").write(H13 + "\n".join("\n".join(sec[k]) for k in L13) + "\n")

# old scripts: draw when the Advanced tab opens
JS = ["24_js_mx2_rd2.js", "25_js_mx2_dr.js", "25_js_mx2_fit.js", "25_js_mx2_hero.js", "27_js_cp_plot.js", "28_js_cp_cm.js",
      "28_js_cp_fg.js", "28_js_cp_fill.js", "28_js_cp_fr.js", "28_js_cp_sc.js", "28_js_cp_toy.js"]
for a_ in JS:
    s = open(os.path.join(OLD, a_)).read()
    s = s.replace("RD.onRender(", "RD.onRenderAdv(").replace("RD.onResize(", "RD.onResizeAdv(")
    assert "t-read" not in s, a_
    b_ = a_   # original names and order: 29_ (the 3D scenes) and 37_ use what 24_ and 27_ define
    open(os.path.join(P, b_), "w").write("// copied from the old page's " + a_ + " (October 2026) by src/lesson/make_adv.py; draws in the Advanced tab\n" + s)

# the root's Mixing lab: mx-s0, mx-s1, mx-s5 (mx-s2, s3, s4 go to lesson 12; mx-s6 to lesson 13; mx-s7 to lesson 20)
def cut_sections(h, ids):
    for i in ids:
        m = re.search(r'<section[^>]*id="' + i + r'"', h)
        if not m: continue
        a = m.start(); b = h.index("</section>", a) + len("</section>"); h = h[:a] + h[b:]
    return h
DROP = ["mx-s2", "mx-s3", "mx-s4", "mx-s6", "mx-s7"]
for f in sorted(glob.glob(os.path.join(ROOT, "34_tab_mix_*.html"))):
    h = open(f).read()
    h = cut_sections(h, DROP)
    h = re.sub(r'<a href="#mx-s[23467]">[^<]*</a>', "", h)
    head = "<!-- copied from the course root's src/parts/" + os.path.basename(f) + " by src/lesson/make_adv.py (sections " + ", ".join(DROP) + " left out) -->\n"
    open(os.path.join(P, "38" + os.path.basename(f)[2:]), "w").write(head + h)
for f in sorted(glob.glob(os.path.join(ROOT, "34_js_mx_*.js"))):
    s = open(f).read()
    open(os.path.join(P, "5" + os.path.basename(f)[1:]), "w").write("// copied from the course root's src/parts/" + os.path.basename(f) + " by src/lesson/make_adv.py\n" + s)

# copies from two other pages of the course (read only): the corpora page's pc-s6 (lesson 1's Advanced A4) and the quality
# page's qc-s9 text (its calculator is rebuilt in Reading section 6); closes the Advanced tab
C = os.path.normpath(os.path.join(SRC, "..", ".."))
h = open(os.path.join(C, "pretraining_corpora", "src", "parts", "30_tab_adv_e.html")).read()
a = h.index('<section id="pc-s6">'); b = h.index("</section>", a) + len("</section>")
pc6 = h[a:b].replace('<details class="dp">', '<details class="mx2-deep">')
q = open(os.path.join(C, "quality_classifiers_and_data_selection", "src", "parts", "37_tab_adv_l8.html")).read()
a = q.index('<section id="qc-s9">'); b = q.index("</section>", a) + len("</section>")
qc9 = q[a:b]
# lesson 12 owns curricula and stages (2026-12-31): the copied sentence names it instead of this page
pc6 = pc6.replace("{{Data mixing|n:3c65c17b0d0d819ea5d6c59471e66875}} owns how much and when", "this page owns how much, and {{Choosing weights with small proxy runs; stages and annealing|n:4475c17b0d0d818b8f17fdff7ab3cdeb}} owns when")
HZ = ('<h2 id="adv-other">From other pages of the course: sources beside the web, and selection against repetition</h2>\n'
      '<p class="ms-from">Two sections of older pages that this lesson takes over, copied unchanged (October 2026): the corpora '
      'page\'s "Beside the web" (code, maths, papers, books and other languages as sources of a mix) and the quality page\'s '
      '"Selection for small models and for large ones" (its calculator is rebuilt in Reading section 6). Their section numbers '
      'refer to those pages.</p>\n')
open(os.path.join(P, "33_tab_adv_z.html"), "w").write(HZ + pc6 + "\n" + qc9 + "\n</div>\n")
print({k: len(v) for k, v in sec.items()})

# dated corrections to copied units that the Reading tab now contradicts (expert read of 2026-12-30); the copies stay as they were
C4L = ('<span class="ms-corr">[Correction, 2026-12-30: {}]</span>')
SEC4 = "see Reading section 4"
CORR = [
 ("31_tab_adv_old.html", 'fitted "half-life" constant', "</p>",
  "R* is not a half-life but an e-folding constant: a repeat's value falls by a factor e over 15.39 repeats, so its half-life is R* · ln 2 = 10.7 repeats; " + SEC4 + "."),
 ("31_tab_adv_old.html", "small enough not to memorise.", "</p>",
  "T5's authors give the opposite reading: they take the falling training loss on the smallest sets as a sign of memorization; see Advanced A2."),
 ("31_tab_adv_old.html", "above about 16 near zero (section 2).", "</div>",
  "not near zero: the 16th pass is still worth 0.39 of a fresh one, and going from 16 to 32 passes adds 35% more effective data; each pass is worth less, none nothing; " + SEC4 + "."),
 ("33_tab_adv_z.html", "after about 16 it is worth little", "</li>",
  "the 16th pass is still worth 0.39 of a fresh one, and 16 to 32 passes add 35% more effective data; " + SEC4 + "."),
 ("38_tab_mix_b.html", "underlined past 16 (repetition is then worth little).", "</p>",
  "past 16 each pass is worth less, not nothing: the 16th is still worth 0.39 of a fresh pass; " + SEC4 + "."),
 ("38_tab_mix_a.html", "{{Data mixing, curricula and continued-pretraining ratios|n:3c65c17b0d0d819ea5d6c59471e66875}}", "</p>",
  "that child page is this page, now called Mixing sources: weights, repetition and epochs."),
]
for fn, phrase, end, note in CORR:
    p = os.path.join(P, fn); s = open(p).read()
    i = s.index(phrase); j = s.index(end, i)
    s = s[:j] + " " + C4L.format(note) + s[j:]
    open(p, "w").write(s)
print("corrections", len(CORR))
