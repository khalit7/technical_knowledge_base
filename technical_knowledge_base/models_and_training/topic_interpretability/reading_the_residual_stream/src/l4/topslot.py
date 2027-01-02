"""topslot.py: at the answer slot of the 600 two-hop questions, the logit lens's most common top token per reading and
the share of people for whom it is the top token (seeds 0 to 2; from eval_logit_s<k>_7539.npz). src/l4/out/topslot.json"""
import os, json, numpy as np
from collections import Counter
from lens_lib import *
out = {}
for s in range(3):
    t = np.load(os.path.join(L4, f"eval_logit_s{s}_7539.npz"))["top1"][600:]
    out[str(s)] = [[TOK.id_to_token(int(k)).replace("Ġ", " "), round(v / 600, 2)] for k, v in (Counter(t[:, b]).most_common(1)[0] for b in range(7))]
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "topslot.json"), "w")); print(out)
