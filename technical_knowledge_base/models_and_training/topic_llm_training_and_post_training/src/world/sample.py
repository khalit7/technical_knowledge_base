"""sample.py: sample from any checkpoint with fixed seeds, and check the three words.

  python sample.py robin-sft --words dog,ball,happy --n 3            # chat template, seeds 0, 1, 2
  python sample.py robin-base --text "Once upon a time" --n 2        # plain continuation (starts after <|endoftext|>)
  python sample.py robin-sft --words dog,ball,happy --temperature 0  # greedy

Prints each answer with the words it used. Same checkpoint, prompt, temperature and seed: the same text
(on the same torch version and GPU; README, Determinism).
"""
import argparse

import common as C

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoint")
    ap.add_argument("--words", default=None, help="three comma-separated words: uses the chat template")
    ap.add_argument("--text", default=None, help="a plain-text prompt instead")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--top-k", type=int, default=None)
    a = ap.parse_args()
    C.set_deterministic()
    m = C.load(a.checkpoint)
    words = a.words.split(",") if a.words else None
    p = C.prompt_ids(words) if words else [C.EOT] + C.encode(a.text or "")
    outs = C.sample(m, [p] * a.n, temperature=a.temperature, top_k=a.top_k, seeds=[a.seed + k for k in range(a.n)])
    print("prompt:", C.decode(p, show_special=True))
    for k, o in enumerate(outs):
        t = C.story_of(o) if words else C.decode(o)
        print(f"\n--- seed {a.seed + k}, {len(o)} tokens" + (f", words used {C.words_used(words, t)}" if words else ""))
        print(t)
