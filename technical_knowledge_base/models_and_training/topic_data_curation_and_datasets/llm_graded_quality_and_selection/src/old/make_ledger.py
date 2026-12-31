"""The knowledge ledger of the old units this lesson takes over (teaching-contract.md, Length). The fragments in frag/ are
the sections named in the course map for lesson 8, cut from the older pages as committed on 2026-12-28 (git HEAD:
quality_classifiers_and_data_selection sections qc-s4, qc-s6, qc-s7, qc-s8, qc-s9 with their side figures; the topic
root's Quality lab sections q-s7 and q-s8, with the numbers its script fills in). One unit per sentence, with a key (a
distinctive run of words) that must be found on this page. Labels: depth (kept in the Advanced tab), core (also taught
in the Reading tab), fat (navigation only). usage: python3 old/make_ledger.py   (from src/, after a build)"""
import html, json, re, os, sys
H = os.path.dirname(os.path.abspath(__file__))
def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
F = lambda n: open(os.path.join(H, "frag", n), encoding="utf-8").read()
SECT = [("quality_classifiers qc-s4", text(F("qc_s4.html"))), ("quality_classifiers qc-s6", text(F("qc_s6.html"))),
        ("quality_classifiers qc-s7", text(F("qc_s7.html"))), ("quality_classifiers qc-s8", text(F("qc_s8.html"))),
        ("quality_classifiers qc-s9", text(F("qc_s9.html"))), ("root Quality lab q-s7, q-s8", text(F("root_q_s7_s8_filled.html"))),
        ("root Reading rd-s5 (with its Fig. 4)", text(F("root_rd_s5.html")) + " " + text(F("root_rd_s5_fig.html"))), ("quality_classifiers qc-s13", text(F("qc_s13.html")))]
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "..", "..", "html_utils"))
import ledger as L
here = L.norm(L.visible("models_and_training/topic_data_curation_and_datasets/llm_graded_quality_and_selection"))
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
FAT = json.load(open(os.path.join(H, "fat.json"))) if os.path.exists(os.path.join(H, "fat.json")) else {}
CORE = ("The second family asks a question instead", "An additive 0 to 5", "A linear regression head on the frozen", "Round the predicted score",
        "Each classifier's score is turned into a rank bucket", "Taking the maximum is a deliberate union", "Train a language model on text you trust",
        "A perplexity of 20 means", "CCNet (2019) used a 5-gram", "The largest difference is length", "A bag of n-grams captures topic",
        "To first order, one gradient step", "2024) makes this practical for instruction tuning")   # also taught in the Reading tab
units, n = [], 0
for src, t in SECT:
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"])", t):
        if len(sent.split()) < 4: continue
        n += 1
        lab = "fat" if any(f in sent for f in FAT) else ("core" if sent.startswith(CORE) else "depth")
        units.append({"id": n, "tab": "t-adv", "section": src, "text": sent, "label": lab, "key": pick(sent), "where": "", "why": FAT.get(next((f for f in FAT if f in sent), ""), "")})
json.dump(units, open(os.path.join(H, "..", "ledger.json"), "w"), indent=1, ensure_ascii=False)
print(len(units), "units;", sum(1 for u in units if not u["key"] and u["label"] != "fat"), "without a key")
for u in units:
    if not u["key"] and u["label"] != "fat": print("  NOKEY", u["section"], "|", u["text"][:150])
