# The code printed in the section "Build it". Its real output is out/blocks.json (python -B build_it.py writes it); check_numbers.py compares both with the page.
import os, sys; os.environ["CUDA_VISIBLE_DEVICES"] = ""; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/world"))
# --- 1
import torch
from torch.nn import functional as F

def info_nce(A, B, T):                    # row i of A and row i of B are partners
    table = A @ B.T / T                   # every similarity, divided by the temperature
    right = torch.arange(len(A))          # the partner of row 0 is column 0, and so on
    return F.cross_entropy(table, right)  # softmax along each row, then -ln of the partner

A = torch.tensor([[1, 0], [0, 1], [-.8, .6], [.6, -.8]])
B = torch.tensor([[.8, .6], [.6, .8], [-.6, .8], [0, -1]])
print("row 1:", F.softmax((A @ B.T)[0], dim=0).numpy().round(3))
for T in (1, .5, .1):
    print(f"T = {T}: first message {info_nce(A[:1], B, T):.3f}, whole batch {info_nce(A, B, T):.3f}")
# --- 2
from torch import nn
from words import make_pairs, encode, vocabulary          # the course's message generator

class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.words = nn.Embedding(len(vocabulary()), 32, padding_idx=0)     # 32 numbers per word
        self.net = nn.Sequential(nn.Linear(32, 64), nn.ReLU(), nn.Linear(64, 16))
    def forward(self, text):
        mean = self.words(text).sum(1) / (text > 0).sum(1, keepdim=True)    # average over the words
        return F.normalize(self.net(mean), dim=1)                           # 16 numbers, length 1

neighbours = [(0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2)]               # which wordings meet in a pair
pairs = make_pairs(2000, seed=0, wordings=neighbours)
a, b = (torch.tensor(encode([p[side] for p in pairs])) for side in "ab")

def train(loss_of, start=0):
    torch.manual_seed(start)
    encoder = Encoder()
    optimiser = torch.optim.Adam(encoder.parameters(), lr=0.003)
    for step in range(400):
        i = torch.randint(0, len(a), (64,))                                 # 64 pairs at random
        loss = loss_of(encoder(a[i]), encoder(b[i]))
        optimiser.zero_grad()
        loss.backward()
        optimiser.step()
    return encoder

both = lambda A, B: (info_nce(A, B, .1) + info_nce(B, A, .1)) / 2           # along the rows and down the columns
pull = lambda A, B: -(A * B).sum(1).mean()                                  # only the partners
three = torch.tensor(encode(["i paid twice", "there are two charges on my card", "i cannot log in"]))
for name, loss_of in (("pull only", pull), ("pull and push", both)):
    paid, charges, login = train(loss_of)(three)
    print(f"{name:14} partner {paid @ charges:.3f}   stranger {paid @ login:.3f}")
# --- 3
from sklearn.linear_model import LogisticRegression

encoder = train(both)
labelled, new = make_pairs(30, seed=1), make_pairs(1000, seed=2)            # 30 messages with labels, 1,000 to judge on
numbers = lambda some: encoder(torch.tensor(encode([p["a"] for p in some]))).detach().numpy()
problem = lambda some: [p["problem"] for p in some]
probe = LogisticRegression(alpha=0.01, max_iter=5000).fit(numbers(labelled), problem(labelled))
print("right:", probe.score(numbers(new), problem(new)), "with", len(set(problem(labelled))), "of 8 problems among the 30 labels")
# --- end
if __name__ == '__main__':
    import contextlib, io, json, os, sys
    H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../src/world')); src = open(__file__).read().split('\n# --- end')[0]; G = {}; out = {}
    for part in src.split('\n# --- ')[1:]:
        n, code = part.split('\n', 1); f = io.StringIO()
        with contextlib.redirect_stdout(f): exec(code, G)
        out['b' + n] = dict(code=code.rstrip('\n'), out=f.getvalue().rstrip('\n'))
    json.dump(out, open(os.path.join(H, 'out/blocks.json'), 'w'), indent=1, ensure_ascii=False)
    for v in out.values(): print(v['out'])
