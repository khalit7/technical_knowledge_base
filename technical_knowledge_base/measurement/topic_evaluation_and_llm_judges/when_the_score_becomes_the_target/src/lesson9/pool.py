"""pool.py: the pool best-of-n draws from: 64 answers from robin-sft to each of 80 held-out requests (CPU).

The requests are lesson 7's gold slice (held-out request p with p % 5 in {0, 2}), so the gold judge can also be checked
against lesson 7's gold labels on the same requests. Sampling as the world's evaluate.py: temperature 0.8, no top-k,
each answer seeded by its own index (seed = 1000 * p + k, k = 0..63), at most 256 tokens in all. Run on the CPU, in
float32 (the world's own samples were drawn on a GPU in bf16, so answers 0 to 3 here are not the world's answers 0 to 3:
same seeds, different arithmetic). Resumable: requests already written are skipped.

  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python pool.py [checkpoint]
Writes $EVAL_L9/pool_<checkpoint>.jsonl (default ~/kb_data/evaluation/l9): one line per answer
  {"p", "k", "words", "ids", "text"}
"""
import json, os, sys, time

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402

OUT = os.environ.get("EVAL_L9", os.path.expanduser("~/kb_data/evaluation/l9"))
PROMPTS = [p for p in range(200) if p % 5 in (0, 2)]   # 80 requests: lesson 7's gold slice
K = 64
TEMP = 0.8


def main(name="robin-sft"):
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    path = os.path.join(OUT, f"pool_{name}.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            done.add(json.loads(line)["p"])
    m = C.load(name, device="cpu")
    f = open(path, "a")
    for b0 in range(0, len(PROMPTS), 4):          # 4 requests x 64 answers per call
        ps = [p for p in PROMPTS[b0:b0 + 4] if p not in done]
        if not ps:
            continue
        t0 = time.time()
        prompts = [C.prompt_ids(words[p]) for p in ps for _ in range(K)]
        seeds = [1000 * p + k for p in ps for k in range(K)]
        with torch.no_grad():
            outs = C.sample(m, prompts, temperature=TEMP, seeds=seeds, batch=256)
        for (p, k), ids in zip([(p, k) for p in ps for k in range(K)], outs):
            f.write(json.dumps({"p": p, "k": k, "words": words[p], "ids": ids, "text": C.story_of(ids)}) + "\n")
        f.flush()
        print(name, ps, f"{time.time() - t0:.1f} s", flush=True)
    f.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
