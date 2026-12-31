"""Lesson 12: carry the older pages' units this lesson takes over into this page, unchanged in content, visuals alive.
Read only: the data_mixing page's src (lesson 11 put the old sections mx2-s3 and mx2-s5 in its Advanced tab under a lesson 12
heading, parts/32_tab_adv_l12.html, with the scripts that draw them) and the course root's src/parts (section rd-s7 of its
Reading tab; its Mixing lab, sections mx-s2, mx-s3, mx-s4). Run by hand after a change there. Writes:
  parts/04_mx2_css.html          the old data_mixing page's styles
  parts/22_js_mx2_data.js        window.MX2, the old page's data (data_mixing/src/data/mx2_data.json)
  parts/23_js_old_pred.js        the old pages' predict-then-reveal blocks (.mx2-pred), from data_mixing's 23_js_mx2_rd.js
  parts/24_*, 25_*, 29_js_sc_rm.js  the old scripts that draw mx2-s3 and mx2-s5 (and the 3D renderer for Fig. 3), unchanged
                                 except that a missing element is a detached div (the scripts also draw sections that stay on
                                 data_mixing, which are not on this page)
  parts/37_tab_adv_old.html      mx2-s3 and mx2-s5 under this page's heading, then the root's rd-s7
  parts/38_tab_mix_*.html, parts/54_js_mx_*.js   the root's Mixing lab, sections mx-s2, mx-s3, mx-s4 only, its scripts
                                 (null-safe in the same way)
Nothing is reworded except: the old heading; in rd-s7, the clause naming the method's use at work (a personal detail, dropped
by the course lead's decision of 2026-12-28) and its predict block written in the old page's predict format; links that pointed
at the root's own tabs and sections now point at this page's copies (each listed below)."""
import os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); P = os.path.join(SRC, "parts")
C = os.path.normpath(os.path.join(SRC, "..", ".."))                  # the course root folder
DM = os.path.join(C, "data_mixing", "src"); ROOT = os.path.join(C, "src", "parts")


def sub1(h, a, b):
    assert h.count(a) == 1, a
    return h.replace(a, b)


def nullsafe(s):
    n = s.count("$=id=>document.getElementById(id)")
    return s.replace("$=id=>document.getElementById(id)", "$=id=>document.getElementById(id)||document.createElement('div')"), n


# 1. styles and data of the old data_mixing page
open(os.path.join(P, "04_mx2_css.html"), "w").write(open(os.path.join(DM, "parts", "04_mx2_css.html")).read())
open(os.path.join(P, "22_js_mx2_data.js"), "w").write("// written by src/lesson/make_old.py from data_mixing/src/data/mx2_data.json (October 2026); do not edit\nwindow.MX2=" + open(os.path.join(DM, "data", "mx2_data.json")).read().strip() + ";\n")

# 2. the predict-then-reveal handler only (the rest of 23_js_mx2_rd.js draws lesson 11's figures)
s = open(os.path.join(DM, "parts", "23_js_mx2_rd.js")).read()
a = s.index("  document.querySelectorAll('.mx2-pred')"); b = s.index("  // bars helper")
open(os.path.join(P, "23_js_old_pred.js"), "w").write("// copied from data_mixing's 23_js_mx2_rd.js (its predict-then-reveal block only) by src/lesson/make_old.py\n(function(){\n" + s[a:b] + "})();\n")

# 3. the old scripts that draw mx2-s3 and mx2-s5, the 3D renderer and Fig. 3
JS = ["21_js_rd_page.js", "24_js_mx2_rd2.js", "25_js_mx2_dr.js", "25_js_mx2_fit.js", "25_js_s3.js", "29_js_sc_rm.js"]
for f in JS:
    s, n = nullsafe(open(os.path.join(DM, "parts", f)).read())
    out = f if f != "21_js_rd_page.js" else "21_js_rd_page.js"
    open(os.path.join(P, out), "w").write("// copied from data_mixing/src/parts/" + f + " by src/lesson/make_old.py (" + str(n) + " lookups made null-safe)\n" + s)

# 4. the old sections, under this page's heading
h = open(os.path.join(DM, "parts", "32_tab_adv_l12.html")).read()
body = h[h.index("</p>", h.index('id="adv-l12"')) + len("</p>"):]
body = body.replace("{{Token-budget planner|#t-plan}}", "{{Token-budget planner|n:3c65c17b0d0d819ea5d6c59471e66875#t-plan}} (on Mixing sources, lesson 11)")
H = ('<h2 id="adv-old">The October 2026 page: proxy models, curricula and stages</h2>\n'
     '<p class="pm-from">The sections of the older page "Data mixing, curricula and continued-pretraining ratios" that this lesson takes over, '
     'kept whole with their figures, ids and measured runs (DoReMi on five pools, Apple M1 Pro, October 2026), then the course root\'s '
     'older section on mixing and staging. They were written with The Pile\'s 22 components and five October pools as running examples; '
     'numbers are published (a paper\'s own table), derived or measured, as each label says. Section and figure numbers inside refer to the old pages.</p>\n')
r = open(os.path.join(ROOT, "20_read_c.html")).read()
a = r.index('<section id="rd-s7">'); b = r.index("</section>", a) + len("</section>")
s7 = r[a:b]
s7, n_ = re.subn(r" It is the method [A-Z]\w+ has used at work to set this ratio;", "", s7); assert n_ == 1   # a personal remark of the older page, dropped (no name kept here)
s7 = sub1(s7, '<h2>7. Mixing and staging: how much of each kind, and when</h2>', '<h2>The root page, section 7: Mixing and staging, how much of each kind, and when</h2>')
# its predict block in the old page's format (handled by 23_js_old_pred.js)
m = re.search(r'<div class="pr"><div class="q">(.*?)</div>\s*<div class="opts">(.*?)</div>\s*<div class="ans" hidden>(.*?)</div></div>', s7, re.S)
btns = re.findall(r'<button data-r="(\d)">(.*?)</button>', m.group(2))
right = "abc"[[k for k, (rr, _) in enumerate(btns) if rr == "1"][0]]
new = ('<div class="mx2-pred" data-ans="' + right + '"><div class="q">' + m.group(1) + '</div>\n<div class="opts">' +
       "".join('<button data-o="' + "abc"[k] + '">' + t + "</button>" for k, (_, t) in enumerate(btns)) +
       '</div>\n<div class="ans" hidden>' + m.group(3) + "</div></div>")
s7 = s7[:m.start()] + new + s7[m.end():]
s7 = s7.replace("{{Mixing lab|#t-mix}}", "{{Mixing lab|#t-mix}} tab")
s7 = s7.replace("section 1's table", "the root page's section 1 table")
s7 = s7.replace("(section 5)", "(the root page's section 5)")
open(os.path.join(P, "37_tab_adv_old.html"), "w").write(H + body.strip() + "\n" + s7 + "\n")

# 5. the root's Mixing lab: mx-s2, mx-s3, mx-s4 only
DROP = ["mx-s0", "mx-s1", "mx-s5", "mx-s6", "mx-s7"]
def cut_sections(h, ids):
    for i in ids:
        m = re.search(r'<section[^>]*id="' + i + r'"', h)
        if not m: continue
        a = m.start(); b = h.index("</section>", a) + len("</section>"); h = h[:a] + h[b:]
    return h
for f in sorted(os.listdir(ROOT)):
    if not re.match(r"34_tab_mix_[a-z]\.html$", f): continue
    h = cut_sections(open(os.path.join(ROOT, f)).read(), DROP)
    h = re.sub(r'<a href="#mx-s[015-7]">[^<]*</a>', "", h)
    h = h.replace("{{Reading tab|#t-read}}, section 7", "{{Advanced|#t-adv}} tab (the root page's section 7, copied)")
    open(os.path.join(P, "38" + f[2:]), "w").write("<!-- copied from the course root's src/parts/" + f + " by src/lesson/make_old.py (sections " + ", ".join(DROP) + " left out) -->\n" + h)
for f in sorted(os.listdir(ROOT)):
    if not re.match(r"34_js_mx_.*\.js$", f): continue
    s = open(os.path.join(ROOT, f)).read()
    s = s.replace("const $=id=>document.getElementById(id);", "const $=id=>document.getElementById(id)||document.createElement('div');")
    s = s.replace("function predict(id,onReveal){const el=$(id);if(!el)return;", "function predict(id,onReveal){const el=$(id);if(!el||!el.querySelector('.opts'))return;")   # its predict blocks were in the sections left out
    open(os.path.join(P, "5" + f[1:]), "w").write("// copied from the course root's src/parts/" + f + " by src/lesson/make_old.py (lookups null-safe)\n" + s)
print("ok")
