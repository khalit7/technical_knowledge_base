"""robin_hard.py: a harder ending test, with distractors written by a model (lesson 4).

robin_ll.py's ending test takes its wrong options from other stories, so a model can rule them out by topic. Here, as
HellaSwag does with machine-written endings, the three wrong options are written for this very story: robin-base (the
world's pretraining run, not one of the branches compared) continues the question (the Words line and the story without
its ending) at temperature 0.8 up to the end of its first sentence, with seeds 9000 k + j + salt. The ending is the
story's last sentence of at least 4 words (a closing "The end." is dropped). A continuation that equals the ending,
repeats a sentence of the question, has under 4 or over 60 words, or repeats another option is redrawn (up to 24
tries); if three are still missing, the ending of another example of the same set fills the place. The
four options are shuffled per item (random.Random(70000 + k) for held-out, 80000 + k for probe); the option with the
highest summed log-probability wins (chance 25%). Scored for l7-robin-contam, l7-robin-both and l7-robin-data on the
200 held-out and 200 probe examples. Writes out/robin_hard.json (items and per-item correctness). CPU only:
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python robin_hard.py
"""
import json, os, random, re, sys, time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from robin_ll import C, words_sets, prefix, ending_scores, _SENT  # noqa: E402

MODELS = ("l7-robin-contam", "l7-robin-both", "l7-robin-data")


def first_sentence(t):
    t = t.strip().split("\n")[0].strip()
    s = _SENT.split(t)
    return s[0].strip() if s else ""


def split_end(story):
    """The question's story part and the ending: the last sentence of at least 4 words (a closing "The end." and other
    sentences under 4 words are dropped), as cloze.py requires of its endings."""
    s = [x.strip() for x in _SENT.split(story.strip()) if x.strip()]
    while len(s) > 2 and len(s[-1].split()) < 4:
        s = s[:-1]
    return " ".join(s[:-1]), s[-1]


def build(gen, exs, salt):
    ends = [split_end(r["story"])[1] for r in exs]
    items, filled = [], 0
    for k, r in enumerate(exs):
        body, true = split_end(r["story"])
        q = prefix(r) + " " + body
        ids = [C.EOT] + C.encode(q)
        ids = ids[-(C.CTX - 48):]
        alts, tries = [], 0
        while len(alts) < 3 and tries < 24:
            out = C.sample(gen, [ids], n_new=48, temperature=0.8, seeds=[9000 * k + tries + salt])[0]
            a = first_sentence(C.story_of(out))
            tries += 1
            if a and a != true and a not in alts and a not in q and 4 <= len(a.split()) <= 60:
                alts.append(a)
        d = 1
        while len(alts) < 3:   # rare: fill with the ending of another example of the same set (cloze.py's distractor)
            o = ends[(k + d * len(exs) // 4) % len(exs)]; d += 1
            if o != true and o not in alts:
                alts.append(o); filled += 1
        opts = [true] + alts
        perm = list(range(4)); random.Random(salt + k).shuffle(perm)
        items.append({"q": q, "options": [opts[p] for p in perm], "answer": perm.index(0)})
    print("filled from other examples:", filled, flush=True)
    return items


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    held, probe, _ = words_sets()
    t0 = time.time()
    gen = C.load("robin-base", device="cpu"); gen.eval()
    items = {"heldout": build(gen, held, 70000), "probe": build(gen, probe, 80000)}
    del gen
    print("built", round(time.time() - t0), flush=True)
    out = {"about": "hard ending test (model-written distractors), written by src/lesson4/robin_hard.py", "items": items, "models": {}}
    for name in MODELS:
        m = C.load(name, device="cpu"); m.eval()
        out["models"][name] = {}
        for s, its in items.items():
            esum, emean = ending_scores(m, its)
            out["models"][name][s] = {"ending_sum": esum, "ending_mean": emean}
            print(name, s, "%.3f %.3f" % (np.mean(esum), np.mean(emean)), round(time.time() - t0), flush=True)
        del m
    with open(os.path.join(HERE, "out", "robin_hard.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
