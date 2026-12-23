"""toy.py: every number of lesson 9's toy, on lesson 0's three words: "dog" (0, 2), "bone" (2, 0), "the" (1, 0). CPU, exact.
  1 recurrent state     s_t = a s_{t-1} + x_t with a = 0.5: the state after each word; "bone" and "bone the the" give the same state
  2 linear attention    queries, keys and values are the rows themselves (lesson 0's plain attention); softmax weights (lesson 0)
                        against linear weights (score q . k, divided by their sum), and the same output as a running sum S, z
  3 decay and gate      S_t = a S_{t-1} + v k^T with a = 0.5; then "dog bone" followed by six "the": the share of "bone" at the end
                        with a fixed a = 0.5 against a gate that keeps everything (a = 1) at "the" and halves (a = 0.5) elsewhere
  4 parallel form       the 3 x 3 table of decayed scores, row by row, equal to the running sum
-> out/toy.json"""
import json, os
import torch
H = os.path.dirname(os.path.abspath(__file__))
R = {"dog": [0., 2.], "bone": [2., 0.], "the": [1., 0.]}
words = ["dog", "bone", "the"]; X = torch.tensor([R[w] for w in words])
out = {}
# 1 recurrent state
s = torch.zeros(2); st = []
for x in X: s = 0.5 * s + x; st.append(s.tolist())
out["rnn_states"] = st
out["rnn_scores"] = {w: float(torch.tensor(R[w]) @ s) for w in words}
def run(ws):
    s = torch.zeros(2)
    for w in ws: s = 0.5 * s + torch.tensor(R[w])
    return s.tolist()
out["rnn_same"] = dict(bone=run(["bone"]), bone_the_the=run(["bone", "the", "the"]))
# 2 linear attention
q = X[-1]
sc = X @ q
out["soft_w"] = sc.softmax(0).tolist(); out["soft_out"] = (sc.softmax(0) @ X).tolist()
out["lin_scores"] = sc.tolist(); out["lin_w"] = (sc / sc.sum()).tolist(); out["lin_out"] = ((sc / sc.sum()) @ X).tolist()
S = torch.zeros(2, 2); z = torch.zeros(2); seq = []
for x in X:
    S = S + torch.outer(x, x); z = z + x; seq.append(dict(S=S.tolist(), z=z.tolist()))
out["lin_running"] = seq; out["lin_read"] = dict(Sq=(S @ q).tolist(), zq=float(z @ q), out=((S @ q) / (z @ q)).tolist())
# 3 decay
S = torch.zeros(2, 2); z = torch.zeros(2); seq = []
for x in X:
    S = 0.5 * S + torch.outer(x, x); z = 0.5 * z + x; seq.append(dict(S=S.tolist(), z=z.tolist()))
out["dec_running"] = seq; out["dec_read"] = dict(Sq=(S @ q).tolist(), zq=float(z @ q), out=((S @ q) / (z @ q)).tolist())
out["dec_w"] = [0.25 * float(sc[0]), 0.5 * float(sc[1]), float(sc[2])]
long = ["dog", "bone"] + ["the"] * 6
def share(gate):
    S = torch.zeros(2, 2); z = torch.zeros(2); f = {}                       # f: each earlier word's remaining factor
    for i, w in enumerate(long):
        a = gate(w); x = torch.tensor(R[w])
        S = a * S + torch.outer(x, x); z = a * z + x
        f = {j: a * v for j, v in f.items()}; f[i] = 1.0
    qq = torch.tensor(R[long[-1]]); wts = [f[j] * float(torch.tensor(R[w]) @ qq) for j, w in enumerate(long)]
    tot = sum(wts)
    return dict(factor_bone=f[1], share_bone=wts[1] / tot, out=((S @ qq) / (z @ qq)).tolist(), weights=[w / tot for w in wts])
out["long_words"] = long
out["long_fixed"] = share(lambda w: 0.5)
out["long_gate"] = share(lambda w: 1.0 if w == "the" else 0.5)
# 4 parallel form with decay 0.5
Q = X; K = X; T = 3
A = torch.zeros(T, T)
for i in range(T):
    for j in range(i + 1): A[i, j] = float(Q[i] @ K[j]) * 0.5 ** (i - j)
out["par_scores"] = (Q @ K.T).tolist(); out["par_A"] = A.tolist()
out["par_out"] = ((A @ X) / A.sum(-1, keepdim=True)).tolist()
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1)
for k, v in out.items(): print(k, v)
