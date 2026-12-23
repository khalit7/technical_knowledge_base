"""gen.py: robin's releases answer the golden set's requests in the three phrasings users write (lesson 12), on the CPU.

Why: lesson 12 treats robin's checkpoints as the weekly releases of a small product. Every release answers the same
200 held-out requests, each written the three ways users phrase it, 4 answers per request, with the same seeds, so any
two releases are paired by request, phrasing and seed. The gate (gate.py) reads these answers; nothing is graded here
except the cheap per-answer facts (the word rule, whether the answer ended by itself, its length, its repeats).

Phrasings (the request for the words dog, ball, happy), lesson 2's formats.py wrote the same three:
  as_trained  <|user|>Words: dog, ball, happy<|assistant|>     the order robin was trained on (verb, noun, adjective)
  reordered   <|user|>Words: happy, ball, dog<|assistant|>     the three words in the opposite order
  capitalised <|user|>Words: Dog, Ball, Happy<|assistant|>     each word capitalised

Releases (checkpoint file in ~/kb_data/llm_training/ckpt; how each was trained is in the LLM training course):
  robin-sft, robin-dpo, l10-seed1 (robin-dpo's recipe retrained with seed 1), l10-noref (DPO without its reference
  model), robin-grpo, l11/seed1 (robin-grpo's recipe retrained with seed 1), l12/beta0-s400 (GRPO without the KL
  term after 400 steps: no-brake).

Sampling as the world's evaluate.py: temperature 0.8, answer k of request p seeded 1000 * p + k; CPU float32, so a
score need not equal the world's GPU numbers to the last digit (lesson 2 measured 0.800 here against 0.818 for
robin-dpo); all releases are generated the same way, so comparisons are fair.

  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python gen.py [release ...]
Writes ~/kb_data/evaluation/l12/ans_<release>_<phrasing>.jsonl (answers; outside the repo) and out/gen.json (per
answer: all three words used, ended by itself, tokens, repeated 3-grams, uses of the required words).
Resumable: a finished (release, phrasing) is skipped.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
sys.path.insert(0, WORLD)
import common as C  # noqa: E402
import torch  # noqa: E402

BIG = os.environ.get("EVAL_L12", os.path.expanduser("~/kb_data/evaluation/l12"))
TEMP, K = 0.8, 4
PHRASINGS = ["as_trained", "reordered", "capitalised"]
RELEASES = ["robin-sft", "robin-dpo", "l10-seed1", "l10-noref", "robin-grpo", "l11/seed1", "l12/beta0-s400"]


def request_ids(ph, words):
    if ph == "as_trained":
        return C.prompt_ids(words)
    if ph == "reordered":
        return C.prompt_ids(list(reversed(words)))
    if ph == "capitalised":
        return C.prompt_ids([w.capitalize() for w in words])
    raise ValueError(ph)


def mentions(words, text):
    """Every use of a required word in any form the word rule accepts (lesson 0's count)."""
    toks = C._WORD.findall(text.lower())
    fs = [C._forms(w.lower()) for w in words]
    return sum(1 for t in toks if any(t in f or (t.endswith("'s") and t[:-2] in f) for f in fs))


def main(names):
    os.makedirs(BIG, exist_ok=True)
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    words = json.load(open(os.path.join(C.RUNS, "splits.json")))["heldout_words"]
    path = os.path.join(HERE, "out/gen.json")
    out = json.load(open(path)) if os.path.exists(path) else {"temperature": TEMP, "answers_per_request": K,
                                                              "phrasings": PHRASINGS, "n_requests": len(words), "runs": {}}
    meta = [(p, k) for p in range(len(words)) for k in range(K)]
    for name in names:
        m = None
        for ph in PHRASINGS:
            key = f"{name}|{ph}"
            if key in out["runs"]:
                continue
            if m is None:
                m = C.load(name, device="cpu")
            t0 = time.time()
            prompts = [request_ids(ph, words[p]) for p, k in meta]
            ids = []
            for b0 in range(0, len(prompts), 200):
                ids += C.sample(m, prompts[b0:b0 + 200], temperature=TEMP, seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
            texts = [C.story_of(x) for x in ids]
            rows = []
            fn = os.path.join(BIG, f"ans_{name.replace('/', '_')}_{ph}.jsonl")
            with open(fn, "w") as f:
                for (p, k), t, x in zip(meta, texts, ids):
                    r = {"p": p, "k": k, "a3": int(C.word_score(words[p], t)[1]), "end": int(x[-1] in (C.END, C.EOT)),
                         "tok": len(x), "rep": C.repeated_trigrams(t), "men": mentions(words[p], t)}
                    rows.append([r["a3"], r["end"], r["tok"], r["rep"], r["men"]])
                    f.write(json.dumps({**r, "words": words[p], "text": t}) + "\n")
            out["runs"][key] = {"fields": ["all_three", "ended", "tokens", "repeated_3grams", "mentions"], "rows": rows,
                                "all_three": round(sum(r[0] for r in rows) / len(rows), 4),
                                "example_prompt": C.decode(prompts[0], show_special=True),
                                "wall_s": round(time.time() - t0, 1)}
            json.dump(out, open(path, "w"))
            print(key, out["runs"][key]["all_three"], out["runs"][key]["wall_s"], "s", flush=True)
        del m


if __name__ == "__main__":
    main(sys.argv[1:] or RELEASES)
