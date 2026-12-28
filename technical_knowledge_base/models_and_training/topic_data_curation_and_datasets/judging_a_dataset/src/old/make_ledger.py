"""The knowledge ledger of the old units this lesson takes over (teaching-contract.md, Length). Reads the older pages
as committed (git show HEAD:<page>/index.html, read only), cuts out the sections named in the course map for lesson 2,
and writes one unit per sentence to ../ledger.json with a key (a distinctive run of words) that must be found on this
page. Labels: depth (kept in the Advanced tab), core (also taught in the Reading tab), fat (navigation only).
usage: python3 old/make_ledger.py   (from src/)"""
import html, json, re, subprocess, os
H = os.path.dirname(os.path.abspath(__file__))
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
def page(p): return subprocess.run(["git", "show", f"HEAD:{D}/{p}index.html"], capture_output=True, text=True, check=True, cwd=H).stdout
def cut(h, start, end):
    i = h.index(start); j = h.index(end, i); return h[i:j]
def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
root, pc, qc = page(""), page("pretraining_corpora/"), page("quality_classifiers_and_data_selection/")
SECT = [("root rd-s1", text(cut(root, '<section id="rd-s1"', '</section>'))),
        ("pretraining_corpora pc-s5", text(cut(pc, '<section id="pc-s5"', 'src/make_ablations.py'))),
        ("quality_classifiers qc-s11", text(cut(qc, '<section id="qc-s11"', '</ol></div>'))),
        ("root Pipeline lab section 6 (drop count)", text(cut(root, 'A filter\'s drop count says nothing', 'Eight per rule is enough to see a pattern, not to estimate a rate'))) ,
        ("root Pipeline lab mistakes (drop count)", text(cut(root, 'Reading a drop count as a quality measure', 'Tuning thresholds on one file')))]
FAT = ("The Quality lab measures", "Pick a study.")   # a pointer to a lab tab and a widget instruction
import sys
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "..", "..", "html_utils"))
import ledger as L
here = L.norm(L.visible("models_and_training/topic_data_curation_and_datasets/judging_a_dataset"))
def pick(sent):
    """the longest run of 4 to 9 words of the sentence (as the ledger normalises it) found on this page"""
    w = L.norm(sent).split()
    for k in range(min(9, len(w)), 3, -1):
        for i in range(0, len(w) - k + 1):
            c = " ".join(w[i:i + k])
            if c in here: return c
    for k in (3, 2, 1):                      # a short but distinctive run (a file name, a number pair)
        for i in range(0, len(w) - k + 1):
            c = " ".join(w[i:i + k])
            if len(c) > 12 and c in here: return c
    return ""
units, n = [], 0
for src, t in SECT:
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"])", t):
        if len(sent.split()) < 4: continue
        n += 1
        lab = "fat" if any(f in sent for f in FAT) else "depth"
        units.append({"id": n, "tab": "t-adv", "section": src, "text": sent, "label": lab, "key": pick(sent), "where": ""})
# units also taught in the Reading tab
for u in units:
    if u["text"].startswith(("The cleanest evidence is a data ablation", "A corpus's quality cannot be seen by reading it")): u["label"] = "core"
json.dump(units, open(os.path.join(H, "..", "ledger.json"), "w"), indent=1, ensure_ascii=False)
print(len(units), "units")
