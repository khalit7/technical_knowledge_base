"""Builds src/ledger.json: the units this lesson took from older pages (by their own ledgers at git HEAD e6bb2793a)
plus this lesson's own Reading-tab units (sentence split, labelled core).
Taken: post_training_data/ Reading sections 4 (reasoning traces: Advanced A1), 6 (preference: A2), 7 (verifiable
reward: A3), 8 (environments: A4), 10 (open recipes: A5), Common mistakes and Method (A6), the Pair inspector and
Checker lab tabs (inside A2 and A3); the root's Post-training lab units on answer checkers (A7). A taken unit
whose key is on this page is labelled depth (core if it was fat-free core and is still in Reading); one whose key
is not is reported (MISS) and left to lesson 16's ledger, which keeps every unit of the old page it does not hand on."""
import json, re, subprocess, html
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; PAGE = HERE.parent
REPO = PAGE.parents[3]; KB = REPO / "technical_knowledge_base"
D = "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets"
ME = "models_and_training/topic_data_curation_and_datasets/preferences_rewards_and_environments"
REV = "e6bb2793a"


def git_json(p): return json.loads(subprocess.check_output(["git", "-C", str(REPO), "show", REV + ":" + p]))


def text(page):
    s = (KB / page / "index.html").read_text(errors="ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip().lower()


mine = text(ME)
old = git_json(D + "/post_training_data/src/ledger.json"); root = git_json(D + "/src/ledger.json")
SEC = re.compile(r"(4|6|7|8|10)\. ")
take = []
for u in old:
    if u["tab"] in ("t-pdpair", "t-pdchk") or (u["tab"] == "t-read" and (SEC.match(u["section"]) or u["section"] in ("common mistakes", "method and sources"))):
        take.append(("ptd", u))
CHK = ("checker", "rlvr", "reference solution", "last-number", "math-verify", "unwinnable", "thousands comma")
for u in root:
    if u["tab"] == "t-post" and any(w in u["text"].lower() for w in CHK):
        take.append(("root", u))
# FIX: taken units whose heading or wording changed here, with the key that now finds them (by source, id)
FIX = {("ptd", 127): "a2. preference data in depth", ("ptd", 162): "a3. verifiable-reward data in depth",
       ("ptd", 107): "rerun math-verify in october 2026 (0.8.0)", ("ptd", 198): "if_multi", ("ptd", 199): "if_multi", ("root", 1073): "a7. answer checkers on reference solutions",
       ("root", 1052): "six ways to extract and compare", ("root", 1054): "six ways to extract and compare",
       ("root", 1096): "six ways to extract and compare", ("root", 1053): "3,380", ("root", 1097): "thousands comma",
       ("root", 1112): "ground_truth_utils", ("root", 1113): "740312ad"}
units, miss = [], []
for src, u in take:
    if (src, u["id"]) in FIX:
        u = dict(u, key=FIX[(src, u["id"])])
    k = u["key"].lower()
    if u["label"] == "fat" or not k or k not in mine:
        if u["label"] != "fat":
            miss.append((src, u))
        continue
    units.append({"id": len(units) + 1, "tab": "t-adv", "section": f"{src} {u['tab']} {u['section']}"[:90], "text": u["text"],
                  "label": "depth", "key": u["key"], "where": ""})
n_taken = len(units)
s = (KB / ME / "index.html").read_text(errors="ignore")
s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", s, flags=re.S)
rd = s[s.index('>', s.index('id="t-read"')) + 1:s.index('id="t-adv"')]
rd = re.sub(r"<nav.*?</nav>", " ", rd, flags=re.S)
for sec in re.split(r"(?=<h2)", rd):
    h = re.search(r"<h2[^>]*>(.*?)</h2>", sec, flags=re.S)
    title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h.group(1)))).strip() if h else ""
    body = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", sec))).strip()
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(])", body):
        if len(sent.split()) < 4: continue
        units.append({"id": len(units) + 1, "tab": "t-read", "section": "lesson 17 " + title[:70], "text": sent,
                      "label": "core", "key": sent[:60].strip().lower(), "where": ""})
json.dump(units, open(HERE / "ledger.json", "w"), indent=1, ensure_ascii=False)
print(len(take), "considered;", n_taken, "taken (depth);", len(units) - n_taken, "own;", len(miss), "not on this page")
for src, m in miss: print(" MISS", src, m["id"], m["tab"], m["section"][:40], "|", m["label"], "|", m["key"][:60])
