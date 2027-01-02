"""slot_and_hop2.py <seed>: two checks for the lesson (CPU).
(a) The second fact alone: for each of the 48 towns, "The town of <town> is in the country of" (training template 2) scored with
    every whole country name, teacher-forced; recall = the town's own country ranks first among the 8. Trained and untrained.
(b) The lean at the answer slot: over the 600 two-hop questions' last position, the logit lens's average distribution after each
    block against the output's average there (KL between the averages, section 3's bias measure), and the average probability
    the lens and the output give to " P" and " D".
Writes src/l4/out/slot_hop2_s<seed>.json."""
import os, sys, json, numpy as np, torch
from lens_lib import *
from model import load
torch.set_num_threads(8)
s = int(sys.argv[1]); out = {}
T2 = FACTS["templates"]["town_country"][2].split("{a}")[0].rstrip()
def enc(x): return TOK.encode(x).ids
cands = [enc(" " + c) for c in COUNTRIES]
tc = FACTS["town_country"]
@torch.no_grad()
def scores(M, prompt_ids):
    L = max(len(prompt_ids) + len(c) for c in cands); x = torch.zeros(len(cands), L, dtype=torch.long); m = torch.zeros(len(cands), L, dtype=torch.bool)
    for j, c in enumerate(cands): x[j, :len(prompt_ids) + len(c)] = torch.tensor(prompt_ids + c); m[j, len(prompt_ids):len(prompt_ids) + len(c)] = True
    return (M(x[:, :-1]).log_softmax(-1).gather(-1, x[:, 1:, None])[..., 0] * m[:, 1:]).sum(1).numpy()
for st in (7539, 0):
    M = load(ckpt(s, st), "cpu"); hits = []
    for t in TOWNS:
        sc = scores(M, [0] + enc(T2.format(t=t))); hits.append(int(np.argmax(sc)) == COUNTRIES.index(tc[t]))
    out[f"hop2_{st}"] = round(float(np.mean(hits)), 4)
with torch.no_grad():
    R = load_reads(s, 7539); H = Head(s, 7539)
    X = torch.as_tensor(R["world"][600:1200]).float()                # two-hop questions' last position, readings 0..6
    pf = H(X[:, 6]).softmax(-1); pbar = pf.mean(0)
    P_, D_ = TOK.token_to_id("\u0120P"), TOK.token_to_id("\u0120D")
    kl, pP, pD = [], [], []
    for b in range(7):
        q = H(X[:, b]).softmax(-1).mean(0)
        kl.append(round(float((pbar * (pbar.clamp_min(1e-12).log() - q.clamp_min(1e-12).log())).sum()), 4))
        pP.append(round(float(q[P_]), 4)); pD.append(round(float(q[D_]), 4))
    out.update(slot_bias=kl, lens_P=pP, lens_D=pD, out_P=round(float(pbar[P_]), 4), out_D=round(float(pbar[D_]), 4))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"slot_hop2_s{s}.json"), "w"))
print(s, out)
