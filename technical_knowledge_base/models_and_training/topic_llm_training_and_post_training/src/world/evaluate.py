"""evaluate.py: the same measurements for every checkpoint, so they can be read side by side.

  python evaluate.py robin-base robin-sft robin-dpo robin-grpo

For each checkpoint:
  heldout_loss       next-token loss on all of TinyStories validation (nats per token; common.heldout_loss)
  word_use           mean fraction of the three required words used, over the 200 held-out prompts x 4 samples
  all_three          fraction of those 800 answers that use all three words
  answer_tokens      mean answer length in tokens; ended: fraction that stopped by themselves (<|end|> or <|endoftext|>)
  lesson0            3 samples for the fixed prompt "Words: dog, ball, happy" (seeds 0, 1, 2)
Sampling: temperature 0.8, no top-k, each answer seeded by its own index (seed = 1000 * prompt number + sample
number), at most 256 tokens in all (prompt included). Writes runs/eval_<checkpoint>.json (scores per prompt, not the
800 stories) and the stories to <data>/samples_<checkpoint>.jsonl (outside the repo; rebuilt by rerunning).
robin-base also gets the lesson-0 prompt as plain text (it never saw the chat tokens).
"""
import json, os, sys, time

import common as C

TEMP, PER_PROMPT = 0.8, 4
LESSON0_WORDS = ["dog", "ball", "happy"]   # constructed: not one of the Instruct file's prompts (none has dog and ball)


def main(names):
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    words = sp["heldout_words"]
    prompts, meta = [], []
    for p, w in enumerate(words):
        for k in range(PER_PROMPT):
            prompts.append(C.prompt_ids(w)); meta.append((p, k))
    for name in names:
        t0 = time.time()
        m = C.load(name)
        res = {"checkpoint": name, "temperature": TEMP, "samples_per_prompt": PER_PROMPT, "n_prompts": len(words)}
        res["heldout_loss"] = round(C.heldout_loss(m), 5)
        outs = []
        for b0 in range(0, len(prompts), 200):   # 50 prompts x 4 answers per call; each answer has its own seed
            outs += C.sample(m, prompts[b0:b0 + 200], temperature=TEMP,
                             seeds=[1000 * p + k for p, k in meta[b0:b0 + 200]])
        per_prompt = [[0, 0] for _ in words]
        lens, ended, wu, a3 = [], 0, 0.0, 0
        with open(os.path.join(C.DATA, f"samples_{name}.jsonl"), "w") as f:
            for (p, k), ids in zip(meta, outs):
                txt = C.story_of(ids)
                u, al = C.word_score(words[p], txt)
                wu += u; a3 += al; per_prompt[p][0] += sum(C.words_used(words[p], txt)); per_prompt[p][1] += al
                lens.append(len(ids)); ended += int(ids[-1] in (C.END, C.EOT))
                f.write(json.dumps({"prompt": p, "sample": k, "words": words[p], "text": txt}) + "\n")
        n = len(outs)
        res.update(word_use=round(wu / n, 4), all_three=round(a3 / n, 4), answer_tokens=round(sum(lens) / n, 1),
                   ended=round(ended / n, 4),
                   per_prompt_words_used=[x[0] for x in per_prompt], per_prompt_all_three=[x[1] for x in per_prompt])
        l0 = C.sample(m, [C.prompt_ids(LESSON0_WORDS)] * 3, temperature=TEMP, seeds=[0, 1, 2])
        res["lesson0"] = {"prompt": C.decode(C.prompt_ids(LESSON0_WORDS), show_special=True),
                          "samples": [{"seed": s, "text": C.story_of(ids), "words_used": C.words_used(LESSON0_WORDS, C.story_of(ids)),
                                       "tokens": len(ids), "ended": ids[-1] in (C.END, C.EOT)} for s, ids in enumerate(l0)]}
        if name.endswith("-base"):
            plain = C.encode("Write a story that uses the words dog, ball and happy.")
            pl = C.sample(m, [[C.EOT] + plain] * 3, temperature=TEMP, seeds=[0, 1, 2])
            res["lesson0_plain"] = {"prompt": "<|endoftext|>Write a story that uses the words dog, ball and happy.",
                                    "samples": [{"seed": s, "text": C.story_of(ids), "words_used": C.words_used(LESSON0_WORDS, C.story_of(ids))}
                                                for s, ids in enumerate(pl)]}
        res["wall_s"] = round(time.time() - t0, 1)
        C.write_json(os.path.join(C.RUNS, f"eval_{name}.json"), res)
        print(name, {k: res[k] for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended", "wall_s")}, flush=True)
        del m


if __name__ == "__main__":
    C.set_deterministic()
    main(sys.argv[1:])
