"""prepare.py: lesson 8's players, their answers and the word rule's grades (CPU, seconds; no model is run).

Reads (outside the repository) the LLM training course's saved answers: 800 per checkpoint, 200 held-out requests x 4
answers at temperature 0.8, answer k of request p seeded 1000 p + k (the same seed for every checkpoint), stored
request-major. Grades each with the world's word rule (common.word_score, imported, not copied) and counts its words.
Writes $EVAL_L8/items.json (default ~/kb_data/evaluation/l8): for each player, its 800 texts, rule grades and lengths.
Run with the llm_training venv (common.py imports torch; nothing runs on it):
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python prepare.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
OUT = os.environ.get("EVAL_L8", os.path.expanduser("~/kb_data/evaluation/l8"))
os.makedirs(OUT, exist_ok=True)
words = json.load(open(os.path.join(WORLD, "runs/splits.json")))["heldout_words"]


def samples(name):
    rows = sorted((json.loads(l) for l in open(os.path.join(KB, f"data/samples_{name}.jsonl"))), key=lambda r: (r["prompt"], r["sample"]))
    assert len(rows) == 800 and [(r["prompt"], r["sample"]) for r in rows] == [(p, k) for p in range(200) for k in range(4)]
    for r in rows:
        assert r["words"] == words[r["prompt"]]
    return [r["text"] for r in rows]


def answers_json(path):
    t = json.load(open(os.path.join(KB, "data", path)))["texts"]
    assert len(t) == 800
    return t


# name on the page -> where its 800 answers are (the same sources as lessons 1 and 6)
SOURCES = {
    "robin-base": ("samples", "robin-base"), "robin-sft": ("samples", "robin-sft"), "robin-dpo": ("samples", "robin-dpo"),
    "robin-grpo": ("samples", "robin-grpo"),
    "sft-seed1": ("samples", "l8-seed1"),                 # the SFT lesson's twin: data-order seed 1
    "dpo-seed1": ("json", "l10/answers_seed1.json"),      # the DPO lesson's twin
    "grpo-seed1": ("json", "l11/answers_seed1.json"),     # the RL lesson's twin
    "no-brake": ("json", "l12/answers_beta0-s400.json"),  # GRPO without the KL term, step 400 (lessons 0 and 6's gamed run)
}


def nwords(t):
    return len(re.findall(r"\S+", t))


P = {}
for n, (kind, s) in SOURCES.items():
    ts = samples(s) if kind == "samples" else answers_json(s)
    ts = [t.strip() for t in ts]
    P[n] = {"source": s, "text": ts, "rule": [C.word_score(words[i // 4], t)[1] for i, t in enumerate(ts)],
            "len": [nwords(t) for t in ts]}
items = {"words": words, "players": P,
         "note": "texts stripped, as lesson 6's prepare.py; rule = common.word_score(...)[1]; len = whitespace-separated words"}
json.dump(items, open(os.path.join(OUT, "items.json"), "w"))
print({n: (sum(v["rule"]) / 800, round(sum(v["len"]) / 800, 1)) for n, v in P.items()})
