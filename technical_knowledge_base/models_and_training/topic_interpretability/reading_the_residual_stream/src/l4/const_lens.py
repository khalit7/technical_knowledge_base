"""const_lens.py: the constant lens, a reader that ignores the stream and always predicts magpie's average output
distribution (the mean of the final distribution over all 63,500 TinyStories validation positions). Its KL to the final
output is the floor a lens must beat to show it reads anything from the stream at all. Seeds 0 to 2, step 7,539 (CPU).
Writes src/l4/out/const_lens.json: mean KL(final || average), nats.
"""
import os, json, numpy as np, torch
from lens_lib import *
torch.set_num_threads(8)
out = {}
with torch.no_grad():
    for s in range(3):
        R = load_reads(s, 7539); H = Head(s, 7539); X = R["ts"][:, :127, 6].reshape(-1, 384)
        lp = torch.cat([H(torch.as_tensor(X[i:i + 4096]).float()).log_softmax(-1) for i in range(0, len(X), 4096)])
        pbar = lp.exp().mean(0); kl = (lp.exp() * (lp - pbar.log())).sum(-1).mean()
        out[str(s)] = round(float(kl), 4); print(s, out[str(s)], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "const_lens.json"), "w"))
