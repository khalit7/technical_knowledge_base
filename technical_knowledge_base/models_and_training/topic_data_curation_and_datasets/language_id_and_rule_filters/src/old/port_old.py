"""Copy the older pages' units that lesson 4 takes over into this page's parts, unchanged (ran once, 2026-12-28).
Sources: the built pages as committed before the course rebuild (git HEAD on 2026-12-28), so prose numbers are filled
and links expanded exactly as readers saw them:
  extraction_and_filtering/index.html: ef-s6, ef-s6b, ef-s7, ef-s7b (language ID, the rule gates and rule table),
     ef-s9, ef-s10 (line-level filtering, URL filters), ef-s13 (checklists); tabs Rule workbench and Label browser;
     its scripts 23, 25, 26, 29, 33, 35, 37 and the EF data (22_js_data.js) reduced to the keys these units read
  index.html (topic root): Pipeline lab sections pip-s-url, pip-s-lid, pip-s-rules, pip-s-labels, pip-s-mist with the
     tab's style, scripts 31_js_pip_0data, _1core, _3ext, _4rules; the defaults aside of rd-s3
Nothing is rewritten except: ids of the copied tabs where they would clash, the opening note of each copied block, and
the old tabs' "hidden" wrappers. usage: python3 src/old/port_old.py <repo root>"""
import json, os, re, subprocess, sys
R = sys.argv[1]; D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, "..", "parts")
show = lambda f: subprocess.run(["git", "-C", R, "show", "HEAD:" + f], capture_output=True, text=True, check=True).stdout
ef, root = show(f"{D}/extraction_and_filtering/index.html").split("\n"), show(f"{D}/index.html").split("\n")


def find(lines, pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]: return i
    raise SystemExit(f"not found: {pat}")


def block(lines, a, b):
    return "\n".join(lines[a:b]) + "\n"


NOTE = ('<p class="lr-old">From the older page {page} (built October 2026): one WARC file of the same crawl (20,991 responses), '
        'run on an Apple M1 Pro with datatrove 0.10.1; labels by Claude, the agent that built it (one reader). Kept as dated old material.</p>\n')
# ---- extraction_and_filtering: language ID and rules (ef-s6 .. ef-s7b), line-level and URL (ef-s9, ef-s10), checklists (ef-s13)
a = find(ef, '<section id="ef-s6">') - 1; b = find(ef, '<section id="ef-s8">')
s69 = block(ef, a, b)
a = find(ef, 'id="ef-ln-card"'); b = find(ef, '<section id="ef-s11">') - 1
s910 = block(ef, a, b)
a = find(ef, '<section id="ef-s13">'); b = find(ef, '<div class="tab" id="t-ext"') - 1
s13 = block(ef, a, b)
OLDNAME = "Extraction and filtering"
with open(os.path.join(P, "35_tab_adv_c_old.html"), "w") as f:
    f.write('<h2 id="lr-old-ef">Older measurements: language ID and rules on one WARC</h2>\n' + NOTE.format(page=OLDNAME) +
            '<p class="lr-old">Its section numbers (6, 7, 9, 10, 13) are the old page\'s. Section 8 (library defaults) is taught in the Reading tab and in lesson 3; sections 11 (toxicity) and 12 (cost) belong to lessons 10 and 3.</p>\n')
    f.write(s69 + s910 + s13)
# ---- tabs: Rule workbench and Label browser (from the same page)
for tab, name in (("t-rules", "36_tab_rules.html"), ("t-labels", "37_tab_labels.html")):
    a = find(ef, f'<div class="tab" id="{tab}" hidden>'); b = find(ef, '<div class="tab" id="', a + 1)
    body = block(ef, a, b).replace(f'<div class="tab" id="{tab}" hidden>', f'<div class="tab" id="{tab}" role="tabpanel" hidden>', 1)
    body = body.replace("</h2>\n", "</h2>\n" + NOTE.format(page=OLDNAME), 1)
    open(os.path.join(P, name), "w").write(body)
# ---- root Pipeline lab: tab style + sections url, lid, rules, labels, mistakes
a = find(root, '<div class="tab" id="t-pipe"'); st_a = find(root, "<style>", a); st_b = find(root, "</style>", a)
style = block(root, st_a, st_b + 1)
def sec(id_, end_pat):
    i = find(root, f'<section id="{id_}">'); j = find(root, end_pat, i + 1); return block(root, i, j)
url = sec("pip-s-url", '<section id="pip-s-extract">')
lid = sec("pip-s-lid", '<section id="pip-s-pii">')            # lid, rules, labels
mist = sec("pip-s-mist", '<div class="tab" id="t-dedup"')
mist = mist[: mist.rfind("</div>")] if mist.rstrip().endswith("</div>") else mist
with open(os.path.join(P, "38_tab_pipe.html"), "w") as f:
    f.write('<div class="tab" id="t-pipe" role="tabpanel" hidden>\n' + style +
            '<h2>Pipeline lab: URL filter, language ID and rules on one WARC</h2>\n' + NOTE.format(page="Topic: data-curation-and-datasets (its Pipeline lab tab)") +
            url + lid + mist + "</div>\n")
# ---- root rd-s3: the defaults aside (a closed block inside section 3)
i = find(root, '<section id="rd-s3">'); j = find(root, "</section>", i)
s3 = block(root, i, j + 1)
m = re.search(r'<details[^>]*>(?:(?!</details>).)*?(?:default|Default)(?:(?!</details>).)*?</details>', s3, re.S)
assert m, "rd-s3 defaults aside not found"
open(os.path.join(HERE, "rd_s3_defaults.html"), "w").write(m.group(0) + "\n")
# ---- scripts, unchanged, renamed so they run after this page's own (data before code)
efp = f"{D}/extraction_and_filtering/src/parts/"; rp = f"{D}/src/parts/"
EF = json.loads(re.search(r"window\.EF=(\{.*\});?\s*$", show(efp + "22_js_data.js"), re.S).group(1))
keep = ["chain", "lid", "lines", "linesEx", "url", "pipe", "wb", "labels", "traf", "c4var"]
open(os.path.join(P, "40_js_old_ef_0data.js"), "w").write(
    "// ---- older page's data (extraction_and_filtering, 22_js_data.js at git HEAD 2026-12-28), keys " + ", ".join(keep) +
    "; copied by src/old/port_old.py; do not edit ----\nwindow.EF=" + json.dumps({k: EF[k] for k in keep}, separators=(",", ":")) + ";\n")
for src, dst in (("23_js_ef_common.js", "40_js_old_ef_1common.js"), ("25_js_ef_read2.js", "40_js_old_ef_2read.js"),
                 ("26_js_ef_figs.js", "40_js_old_ef_3figs.js"), ("29_js_sc_gate.js", "40_js_old_ef_4gate.js"),
                 ("33_js_ef_lid.js", "40_js_old_ef_5lid.js"), ("35_js_ef_rules.js", "40_js_old_ef_6rules.js"),
                 ("37_js_ef_labels.js", "40_js_old_ef_7labels.js")):
    open(os.path.join(P, dst), "w").write(show(efp + src))
for src, dst in (("31_js_pip_0data.js", "41_js_old_pip_0data.js"), ("31_js_pip_1core.js", "41_js_old_pip_1core.js"),
                 ("31_js_pip_3ext.js", "41_js_old_pip_3ext.js"), ("31_js_pip_4rules.js", "41_js_old_pip_4rules.js")):
    open(os.path.join(P, dst), "w").write(show(rp + src))
open(os.path.join(P, "04_old_ef_css.html"), "w").write(show(efp + "02_css.html"))
print("ported")
