"""The knowledge ledger of the older units this lesson takes over (teaching-contract.md, Length). Reads the older pages
as committed (git show HEAD:<page>/index.html, read only), cuts out the units named in the course map for lesson 4,
and writes one unit per sentence to ../ledger.json with a key (a distinctive run of words) that must be found on this
page. Labels: depth (kept in the Advanced tab or a lab tab), core (also taught in the Reading tab), fat (navigation and
widget instructions only).
usage: python3 old/make_ledger.py   (from src/, after a build)"""
import html, json, re, subprocess, os, sys
H = os.path.dirname(os.path.abspath(__file__))
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
def page(p): return subprocess.run(["git", "show", f"HEAD:{D}/{p}index.html"], capture_output=True, text=True, check=True, cwd=H).stdout
def cut(h, start, end):
    i = h.index(start); j = h.index(end, i + len(start)); return h[i:j]
def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
ef, root = page("extraction_and_filtering/"), page("")
SECT = [("extraction ef-s6 to ef-s7b (language ID, rule gates, rule table)", "t-adv", text(cut(ef, '<section id="ef-s6">', '<section id="ef-s8">'))),
        ("extraction ef-s9, ef-s10 (line-level, URL)", "t-adv", text(cut(ef, '<section id="ef-s9">', '<section id="ef-s11">'))),
        ("extraction ef-s13 (checklists)", "t-adv", text(cut(ef, '<section id="ef-s13">', '</section>'))),
        ("extraction tab Rule workbench", "t-rules", text(cut(ef, '<div class="tab" id="t-rules"', '<div class="tab" id="t-labels"'))),
        ("extraction tab Label browser", "t-labels", text(cut(ef, '<div class="tab" id="t-labels"', '<div class="tab" id="t-', ))),
        ("root Pipeline lab pip-s-url", "t-pipe", text(cut(root, 'id="pip-s-url"', 'id="pip-s-extract"'))),
        ("root Pipeline lab pip-s-lid, pip-s-rules", "t-pipe", text(cut(root, 'id="pip-s-lid"', 'id="pip-s-labels"'))),
        ("root Pipeline lab pip-s-labels", "t-pipe", text(cut(root, 'id="pip-s-labels"', 'id="pip-s-pii"'))),
        ("root Pipeline lab pip-s-mist", "t-pipe", text(cut(root, 'id="pip-s-mist"', '</section>')))]
FAT = ("Click a row",)   # a widget instruction (the one sentence that only says where to click)
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "..", "..", "html_utils"))
import ledger as L
here = L.norm(L.visible("models_and_training/topic_data_curation_and_datasets/language_id_and_rule_filters"))
def pick(sent):
    """the longest run of 4 to 9 words of the sentence (as the ledger normalises it) found on this page"""
    w = L.norm(sent).split()
    for k in range(min(9, len(w)), 3, -1):
        for i in range(0, len(w) - k + 1):
            c = " ".join(w[i:i + k])
            if c in here: return c
    for k in (3, 2, 1):
        for i in range(0, len(w) - k + 1):
            c = " ".join(w[i:i + k])
            if len(c) > 12 and c in here: return c
    return ""
CORE = ("RefinedWeb", "0.65", "curly bracket", "terminal punctuation", "stop words", "lorem ipsum")   # also taught in the Reading tab
units, n = [], 0
for src, tab, t in SECT:
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"])", t):
        if len(sent.split()) < 4: continue
        n += 1
        lab = "fat" if sent.startswith(FAT) else ("core" if tab == "t-adv" and any(c in sent for c in CORE) else "depth")
        units.append({"id": n, "tab": tab, "section": src, "text": sent, "label": lab, "key": pick(sent), "where": ""})
json.dump(units, open(os.path.join(H, "..", "ledger.json"), "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(units), "units", dict(Counter(u["label"] for u in units)), "no key:", sum(not u["key"] for u in units))
