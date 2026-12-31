"""Copies, unchanged in content, the older units lesson 16 takes over from two other pages, read from git HEAD (never
edited there): the course root's Post-training data lab sections pt-s2 and pt-s3 (HTML, CSS, data and the two scripts
that draw them) and synthetic_data's instruction-strategies table (section sy-s2d, the "Instructions and answers" part).
Changes made to the copies, so they run in this page's Advanced tab: #t-post becomes #t-adv; the lab's core script
skips its one-screen cards (pt-one, in pt-s0, not copied); ids keep their names (none clashes with this page's).
usage: python3 l16_port.py   (writes parts/30_tab_adv_a3_*.html, parts/35_js_pt_*.js, parts/05_pt_css.html)"""
import os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = os.path.join(HERE, "..", "parts")
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
git = lambda p: subprocess.run(["git", "show", "HEAD:" + p], cwd=HERE, capture_output=True, text=True, check=True).stdout
w = lambda name, s: open(os.path.join(PARTS, name), "w").write(s)

a = git(f"{D}/src/parts/35_tab_post_a.html")
css = re.search(r"<style>.*?</style>", a, re.S).group(0).replace("#t-post", "#t-adv")
css = re.sub(r"#t-adv (section|canvas|\.chk|\.meas|\.pub)\b", r"#t-adv :is(#pt-s2,#pt-s3) \1", css)   # generic rules: only on the copied sections
w("05_pt_css.html", "<!-- copied from the course root's Post-training data lab (src/parts/35_tab_post_a.html), rescoped to #t-adv -->\n" + css + "\n")
b, c = git(f"{D}/src/parts/35_tab_post_b.html"), git(f"{D}/src/parts/35_tab_post_c.html")
s2 = re.search(r'<section id="pt-s2">.*?</section>', b, re.S).group(0)
s3 = re.search(r'<section id="pt-s3">.*?</section>', c, re.S).group(0)
w("30_tab_adv_a3_b_pt.html", '<p class="l16-from">From the course root\'s Post-training data lab (copied 2026-12-28; the root keeps its own)</p>\n'
  + (s2 + "\n" + s3).replace("#t-post", "#t-adv").replace("{{Reading, section 9|#t-read}}", "the course root's Reading, section 9") + "\n")
for f in ["35_js_pt_0data.js", "35_js_pt_2browse.js", "35_js_pt_3filter.js"]:
    w(f, git(f"{D}/src/parts/{f}").replace("#t-post", "#t-adv"))
core = git(f"{D}/src/parts/35_js_pt_1core.js").replace("const TAB='t-post';", "const TAB='t-adv';").replace("#t-post", "#t-adv")
old = "  const one=document.getElementById('pt-one');\n"
assert old in core and "one.innerHTML=" in core
core = core.replace("  one.innerHTML=", "  if(one)one.innerHTML=")
w("35_js_pt_1core.js", core)
sy = git(f"{D}/synthetic_data/src/parts/20_read_b.html")
m = re.search(r"<h3>Instructions and answers: the same problem, other seeds</h3>.*?(?=</section>)", sy, re.S).group(0)
m = (m.replace("{{Post-training data|n:3f95c17b0d0d81318c3ec7e4564d7b42}} (section 2)", "this page (Advanced, A1, the older page's section 1)")
     .replace("terms of use (section 8)", "terms of use (lesson 14, Advanced, section 8)")
     .replace("the checks of section 6", "the checks of this lesson's section 6"))
assert "(section " not in m
w("30_tab_adv_a3_a_sy.html", '<p class="l16-from">From the Synthetic data page, section 2 (copied 2026-12-28; that page keeps its own)</p>\n'
  + m.replace("<h3>Instructions and answers: the same problem, other seeds</h3>", "<h3>Instructions and answers: the same problem, other seeds</h3>") + "\n")
import l16_split  # noqa: the split layout (fix list v3)
for _n, _f in (("30_tab_adv_a3_b_pt.html", l16_split.split), ("31_tab_pdat.html", l16_split.atlas)):
    _p = os.path.join(PARTS, _n); open(_p, "w").write(_f(open(_p).read()))
print("ported")
