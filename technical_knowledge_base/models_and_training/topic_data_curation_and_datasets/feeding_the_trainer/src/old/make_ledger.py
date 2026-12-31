"""The knowledge ledger of lesson 19 (teaching-contract.md, Length): the units it takes over from older pages, and its own.
Taken over (read as committed, git show HEAD:<page>/index.html, read only): storage_and_loading sections sl-s8 (sharding),
sl-s9 (shuffling, with its visualiser), sl-s10 (streaming), sl-s11 (loaders and prefetch), sl-s12 (resuming), sl-s15
(design questions), and the topic root's rd-s10 sentence on the loader. Own: every sentence of this page's Reading tab
(core in the main line, depth in a closed aside) and Advanced sections A1 to A6 (depth).
Each unit gets a key (a distinctive run of words) that ledger.py check must find on this page.
Labels for the taken-over units: depth (copied whole into the Advanced tab), core (also taught in the Reading tab: the
keys below), fat (widget instructions only). usage: python3 old/make_ledger.py   (from src/, after a build)"""
import html, json, re, subprocess, os, sys
H = os.path.dirname(os.path.abspath(__file__))
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
ME = "models_and_training/topic_data_curation_and_datasets/feeding_the_trainer"
def page(p): return subprocess.run(["git", "show", f"HEAD:{D}/{p}index.html"], capture_output=True, text=True, check=True, cwd=H).stdout
def cut(h, start, end):
    i = h.index(start); j = h.index(end, i + len(start)); return h[i:j]
def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
sl, root = page("storage_and_loading/"), page("")
SECT = [("storage sl-s8 sharding", text(cut(sl, '<section id="sl-s8">', '</section>'))),
        ("storage sl-s9 shuffling", text(cut(sl, '<section id="sl-s9">', '<section id="sl-s10">'))),
        ("storage sl-s10 streaming", text(cut(sl, '<section id="sl-s10">', '</section>'))),
        ("storage sl-s11 loaders and prefetch", text(cut(sl, '<section id="sl-s11">', '<section id="sl-s12">'))),
        ("storage sl-s12 resuming", text(cut(sl, '<section id="sl-s12">', '<section id="sl-s13">'))),
        ("storage sl-s15 design questions", text(cut(sl, '<section id="sl-s15">', '</section>'))),
        ("root rd-s10 loader sentence", text(cut(root, 'the loader samples domains', 'The tools.')))]
FAT = ("The same runs, every document of the epoch: pick a recorded scheme", "The strip holds 100 documents per row")
CORE = {"global permutation": "global permutation", "shuffle buffer": "shuffle buffer", "round robin": "round robin",
        "examples from shuffle buffers are lost": "examples from shuffle buffers are lost", "466": "466", "object storage": "object storage",
        "StatefulDataLoader": "statefuldataloader", "num_canonical_nodes": "num_canonical_nodes", "samples consumed": "samples consumed",
        "resume exactly": "resume", "prefetch": "prefetch"}
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "..", "..", "html_utils"))
import ledger as L
here = L.norm(L.visible(ME))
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
split = lambda t: [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"])", t) if len(s.split()) >= 4]
units, n = [], 0
for src, t in SECT:
    for sent in split(t):
        n += 1
        lab = "fat" if sent.startswith(FAT) else ("core" if any(c in sent for c in CORE) else "depth")
        units.append({"id": n, "tab": "t-adv", "section": src, "text": sent, "label": lab, "key": pick(sent), "where": ""})
# this page's own units
built = (L.KB / ME / "index.html").read_text()
read = cut(built, '<div class="tab" id="t-read"', '<div class="tab" id="t-adv"')
adv = cut(built, '<div class="tab" id="t-adv"', 'id="ft-a-old"')
closed = " ".join(text(m) for m in re.findall(r"<details.*?</details>", read, flags=re.S))
main = text(re.sub(r"<details.*?</details>|<nav.*?</nav>", " ", read, flags=re.S))
for src, t, lab in (("own Reading tab, main line", main, "core"), ("own Reading tab, closed asides", closed, "depth"), ("own Advanced A1 to A6", text(adv), "depth")):
    for sent in split(t):
        n += 1
        units.append({"id": n, "tab": "t-adv" if "Advanced" in src else "t-read", "section": src, "text": sent, "label": lab, "key": pick(sent), "where": ""})
json.dump(units, open(os.path.join(H, "..", "ledger.json"), "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(units), "units", dict(Counter(u["label"] for u in units)), "taken over:", sum(1 for u in units if not u["section"].startswith("own")),
      "no key:", [u["text"][:60] for u in units if not u["key"]])
