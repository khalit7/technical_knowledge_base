"""pieces.py: the first 40 token pieces of held-out example 0's gold story, each marked 1 if it lies inside a 13-token
run also found in TinyStories train (out/ngram.json's mask), for the by-hand figure. Writes out/pieces.json.
  ~/kb_data/llm_training/venv/bin/python pieces.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
sys.path.insert(0, os.path.join(TOPIC, "src/world")); sys.path.insert(0, os.path.join(TOPIC, "pretraining/src"))
import common as C  # noqa: E402
from anneal import words_sets  # noqa: E402
held, probe, rest = words_sets()
N = json.load(open(os.path.join(HERE, "out", "ngram.json")))
out = []
for j in (0, 3):
    ids = C.encode(held[j]["story"].strip())
    m = N["sets"]["heldout"][j]["mask13_tinystories"]
    out.append({"j": j, "words": held[j]["words"], "cov13": N["sets"]["heldout"][j]["tinystories_13_cov"], "tokens": len(ids),
                "pieces": [[C.decode([t]), int(c)] for t, c in zip(ids[:40], m[:40])]})
json.dump(out, open(os.path.join(HERE, "out", "pieces.json"), "w"))
print([ (o["j"], sum(c for _, c in o["pieces"])) for o in out])
