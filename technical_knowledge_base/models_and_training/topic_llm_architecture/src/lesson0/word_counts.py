"""word_counts.py: how often " ball" and the 16 things occur in the first 120M training tokens -> out/word_counts.json. CPU, seconds."""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../topic_llm_training_and_post_training/src/world"))
import common as C
t = C.load_bin("train")[:120_000_000]; n = np.bincount(np.asarray(t), minlength=4160)
o = {w: round(float(n[C.encode(" " + w)[0]]) / len(t) * 1e6, 1) for w in "ball stick bone toy rock hat shoe book fish apple cake car doll rope leaf box cup".split()}
json.dump(dict(tokens=len(t), per_million=o), open(os.path.join(H, "out/word_counts.json"), "w"), indent=0); print(len(t), o)
