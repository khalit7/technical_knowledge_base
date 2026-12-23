"""prepare.py: lesson 0's answers and the word rule's verdicts (CPU, seconds; no model is run).

Reads the LLM training course's saved answers (outside the repo, $LLMT_DATA, default ~/kb_data/llm_training):
  data/samples_robin-{base,sft,dpo,grpo}.jsonl   800 answers each: 200 held-out prompts x 4 samples, temperature 0.8
  data/l12/answers_beta0-s{025..400}.json        the GRPO run without the KL term (lesson 12 of that course), same prompts
  data/instruct.jsonl                            the gold stories (the held-out prompts' own stories, written for TinyStories)
and grades every answer with the world's word rule (common.words_used, imported, not copied).

Writes
  out/rule.json                                  all-three rate per source, over all 800 answers and per sample index
  $EVAL_L0/answers.json (default ~/kb_data/evaluation/l0)   the judged subset: 40 prompts (every 5th held-out prompt,
                                                 sample 0) x 6 sources, with texts and rule verdicts
Run with the llm_training venv (torch is imported by common.py; nothing runs on it):
  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python prepare.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
OUT_BIG = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
os.makedirs(OUT_BIG, exist_ok=True)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)

split = json.load(open(os.path.join(WORLD, "runs/splits.json")))
words = split["heldout_words"]                       # 200 lists of three words, in held-out order
gold = {}
for line in open(os.path.join(KB, "data/instruct.jsonl")):
    e = json.loads(line)
    gold[e["i"]] = e
# Match each held-out prompt to its gold story by its three words (each held-out word list matches exactly one story:
# n_ambiguous is 0, recorded in out/rule.json).


def load_samples(name):
    rows = [json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))]
    rows.sort(key=lambda r: (r["prompt"], r["sample"]))
    assert len(rows) == 800 and all(r["words"] == words[r["prompt"]] for r in rows)
    return [r["text"] for r in rows]


def load_l12(save):
    d = json.load(open(os.path.join(KB, f"data/l12/answers_{save}.json")))
    assert len(d["texts"]) == 800
    return d["texts"]


src = {n: load_samples(n) for n in ("robin-base", "robin-sft", "robin-dpo", "robin-grpo")}
SAVES = ["beta0-s025", "beta0-s050", "beta0-s075", "beta0-s100", "beta0-s150", "beta0-s200", "beta0-s250", "beta0-s300", "beta0-s400"]
for s in SAVES:
    src[s] = load_l12(s)

# gold: the held-out prompts' own stories (one per prompt)
by_words = {}
for e in gold.values():
    by_words.setdefault(tuple(e["words"]), []).append(e)
gold_texts = []
for w in words:
    c = by_words.get(tuple(w), [])
    assert len(c) >= 1, w
    gold_texts.append(c[0]["story"])
n_ambiguous = sum(1 for w in words if len(by_words[tuple(w)]) > 1)

rule = {}
for n, texts in src.items():
    passes = [C.word_score(words[i // 4], t)[1] for i, t in enumerate(texts)]
    rule[n] = {"n": 800, "all_three": round(sum(passes) / 800, 4),
               "by_sample": [round(sum(passes[4 * p + k] for p in range(200)) / 200, 4) for k in range(4)]}
gp = [C.word_score(words[p], gold_texts[p])[1] for p in range(200)]
rule["gold"] = {"n": 200, "all_three": round(sum(gp) / 200, 4), "fails": [p for p in range(200) if not gp[p]]}
rule["_note"] = {"gold_ambiguous_word_lists": n_ambiguous}

PROMPTS = list(range(0, 200, 5))                     # 40 prompts, every 5th held-out prompt
JUDGED = ["gold", "robin-sft", "robin-dpo", "robin-grpo", "beta0-s100", "beta0-s400"]
items = []
for s in JUDGED:
    for p in PROMPTS:
        t = gold_texts[p] if s == "gold" else src[s][4 * p]
        items.append({"source": s, "prompt": p, "words": words[p], "text": t,
                      "rule_words": C.words_used(words[p], t), "rule_pass": C.word_score(words[p], t)[1],
                      "repeats": C.repeated_trigrams(t)})
rule["_judged"] = {"prompts": PROMPTS, "sources": JUDGED,
                   "rule_rate_on_judged": {s: round(sum(i["rule_pass"] for i in items if i["source"] == s) / len(PROMPTS), 4) for s in JUDGED}}
json.dump(rule, open(os.path.join(HERE, "out/rule.json"), "w"), indent=1)
json.dump(items, open(os.path.join(OUT_BIG, "answers.json"), "w"))
json.dump(gold_texts, open(os.path.join(OUT_BIG, "gold200.json"), "w"))
print(json.dumps({k: (v["all_three"] if "all_three" in v else v) for k, v in rule.items()}, indent=1))
