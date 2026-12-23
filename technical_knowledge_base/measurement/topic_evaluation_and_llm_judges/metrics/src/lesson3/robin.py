"""Lesson 3 on robin: one set of answers, many metrics. CPU only, seconds.

Reads the LLM training course's saved answers (800 per checkpoint: 200 held-out requests x 4, temperature 0.8)
and the 200 gold stories, and writes out/robin.json:
  chain      per checkpoint: all three (the word rule), word use (partial credit), the strict and lenient
             word matches, pass@k and pass^k (k = 1..4), BLEU and ROUGE against the gold story
  opening    which stage helped more, SFT or DPO, by all three and by word use, with paired standard errors
  cube       all three against word use for every saved checkpoint of the training course (about 100)
  overlap    the by-hand example, the wrong-reference baseline, ROUGE against the lesson-0 judge
Run: OMP_NUM_THREADS=4 nice -n 15 <venv with sacrebleu, rouge-score>/bin/python robin.py
"""
import glob, json, math, os, re, sys
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C                       # the training course's word rule (words_used, word_score), imported, not copied
import sacrebleu
from rouge_score import rouge_scorer

D = os.path.expanduser("~/kb_data/llm_training/data")
L0 = os.path.expanduser("~/kb_data/evaluation/l0")
gold = json.load(open(os.path.join(L0, "gold200.json")))          # the dataset's story for each held-out request
judged = json.load(open(os.path.join(L0, "judged.json")))         # lesson 0: 240 answers with Claude's verdicts
words = {}
for l in open(os.path.join(D, "samples_robin-dpo.jsonl")):
    r = json.loads(l); words[r["prompt"]] = r["words"]

SRC = {"robin-base": "samples_robin-base.jsonl", "robin-sft": "samples_robin-sft.jsonl",
       "robin-dpo": "samples_robin-dpo.jsonl", "robin-grpo": "samples_robin-grpo.jsonl",
       "no brake, step 100": "l12/answers_beta0-s100.json", "no brake, step 400": "l12/answers_beta0-s400.json"}


def load(f):
    f = os.path.join(D, f)
    if f.endswith(".jsonl"):
        return [(json.loads(l)["prompt"], json.loads(l)["text"]) for l in open(f)]
    return [(i // 4, t) for i, t in enumerate(json.load(open(f))["texts"])]


from wordmatch import IRREG, strict_used, lenient_used


def all3(u):
    return int(all(u))


def pass_at_k(n, c, k):
    """Unbiased pass@k: chance that at least one of k answers drawn without replacement from n passes."""
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    """Unbiased pass^k: chance that all k answers drawn without replacement from n pass."""
    return comb(c, k) / comb(n, k)


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def paired(a, b):
    """Per-request lists a, b (same requests): mean of b - a, its standard error (one difference per request), 95% CI."""
    d = [y - x for x, y in zip(a, b)]
    m, se = mean(d), sd(d) / math.sqrt(len(d))
    return {"diff": m, "se": se, "lo": m - 1.96 * se, "hi": m + 1.96 * se}


sc = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
out = {"chain": {}, "per_request": {}}
for name, f in SRC.items():
    a = load(f)
    per = {}
    rec = {"all3": [], "wu": [], "strict": [], "lenient": [], "r1": [], "r2": [], "rl": [], "bleu": [], "rl_wrong": []}
    for p, t in a:
        u = C.words_used(words[p], t)
        rec["all3"].append(all3(u)); rec["wu"].append(sum(u) / 3)
        rec["strict"].append(all3(strict_used(words[p], t))); rec["lenient"].append(all3(lenient_used(words[p], t)))
        s = sc.score(gold[p], t)
        rec["r1"].append(s["rouge1"].fmeasure); rec["r2"].append(s["rouge2"].fmeasure); rec["rl"].append(s["rougeL"].fmeasure)
        rec["bleu"].append(sacrebleu.sentence_bleu(t, [gold[p]]).score)
        rec["rl_wrong"].append(sc.score(gold[(p + 1) % 200], t)["rougeL"].fmeasure)
        per.setdefault(p, []).append(all3(u))
    row = {k: mean(v) for k, v in rec.items()}
    row["corpus_bleu"] = sacrebleu.corpus_bleu([t for _, t in a], [[gold[p] for p, _ in a]]).score
    row["pass_at"] = [mean([pass_at_k(4, sum(v), k) for v in per.values()]) for k in (1, 2, 3, 4)]
    row["pass_hat"] = [mean([pass_hat_k(4, sum(v), k) for v in per.values()]) for k in (1, 2, 3, 4)]
    # the shortcut 1 - (1 - c/n)^k, biased low (section 6)
    row["naive_at"] = [mean([1 - (1 - sum(v) / 4) ** k for v in per.values()]) for k in (1, 2, 3, 4)]
    row["c_hist"] = [sum(1 for v in per.values() if sum(v) == c) for c in range(5)]   # requests with c of 4 passing
    out["chain"][name] = row
    # per request means (4 answers), for paired comparisons clustered by request
    out["per_request"][name] = {k: [mean(v[4 * i:4 * i + 4]) for i in range(200)] for k, v in rec.items()}
    out["per_request"][name]["pass_hat4"] = [pass_hat_k(4, sum(per[i]), 4) for i in range(200)]
    out["per_request"][name]["pass_at4"] = [pass_at_k(4, sum(per[i]), 4) for i in range(200)]

# gold stories: one per request
g = {"all3": [], "wu": [], "strict": [], "lenient": [], "rl_wrong": []}
for p in range(200):
    u = C.words_used(words[p], gold[p])
    g["all3"].append(all3(u)); g["wu"].append(sum(u) / 3)
    g["strict"].append(all3(strict_used(words[p], gold[p]))); g["lenient"].append(all3(lenient_used(words[p], gold[p])))
    g["rl_wrong"].append(sc.score(gold[(p + 1) % 200], gold[p])["rougeL"].fmeasure)
out["chain"]["gold stories"] = {k: mean(v) for k, v in g.items()}
out["gold_vs_grpo"] = {m: paired(g[m], PRG[m]) for m in ("strict", "all3", "lenient")
                       for PRG in [out["per_request"]["robin-grpo"]]}
out["gold_lenient_fails"] = [{"prompt": p, "words": words[p]} for p in range(200) if not g["lenient"][p]]
out["gold_rule_fails_fixed"] = [{"prompt": p, "words": words[p]} for p in range(200) if g["lenient"][p] and not g["all3"][p]]

# ---- opening: which stage helped more?
PR = out["per_request"]
op = {}
for m in ("all3", "wu"):
    sft_gain = paired(PR["robin-base"][m], PR["robin-sft"][m])
    dpo_gain = paired(PR["robin-sft"][m], PR["robin-dpo"][m])
    dd = [(s - b) - (d - s) for b, s, d in zip(PR["robin-base"][m], PR["robin-sft"][m], PR["robin-dpo"][m])]
    op[m] = {"sft_gain": sft_gain, "dpo_gain": dpo_gain,
             "sft_minus_dpo": {"diff": mean(dd), "se": sd(dd) / math.sqrt(200),
                               "lo": mean(dd) - 1.96 * sd(dd) / math.sqrt(200), "hi": mean(dd) + 1.96 * sd(dd) / math.sqrt(200)}}
out["opening"] = op
out["paired"] = {
    "grpo_vs_dpo_all3": paired(PR["robin-dpo"]["all3"], PR["robin-grpo"]["all3"]),
    "nb400_vs_sft_all3": paired(PR["robin-sft"]["all3"], PR["no brake, step 400"]["all3"]),
    "nb400_vs_sft_bleu": paired(PR["robin-sft"]["bleu"], PR["no brake, step 400"]["bleu"]),
    "nb400_vs_sft_rl": paired(PR["robin-sft"]["rl"], PR["no brake, step 400"]["rl"]),
    "grpo_vs_dpo_rl": paired(PR["robin-dpo"]["rl"], PR["robin-grpo"]["rl"]),
    "sft_right_vs_wrong_rl": paired(PR["robin-sft"]["rl_wrong"], PR["robin-sft"]["rl"]),
    "dpo_vs_grpo_pass_hat4": paired(PR["robin-dpo"]["pass_hat4"], PR["robin-grpo"]["pass_hat4"]),
}

# ---- the cube: all three against word use, every saved checkpoint with 800 answers
cube = []
for f in sorted(glob.glob(os.path.join(D, "samples_*.jsonl")) + glob.glob(os.path.join(D, "l1*/answers_*.json"))):
    rel = os.path.relpath(f, D)
    a = load(rel)
    if len(a) != 800:
        continue
    wu = a3 = 0
    pw = [0, 0, 0]
    for p, t in a:
        u = C.words_used(words[p], t)
        wu += sum(u) / 3; a3 += all3(u)
        for j in range(3):
            pw[j] += u[j]
    cube.append({"name": rel.replace("samples_", "").replace("answers_", "").replace(".jsonl", "").replace(".json", ""),
                 "wu": wu / 800, "all3": a3 / 800, "prod": (pw[0] / 800) * (pw[1] / 800) * (pw[2] / 800)})
# drop exact duplicates (the same answers saved by several lessons)
seen, uniq = set(), []
for c in cube:
    key = (round(c["wu"], 6), round(c["all3"], 6))
    if key not in seen:
        seen.add(key); uniq.append(c)
out["cube"] = uniq
errs = [c["all3"] - c["wu"] ** 3 for c in uniq]
out["cube_fit"] = {"n": len(uniq), "max_abs_err": max(abs(e) for e in errs), "mean_err": mean(errs),
                   "max_abs_err_prod": max(abs(c["all3"] - c["prod"]) for c in uniq)}

# ---- overlap metrics: the wrong-reference baseline and ROUGE against the lesson-0 judge
rob = [r for r in judged if r["source"] != "gold"]
gl = [sc.score(gold[r["prompt"]], r["text"])["rougeL"].fmeasure for r in rob]
good = [x for x, r in zip(gl, rob) if r["judge"]["good"]]
bad = [x for x, r in zip(gl, rob) if not r["judge"]["good"]]
auc = sum((p > q) + 0.5 * (p == q) for p in good for q in bad) / (len(good) * len(bad))
out["overlap_judge"] = {"n_good": len(good), "n_bad": len(bad), "rl_good": mean(good), "rl_bad": mean(bad), "auc": auc}
for k in ("rl", "rl_wrong"):
    pass
json.dump(out, open(os.path.join(HERE, "out/robin.json"), "w"), indent=1)
for k, v in out["chain"].items():
    print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})
print(json.dumps(out["opening"], indent=1)); print(json.dumps(out["paired"], indent=1))
print(out["cube_fit"], out["overlap_judge"])
print("gold lenient fails", out["gold_lenient_fails"]); print("gold fixed", out["gold_rule_fails_fixed"])
