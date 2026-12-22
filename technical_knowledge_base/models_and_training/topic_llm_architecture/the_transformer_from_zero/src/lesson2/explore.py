"""explore.py: does robin have copying heads and parking heads at all? A first look (CPU, 4 threads), before choosing robin or the guest.
Copying: random token sequences of length L, repeated; loss on the first and the second copy; each head's weight on "the token after the
last time this token appeared". Parking: each head's weight on the start token over held-out stories."""
import os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base", "cpu"); g = torch.Generator().manual_seed(0); L = 60
x = torch.randint(1, 4096, (16, L), generator=g); ids = torch.cat([torch.zeros(16, 1, dtype=torch.long), x, x], 1)
lg, _, _, rec = m(ids, record=True); lp = lg.log_softmax(-1); tgt = ids[:, 1:]; nll = -lp[:, :-1].gather(-1, tgt[..., None])[..., 0]
print("loss first copy", nll[:, :L - 1].mean().item(), "second copy", nll[:, L + 1:].mean().item())
sc = []
for l, a in enumerate(rec["attn"]):
    # query at position p in the second copy (p = L+1+i), token x_i; its earlier copy sits at 1+i; the token after it at 2+i
    q = torch.arange(L + 2, 2 * L + 1); s = a[:, :, q, q - L + 1].mean((0, 2)); sc += [(round(float(v), 3), l + 1, h + 1) for h, v in enumerate(s)]
print("induction score top 12", sorted(sc, reverse=True)[:12])
va = C.load_bin("val")[:400000]; import numpy as np
e = np.where(va == 0)[0]; st = [va[a:a + 120].astype(np.int64) for a in e[:-1] if 0 < 1] ; st = [s for s in st if len(s) == 120][:32]
lg, _, _, rec = m(torch.tensor(np.stack(st)), record=True)
for l, a in enumerate(rec["attn"]):
    print("block", l + 1, "weight on start token per head (positions 20..119):", [round(float(v), 2) for v in a[:, :, 20:, 0].mean((0, 2))])
