"""wow.py: what follows ' said, "Wow' in the training text (section 3's worked position). Counts every occurrence in the
first 100 million training tokens (the 100M runs read a random 100M sample of the windows; the first 100M stand in for it)
and the share of each next token. Writes out/wow.json. CPU only. usage: P=<the course venv python>; $P wow.py
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C

ids = C.encode(' said, "Wow')
a = np.asarray(C.load_bin("train")[:100_000_000])
k = len(ids)
m = np.ones(len(a) - k, bool)
for j, t in enumerate(ids):
    m &= a[j:len(a) - k + j] == t
nxt = a[np.nonzero(m)[0] + k]
u, c = np.unique(nxt, return_counts=True)
o = np.argsort(-c)
res = {"context_ids": [int(i) for i in ids], "n": int(m.sum()),
       "next": [[C.decode([int(u[i])]), round(float(c[i] / c.sum()), 4)] for i in o[:6]]}
json.dump(res, open(os.path.join(HERE, "out", "wow.json"), "w"), indent=1, ensure_ascii=False)
print(res)
