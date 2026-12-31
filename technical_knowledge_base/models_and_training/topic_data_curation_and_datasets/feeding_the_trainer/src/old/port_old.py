"""Copy the older page's units that lesson 19 takes over into this page's parts, unchanged (ran once, 2026-12-28).
Source: storage_and_loading/index.html as committed before the course rebuild (git HEAD on 2026-12-28), so prose numbers
are filled and links expanded exactly as readers saw them: sections sl-s8 (sharding, Fig. 7 stg-shard), sl-s9 (shuffling,
Fig. 8 stg-buf, the shuffle visualiser sl-s-card and its summary sl-shsum), sl-s10 (streaming), sl-s11 (loaders and
prefetch, sl-pf, the iterable-dataset worker trap, loader speed, mixing at load time), sl-s12 (resuming: the measured
table sl-restbl and the resume panel sl-r-card) and sl-s15 (design questions); its CSS (02_css.html, re-scoped from
#t-read to #t-adv) and the scripts these units need: window.SL (22_js_data.js), 23_js_sl_rd.js, 25_js_sl_vis.js,
26_js_sc_kit.js, 34_js_sc_shard.js, 35_js_sl_shuf.js, 36_js_sc_buf.js.
Changed, and only this: the blocks sit in the Advanced tab (CSS scope #t-adv); 25_js_sl_vis.js's early return when its
other figure (sl-shd, lesson 18's) is missing now returns only from that figure, so the prefetch figure still draws;
the old scripts register their redraws on the Advanced tab (41_js_old_shim.js and 49_js_old_unshim.js around them).
usage: python3 src/old/port_old.py <repo root>"""
import os, subprocess, sys
R = sys.argv[1]; D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/storage_and_loading"
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, "..", "parts")
show = lambda f: subprocess.run(["git", "-C", R, "show", "HEAD:" + f], capture_output=True, text=True, check=True).stdout
page = show(f"{D}/index.html").split("\n")


def find(pat, start=0):
    for i in range(start, len(page)):
        if pat in page[i]: return i
    raise SystemExit(f"not found: {pat}")


a = find('<div class="s3sp"><div class="s3R"><div id="stg-shard">'); b = find('<section id="sl-s13">')
units = "\n".join(page[a:b - 1]) + "\n"
assert units.count("<div") == units.count("</div>"), (units.count("<div"), units.count("</div>"))
a = find('<section id="sl-s15">'); b = find("</section>", a)
units += "\n".join(page[a:b + 1]) + "\n"
open(os.path.join(P, "36_tab_adv_c_old.html"), "w").write(units)
css = show(f"{D}/src/parts/02_css.html").replace("#t-read", "#t-adv")
open(os.path.join(P, "04_old_sl_css.html"), "w").write(css)
for src, dst in (("22_js_data.js", "42_js_old_sl_data.js"), ("23_js_sl_rd.js", "43_js_old_sl_rd.js"), ("26_js_sc_kit.js", "44_js_old_sc_kit.js"),
                 ("25_js_sl_vis.js", "45_js_old_sl_vis.js"), ("34_js_sc_shard.js", "46_js_old_sc_shard.js"),
                 ("35_js_sl_shuf.js", "47_js_old_sl_shuf.js"), ("36_js_sc_buf.js", "48_js_old_sc_buf.js")):
    s = show(f"{D}/src/parts/{src}")
    if src == "25_js_sl_vis.js":
        old = "const U=SLU,$=U.$,S=window.SL;if(!$('sl-shd'))return;"
        assert old in s; s = s.replace(old, "const U=SLU,$=U.$,S=window.SL;if(!$('sl-pf'))return;   /* lesson 19: was sl-shd (lesson 18's figure) */")
    open(os.path.join(P, dst), "w").write(f"// copied unchanged from storage_and_loading/src/parts/{src} (git HEAD 2026-12-28) by src/old/port_old.py\n" + s)
print("ok", len(units))
