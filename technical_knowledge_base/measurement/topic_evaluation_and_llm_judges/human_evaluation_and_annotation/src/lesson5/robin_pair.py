"""robin_pair.py: the pair of robin answers lesson 5 opens with (CPU, a second).

For each held-out request, the first answers (answer 0) of robin-dpo and robin-grpo from the LLM training course's
saved samples; keeps the requests where the world's word rule passes both (so the rule cannot say which is better)
and writes out/robin_pair.json: how many such requests there are, and the request with the shortest pair of answers.
Run with the llm_training venv (the world's common.py imports torch; no GPU is used):
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python robin_pair.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))


def first(name):
    return {r["prompt"]: r for r in map(json.loads, open(os.path.join(KB, f"data/samples_{name}.jsonl"))) if r["sample"] == 0}


D, G = first("robin-dpo"), first("robin-grpo")
both = [p for p in sorted(D) if C.word_score(D[p]["words"], D[p]["text"])[1] and C.word_score(G[p]["words"], G[p]["text"])[1]]
p = min(both, key=lambda p: max(len(D[p]["text"]), len(G[p]["text"])))
out = {"requests": len(D), "both_pass": len(both), "request": p, "words": D[p]["words"],
       "robin_dpo": D[p]["text"], "robin_grpo": G[p]["text"]}
json.dump(out, open(os.path.join(HERE, "out", "robin_pair.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
