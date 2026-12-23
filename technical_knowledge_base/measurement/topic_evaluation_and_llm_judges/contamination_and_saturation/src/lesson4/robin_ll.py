"""robin_ll.py: what the planted branch learned about the test, read from its probabilities (lesson 4).

The planted contamination: the LLM training course's lesson 7 ran five 4,000-step branches from one robin pretraining
trunk. Two matter here, identical except for one thing:
  l7-robin-both    learning rate to zero, 15% of each batch from the Words-task training pool written as plain text
                   (13,059 examples: the world's training pool minus 200 probe examples kept out of every branch)
  l7-robin-contam  the same, but the pool also holds the 200 held-out examples the course's eval uses (read about four
                   times each)
So the held-out examples are seen by contam and by nobody else; the 200 probe examples are seen by neither. A third
model, robin-base (the world's full pretraining run on TinyStories), shows what the pretraining corpus alone gives.

For every model, on the 200 held-out and 200 probe examples, in the plain format both branches trained on
("<|endoftext|>Words: a, b, c\\nStory: <story>"):
  story loss    mean next-token loss (nats per token) on the story's tokens, given the Words line
  min-k%        the mean log-probability of the k% least likely story tokens (Shi et al. 2023, arXiv 2310.16789), k = 20
  ending test   a four-choice test scored by likelihood, built from the same examples: the question is the Words line
                and the story without its last sentence; the options are its true last sentence and the last sentences
                of three other examples of the same set (cloze.py's construction); the option with the highest summed
                log-probability wins (chance 25%)
Per-item values go to out/robin_ll.json. CPU only:
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python robin_ll.py   (a few minutes)
"""
import json, os, random, re, sys, time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
sys.path.insert(0, os.path.join(TOPIC, "src/world"))
sys.path.insert(0, os.path.join(TOPIC, "pretraining/src"))
import common as C  # noqa: E402
from anneal import words_sets  # noqa: E402

MODELS = ("l7-robin-contam", "l7-robin-both", "l7-robin-data", "robin-base")
K = 0.20
_SENT = re.compile(r"(?:(?<=[.!?])|(?<=[.!?]\"))\s+")


def prefix(r):
    return "Words: " + ", ".join(r["words"]) + "\nStory:"


def ending_items(exs, salt):
    """Four-choice ending items: the true last sentence and the last sentences of three other examples."""
    base = []
    for k, r in enumerate(exs):
        s = _SENT.split(r["story"].strip())
        base.append((prefix(r) + " " + " ".join(s[:-1]), s[-1], len(s)))
    n = len(base)
    out = []
    for k, (q, end, ns) in enumerate(base):
        others = [base[(k + d) % n][1] for d in (n // 4, n // 2, 3 * n // 4)]
        opts = [end] + others
        perm = list(range(4)); random.Random(salt + k).shuffle(perm)
        out.append({"q": q, "options": [opts[p] for p in perm], "answer": perm.index(0), "sentences": ns})
    return out


@torch.no_grad()
def story_scores(m, exs):
    loss, mink, ntok = [], [], []
    for r in exs:
        p = [C.EOT] + C.encode(prefix(r))
        s = C.encode(" " + r["story"].strip())[: C.CTX + 1 - len(p)]
        x = torch.tensor([p + s])
        lg = m(x[:, :-1])[0].float()[0, len(p) - 1:]
        lp = F.log_softmax(lg, -1).gather(-1, x[0, len(p):, None])[:, 0].numpy()
        loss.append(float(-lp.mean()))
        k = max(1, int(round(K * len(lp))))
        mink.append(float(np.sort(lp)[:k].mean()))
        ntok.append(len(lp))
    return loss, mink, ntok


@torch.no_grad()
def ending_scores(m, its):
    tot = np.zeros((len(its), 4)); mean = np.zeros((len(its), 4))
    for k, it in enumerate(its):
        q = [C.EOT] + C.encode(it["q"])
        for j, o in enumerate(it["options"]):
            oi = C.encode(" " + o)
            room = C.CTX + 1 - len(oi)
            ids = ([C.EOT] + q[-(room - 1):]) if len(q) > room else q
            x = torch.tensor([ids + oi])
            lg = m(x[:, :-1])[0].float()[0]
            lp = F.log_softmax(lg, -1).gather(-1, x[0, 1:, None])[:, 0]
            s = float(lp[len(ids) - 1:].sum())
            tot[k, j] = s; mean[k, j] = s / len(oi)
    ans = np.array([it["answer"] for it in its])
    return (tot.argmax(1) == ans).astype(int).tolist(), (mean.argmax(1) == ans).astype(int).tolist()


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    held, probe, rest = words_sets()
    sets = {"heldout": held, "probe": probe}
    items = {"heldout": ending_items(held, 50_000), "probe": ending_items(probe, 60_000)}
    out = {"about": "per-example story loss, min-20% log-probability and four-choice ending test, written by src/lesson4/robin_ll.py",
           "k": K, "sets": {s: [{"i": r["i"], "words": r["words"]} for r in exs] for s, exs in sets.items()},
           "ending_answers": {s: [it["answer"] for it in v] for s, v in items.items()}, "models": {}}
    for name in MODELS:
        t0 = time.time()
        m = C.load(name, device="cpu"); m.eval()
        res = {}
        for s, exs in sets.items():
            loss, mink, ntok = story_scores(m, exs)
            esum, emean = ending_scores(m, items[s])
            res[s] = {"story_loss": [round(v, 5) for v in loss], "min20": [round(v, 5) for v in mink], "story_tokens": ntok,
                      "ending_sum": esum, "ending_mean": emean}
            print(name, s, "loss %.4f min20 %.3f ending %.3f / %.3f" % (np.mean(loss), np.mean(mink), np.mean(esum), np.mean(emean)),
                  round(time.time() - t0), "s", flush=True)
        out["models"][name] = res
        del m
    with open(os.path.join(HERE, "out", "robin_ll.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
