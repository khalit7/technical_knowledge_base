"""toy.py: every by-hand number of lesson 13 on lesson 0's toy (width 2; rows the (1, 0), dog (0, 2), bone (2, 0); sentence "dog bone the").
The toy block is lesson 0's: attention with the vectors used as they are (scores are dot products, softmax over the token itself and earlier
ones, the weighted average added to the stream), then the feed-forward layer with unit patterns (1, -1), (-1, 1), cut at 0, writing (0.5, 0)
and (0, 0.5), added to the stream. No norms, as in lesson 0. Writes out/toy.json."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
ROWS = {"the": np.array([1., 0.]), "dog": np.array([0., 2.]), "bone": np.array([2., 0.])}
SENT = ["dog", "bone", "the"]
A = np.array([[1., -1.], [-1., 1.]]); Bm = np.array([[0.5, 0.], [0., 0.5]])   # FFN: rows of A are patterns, columns of B are writes
r = lambda v, d=3: [round(float(x), d) for x in np.atleast_1d(v)]
sm = lambda s: np.exp(s - s.max()) / np.exp(s - s.max()).sum()

def attend(X, t, keep=None):
    """attention for token t over tokens 0..t (or only those in keep): weights and the weighted average"""
    idx = [j for j in range(t + 1) if keep is None or j in keep]
    s = np.array([X[t] @ X[j] for j in idx]); w = sm(s)
    return idx, s, w, (w[:, None] * X[idx]).sum(0)

def block(X):
    Y = X.copy(); att = [attend(X, t)[3] for t in range(len(X))]
    Y = X + np.array(att)
    f = np.array([Bm @ np.maximum(0, A @ y) for y in Y])
    return Y + f, np.array(att), f

def logits(v): return {w: float(v @ ROWS[w]) for w in ROWS}

out = {}
X0 = np.array([ROWS[w] for w in SENT])
X1, a1, f1 = block(X0); X2, a2, f2 = block(X1)
for name, X in (("pass1", X1), ("pass2", X2)):
    lg = logits(X[2]); p = sm(np.array(list(lg.values())))
    out[name] = dict(stream={w: r(X[i]) for i, w in enumerate(SENT)}, the_logits={k: round(v, 3) for k, v in lg.items()},
                     the_probs={k: round(float(q), 3) for k, q in zip(lg, p)})
out["pass1"]["the_attn_add"] = r(a1[2]); out["pass1"]["the_ffn_add"] = r(f1[2])
out["pass2"]["the_attn_add"] = r(a2[2]); out["pass2"]["the_ffn_add"] = r(f2[2])
i2, s2, w2, _ = attend(X1, 2); out["pass2"]["the_scores"] = r(s2); out["pass2"]["the_weights"] = r(w2)

# sparse attention: the toy's "the" keeps only its top 2 earlier-or-own tokens by score (here the indexer is the dot product itself)
idx, s, w, avg = attend(X0, 2)
keep = sorted(np.argsort(-s)[:2].tolist()); idx2, s2_, w2_, avg2 = attend(X0, 2, keep)
out["sparse"] = dict(full_scores=r(s), full_weights=r(w), full_avg=r(avg), kept=[SENT[i] for i in idx2], kept_weights=r(w2_), kept_avg=r(avg2))

# hyper-connections: the stream widened to n = 2 copies; 12 layers that write nothing, only the mixing matrix acts
x = np.array([[1., 0.], [1., 0.]])          # two copies of "the"
free = np.array([[1.2, 0.1], [0.1, 1.2]])   # unconstrained: rows sum to 1.3
ds = np.array([[0.9, 0.1], [0.1, 0.9]])     # doubly stochastic: rows and columns sum to 1
mix = lambda M, L: np.linalg.matrix_power(M, L) @ x
out["hc"] = dict(free_row_sum=1.3, after12_free=r(mix(free, 12)[0]), gain12_free=round(1.3 ** 12, 2), after12_ds=r(mix(ds, 12)[0]),
                 ds_after12_matrix=[r(row) for row in np.linalg.matrix_power(ds, 12)])
y = np.array([[3., 0.], [-1., 0.]]); out["hc"]["uneven_in"] = [r(v) for v in y]; out["hc"]["uneven_after12"] = [r(v) for v in np.linalg.matrix_power(ds, 12) @ y]
out["hc"]["after1_free"] = r(mix(free, 1)[0])
# one layer of hyper-connections, x_next = H_res x + H_post^T F(H_pre x), on copies (3, 0) and (-1, 0); F a stand-in layer that writes (0, 1)
Hpre = np.array([0.5, 0.5]); Hpost = np.array([1.0, 0.5]); Fw = np.array([0., 1.])
read = Hpre @ y; nxt = ds @ y + np.outer(Hpost, Fw)
out["hc"]["layer"] = dict(copies=[r(v) for v in y], H_pre=r(Hpre), read=r(read), write=r(Fw), H_post=r(Hpost), mixed=[r(v) for v in ds @ y], after=[r(v) for v in nxt])

# the delta rule: a memory S (2 x 2) written with value v under key k; reading with key k returns S k
k = np.array([1., 0.]); v1, v2 = ROWS["dog"], ROWS["bone"]
S_sum = np.outer(v1, k) + np.outer(v2, k)
S = np.zeros((2, 2)); S = S + np.outer(v1 - S @ k, k); S_d1 = S.copy(); S = S + np.outer(v2 - S @ k, k)
S_half = np.outer(v1, k); S_half = S_half + 0.5 * np.outer(v2 - S_half @ k, k)
S0 = np.outer(v1, k); old = 0.5 * S0; S_both = old + 0.5 * np.outer(v2 - old @ k, k)
out["delta_both"] = dict(alpha=0.5, beta=0.5, faded_read=r(old @ k), correction=r(v2 - old @ k), read=r(S_both @ k))
out["delta"] = dict(key=r(k), first=r(v1), second=r(v2), sum_read=r(S_sum @ k), delta_read_after_first=r(S_d1 @ k), delta_read=r(S @ k),
                    delta_correction=r(v2 - S_d1 @ k), beta_half_read=r(S_half @ k),
                    gated_read=r((0.5 * S_d1) @ k))
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out, indent=1))
