"""toy.py: the lesson's toy, by hand and in PyTorch -> out/toy.json. Lesson 0's three words and rows (width 2), heads of width 1.
Head 1: query table (2, 0), key table (1, -1), value table (1, 0). Head 2: all three tables (0, 1). Output table: head 1's number first,
head 2's second (the identity). Also lesson 0's plain average (no tables) and the flipped query table (-2, 0) of the check."""
import json, os, torch
H = os.path.dirname(os.path.abspath(__file__))
X = torch.tensor([[0., 2.], [2., 0.], [1., 0.]])                       # dog, bone, the: lesson 0's rows
r = lambda t, n=4: [round(float(v), n) for v in t.flatten()]
def head(wq, wk, wv, X=X):
    q, k, v = X @ torch.tensor(wq), X @ torch.tensor(wk), X @ torch.tensor(wv)   # one number per word each
    s = q[:, None] * k[None, :]                                                  # score[i, j] = query of i times key of j (width 1: a product)
    M = torch.triu(torch.full((3, 3), float("-inf")), 1)                        # the causal mask: later words get minus infinity
    w = (s + M).softmax(-1)
    return dict(q=r(q), k=r(k), v=r(v), scores=[r(row, 3) for row in s], weights=[r(row, 4) for row in w], out=r(w @ v, 4)), w @ v
out = {}
out["plain"] = dict(weights=r((X @ X[-1]).softmax(0), 3), out=r((X @ X[-1]).softmax(0) @ X, 3))
out["head1"], o1 = head([2., 0.], [1., -1.], [1., 0.])
out["head2"], o2 = head([0., 1.], [0., 1.], [0., 1.])
out["flipped"], _ = head([-2., 0.], [1., -1.], [1., 0.])
joined = torch.stack([o1, o2], -1); Wo = torch.eye(2); added = joined @ Wo.T
out["joined_last"] = r(joined[-1]); out["after_add_last"] = r(X[-1] + added[-1])
out["final_scores_last"] = r((X[-1] + added[-1]) @ X.T, 3)
# the same as one call of PyTorch's fused function, both heads at once: (batch 1, heads 2, 3 words, width 1)
import torch.nn.functional as F
Q = torch.stack([X @ torch.tensor([2., 0.]), X @ torch.tensor([0., 1.])])[None, :, :, None]
K = torch.stack([X @ torch.tensor([1., -1.]), X @ torch.tensor([0., 1.])])[None, :, :, None]
V = torch.stack([X @ torch.tensor([1., 0.]), X @ torch.tensor([0., 1.])])[None, :, :, None]
f = F.scaled_dot_product_attention(Q, K, V, is_causal=True)                   # divides by sqrt(1) = 1
out["fused_matches"] = float((f[0, :, :, 0].T - joined).abs().max())
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out, indent=0))
