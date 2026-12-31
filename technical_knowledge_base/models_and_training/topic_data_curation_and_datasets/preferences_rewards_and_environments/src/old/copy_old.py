"""Copy the units lesson 17 takes over from the PUBLISHED pages (git HEAD, read only) into this page's Advanced tab.

Sources (never edited): post_training_data sections pd-s3, pd-s5, pd-s6, pd-s7, pd-s9 and three items of pd-depth, with
their CSS, data (window.PD, trimmed to the keys these sections read), facts (@@key@@, filled by build.sh) and scripts;
the course root's Post-training data lab, section pt-s4 (answer checkers), with its data (window.PTD.checkers).
Writes parts/04_pd_old_css.html, parts/36_tab_adv_b..g.html, parts/40_js_pd_data.js, parts/41..48_js_pd_*.js and
data/old_facts.json. Edits on copy: headings renamed A1 to A6 with an "Extends" line, section numbers of the older page
pointed at these A sections or named as lesson 16's, '#t-read' scopes changed to '#t-adv', the "pending GPU run"
placeholder dropped (its run is recorded and shown by 24_pd_rd3.js). Run from anywhere: python3 copy_old.py
"""
import json, pathlib, re, subprocess

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent
PARTS = SRC / "parts"
ROOT = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
PD = D + "/post_training_data/src"
REV = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def show(path):
    r = subprocess.run(["git", "-C", ROOT, "show", "HEAD:" + path], capture_output=True, text=True)
    assert r.returncode == 0, path
    return r.stdout


def lines(path, a=None, b=None):
    L = show(path).split("\n")
    return "\n".join(L[a:b])


OLDNOTE = ('<p class="rw-old">From the course\'s earlier page "Post-training data: SFT, preference, verifiable-reward and environments" '
           '(October 2026), copied as it was published: measured on an Apple M1 Pro (CPU) on 2026-10-15 to 16, on samples of '
           'published datasets; hand labels there are one agent reader\'s. Its section numbers are replaced by this tab\'s A numbers.</p>')


def head(html, old, new, ext):
    assert old in html, old
    return html.replace(old, new, 1).replace(new + "</h2>", new + "</h2>\n<p class=\"rw-from\">" + ext + "</p>\n" + OLDNOTE, 1)


# ---- HTML -------------------------------------------------------------------------------------------------
c = show(PD + "/parts/20_read_c.html")
i = c.index('<div class="s3sp"><div class="s3R"><div id="stg-rs">')
a1 = head(c[i:], "<h2>3. Reasoning traces: rejection sampling, and who checks the checker",
          "<h2>A1. Rejection sampling with a checker: reasoning traces, and who checks the checker",
          "Extends section 4, Verifiable reward: a checker deciding which generated answers become training data.")
a1 = a1.replace("SFT trains on all of it (section 4)", "SFT trains on all of it (lesson 16)")
a1 = a1.replace("from the thinking (section 6)", "from the thinking (A3)")
a1 = a1.replace("today (0.8.0)", "in October 2026 (0.8.0)")  # expert v1: date it
a1 = a1.replace("today's version accepts", "the October 2026 version (0.8.0) accepts")  # expert v2: date it

e = show(PD + "/parts/20_read_e.html")
a2 = head(e, "<h2>5. Preference data: pairs, judges and the length trap",
          "<h2>A2. Preference data in depth: five recipes, binarization, length and a small judge",
          "Extends sections 1 to 3: preference pairs, where they come from, and judge bias.")
a2 = a2.replace('<div id="pd-judge-out"><div class="pend"><b>Pending GPU run</b> (src/scripts/run_pending.sh, about 30 minutes).</div></div>',
                '<div id="pd-judge-out"></div>')
assert "Pending GPU run" not in a2

f = show(PD + "/parts/20_read_f.html")
a3 = head(f, "<h2>6. Verifiable-reward data: a prompt, a label and a checker",
          "<h2>A3. Verifiable-reward data in depth: six checkers, pass rates, code tests, constraints",
          "Extends sections 4 to 6 and 8: checkers, pass rates, difficulty filters and weak graders.")
a3 = a3.replace("have a pass rate under 1/16 (in effect none of eight right)", "were never solved in 8 rollouts (0 of 8; for instruction-following rows, which count partial credit, under half a correct rollout)")  # expert v6: say 0 of 8 (HF histogram: total_correct_rollouts < 0.5)

g = show(PD + "/parts/20_read_g.html")
a4 = head(g, "<h2>7. Environments and trajectories: the row is a task",
          "<h2>A4. Environments and trajectories: the row is a task",
          "Extends section 7, Environment: what a software-engineering task row holds, and one trajectory turn by turn.")

h = show(PD + "/parts/20_read_h.html").split("\n")
j = [k for k, l in enumerate(h) if 'id="pd-s9"' in l][0]
a5 = head("\n".join(h[j:]), "<h2>9. What open recipes use now", "<h2>A5. What open recipes used (October 2026)",
          "Extends section 2, Delta learning, and section 6, Difficulty filtering: what five open recipes put in each stage.")
a5 = a5.replace("gives no signal (section 6)", "gives no signal (section 5 and A3)")

dep = show(PD + "/parts/20_read_i.html")
m = re.search(r'<details class="dp"><summary>Mistakes.*?</details>', dep, re.S).group(0)
m = m.replace("Math-Verify today disagrees", "Math-Verify 0.8.0 (October 2026) disagrees")  # expert v2: date it
m = m.replace("(section 3)", "(A1)").replace("(section 5)", "(A2)").replace("(section 6)", "(A3)")
m = re.sub(r"<li><b>An n-gram contamination rule.*?</li>\n?", "", m, flags=re.S)
meth = re.search(r'<details class="dp"><summary>Method and sources.*?</details>', dep, re.S).group(0)
meth = meth.replace("(<code>src/scripts/run_pending.sh</code>, section 5)", "(<code>src/scripts/run_pending.sh</code> of the earlier page, A2)")
a6tail = ('<section id="rw-oldmore"><h2>A6. Mistakes, and how the earlier page measured</h2>\n<p class="rw-from">Extends the whole lesson: '
          'three mistakes tied to the measurements in A1 to A3, and the earlier page\'s method (its scripts live in the earlier page\'s '
          '<code>src/scripts/</code>).</p>\n' + OLDNOTE + "\n" + m + "\n" + meth + "\n</section>\n")

# the course root's Post-training data lab, section pt-s4
R = D + "/src/parts"
post_c = show(R + "/35_tab_post_c.html")
pt4 = re.search(r'<section id="pt-s4">.*?</section>', post_c, re.S).group(0)
pt4 = pt4.replace("<h3>Answer checkers: when is an answer right?</h3>",
                  '<h2>A7. Answer checkers on reference solutions</h2>\n<p class="rw-from">Extends section 4, Verifiable reward: '
                  'six checkers run on the reference solutions themselves, where every answer is right.</p>\n'
                  '<p class="rw-old">From the course root\'s Post-training data lab (October 2026), copied as published: measured on an Apple M1 Pro (CPU), 2026-10-15.</p>')
pt4 = pt4.replace('<span data-pt="ref_join"></span>', '<span id="pt-refjoin"></span>')
pt4 = pt4.replace('<section id="pt-s4">', '<section id="pt-s4" class="rw-pt">')

for name, body in (("36_tab_adv_b.html", a1), ("36_tab_adv_c.html", a2), ("36_tab_adv_d.html", a3),
                   ("36_tab_adv_e.html", a4), ("36_tab_adv_f.html", a5 + "\n" + a6tail), ("36_tab_adv_g.html", pt4)):
    assert "#t-read" not in body, name
    (PARTS / name).write_text("<!-- written by src/old/copy_old.py from git HEAD " + REV + "; do not edit by hand -->\n" + body.rstrip() + "\n")

# ---- CSS --------------------------------------------------------------------------------------------------
css = show(PD + "/parts/20_read_0css.html").split("\n")
assert css[0].startswith('<div class="tab" id="t-read"')
css = "\n".join(css[1:]).replace("#t-read", "#t-adv")
post_a = show(R + "/35_tab_post_a.html")
ptcss = "\n".join(l.replace("#t-post", "#t-adv") for l in post_a.split("\n") if l.startswith("#t-post .pt-"))
css = css.replace("</style>", "/* the root Post-training data lab's section pt-s4 */\n" + ptcss + "\n</style>", 1)
(PARTS / "04_pd_old_css.html").write_text("<!-- written by src/old/copy_old.py: the earlier page's CSS, scoped to #t-adv -->\n" + css.rstrip() + "\n")

# ---- data -------------------------------------------------------------------------------------------------
pdd = json.loads(show(PD + "/data/pd_data.json"))
keep = ["check", "judge", "pref", "rl", "rl_hist", "code", "env", "trace", "pending"]
pdd = {k: pdd[k] for k in keep}
(PARTS / "40_js_pd_data.js").write_text("// written by src/old/copy_old.py from the earlier page's data/pd_data.json (keys " + ", ".join(keep) +
                                        "); do not edit by hand\nwindow.PD=" + json.dumps(pdd, ensure_ascii=False, separators=(",", ":")) + ";\n")
(SRC / "data/old_facts.json").write_text(show(PD + "/data/facts.json"))
ptd = show(R + "/35_js_pt_0data.js")
ptd = json.loads(ptd[ptd.index("window.PTD=") + len("window.PTD="):].rstrip().rstrip(";"))
(PARTS / "47_js_pt_data.js").write_text("// written by src/old/copy_old.py from the course root's 35_js_pt_0data.js (checkers only); do not edit by hand\n"
                                        "window.PTD={checkers:" + json.dumps(ptd["checkers"], ensure_ascii=False, separators=(",", ":")) + "};\n")

# ---- scripts ----------------------------------------------------------------------------------------------
rd1 = show(PD + "/parts/22_pd_rd1.js")
top = rd1[:rd1.index("// 0. four kinds")].replace("#t-read .pr", "#t-adv .pr")
tr = rd1[rd1.index("// 4. traces"):rd1.index("// 4. one row before")]
(PARTS / "41_js_pd_rd1.js").write_text("// written by src/old/copy_old.py: the earlier 22_pd_rd1.js, its helpers and the traces block only\n" + top + tr + "})();\n")
rd2 = show(PD + "/parts/23_pd_rd2.js")
k = rd2.index("// 9. overlap and contamination")
(PARTS / "42_js_pd_rd2.js").write_text("// written by src/old/copy_old.py: the earlier 23_pd_rd2.js without its contamination block\n" + rd2[:k] + "})();\n")
for src, dst in (("24_pd_rd3.js", "43_js_pd_rd3.js"), ("26_js_sc_rs.js", "44_js_pd_sc_rs.js"), ("28_js_sc_pref.js", "45_js_pd_sc_pref.js"),
                 ("32_pd_pair.js", "46_js_pd_pair.js"), ("33_pd_chk.js", "46_js_pd_ylab.js")):
    s = show(PD + "/parts/" + src)
    assert "#t-read" not in s, src
    note = ", unchanged"
    if src == "33_pd_chk.js":  # expert v2: date the undated "today"
        s = s.replace("Math-Verify today differs from the recorded 2025 verdict", "Math-Verify 0.8.0 (October 2026) differs from the recorded 2025 verdict"); note = ", one label dated"
    (PARTS / dst).write_text("// written by src/old/copy_old.py: the earlier page's " + src + note + "\n" + s)
ck = show(R + "/35_js_pt_4check.js")
ck = ck[:ck.index("  // ---------------- contamination checker")]
shim = ("// written by src/old/copy_old.py: the course root's 35_js_pt_4check.js, answer-checker block only, on a small stand-in for window.PT\n"
        "window.PT=window.PT||(function(){const D=window.PTD;const esc=s=>String(s==null?'':s).replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c]));\n"
        "  const fmt=(x,d)=>(x==null||!isFinite(x))?'n/a':Number(x).toLocaleString('en-GB',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});\n"
        "  const pct=(x,d)=>fmt(100*x,d==null?1:d)+'%';return {D,esc,fmt,pct}})();\n"
        "(function(){const C=window.PTD&&PTD.checkers,el=document.getElementById('pt-refjoin');if(!C||!el)return;const f=PT.fmt;\n"
        "  el.textContent=f(C.joined.gsm8k)+' of '+f(C.rows.gsm8k)+' GSM8K and '+f(C.joined.MATH)+' of '+f(C.rows.MATH)+' MATH'})();\n")
(PARTS / "48_js_pt_check.js").write_text(shim + ck.rstrip() + "\n})();\n")
print("copied from HEAD", REV)
