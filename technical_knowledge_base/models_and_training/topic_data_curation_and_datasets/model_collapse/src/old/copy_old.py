"""Copy the older page's model-collapse section (synthetic_data sy-s7: 7a to 7f) into this page's Advanced tab, alive.
Source: the CURRENT published synthetic_data at git HEAD (read only: `git show HEAD:<path>`; that page is being rebuilt
as lesson 14 at the same time and is never edited from here). Writes:
  parts/32_tab_adv_old.html   the section's HTML (old lines 1 to 112 of 20_read_f.html), ids unchanged
  parts/33_js_sy_0data.js     window.SY = {bigram, collapse_ref} (from the old syn_data.json; collapse_ref is this page's rerun)
  parts/33_js_sy_1col.js      the categorical widget (old 25_sy_rd4_collapse.js, unchanged)
  parts/33_js_sy_2surv.js     the survival calculator and the bigram animation (old 23_sy_rd2.js, those two blocks)
  parts/33_js_sy_3stage.js    Fig. 4, the 3D stage (old 28_js_sc_col.js, unchanged)
  data/old_facts.json         the old facts the section uses (cat_*, bg_*)
Changes made, all listed in src/README.md: the heading renamed for the Advanced tab; the ToEdit row's pointer "(the narrowing
section 6 measures)" names the older page's section 6, marked in place; Kazdan's "Gemma 2 (2B to 27B)" is kept (checked:
Fig. 3 of v4 plots 2B, 9B and 27B); the "Not run here" box gets a line pointing to this
lesson's runs; the script path in two captions points to this page's src/toys/."""
import json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
OLD = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/synthetic_data/src/"
show = lambda p: subprocess.run(["git", "show", "HEAD:" + OLD + p], cwd=SRC, capture_output=True, text=True, check=True).stdout

html = show("parts/20_read_f.html").split("\n")
assert html[0] == '<section id="sy-s7">' and html[111] == "</section>", (html[0], html[111])
sec = "\n".join(html[:112])
def sub(a, b, s, n=1):
    assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
sec = sub("<h2>7. Model collapse: what the experiments show, and what they do not</h2>",
          "<h2>A1. The older page's model collapse section</h2>\n<p class=\"small mute\">Copied from the older page \"Synthetic data: rephrasing, textbooks and model collapse\" (its section 7, written in October 2026), with its figures and widgets alive. It extends sections 2 to 5 of the Reading tab. Its numbers were measured then on an Apple M1 Pro (CPU) and are labelled as they were. Edits made in copying are marked in place; the script paths now point to this page's <code>src/toys/</code>.</p>", sec)
sec = sub("(the narrowing section 6 measures)", "(the narrowing the older page's section 6 measured <span class=\"mute\">[edited in copying: that section is now in lesson 14]</span>)", sec)
sec = sub("src/scripts/collapse_categorical.py", "src/toys/collapse_categorical.py", sec)
i = sec.index("Not run here: a neural model trained from scratch")
j = sec.index("</div></details>", i)
sec = sec[:j] + "<p><b>Now run (December 2026, added in copying):</b> this lesson trains sparrow from scratch generation after generation (Reading tab, sections 4 to 6).</p>" + sec[j:]
open(os.path.join(SRC, "parts", "32_tab_adv_old.html"), "w").write(sec + "\n")

syn = json.loads(show("data/syn_data.json"))
ref = json.load(open(os.path.join(SRC, "data", "collapse_ref.json")))
open(os.path.join(SRC, "parts", "33_js_sy_0data.js"), "w").write(
    "// written by src/old/copy_old.py from the older page's data (bigram) and src/data/collapse_ref.json; do not edit by hand\n"
    "window.SY=" + json.dumps(dict(bigram=syn["bigram"], collapse_ref=ref), separators=(",", ":")) + ";\n")
col = show("parts/25_sy_rd4_collapse.js").replace("src/scripts/collapse_categorical.py", "src/toys/collapse_categorical.py")
open(os.path.join(SRC, "parts", "33_js_sy_1col.js"), "w").write("// copied by src/old/copy_old.py from the older page (25_sy_rd4_collapse.js)\n" + col)
rd2 = show("parts/23_sy_rd2.js")
a = rd2.index("  (function(){const pS=document.getElementById('sy-surv-p')"); b = rd2.index("  // cost calculator")
head = "// copied by src/old/copy_old.py from the older page (23_sy_rd2.js: survival calculator and bigram animation)\n(function(){\n  const D=window.SY||{},esc=RD.esc;\n"
open(os.path.join(SRC, "parts", "33_js_sy_2surv.js"), "w").write(head + rd2[a:b] + "})();\n")
open(os.path.join(SRC, "parts", "33_js_sy_3stage.js"), "w").write("// copied by src/old/copy_old.py from the older page (28_js_sc_col.js)\n" + show("parts/28_js_sc_col.js"))
facts = json.loads(show("data/facts.json"))
keep = sorted(set(re.findall(r"@@([A-Za-z0-9_]+)@@", sec)))
json.dump({k: facts[k] for k in keep}, open(os.path.join(SRC, "data", "old_facts.json"), "w"), indent=0)
img = subprocess.run(["git", "show", "HEAD:" + OLD.replace("src/", "") + "img/shumailov_2024_fig1.webp"], cwd=SRC, capture_output=True, check=True).stdout
os.makedirs(os.path.join(SRC, "..", "img"), exist_ok=True); open(os.path.join(SRC, "..", "img", "shumailov_2024_fig1.webp"), "wb").write(img)
open(os.path.join(SRC, "..", "img", "CREDITS.md"), "w").write(subprocess.run(["git", "show", "HEAD:" + OLD.replace("src/", "") + "img/CREDITS.md"], cwd=SRC, capture_output=True, text=True, check=True).stdout)
print("copied:", len(sec), "chars of HTML,", len(keep), "facts")
