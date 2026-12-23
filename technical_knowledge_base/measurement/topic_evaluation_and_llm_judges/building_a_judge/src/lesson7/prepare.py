"""prepare.py: lesson 7's items (CPU, seconds; no model is run).

Reads (outside the repo):
  $LLMT_DATA/data/samples_robin-{dpo,grpo}.jsonl   the LLM training course's saved answers (200 held-out requests x 4
                                                   answers at temperature 0.8)
  $EVAL_L0/gold200.json                            the dataset's own story for each held-out request (lesson 0)
Writes $EVAL_L7/items.json (default ~/kb_data/evaluation/l7):
  per held-out request p: the three words, the dataset's story (the reference), and for i = 0..3 the pair
  (robin-dpo's answer i, robin-grpo's answer i), each with the word rule's verdict (the world's common.word_score,
  imported, not copied) and its length in words.
Run with the llm_training venv (common.py imports torch; nothing runs on it):
  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python prepare.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
L0 = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
OUT = os.environ.get("EVAL_L7", os.path.expanduser("~/kb_data/evaluation/l7"))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402


def nwords(t):
    return len(re.findall(r"\S+", t))


def load(name):
    rows = [json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))]
    return {(r["prompt"], r["sample"]): r for r in rows}


dpo, grpo = load("robin-dpo"), load("robin-grpo")
gold = json.load(open(os.path.join(L0, "gold200.json")))
R = []
for p in range(200):
    w = dpo[(p, 0)]["words"]
    ref = gold[p].strip()
    assert C.word_score(w, ref) is not None
    e = {"p": p, "words": w, "ref": ref, "ref_rule": C.word_score(w, ref)[1], "pairs": []}
    for i in range(4):
        assert grpo[(p, i)]["words"] == w
        x, y = dpo[(p, i)]["text"].strip(), grpo[(p, i)]["text"].strip()
        e["pairs"].append({"i": i, "dpo": x, "grpo": y, "dpo_rule": C.word_score(w, x)[1], "grpo_rule": C.word_score(w, y)[1],
                           "dpo_used": C.words_used(w, x), "grpo_used": C.words_used(w, y),
                           "dpo_len": nwords(x), "grpo_len": nwords(y)})
    R.append(e)
os.makedirs(OUT, exist_ok=True)
json.dump({"robin": R, "source": "LLM training course samples_robin-dpo/grpo.jsonl (4 answers per request); references: "
           "lesson 0 gold200.json (TinyStories-Instruct's story for the request); word rule: world common.word_score"},
          open(os.path.join(OUT, "items.json"), "w"))
n = sum(1 for e in R for q in e["pairs"])
print(n, "pairs;", sum(q["dpo_rule"] != q["grpo_rule"] for e in R for q in e["pairs"]), "with exactly one passing the rule")
