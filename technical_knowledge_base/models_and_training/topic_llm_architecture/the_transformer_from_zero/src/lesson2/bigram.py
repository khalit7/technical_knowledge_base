# bigram.py: a counted word-pair model on the same 50 million training tokens as wren, scored like common.heldout_loss
# (all validation windows of 257 tokens). From the expert check of lesson 2 (2026-12-22), rerun here. -> out/bigram.json
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
tr = np.asarray(C.load_bin("train")); va = np.asarray(C.load_bin("val")); V = C.VOCAB; CTX = 256
print("train", len(tr), "val", len(va))
n = (len(va) - 1) // CTX; print("val windows", n, "targets", n * CTX)
def windows(a, nwin):
    return np.stack([a[i*CTX:i*CTX+CTX+1] for i in range(nwin)]).astype(np.int64)
# training: same windowing as training (each window starts fresh; position 0 predicts from token at pos 0)
ntr = (len(tr) - 1) // CTX
use = min(ntr, 3051 * 64)  # about 50M tokens, as wren
rng = np.random.default_rng(0); idx = rng.permutation(ntr)[:use]
cnt = np.zeros((V, V), np.float64)
for c0 in range(0, use, 20000):
    W = np.stack([tr[i*CTX:i*CTX+CTX+1] for i in idx[c0:c0+20000]]).astype(np.int64)
    np.add.at(cnt, (W[:, :-1].ravel(), W[:, 1:].ravel()), 1)
Wv = windows(va, n); x, y = Wv[:, :-1].ravel(), Wv[:, 1:].ravel()
for k in (0.01, 0.03, 0.1):
    P = (cnt + k) / (cnt.sum(1, keepdims=True) + k * V)
    print("bigram add-k", k, "val loss", round(float(-np.log(P[x, y]).mean()), 4))
json.dump({"add_k": {str(k): round(float(-np.log(((cnt + k) / (cnt.sum(1, keepdims=True) + k * V))[x, y]).mean()), 4) for k in (0.01, 0.03, 0.1)}, "targets": int(len(y))}, open(os.path.join(H, "out/bigram.json"), "w"), indent=1)
