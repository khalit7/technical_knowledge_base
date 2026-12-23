"""formats.py: robin's 200 held-out requests written in four formats, every answer sampled on the CPU (lesson 2).

Why: the eval in lessons 0 and 1 fixed the wording of the request. Here only the wording changes: the same
checkpoint, the same 200 requests, the same seeds, the same word rule; any change in the score is the format's.

Formats (the request for the words dog, ball, happy):
  chat      <|user|>Words: dog, ball, happy<|assistant|>          the training format (world common.prompt_ids)
  reversed  <|user|>Words: happy, ball, dog<|assistant|>          the three words in the opposite order
  caps      <|user|>Words: Dog, Ball, Happy<|assistant|>          each word capitalised
  nochat    <|endoftext|>Words: dog, ball, happy\n                the same line with no chat tokens (no chat template)

Each answer is sampled at temperature 0.8 with seed 1000 * request + answer number, 4 answers per request, as the
world's evaluate.py does; the same seed in every format, so the formats are paired by request and by seed.
All on the CPU in float32 (both GPUs belong to other courses): the chat format's score here need not equal the
world's GPU numbers (0.361, 0.818, 0.956), so each format is compared with the chat format run here.

  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python formats.py [checkpoints]
Writes ~/kb_data/evaluation/l2/fmt_<checkpoint>_<format>.jsonl (the answers) and out/formats.json (per request:
the number of the 4 answers that use all three words, under the world's word rule).
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
import torch  # noqa: E402

BIG = os.environ.get("EVAL_L2", os.path.expanduser("~/kb_data/evaluation/l2"))
TEMP, K = 0.8, 4
FORMATS = ["chat", "reversed", "caps", "nochat"]
RUN_FORMATS = os.environ.get("FORMATS", ",".join(FORMATS)).split(",")   # robin-base was run with FORMATS=chat,nochat


def request_ids(fmt, words):
    if fmt == "chat":
        return C.prompt_ids(words)
    if fmt == "reversed":
        return C.prompt_ids(list(reversed(words)))
    if fmt == "caps":
        return C.prompt_ids([w.capitalize() for w in words])
    if fmt == "nochat":
        return [C.EOT] + C.encode(C.prompt_text(words) + "\n")
    raise ValueError(fmt)


def main(names):
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    words = sp["heldout_words"]
    path = os.path.join(HERE, "out/formats.json")
    out = json.load(open(path)) if os.path.exists(path) else {"temperature": TEMP, "answers_per_request": K, "formats": FORMATS,
                                                              "n_requests": len(words), "runs": {}}
    meta = [(p, k) for p in range(len(words)) for k in range(K)]
    for name in names:
        m = C.load(name, device="cpu")
        for fmt in RUN_FORMATS:
            key = f"{name}/{fmt}"
            if key in out["runs"]:
                continue
            t0 = time.time()
            prompts = [request_ids(fmt, words[p]) for p, k in meta]
            ids = []
            for b0 in range(0, len(prompts), 200):
                ids += C.sample(m, prompts[b0:b0 + 200], temperature=TEMP, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
            texts = [C.story_of(x) for x in ids]
            per = [0] * len(words)
            with open(os.path.join(BIG, f"fmt_{name}_{fmt}.jsonl"), "w") as f:
                for (p, k), t, x in zip(meta, texts, ids):
                    a3 = C.word_score(words[p], t)[1]
                    per[p] += a3
                    f.write(json.dumps({"prompt": p, "sample": k, "words": words[p], "text": t,
                                        "tokens": len(x), "ended": x[-1] in (C.END, C.EOT)}) + "\n")
            out["runs"][key] = {"per_request_all_three": per, "score": round(sum(per) / len(meta), 4),
                                "example_prompt": C.decode(prompts[0], show_special=True),
                                "wall_s": round(time.time() - t0, 1)}
            json.dump(out, open(path, "w"), indent=1)
            print(key, out["runs"][key]["score"], out["runs"][key]["wall_s"], "s", flush=True)
        del m


if __name__ == "__main__":
    main(sys.argv[1:] or ["robin-sft", "robin-dpo", "robin-grpo"])
