"""share_words.py: the share of required words robin-dpo used, per request format (round 1 fix).
The course's rule (world common.words_used) lowercases the text and the words, so capitals in the request cannot
fail a word by themselves: a drop under capitals is robin leaving the words out.
  ~/kb_data/llm_training/venv/bin/python share_words.py   -> out/share_words.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
import common as C  # noqa: E402
L2 = os.path.expanduser("~/kb_data/evaluation/l2")
out = {}
for ck in ("robin-sft", "robin-dpo", "robin-grpo"):
    for f in ("chat", "reversed", "caps", "nochat"):
        p = f"{L2}/fmt_{ck}_{f}.jsonl"
        if not os.path.exists(p): continue
        rows = [json.loads(l) for l in open(p)]
        sh = [C.word_score(r["words"], r["text"])[0] for r in rows]
        out[f"{ck}/{f}"] = round(sum(sh) / len(sh), 4)
json.dump(out, open(os.path.join(HERE, "out/share_words.json"), "w"), indent=1)
print(out)
