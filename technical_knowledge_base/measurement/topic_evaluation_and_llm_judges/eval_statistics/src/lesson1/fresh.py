"""fresh.py: robin-dpo and robin-grpo on 2,000 fresh requests, one answer each (CPU, about 25 minutes).

Why: the 200 held-out requests are one draw of requests. To see how much a score moves when the requests are
drawn again, we need more requests robin has never seen. The TinyStories-Instruct validation file has 3,216
three-word requests whose example story is too long for robin's 256-token context; no training stage used them
(the training pool and the held-out set are drawn only from the examples that fit). We drop any whose three
words (as a set) also appear in the training pool or the held-out set, shuffle with random.Random(2027), and keep
2,000. Each checkpoint answers each request once at temperature 0.8, as the world's evaluate.py does, with the
answer for request j seeded 7,000,000 + j (the same seed for both checkpoints).

Run on CPU only (both GPUs belong to other courses):
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python fresh.py
Writes ~/kb_data/evaluation/l1/fresh_<checkpoint>.jsonl (the answers, outside the repo) and out/fresh.json (the
requests and the 0/1 grade of each answer under the word rule).
Note: the world's answers were sampled on a GPU in bf16; these on the CPU in float32, so the same seed need not
give the same answer as it would on the GPU. The level of the fresh scores is not compared with the held-out ones.
"""
import json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
import prepare as PR  # noqa: E402
import torch  # noqa: E402

BIG = os.environ.get("EVAL_L1", os.path.expanduser("~/kb_data/evaluation/l1"))
N, SEED0, TEMP = 2000, 7_000_000, 0.8


def fresh_requests():
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    used = set(sp["heldout"]) | set(sp["train"])
    ex, _ = PR.parse_instruct(os.path.join(C.DL, PR.INSTRUCT))
    byi = {e["i"]: e for e in ex}
    seen = {frozenset(w.lower() for w in byi[i]["words"]) for i in used}
    cand, keys = [], set()
    for e in ex:
        k = frozenset(w.lower() for w in e["words"])
        if e["i"] in used or k in seen or k in keys:
            continue
        keys.add(k); cand.append(e)
    random.Random(2027).shuffle(cand)
    return cand[:N], len(cand), len(ex) - len(used)


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    reqs, n_cand, n_unused = fresh_requests()
    out = {"n_unused_examples": n_unused, "n_candidates": n_cand, "n": len(reqs), "temperature": TEMP,
           "seed0": SEED0, "requests": [{"i": e["i"], "words": e["words"]} for e in reqs], "grades": {}}
    prompts = [C.prompt_ids(e["words"]) for e in reqs]
    for name in ("robin-dpo", "robin-grpo"):
        t0 = time.time()
        m = C.load(name, device="cpu")
        ids = []
        for b0 in range(0, len(prompts), 100):
            ids += C.sample(m, prompts[b0:b0 + 100], temperature=TEMP, seeds=[SEED0 + j for j in range(b0, min(b0 + 100, len(prompts)))])
            print(name, b0 + 100, round(time.time() - t0), "s", flush=True)
        texts = [C.story_of(x) for x in ids]
        with open(os.path.join(BIG, f"fresh_{name}.jsonl"), "w") as f:
            for j, (e, t) in enumerate(zip(reqs, texts)):
                f.write(json.dumps({"request": j, "words": e["words"], "text": t}) + "\n")
        out["grades"][name] = [C.word_score(e["words"], t)[1] for e, t in zip(reqs, texts)]
        out.setdefault("wall_s", {})[name] = round(time.time() - t0, 1)
        print(name, "score", sum(out["grades"][name]) / len(reqs), flush=True)
        del m
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out/fresh.json"), "w"))


if __name__ == "__main__":
    main()
