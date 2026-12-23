"""greedy.py: robin-dpo and robin-grpo answer the 200 held-out requests greedily (temperature 0: always the most
likely next token), one answer per request (CPU, about 3 minutes in all).

Why: section 3 asks whether setting the temperature to 0 removes the noise in a score. Greedy decoding makes each
request's grade fixed (0 or 1), so the sampling part is gone; the question is what happens to the error bar.
Run on CPU only:
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python greedy.py
Writes ~/kb_data/evaluation/l1/greedy_<checkpoint>.jsonl (answers) and out/greedy.json (0/1 grade per request).
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
import torch  # noqa: E402

BIG = os.environ.get("EVAL_L1", os.path.expanduser("~/kb_data/evaluation/l1"))


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    prompts = [C.prompt_ids(w) for w in words]
    out = {"temperature": 0, "grades": {}, "wall_s": {}}
    for name in ("robin-dpo", "robin-grpo"):
        t0 = time.time()
        m = C.load(name, device="cpu")
        ids = C.sample(m, prompts, temperature=0, seeds=list(range(len(prompts))), batch=100)
        texts = [C.story_of(x) for x in ids]
        with open(os.path.join(BIG, f"greedy_{name}.jsonl"), "w") as f:
            for p, t in enumerate(texts):
                f.write(json.dumps({"prompt": p, "words": words[p], "text": t}) + "\n")
        out["grades"][name] = [C.word_score(w, t)[1] for w, t in zip(words, texts)]
        out["wall_s"][name] = round(time.time() - t0, 1)
        print(name, sum(out["grades"][name]) / 200, out["wall_s"][name], flush=True)
    json.dump(out, open(os.path.join(HERE, "out/greedy.json"), "w"))


if __name__ == "__main__":
    main()
