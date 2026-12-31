"""The knowledge ledger of the older units this lesson takes over (teaching-contract.md, Length). Reads the older pages as
committed at 8af9c10ea (git show, read only), cuts out each unit named in the course map for lesson 10, and writes one unit
per sentence to ../ledger.json with a key (a distinctive run of words) that must be found on this page. Labels: depth
(kept in the Advanced tab), core (also taught in the Reading tab), fat (navigation only).
usage: python3 old/make_ledger.py   (from src/, after build.sh)"""
import html, json, re, subprocess, os, sys
H = os.path.dirname(os.path.abspath(__file__))
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"; COMMIT = "8af9c10ea"
def page(p): return subprocess.run(["git", "show", f"{COMMIT}:{D}/{p}index.html"], capture_output=True, text=True, check=True, cwd=H).stdout
def cut(h, start, end):
    i = h.index(start); j = h.index(end, i); return h[i:j]
def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
root, pc, ef, dg, sy = page(""), page("pretraining_corpora/"), page("extraction_and_filtering/"), page("decontamination_pii_and_governance/"), page("synthetic_data/")
SECT = [("decontamination dg-s7", text(cut(dg, '<section id="dg-s7"', '<section id="dg-s8"'))),
        ("decontamination dg-s8", text(cut(dg, '<section id="dg-s8"', '<section id="dg-s9"'))),
        ("decontamination dg-s9", text(cut(dg, '<section id="dg-s9"', '<section id="dg-dp"'))),
        ("extraction_and_filtering ef-s11", text(cut(ef, '<section id="ef-s11"', '<section id="ef-s12"'))),
        ("pretraining_corpora pc-s7", text(cut(pc, '<section id="pc-s7"', '<section id="pc-s8"'))),
        ("pretraining_corpora pc-rb", text(cut(pc, 'id="pc-rb-card"', '<div id="pc-s1c">'))),
        ("root pip-s-pii", text(cut(root, '<section id="pip-s-pii"', '</section>'))),
        ("root tm-s-lic", text(cut(root, '<section id="tm-s-lic"', '</section>'))),
        ("synthetic_data sy-s8", text(cut(sy, '<section id="sy-s8"', '</section>')))]
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "..", "..", "html_utils"))
import ledger as L
here = L.norm(L.visible("models_and_training/topic_data_curation_and_datasets/personal_data_licences_and_opt_outs"))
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
FAT = ()
CORE = ("Dolma trained two fastText classifiers", "phone numbers not done", "Getty Images v. Stability AI", "Bartz v. Anthropic")
units, n = [], 0
for src, t in SECT:
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"])", t):
        if len(sent.split()) < 4: continue
        n += 1
        lab = "fat" if any(f in sent for f in FAT) else ("core" if any(c in sent for c in CORE) else "depth")
        units.append({"id": n, "tab": "t-adv", "section": src, "text": sent, "label": lab, "key": pick(sent), "where": ""})
json.dump(units, open(os.path.join(H, "..", "ledger.json"), "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(units), "units", dict(Counter(u["label"] for u in units)), "no key:", sum(1 for u in units if not u["key"]))
