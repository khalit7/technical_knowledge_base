"""Concept erasure on the wired model, whose mechanism we wrote (known answer for 'decodable against used').
After block 0 the stream holds the current token twice (its own coordinates, and the decoy head's copy, which nothing
reads) and the previous token once (written by head 0.0, read by the induction heads 1.0 and 1.1).
We fit linear probes on the stream after block 0 (positions 1 to 24, 1,000 sequences), test them on 1,000 others, then
project each probe's subspace out of the stream after block 0 (every position) and score induction (wired.score).
  probe A: 'previous token' on the whole stream            -> expect decodable AND used: accuracy falls
  probe B: 'current token' on the decoy coordinates only   -> expect decodable, NOT used: accuracy unchanged
  control: a random subspace of the same rank
Writes ../data/wired_erasure.json. CPU, seconds."""
import json, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world"))
import wired as W
from probe_lib import fit_linear, acc, erase_basis, random_basis

m = W.Wired().eval()
tr_t, te_t = W.batch(1000, seed=1), W.batch(1000, seed=2)
def acts(toks):
    with torch.no_grad():
        _, c = m.run_with_cache(toks)
    X = c["blocks.0.hook_resid_post"][:, 1:].reshape(-1, W.D).numpy()
    cur = toks[:, 1:].reshape(-1).numpy()
    prev = toks[:, :-1].reshape(-1).numpy()
    return X, cur, prev
Xtr, ctr, ptr = acts(tr_t); Xte, cte, pte = acts(te_t)
dec = np.zeros(W.D, bool); dec[W.DECOY:W.DECOY + W.NV] = True

pA = fit_linear(Xtr, ptr, W.NV, l2=1e-4)
Xtr_d = Xtr * dec; Xte_d = Xte * dec                 # probe B sees only the decoy coordinates
pB = fit_linear(Xtr_d, ctr, W.NV, l2=1e-4)
QA = erase_basis(pA.W.numpy()); QB = erase_basis(pB.W.numpy())

def erased_score(Q, mu):
    def hook(x, hook):
        z = x - mu
        return x - (z @ Q) @ Q.T
    hooks = [("blocks.0.hook_resid_post", hook)]
    with torch.no_grad():
        lg = m.run_with_hooks(te_t, fwd_hooks=hooks)
    lg, tgt = lg[:, W.HALF + 1:-1], te_t[:, W.HALF + 2:]
    right = lg.gather(-1, tgt[..., None])[..., 0]
    rest = lg[..., 1:].scatter(-1, (tgt - 1)[..., None], float("-inf")).max(-1).values
    return dict(acc=round((right > rest).float().mean().item(), 4),
                p_right=round(lg.softmax(-1).gather(-1, tgt[..., None]).mean().item(), 4))

base = W.score(m, te_t)
W_LAYOUT = dict(token=(W.TOK, W.TOK + W.NV), position=(W.POS, W.POS + W.T), previous=(W.PREV, W.PREV + W.NV), decoy=(W.DECOY, W.DECOY + W.NV), answer=(W.ANS, W.ANS + W.NV))
out = dict(
    setup="wired model, stream after block 0, positions 1-24; probes fit on 1,000 sequences (seed 1), tested and erased on 1,000 others (seed 2)",
    no_erasure=dict(acc=base["acc"], p_right=base["p_right"]),
    probe_prev=dict(test_acc=round(acc(pA, Xte, pte), 4), rank=int(QA.shape[1]), erased=erased_score(QA, pA.mu)),
    probe_decoy=dict(test_acc=round(acc(pB, Xte_d, cte), 4), rank=int(QB.shape[1]), erased=erased_score(QB, pB.mu)),
    share_in_block={n: {k: round(float((Q**2).sum(1)[a:b].sum() / (Q**2).sum()), 4) for k, (a, b) in W_LAYOUT.items()} for n, Q in (("probe_prev", QA), ("probe_decoy", QB))},
    random=[erased_score(random_basis(W.D, int(QA.shape[1]), s), torch.zeros(W.D)) for s in range(5)],
)
os.makedirs(os.path.join(HERE, "../data"), exist_ok=True)
json.dump(out, open(os.path.join(HERE, "../data/wired_erasure.json"), "w"), indent=1)
if __name__ == "__main__":
    print(json.dumps(out, indent=1))
