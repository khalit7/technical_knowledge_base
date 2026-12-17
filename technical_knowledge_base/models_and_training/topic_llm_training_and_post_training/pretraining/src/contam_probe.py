"""contam_probe.py: what did planting the test teach the contam branch? (lesson 7, Contamination)

anneal.py's contam branch read the 200 held-out Words examples (prompt words and their reference story) about four
times each in its last stretch; the both branch read the same mix without them. Their Words-task scores (all three
words used) came out alike. This script asks whether the planted examples were memorised even so: for both branches,
on the 200 held-out examples and on the 200 probe examples no branch trained on,
  (a) the mean next-token loss on the reference story's tokens, given "<|endoftext|>Words: a, b, c\\nStory:" before it;
  (b) greedy continuation of 32 tokens from that prompt: the share of examples whose first 32 story tokens are
      reproduced exactly, and the mean number of leading tokens that match.
Writes runs/contam_probe.json. Run from src/: sh ../../src/world/gpu.sh l7 $P contam_probe.py   (under a minute)
"""
import json, os, sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from anneal import words_sets  # noqa: E402

G = 32


@torch.no_grad()
def measure(m, exs):
    losses, exact, pref = [], 0, []
    for r in exs:
        p = [C.EOT] + C.encode("Words: " + ", ".join(r["words"]) + "\nStory:")
        s = C.encode(" " + r["story"].strip())[: C.CTX - len(p)]
        x = torch.tensor([p + s], device="cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(x[:, :-1])[0]
        l = F.cross_entropy(lg.float()[0, len(p) - 1:], x[0, len(p):], reduction="mean")
        losses.append(float(l))
        cur = list(p)
        for _ in range(G):
            with torch.autocast("cuda", dtype=torch.bfloat16):
                nxt = int(m(torch.tensor([cur], device="cuda"))[0][0, -1].argmax())
            cur.append(nxt)
        gen = cur[len(p):]
        k = 0
        while k < min(G, len(s)) and gen[k] == s[k]:
            k += 1
        pref.append(k); exact += int(k >= min(G, len(s)))
    return {"story_loss": round(float(np.mean(losses)), 4), "exact_32": round(exact / len(exs), 4),
            "mean_matching_tokens": round(float(np.mean(pref)), 2)}


def main():
    C.set_deterministic()
    held, probe, _ = words_sets()
    out = {"about": "contam and both branches on the planted (held-out) and never-trained (probe) Words examples. Written by src/contam_probe.py.",
           "models": {}}
    for name in ("l7-robin-both", "l7-robin-contam"):
        m = C.load(name); m.eval()
        out["models"][name] = {"heldout": measure(m, held), "probe": measure(m, probe)}
        print(name, out["models"][name], flush=True)
        del m
    C.write_json(os.path.join(HERE, "runs", "contam_probe.json"), out)


if __name__ == "__main__":
    main()
