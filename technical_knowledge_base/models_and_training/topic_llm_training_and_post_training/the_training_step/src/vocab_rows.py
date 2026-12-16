"""vocab_rows.py: where wren's probability goes at birth (lesson 1, section 3; review round 1, item 4). CPU, about a minute.
The softmax runs over all 4,160 rows of the token table: 4,096 real tokens, 3 reserved chat tokens (ids 4096 to 4098,
unused until lesson 8) and 61 padding rows. Also the loss of the freshly built wren on the second batch (windows
perm[64:128]), the "before" of the whole step's 8.311. Writes out/vocab_rows.json. Run: <world venv python> vocab_rows.py
"""
import json, math, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402

tr = C.load_bin("train"); T = C.CTX
perm = np.random.default_rng(0).permutation((len(tr) - 1) // T)
xy = torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in perm[:64]]))
m = C.build("wren", "cpu", 0); m.eval()
with torch.no_grad():
    lg = m(xy[:, :-1])[0].float()
p = lg.softmax(-1)
out = {"rows": C.VOCAB, "ln_rows": math.log(C.VOCAB), "ln_4096": math.log(4096),
       "pos81_p_nonreal": float(p[0, 81, 4096:].sum()), "pos81_p_padding": float(p[0, 81, 4099:].sum()),
       "batch_mean_p_nonreal": float(p[..., 4096:].sum(-1).mean()),
       "loss_fp32_cpu": float(torch.nn.functional.cross_entropy(lg.reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1))),
       "logit_std": float(lg.std())}
xy2 = torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in perm[64:128]]))
with torch.no_grad():
    out["next_batch_loss_init_fp32_cpu"] = float(m(xy2[:, :-1], xy2[:, 1:])[1])
json.dump(out, open(os.path.join(HERE, "out", "vocab_rows.json"), "w"), indent=1)
print(out)
