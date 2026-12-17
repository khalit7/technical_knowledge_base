"""overlap.py: were the 200 held-out gold stories, and the first 1,000 training-pool stories (stories under 80 tokens
skipped), in robin's pretraining text?
Each story's first 32 tokens (and a middle stretch of 32) are searched for in train.bin as exact token sequences.
CPU:  $P overlap.py   (writes out/overlap.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import numpy as np  # noqa: E402
import common as C  # noqa: E402
import sft as S  # noqa: E402

tr = np.asarray(C.load_bin("train")).astype("<u2").tobytes()


def found(story):
    ids = C.encode(story)
    if len(ids) < 80:
        return None
    hits = []
    for a in (8, len(ids) // 2):     # skip the first tokens (a story's start may tokenise differently after a boundary)
        pat = np.array(ids[a:a + 32], dtype="<u2").tobytes()
        k = tr.find(pat)
        while k != -1 and k % 2:      # align to token boundaries
            k = tr.find(pat, k + 1)
        hits.append(k != -1)
    return all(hits)


out = {}
for split, lim in (("heldout", None), ("train", 1000)):
    pool = S.load_pool(split)[:lim] if lim else S.load_pool(split)
    r = [found(e["story"]) for e in pool]
    r = [x for x in r if x is not None]
    out[split] = {"checked": len(r), "in_pretraining_text": sum(r)}
    print(split, out[split], flush=True)
json.dump(out, open(os.path.join(HERE, "out/overlap.json"), "w"), indent=1)
