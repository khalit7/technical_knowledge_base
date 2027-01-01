"""Copy the older sections and tabs this page takes over, from the CURRENT PUBLISHED pages (git show HEAD:<path>), with
their visuals alive, and update the stale facts with dates. Read-only on git; writes only into this page's src/.
Sources (inv/old_pages.md, MAP row 20):
  root (Topic: data-curation-and-datasets): Tool map tab (36_*), Fig. 2 corpus sizes (23_js_rd_s012.js, 22_js_rd_data.js lin),
      Fig. 5 sizing calculator (28_js_rd_calc.js); its Reading sections 1, 9, 11 and rd-iq go to snips/ for hand placement.
  pretraining_corpora: section 3 lineage (Fig. 1 stg-lin 30_js_sc_lin.js, the tree 31_pc_lin.js, tables 25_pc_rd_lin.js),
      section 8 measured samples (28_pc_rd_ms.js), sections 9 and 10, Corpus comparer and What to train on tabs; data 22_pc_data.js.
Updates (each dated): Tool map versions and pushes re-read 2026-12-31 (inputs/tool_versions_2026-12-31.json); FinePhrase added to
the lineage and Fig. 2; Nemotron-CC v2.1's synthetic share and gate; Dolma 3.5 pool in Fig. 2.
usage: python3 src/old/port.py"""
import json, os, re, subprocess

H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, ".."); PARTS = os.path.join(SRC, "parts"); SNIP = os.path.join(H, "snips")
os.makedirs(SNIP, exist_ok=True)
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
REPO = subprocess.check_output(["git", "-C", H, "rev-parse", "--show-toplevel"], text=True).strip()
TPL = os.path.join(REPO, ".claude/skills/explainer-page/build/templates")


def show(path):
    return subprocess.check_output(["git", "-C", REPO, "show", "HEAD:" + path], text=True)


def root(f): return show(f"{D}/src/parts/{f}")
def pc(f): return show(f"{D}/pretraining_corpora/src/{f}")
# link texts that are former titles of their pages (check_stale.py TITLE), set to the titles in pages.json on 2026-12-31
RETITLE = {"{{Data mixing|": "{{Mixing sources: weights, repetition and epochs|",
           "{{Decontamination, PII and data governance|": "{{Decontamination: keeping the test out of the training data|",
           "{{Extraction and filtering|": "{{Extraction: from a page's HTML to its main text|",
           "{{LLM training: the whole pipeline|": "{{LLM training: the whole pipeline, read last|",
           "{{Quality classifiers and data selection|": "{{Quality classifiers: fastText on a reference set|",
           "{{Storage and loading at scale|": "{{From documents to tokens on disk: formats, shards, packing|",
           # lesson 18 published under its new title 2027-01-01 (full title as link text, review round 2); the snips were retitled in place the same day,
           # and the Tool map's packing note and Go deeper (36_tab_map_c) took the root's new text (rewire_l18_pending.md)
           "{{Storage and loading at scale: formats, shards, streaming|": "{{From documents to tokens on disk: formats, shards, packing|",
           "{{Storage and loading|n:": "{{From documents to tokens on disk: formats, shards, packing|n:",
           "(measured by the Storage and loading at scale page)": "(measured on lesson 18, From documents to tokens on disk)"}
def retitle(text):
    for a, b in RETITLE.items(): text = text.replace(a, b)
    return text
def put(name, text): open(os.path.join(PARTS, name), "w").write(retitle(text))
def snip(name, text): open(os.path.join(SNIP, name), "w").write(retitle(text))
def js_obj(s):
    return json.loads(s[s.index("{"):s.rstrip().rstrip(";").rindex("}") + 1])


HEAD_NOTE = "// copied by src/old/port.py from git HEAD:{} on 2026-12-31{}\n"

# ---------------- pretraining_corpora: data
P = js_obj(pc("parts/22_pc_data.js"))
C = P["corpora"]
byid = {c["id"]: c for c in C}
n2 = byid["nemotron_cc2"]
n2["status"] = n2["status"] + "; v2.1 (2025-12-15): 2,544.8B new tokens, 93.6% of them synthetic (derived from its card); both re-touched 2026-12-07 (read 2026-12-28)"
n2["gated"] = "yes: NVIDIA Data Access Agreement for Model Training, manual approval"
d3 = byid["dolma3"]
d3["status"] = d3["status"] + "; Dolma 3.5 pool (created 2026-03-25, last change 2026-07-10): nearly 10 trillion tokens, no mixing or upsampling, PDFs re-OCRed, crawl cutoff November 2025 (read 2026-12-28)"
C.append({"id": "finephrase", "idea": "Keep the source, change the form: every FineWeb-Edu page rewritten four ways by a small model.",
          "name": "FinePhrase", "org": "Hugging Face", "date": "2026-03", "kind": "web",
          "parents": {"fineweb_edu": "filtered from"},
          "source": "FineWeb-Edu's sample-350BT, rewritten by SmolLM2-1.7B-Instruct with four prompts (FAQ, maths problem, table, tutorial)",
          "tokens_b": 486.4, "tok": "SmolLM2 completion tokens",
          "size": "1,354,044,711 rewrites, 486,367,076,933 completion tokens (card)",
          "recipe": "datatrove inference blocks; temperature 1.0, top-k 50, up to 2,048 new tokens; source text kept beside each rewrite",
          "lic": "odc-by", "lic_cls": "open",
          "terms": "ODC-By on the compilation; the rewrites inherit the generator's terms (SmolLM2, Apache-2.0) and the source pages' Common Crawl terms",
          "gated": "no", "users": "Ablations in its makers' Synthetic Data Playbook (2026)",
          "evidence": "Its maths prompt alone: 15.20 on its makers' benchmark average against 13.77 for DCLM-baseline (arXiv 2604.13977v2, as read for this course 2026-12-28)",
          "status": "Released 2026 (last change 2026-03-31)", "hf": "HuggingFaceFW/finephrase",
          "srcs": [["HuggingFaceFW/finephrase", "https://huggingface.co/datasets/HuggingFaceFW/finephrase"], ["arXiv 2604.13977", "https://arxiv.org/abs/2604.13977"]]})
keep = {k: P[k] for k in ["corpora", "crawls", "measured", "mixes"]}
put("31_js_pc_data.js", "// written by src/old/port.py from git HEAD:" + D + "/pretraining_corpora/src/parts/22_pc_data.js (generated there by build_data.py, checked 2026-10-14); keys corpora, crawls, measured, mixes kept; FinePhrase added and Nemotron-CC v2.1, Dolma 3.5 updated 2026-12-31; do not edit by hand\nwindow.PC=" + json.dumps(keep, separators=(",", ":"), ensure_ascii=False) + ";\n")
for src, dst in [("parts/25_pc_rd_lin.js", "31_js_pc_genlin.js"), ("parts/31_pc_lin.js", "31_js_pc_lin.js"), ("parts/28_pc_rd_ms.js", "31_js_pc_ms.js"),
                 ("parts/30_js_sc_lin.js", "31_js_sc_lin.js"), ("parts/32_pc_cmp.js", "37_js_pc_cmp.js"), ("parts/33_pc_pick.js", "38_js_pc_pick.js")]:
    t = pc(src)
    if dst == "31_js_pc_lin.js":  # verify_layout: an animation plays once in view and stops when the reader takes a control
        old = "ms:1300,label:'Corpus',start:rows.length-1,auto:false,"
        assert old in t; t = t.replace(old, "ms:700,label:'Corpus',start:RD.RM?rows.length-1:0,auto:true,")
        note = "; autoplay once in view from the first corpus (700 ms a step), 2026-12-31"
    else: note = ""
    put(dst, HEAD_NOTE.format(f"{D}/pretraining_corpora/src/{src}", note) + t)
put("37_tab_pccmp.html", pc("parts/32_tab_pccmp.html"))
put("38_tab_pcpick.html", pc("parts/33_tab_pcpick.html"))
put("25_js_s3.js", open(os.path.join(TPL, "25_js_s3.js")).read())
# old pretraining_corpora facts used by the copied HTML (@@ms_*@@, @@lin_n@@)
F = json.loads(pc("data/facts.json"))
json.dump(F, open(os.path.join(SRC, "data", "old_pc_facts.json"), "w"), indent=0, ensure_ascii=False)
for f in "adhi":
    snip(f"pc_read_{f}.html", pc(f"parts/20_read_{f}.html"))
snip("pc_read_a_style.html", "".join(re.findall(r"<style>.*?</style>", pc("parts/20_read_a.html"), re.S)))
snip("pc_more.html", pc("parts/39_tab_more.html"))

# ---------------- root: Fig. 2 data and code, Fig. 5 calculator, Tool map
R = root("22_js_rd_data.js")
R = R.replace("['Nemotron-CC v2.1',2025.96,2.5e12,'web',0,'2.5T new tokens to add to v2: three 2025 crawls, translated and rephrased data.','https://huggingface.co/datasets/nvidia/Nemotron-CC-v2.1']",
              "['Nemotron-CC v2.1',2025.96,2.5e12,'web',0,'2,544.8B new tokens to add to v2: three 2025 crawls, translated and rephrased data; 93.6% of the new tokens are synthetic (derived from its card, read 2026-12-28); gated behind NVIDIA\\'s data agreement.','https://huggingface.co/datasets/nvidia/Nemotron-CC-v2.1'],\n"
              "['FinePhrase',2026.22,486.4e9,'syn',0,'FineWeb-Edu pages rewritten by SmolLM2-1.7B as FAQs, maths problems, tables and tutorials: 486.4B completion tokens (card, 2026-03-31).','https://huggingface.co/datasets/HuggingFaceFW/finephrase'],\n"
              "['Dolma 3.5 pool',2026.5,10e12,'mixed',0,'\"Nearly 10 trillion tokens\", no mixing or upsampling: web to a November 2025 cutoff, re-OCRed PDFs, 1.35T tokens of code (card, last change 2026-07-10).','https://huggingface.co/datasets/allenai/dolma3.5_pool']")
assert "FinePhrase" in R
put("32_js_rd_data.js", HEAD_NOTE.format(f"{D}/src/parts/22_js_rd_data.js", "; lin: Nemotron-CC v2.1 note updated, FinePhrase and Dolma 3.5 pool added") + R)
S = root("23_js_rd_s012.js")
S = S.replace("const col={web:'var(--c1)',mixed:'var(--c2)',pdf:'var(--c4)'};", "const col={web:'var(--c1)',mixed:'var(--c2)',pdf:'var(--c4)',syn:'var(--rc-fp)'};")
S = S.replace("const x=y=>L+(y-2019)/(2026.3-2019)*(W-L-R)", "const x=y=>L+(y-2019)/(2026.8-2019)*(W-L-R)")
S = S.replace("x(yr+0.5>2026.3?yr:yr+0.5),H-10,yr===2026?'':String(yr)", "x(yr+0.5),H-10,String(yr)")
assert "syn:'var(--rc-fp)'" in S and "2026.8" in S
put("32_js_rd_s012.js", HEAD_NOTE.format(f"{D}/src/parts/23_js_rd_s012.js", "; FinePhrase colour and the 2026 column added") + S)
put("32_js_rd_calc.js", HEAD_NOTE.format(f"{D}/src/parts/28_js_rd_calc.js", "") + root("28_js_rd_calc.js"))
TMD = js_obj(root("36_js_tm_0data.js"))
V = json.load(open(os.path.join(H, "inputs", "tool_versions_2026-12-31.json")))
changed = []
for t in TMD["tools"]:
    m = t.get("m") or {}
    p = t.get("pypi")
    if p and p in V["pypi"] and "ver" in V["pypi"][p] and m.get("ver") and V["pypi"][p]["ver"] != m.get("ver"):
        changed.append(f'{t["name"]} {m.get("ver")} to {V["pypi"][p]["ver"]}')
        m["ver"], m["verDate"] = V["pypi"][p]["ver"], V["pypi"][p]["date"]
    r = m.get("repo")
    if r in V["github"] and V["github"][r].get("pushed"):
        m["pushed"] = V["github"][r]["pushed"]
        if V["github"][r].get("archived") is not None: m["archived"] = V["github"][r]["archived"]
TMD["asof"] = "2026-12-31"
put("36_js_tm_0data.js", "// written by src/old/port.py from git HEAD:" + D + "/src/parts/36_js_tm_0data.js (generated there by src/map/gen_data.py, read 2026-10-14); PyPI versions and GitHub pushes re-read 2026-12-31 (src/old/inputs/tool_versions_2026-12-31.json); do not edit by hand\nwindow.TM_DATA=" + json.dumps(TMD, separators=(",", ":"), ensure_ascii=False) + ";\n")
json.dump(changed, open(os.path.join(H, "inputs", "tool_versions_changed.json"), "w"), indent=0)
for f in ["36_js_tm_1core.js", "36_js_tm_2pick.js", "36_js_tm_3line.js", "36_js_tm_4toy.js"]:
    t, note = root(f), ""
    if f == "36_js_tm_3line.js":  # verify_layout: the lineage by year plays once in view, stops on any control (2026-12-31)
        old = "ms:2200,auto:false,label:'Year'"; assert old in t; t = t.replace(old, "ms:2200,label:'Year'"); note = "; autoplay once in view, 2026-12-31"
    put(f, HEAD_NOTE.format(f"{D}/src/parts/{f}", note) + t)
for f in ["36_tab_map_a.html", "36_tab_map_b.html", "36_tab_map_c.html"]:
    t = root(f)
    if f.endswith("_b.html"):  # verify_layout: the lineage chart beside its text, in a split (2026-12-31)
        i = t.index('<section id="tm-s-line">'); j = t.index('</section>', i) + len('</section>')
        sec = t[i:j]; bi = sec.index('<div class="tm-box" id="tm-lcard">'); bj = sec.index('<details class="tm-iq">')
        box, det = sec[bi:bj], sec[bj:sec.index('</section>')]
        new = ('<div class="s3sp"><div class="s3L">' + sec[:bi] + '</section></div><div class="s3R"><div class="s3side">' + box +
               '</div></div></div>\n' + det)
        t = t[:i] + new + t[j:]
    if f.endswith("_a.html"):
        old = '<b>checked live on <span id="tm-asof"></span></b> against PyPI, the GitHub API and feeds, and the Hugging Face API.'
        assert old in t
        t = t.replace(old, '<b>checked live on 14 October 2026</b> against PyPI, the GitHub API and feeds, and the Hugging Face API, for the course\'s first version; <b>versions and last pushes re-read on <span id="tm-asof"></span></b> for this page (16 newer releases; descriptions, statuses and corpus facts are as of October, and section 3 of the Reading tab has the corpora as of December).')
    put(f, t)
for f in ["20_read.html", "20_read_a.html", "20_read_c.html", "20_read_d.html", "20_read_e.html", "39_tab_more.html", "01_head.html"]:
    snip("root_" + f, root(f))
snip("pc_head.html", pc("parts/01_head.html"))
print("ported;", len(changed), "tool versions changed:", "; ".join(changed))
