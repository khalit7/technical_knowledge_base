"""cloze_split.py: the cloze benchmark (cloze.py) split by whether the item's story also occurs in the training data.

30.0% of TinyStories validation stories occur verbatim in train (data_stats.py), so some of the cloze items were
trained on. For robin-base and the anneal branches of anneal.py (robin), accuracy (summed and per-token scoring) on the
items whose story is also in train and on the clean items. Writes runs/cloze_split.json.
Run from src/: sh ../../src/world/gpu.sh l7 $P cloze_split.py
"""
import hashlib, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402
import cloze  # noqa: E402


def main():
    C.set_deterministic()
    tr, va = np.asarray(C.load_bin("train")), np.asarray(C.load_bin("val"))
    z = np.flatnonzero(tr == C.EOT)
    tset = {hashlib.blake2b(tr[s:e].tobytes(), digest_size=8).digest() for s, e in zip(z + 1, np.append(z[1:], len(tr))) if e > s}
    zv = np.flatnonzero(va == C.EOT)
    vb = list(zip(zv + 1, np.append(zv[1:], len(va))))
    its = cloze.items()
    flag = np.array([hashlib.blake2b(va[vb[it["val_story"]][0]:vb[it["val_story"]][1]].tobytes(), digest_size=8).digest() in tset for it in its])
    out = {"items": len(its), "items_story_in_train": int(flag.sum()), "models": {}}
    for name in ["robin-base"] + [f"l7-robin-{b}" for b in ("stable", "decay", "data", "both", "contam")]:
        if not os.path.exists(os.path.join(C.CKPT, name + ".pt")):
            continue
        m = C.load(name)
        r = cloze.score(m, its, per_item=True)
        res = {}
        for k in ("sum", "mean"):
            a = np.array(r[k])
            res[k] = {"all": round(float(a.mean()), 4), "in_train": round(float(a[flag].mean()), 4), "clean": round(float(a[~flag].mean()), 4)}
        out["models"][name] = res
        print(name, res, flush=True)
        del m
    C.write_json(os.path.join(HERE, "runs", "cloze_split.json"), out)


if __name__ == "__main__":
    main()
