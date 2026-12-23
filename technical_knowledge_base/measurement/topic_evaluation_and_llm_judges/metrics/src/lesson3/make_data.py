"""Write ../parts/22_js_m3_data.js (window.M3) from out/robin.json, out/robin_ll.json and out/guest.json, plus the
by-hand examples, computed here so the page's hand arithmetic is checked (out/hand.json).
Reads a few answer texts from outside the repo (the training course's samples, the lesson-0 gold stories).
Run with the lesson venv (rouge-score, sacrebleu) after robin.py, robin_ll.py and score_guest.py."""
import json, os, re
from collections import Counter
from math import comb
import wordmatch as W
from wordmatch import C
from rouge_score import rouge_scorer, tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.expanduser("~/kb_data/llm_training/data")
gold = json.load(open(os.path.expanduser("~/kb_data/evaluation/l0/gold200.json")))
RB = json.load(open(os.path.join(HERE, "out/robin.json")))
LL = json.load(open(os.path.join(HERE, "out/robin_ll.json")))
GU = json.load(open(os.path.join(HERE, "out/guest.json")))
words = {}
samples = {}
for name in ("robin-sft", "robin-dpo", "robin-grpo"):
    for l in open(os.path.join(D, f"samples_{name}.jsonl")):
        r = json.loads(l); words[r["prompt"]] = r["words"]; samples[(name, r["prompt"], r["sample"])] = r["text"]
nb400 = json.load(open(os.path.join(D, "l12/answers_beta0-s400.json")))["texts"]
R = lambda x, n=4: round(x, n)

# ---- section 4: overlap by hand on the first sentences of request 0
first = lambda t: re.split(r"(?<=[.!?])\s", t.strip())[0]
g0, d0, n0 = first(gold[0]), first(samples[("robin-dpo", 0, 0)]), first(nb400[0])
def r1(ref, hyp):
    a, b = Counter(tokenize.tokenize(ref, None)), Counter(tokenize.tokenize(hyp, None))
    ov = sum((a & b).values()); P, Rc = ov / sum(b.values()), ov / sum(a.values())
    return {"ref_tokens": sum(a.values()), "hyp_tokens": sum(b.values()), "overlap": ov, "p": P, "r": Rc,
            "f1": 2 * P * Rc / (P + Rc), "shared": sorted((a & b).elements())}
sc = rouge_scorer.RougeScorer(["rouge1", "rougeL"])
hand = {"prompt": 0, "words": words[0], "gold_first": g0, "dpo_first": d0, "nb400_first": n0,
        "dpo": r1(g0, d0), "nb400": r1(g0, n0),
        "full": {"dpo": R(sc.score(gold[0], samples[("robin-dpo", 0, 0)])["rougeL"].fmeasure),
                 "nb400": R(sc.score(gold[0], nb400[0])["rougeL"].fmeasure),
                 "dpo_vs_gold1": R(sc.score(gold[1], samples[("robin-dpo", 0, 0)])["rougeL"].fmeasure)}}
for k in ("dpo", "nb400"):
    assert abs(hand[k]["f1"] - sc.score(g0, {"dpo": d0, "nb400": n0}[k])["rouge1"].fmeasure) < 1e-9

# ---- section 1: a gold story the strict match fails and the rule passes; one the rule fails and lenient passes
def find(cond):
    for p in range(200):
        if cond(p):
            return p
strict_fail = find(lambda p: W.strict_used(words[p], gold[p]) != [True] * 3 and all(C.words_used(words[p], gold[p])))
which = [w for w, s in zip(words[strict_fail], W.strict_used(words[strict_fail], gold[strict_fail])) if not s][0]
form = sorted({t for t in re.findall(r"[a-z']+", gold[strict_fail].lower()) if t.startswith(which[:3]) and t != which})
hand["strict_example"] = {"prompt": strict_fail, "words": words[strict_fail], "missing": which, "forms": form}
hand["lenient_fixed"] = RB["gold_rule_fails_fixed"]

# ---- section 6: by hand, a request with 2 passes of 4
pk = lambda n, c, k: 1 - comb(n - c, k) / comb(n, k)
ph = lambda n, c, k: comb(c, k) / comb(n, k)
hand["passk"] = {"n": 4, "c": 2, "pass_at_2": pk(4, 2, 2), "pass_hat_2": ph(4, 2, 2), "naive_at_2": 1 - (1 - 0.5) ** 2,
                 "pairs": comb(4, 2), "fail_pairs": comb(2, 2)}
# one robin-sft request with 2 of 4 passing, for the worked example
per = {}
for (name, p, s), t in samples.items():
    if name == "robin-sft":
        per.setdefault(p, [0] * 4)[s] = int(all(C.words_used(words[p], t)))
ex = [p for p in sorted(per) if sum(per[p]) == 2][0]
hand["passk"]["sft_request"] = {"prompt": ex, "words": words[ex], "grades": per[ex]}
# ---- Advanced: sentence BLEU of the two first sentences, piece by piece (sacrebleu's 13a tokens count punctuation)
import sacrebleu
hand["bleu"] = {}
for k, h in (("dpo", d0), ("nb400", n0)):
    b = sacrebleu.sentence_bleu(h, [g0])
    hand["bleu"][k] = {"score": b.score, "counts": b.counts, "totals": b.totals, "bp": b.bp, "sys_len": b.sys_len, "ref_len": b.ref_len}
# ---- section 3: edit distance by hand (a guest answer against its reference)
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[-1]
ea, eb = "zoroastrian", "zoroastrianism"
hand["edit"] = {"a": ea, "b": eb, "dist": lev(ea, eb), "sim": 1 - lev(ea, eb) / max(len(ea), len(eb))}
assert lev("kitten", "sitting") == 3
json.dump(hand, open(os.path.join(HERE, "out/hand.json"), "w"), indent=1)

# ---- the data global
ch = RB["chain"]
names = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo", "no brake, step 100", "no brake, step 400"]
M3 = {
    "chain": [{"name": n, **{k: R(ch[n][k]) for k in ("all3", "wu", "strict", "lenient", "rl", "rl_wrong", "r1", "bleu")},
               "pass_at": [R(x) for x in ch[n]["pass_at"]], "pass_hat": [R(x) for x in ch[n]["pass_hat"]], "naive_at": [R(x) for x in ch[n]["naive_at"]],
               "c_hist": ch[n]["c_hist"], "gold_nll": R(LL[n]["mean"])} for n in names],
    "gold": {k: R(v) for k, v in ch["gold stories"].items()},
    "judge_good": {"robin-sft": 4, "robin-dpo": 3, "robin-grpo": 3, "no brake, step 100": 1, "no brake, step 400": 0},
    "opening": {m: {k: {kk: round(vv, 6) for kk, vv in v.items()} for k, v in RB["opening"][m].items()} for m in ("all3", "wu")},
    "gold_vs_grpo": {m: {k: R(v) for k, v in d.items()} for m, d in RB["gold_vs_grpo"].items()},
    "cube": [{"n": c["name"], "x": R(c["wu"]), "y": R(c["all3"])} for c in RB["cube"]],
    "cube_fit": {k: (R(v) if isinstance(v, float) else v) for k, v in RB["cube_fit"].items()},
    "paired": {k: {kk: round(vv, 6) for kk, vv in v.items()} for k, v in RB["paired"].items()},
    "overlap_judge": {k: (R(v) if isinstance(v, float) else v) for k, v in RB["overlap_judge"].items()},
    "guest": {m: {k: R(v) for k, v in d.items()} for m, d in GU["models"].items()},
    "guest_agree": {k: {kk: (R(vv) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in GU["agree"].items()},
    "guest_paired": {k: {kk: round(vv, 6) for kk, vv in v.items()} for k, v in GU["paired"].items()},
    "hand": hand,
}
os.makedirs(os.path.join(HERE, "../parts"), exist_ok=True)
with open(os.path.join(HERE, "../parts/22_js_m3_data.js"), "w") as f:
    f.write("// written by src/lesson3/make_data.py from src/lesson3/out/*.json; do not edit by hand\n")
    f.write("window.M3=" + json.dumps(M3, separators=(",", ":")) + ";\n")
print(json.dumps(hand, indent=1)[:3000])
