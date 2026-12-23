"""tokens.py: the token pieces robin reads for one held-out request in each format (lesson 2, figures 1 and 2).
  ~/kb_data/llm_training/venv/bin/python tokens.py   (writes out/tokens.json; seconds)
Pieces come from the world's tokenizer (common.decode of each id), as the world's figures require."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world")))
import common as C  # noqa: E402
from formats import FORMATS, request_ids  # noqa: E402

WORDS = ["marry", "mustache", "glad"]     # held-out request 0
out = {"words": WORDS, "formats": {}}
for f in FORMATS:
    ids = request_ids(f, WORDS)
    out["formats"][f] = [{"t": C.decode([i], show_special=True), "id": i} for i in ids]
out["word_tokens"] = {w: {"lower": [C.decode([i]) for i in C.encode(" " + w)], "caps": [C.decode([i]) for i in C.encode(" " + w.capitalize())]} for w in WORDS}
json.dump(out, open(os.path.join(HERE, "out/tokens.json"), "w"), indent=1)
print(json.dumps(out["word_tokens"]))
