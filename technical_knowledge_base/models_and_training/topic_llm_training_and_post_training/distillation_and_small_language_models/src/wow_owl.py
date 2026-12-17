"""wow_owl.py: owl-base's probability for the next token after ' said, "Wow' at every validation occurrence
(review round 5, after the expert's check), and how often the comma came next in bins of owl's probability for it.
Writes out/wow_owl.json. CPU only. usage: P=<the course venv python>; $P wow_owl.py
"""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C
torch.set_num_threads(8)
ids = C.encode(' said, "Wow'); k = len(ids)
m = C.load("owl-base", device="cpu").float()
COMMA = C.encode(',')[0]
a = np.asarray(C.load_bin("val"))
mk = np.ones(len(a) - k, bool)
for j, t in enumerate(ids): mk &= a[j:len(a) - k + j] == t
pos = np.nonzero(mk)[0] + k
pos = pos[pos >= 256]                     # a full 256-token context before each
P, Y = [], []
with torch.no_grad():
    for b in range(0, len(pos), 32):
        pp = pos[b:b + 32]
        x = torch.from_numpy(np.stack([a[p - 256:p].astype(np.int64) for p in pp]))
        lg = m(x)[0][:, -1, :4096].float()
        P.append(F.softmax(lg, -1)[:, COMMA].numpy()); Y += [int(a[p]) for p in pp]
pc = np.concatenate(P); Y = np.array(Y)
res = {"n": int(len(Y)), "data_comma": float((Y == COMMA).mean()), "owl_comma": float(pc.mean()), "bins": []}
for lo, hi in ((0, .3), (.3, .6), (.6, .8), (.8, 1.01)):
    s = (pc >= lo) & (pc < hi)
    res["bins"].append({"lo": lo, "hi": hi, "n": int(s.sum()), "owl": float(pc[s].mean()) if s.sum() else None,
                        "actual": float((Y[s] == COMMA).mean()) if s.sum() else None})
json.dump(res, open(os.path.join(HERE, "out", "wow_owl.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
