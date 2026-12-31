"""Lesson 11 (2026-12-28): relabel the old page's ledger for the rebuilt page and add the lesson's new units.
A unit whose key is in the Reading tab's main line (outside closed boxes) is core; one found elsewhere (closed boxes, Advanced,
other tabs) is depth; fat stays fat. New units: the lesson's core ideas and measured numbers. Run once after a build;
reads ~/kb_data/data/l11/old/ledger_before.json (the ledger as it was) and writes src/ledger.json."""
import json, os, re, html
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
h = open(os.path.join(SRC, "..", "index.html")).read()
h = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", " ", h, flags=re.S)
def norm(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip().lower()
a = h.index('id="t-read"'); b = h.index('id="t-adv"')
read = h[a:b]
main = norm(re.sub(r"<details.*?</details>", " ", read, flags=re.S))   # nested details: the outer regex is enough for the check
allt = norm(h)
L = json.load(open(os.path.expanduser("~/kb_data/data/l11/old/ledger_before.json")))
for u in L:
    if u["id"] == 575: u["key"] = "smallest sources get 9.34% of the stream"
    if u["label"] == "fat": continue
    k = u["key"].lower()
    u["label"] = "core" if k and k in main else "depth"
NEW = [
 ("ms-start", "Wikipedia pages in FineWeb rows are 0.005% of the tokens", "0.005%"),
 ("ms-start", "Natural proportions give a 160M-token run about 8,600 tokens of Wikipedia", "8,600 tokens of wikipedia"),
 ("ms-w", "A domain or source is any group of documents treated as one pile", "is any group of documents treated as one pile"),
 ("ms-w", "A mixture weight is the share of training tokens from a domain; weights add up to 1", "is the share of the training tokens drawn from domain i"),
 ("ms-w", "The Pile's Wikipedia weight under four ways of counting: 1.53%, 0.77%, 8.11%, 9.19%", "four \"weights\" for wikipedia"),
 ("ms-w", "Equal documents are unequal tokens: one each of 500 and 5,000 tokens gives 9.1% and 90.9%", "90.9%"),
 ("ms-w", "SmolLM3 stage 1: web 70.3%, code 12.5%, multilingual 12.0%, maths 2.7%", "english web 70.3%"),
 ("ms-ep", "epochs_i = w_i D / U_i", "the unique tokens the domain holds"),
 ("ms-ep", "At natural shares every source is read the same 0.34 times on sparrow", "natural shares drown the small sources"),
 ("ms-ep", "5% of sparrow's run on its Wikipedia pages is 313.3 epochs", "313.3 epochs"),
 ("ms-ep", "Upweighting a small source and repeating it are one decision", "upweighting a small source and repeating it are one decision"),
 ("ms-ep", "Epochs grow with the budget at a fixed weight; a weight is set with a budget", "a weight is always set together with a budget"),
 ("ms-ep", "SmolLM2 kept code at 10% to ensure about 4 epochs over 11T tokens", "approximately 4 epochs over 11t tokens"),
 ("ms-temp", "Temperature sampling q_i proportional to p_i^(1/tau)", "temperature sampling sets each source's weight"),
 ("ms-temp", "UniMax: equal share of the remaining budget, smallest first, capped at N epochs", "unimax gives every source an equal share"),
 ("ms-temp", "At tau 3.33 Pile Wikipedia gets 3.23%, 6.35 epochs; Pile-CC 9.44%, 0.52 epochs", "6.35 epochs"),
 ("ms-temp", "UniMax N=3 gives Wikipedia 1.53%, Enron fair 57.01 GiB capped at 2.64", "fair 57.01 gib"),
 ("ms-temp", "UniMax beat temperature 1 and 3.33 at every size on TyDi QA and WMT21; N=1 best but small effect", "but the effect is small"),
 ("ms-temp", "umT5 trained with UniMax on 29T characters in 107 languages", "29t characters in 107 languages"),
 ("ms-dp", "D' = U + U R* (1 - e^(-R/R*)), R* = 15.39", "effective data d′ is the number of fresh tokens"),
 ("ms-dp", "4 passes worth 3.73 U (93%), 16 worth 10.58 (66%), ceiling 16.39", "16.39 u"),
 ("ms-dp", "Second pass worth 0.97, fourth 0.85, sixteenth 0.39 of fresh", "the sixteenth still 0.39"),
 ("ms-dp", "40th pass worth 0.082: a decay, not a cliff", "the curve has no cliff"),
 ("ms-dp", "8.7B: 4 epochs over 44B only 0.5% higher validation loss than 1 over 178B", "only 0.5% higher validation loss"),
 ("ms-rep", "Repetition ablation: same tokens, less unique data read more times", "every run reads the same number of tokens, but the unique data shrinks"),
 ("ms-rep", "Arms 1, 2, 4, 8, 16 times; nested subsets of FineWeb rows", "each smaller set lies inside the larger ones"),
 ("ms-rep", "The law's prediction tested with fresh runs of D' tokens (105.8M, 132.5M)", "if the law holds for sparrow"),
 ("ms-rep", "Held-out FineWeb rows: 1,003 rows none of the runs read", "1,003 rows"),
 ("ms-rep", "Training loss falls with repetition while held-out rises: memorisation", "a low training loss says nothing about the model"),
 ("ms-rep", "T5: C4 repeated 64 times nearly free; 1,024 cost 3.7 GLUE", "1,024 times cost 3.7 points"),
 ("ms-up", "Quality-aware upsampling: buckets get their own number of passes", "cut a source into quality buckets"),
 ("ms-up", "Lesson 7's top 10% (53.6M tokens) read 2.99 times, worth 96%", "53.6m tokens"),
 ("ms-up", "Keep 10% of 15T for a 15T run: 10 passes, 7.81 x 1.5T = 11.7T", "11.7t fresh tokens"),
 ("ms-up", "Olmo 3: 24 topics x 20 buckets, top 5% up to 7 times, mix caps 4 to 7", "24 topics and each topic into 20 quality buckets"),
 ("ms-up", "Nemotron-CC 6.3T in five quality levels", "6.3t tokens in five quality levels"),
 ("ms-end", "Summary for later", "summary for later"),
 ("adv-a1", "Held-out rows exclude every document the runs read", "docs" if False else "none has the exact text of a document any run reads"),
 ("adv-a2", "R_N* = 5.309743 for excess parameters", "5.309743"),
 ("adv-a2", "Masked diffusion models reported to use repeated data better (2507.15857)", "2507.15857"),
 ("adv-a3", "mBERT 1.43, XLM 2.00, XLM-R and mT5 3.33; alpha = 1/tau", "α = 1/τ"),
]
n = max(u["id"] for u in L)
for sec, text, key in NEW:
    n += 1
    L.append({"id": n, "tab": "t-adv" if sec.startswith("adv") else "t-read", "section": sec, "text": text,
              "label": "depth" if sec.startswith("adv") else "core", "key": key, "where": ""})
json.dump(L, open(os.path.join(SRC, "ledger.json"), "w"), indent=1, ensure_ascii=False)
import collections; print(collections.Counter(u["label"] for u in L))
