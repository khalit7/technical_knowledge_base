"""Builds src/ledger.json: the units this lesson took from older pages (by their own ledgers at git HEAD 8af9c10ea) plus
this lesson's own Reading-tab units (drafted by html_utils/ledger.py's sentence split, labelled core or depth here).
Taken: deduplication/ sections 4 (MinHash and LSH), 5 (union-find), 6 (SimHash), 9 (semantic), 10 (at scale), tabs t-mh,
t-band, t-uf, t-cmp; the root's whole Dedup lab tab (t-dedup). A taken unit whose key is on this page is labelled depth;
one whose key is not is reported and labelled by hand below (FIX)."""
import json, re, subprocess, html, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; PAGE = HERE.parent
REPO = PAGE.parents[3]; KB = REPO / "technical_knowledge_base"
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
ME = "models_and_training/topic_data_curation_and_datasets/near_duplicates_minhash_lsh"
L5 = "models_and_training/topic_data_curation_and_datasets/deduplication"


def git_json(p): return json.loads(subprocess.check_output(["git", "-C", str(REPO), "show", "8af9c10ea:" + p]))


def text(page):
    s = (KB / page / "index.html").read_text(errors="ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip().lower()


mine = text(ME)
old = git_json(D + "/deduplication/src/ledger.json"); root = git_json(D + "/src/ledger.json")
take = []
for u in old:
    sec = u["section"]
    if u["tab"] in ("t-mh", "t-band", "t-uf", "t-cmp") or (u["tab"] == "t-read" and re.match(r"(4|5|6|9|10)\. ", sec)):
        take.append(("dedup", u))
for u in root:
    if u["tab"] == "t-dedup":
        take.append(("root", u))
# FIX: taken units whose wording changed on this page, with the key that now finds them
FIX = {"a document becomes the set of its": ("core", "a page becomes a set of shingles"),
       "shared shingles over all distinct shingles": ("core", "jaccard: shared over all"),
       "the root lab measured 0 misses and 0 candidates": ("depth", "the dedup lab tab measured 0 misses"),
       "from pairs to clusters: union-find, chaining, and which copy": ("depth", "union-find step by step"),
       "simhash: one 64-bit fingerprint per document the idea (charikar": ("depth", "a3. simhash: one 64-bit fingerprint"),
       "semantic dedup: semdedup and d4 the problem.": ("depth", "a4. semantic dedup: semdedup and d4"),
       "is 1 − (1 − s r ) b": ("depth", "band designer draws 1 − (1 − s r ) b"),
       "the deduplication child page extends this lab.": ("depth", "and this lesson's advanced tab extend this lab"),
       "related here: the pipeline lab for the stages before dedup (extraction decides": ("depth", "related here: the pipeline lab (on the course root"),
       "scripts and outputs: src/dedup/": ("depth", "scripts and outputs: the course root's src/dedup/")}
units, miss = [], []
for src, u in take:
    k = u["key"].lower()
    v = {"id": len(units) + 1, "tab": "t-adv" if u["tab"] in ("t-read", "t-mh", "t-band", "t-uf") else u["tab"],
         "section": f"{src} {u['tab']} {u['section']}"[:90], "text": u["text"], "label": u["label"], "key": u["key"], "where": ""}
    fk = next((x for x in FIX if u["key"].lower().startswith(x) or x.startswith(u["key"].lower())), None) if u["key"] else None
    if fk:
        v["label"], v["key"] = FIX[fk]
        u = dict(u, key=v["key"])
    if src == "dedup" and u["tab"] == "t-cmp" and u["label"] != "fat":
        v["label"] = "owned:" + L5; v["tab"] = "t-cmp"   # lesson 5's Method comparer owns it (review round 1)
        units.append(v); continue
    if src == "root" and u["label"] != "fat" and not (u["key"].lower() in mine) and u["section"] not in (
            "minhash and lsh, measured on every pair", "the 31 clusters minhash found", "semantic dedup: neighbours in embedding space", "reading the source"):
        v["label"] = "owned:" + L5      # Dedup lab sections lesson 5 takes (lead, 2026-12-28)
        units.append(v); continue
    if u["label"] == "fat":
        pass
    elif k and k in mine:
        if u["label"].startswith("owned:") and not u["label"].endswith("/deduplication"):
            pass
        else:
            v["label"] = "depth"
    else:
        miss.append(v)
    units.append(v)
# own Reading units: sentence split of t-read
s = (KB / ME / "index.html").read_text(errors="ignore")
s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
rd = s[s.index('>', s.index('id="t-read"')) + 1:s.index('id="t-adv"')]
rd = re.sub(r"<nav.*?</nav>", " ", rd, flags=re.S)
for sec in re.split(r"(?=<h2)", rd):
    h = re.search(r"<h2[^>]*>(.*?)</h2>", sec, flags=re.S)
    title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h.group(1)))).strip() if h else ""
    body = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", sec))).strip()
    in_aside = False
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(])", body):
        if len(sent.split()) < 4: continue
        key = sent[:60].strip().lower()
        units.append({"id": len(units) + 1, "tab": "t-read", "section": "lesson 6 " + title[:70], "text": sent,
                      "label": "core", "key": key, "where": ""})
json.dump(units, open(HERE / "ledger.json", "w"), indent=1, ensure_ascii=False)
print(len(take), "taken;", len(units) - len(take), "own;", len(miss), "taken units not found on this page")
for m in miss: print(" MISS", m["id"], m["section"][:50], "|", m["label"], "|", m["key"][:60])
