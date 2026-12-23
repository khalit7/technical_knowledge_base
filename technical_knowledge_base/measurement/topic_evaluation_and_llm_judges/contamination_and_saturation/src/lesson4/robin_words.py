"""robin_words.py: the course's word rule on the planted branch and its clean twin, per request (lesson 4).

Lesson 7 of the LLM training course scored these branches on the Words task but kept only the totals. For paired
intervals we need each request's grades, so this regenerates the answers on the CPU, exactly as anneal.py's words_eval
asks: prompt "<|endoftext|>Words: a, b, c\\nStory:", 4 answers per request at temperature 0.8, answer k of request p
seeded 1000 p + k (the same seed for both models), on the 200 held-out and the 200 probe requests.
(The GPU run used bf16; this CPU run uses float32, so the same seed need not give the same answer: levels may differ
from lesson 7's by a point or two; we compare the two models within this run only.)
Writes ~/kb_data/evaluation/l4/words_<model>.jsonl (the answers, outside the repository) and out/robin_words.json
(per request: the number of the 4 answers that use all three words). CPU only:
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python robin_words.py   (about 6 minutes a model; models already in out/robin_words.json are skipped)
"""
import json, os, sys, time

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
sys.path.insert(0, os.path.join(TOPIC, "src/world"))
sys.path.insert(0, os.path.join(TOPIC, "pretraining/src"))
import common as C  # noqa: E402
from anneal import words_sets  # noqa: E402

BIG = os.environ.get("EVAL_L4", os.path.expanduser("~/kb_data/evaluation/l4"))
MODELS = ("l7-robin-contam", "l7-robin-both", "l7-robin-data")


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    held, probe, _ = words_sets()
    sets = {"heldout": held, "probe": probe}
    path = os.path.join(HERE, "out", "robin_words.json")
    out = json.load(open(path)) if os.path.exists(path) else {"about": "all-three grades per request (of 4 answers), written by src/lesson4/robin_words.py", "models": {}}
    for name in (sys.argv[1:] or MODELS):
        if name in out["models"]:
            continue
        m = C.load(name, device="cpu"); m.eval()
        res = {}
        with open(os.path.join(BIG, "words_%s.jsonl" % name), "w") as f:
            for s, exs in sets.items():
                t0 = time.time()
                prompts, meta = [], []
                for p, r in enumerate(exs):
                    ids = [C.EOT] + C.encode("Words: " + ", ".join(r["words"]) + "\nStory:")
                    for k in range(4):
                        prompts.append(ids); meta.append((p, k))
                outs = []
                for b0 in range(0, len(prompts), 100):
                    outs += C.sample(m, prompts[b0:b0 + 100], temperature=0.8, seeds=[1000 * p + k for p, k in meta[b0:b0 + 100]])
                    print(name, s, b0 + 100, round(time.time() - t0), "s", flush=True)
                a3 = [0] * len(exs); wu = [0.0] * len(exs)
                for (p, k), ids in zip(meta, outs):
                    t = C.story_of(ids)
                    u, al = C.word_score(exs[p]["words"], t)
                    a3[p] += al; wu[p] += u
                    f.write(json.dumps({"set": s, "p": p, "k": k, "words": exs[p]["words"], "text": t}) + "\n")
                res[s] = {"all_three_of4": a3, "word_use_sum": [round(v, 4) for v in wu]}
        out["models"][name] = res
        del m
        with open(path, "w") as f:
            json.dump(out, f)


if __name__ == "__main__":
    main()
