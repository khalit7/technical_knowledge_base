# The code printed on the page (section "Autograd" and "Build it"). Its real output is out/build_it.txt; check_numbers.py compares both with the page.
# --- 1
import math

class Value:
    def __init__(self, number, inputs=(), local=()):
        self.number = number          # what the forward pass computed
        self.inputs = inputs          # the Values that went into this box
        self.local = local            # one local slope per input
        self.slope = 0.0              # slope of the loss for this number

    def __add__(self, other):
        return Value(self.number + other.number, (self, other), (1.0, 1.0))

    def __mul__(self, other):
        return Value(self.number * other.number, (self, other), (other.number, self.number))

    def relu(self):
        on = self.number > 0
        return Value(self.number if on else 0.0, (self,), (1.0 if on else 0.0,))

    def exp(self):
        e = math.exp(self.number)
        return Value(e, (self,), (e,))

    def ln(self):
        return Value(math.log(self.number), (self,), (1 / self.number,))

    def backward(self):
        order, seen = [], set()
        def visit(v):                 # list a box only after its inputs
            if v not in seen:
                seen.add(v)
                for u in v.inputs:
                    visit(u)
                order.append(v)
        visit(self)
        self.slope = 1.0              # the loss moves one for one with itself
        for v in reversed(order):     # from the loss back to the weights
            for u, s in zip(v.inputs, v.local):
                u.slope += v.slope * s
        return order
# --- 2
def table(rows):
    return [[Value(w) for w in row] for row in rows]

def times(W, xs):                     # one sum of products per row
    out = []
    for row in W:
        total = row[0] * xs[0]
        for w, x in zip(row[1:], xs[1:]):
            total = total + w * x
        out.append(total)
    return out

def loss(W1, W2, xs, came):           # ln(total) - the score of the word that came
    h = [v.relu() for v in times(W1, xs)]
    z = times(W2, h)
    total = z[0].exp()
    for s in z[1:]:
        total = total + s.exp()
    return total.ln() + z[came] * Value(-1.0)

W1 = table([[0.5, 0.], [0., 1.], [1., -3.]])
W2 = table([[2., 0., 1.], [0., 1., 0.], [-1., 1., 0.]])
L = loss(W1, W2, [Value(2.), Value(1.)], came=2)
order = L.backward()

print("loss", round(L.number, 3), "from", len(order), "numbers in the graph")
for W in (W1, W2):
    print([[round(w.slope, 3) for w in row] for row in W])
# --- 3
import torch
import torch.nn.functional as F

t1 = torch.tensor([[w.number for w in row] for row in W1], dtype=torch.float64, requires_grad=True)
t2 = torch.tensor([[w.number for w in row] for row in W2], dtype=torch.float64, requires_grad=True)
z = t2 @ torch.relu(t1 @ torch.tensor([2., 1.], dtype=torch.float64))
F.cross_entropy(z, torch.tensor(2)).backward()
apart = [abs(w.slope - g) for W, t in ((W1, t1), (W2, t2))
         for row, gs in zip(W, t.grad.tolist()) for w, g in zip(row, gs)]
print(len(apart), "slopes, largest difference", f"{max(apart):.0e}")
# --- 4
import numpy as np

def forward(tables, x):
    inputs, on = [], []               # what the backward pass will need
    for k, W in enumerate(tables):
        inputs.append(x)
        x = W @ x
        if k < len(tables) - 1:       # relu after every table but the last
            on.append(x > 0)
            x = x * on[k]
    return x, inputs, on              # the scores, and what was kept

def softmax(z):
    e = np.exp(z)
    return e / e.sum()

def backward(tables, inputs, on, slope):
    grads = [None] * len(tables)
    for k in reversed(range(len(tables))):
        grads[k] = np.outer(slope, inputs[k])      # slope arriving x number that went in
        slope = tables[k].T @ slope                # down the columns, to the table's inputs
        if k > 0:
            slope = slope * on[k - 1]              # an off unit passes nothing
    return grads, slope               # one table of slopes per table; the slopes of x
# --- 5
tables = [t1.detach().numpy(), t2.detach().numpy()]
x, y = np.array([2., 1.]), np.array([0., 0., 1.])

z, inputs, on = forward(tables, x)
grads, x_slopes = backward(tables, inputs, on, softmax(z) - y)
print(grads[0].round(3))
print("slopes of x", x_slopes.round(3))
# --- 6
rng = np.random.default_rng(0)
for depth in (2, 5, 20):
    deep = [rng.normal(size=(32, 32)) / 4 for _ in range(depth)]     # random tables
    x0, came = rng.normal(size=32), 3
    z, inputs, on = forward(deep, x0)
    mine, _ = backward(deep, inputs, on, softmax(z) - np.eye(32)[came])     # y: 1 for the word that came, 0 elsewhere

    ts = [torch.tensor(W, requires_grad=True) for W in deep]
    h = torch.tensor(x0)
    for t in ts[:-1]:
        h = torch.relu(t @ h)
    F.cross_entropy(ts[-1] @ h, torch.tensor(came)).backward()
    worst = max(np.abs(g - t.grad.numpy()).max() / t.grad.abs().max().item() for g, t in zip(mine, ts))
    print(f"{depth:2} tables: largest relative difference {worst:.0e}")
# --- 7
import grown                          # the trained tables E, W1, W2 and one text

def all_slopes(heard, came):
    x = grown.E[heard].reshape(-1)                 # four words' vectors, side by side
    z, inputs, on = forward([grown.W1, grown.W2], x)
    (g1, g2), gx = backward([grown.W1, grown.W2], inputs, on, softmax(z) - np.eye(2000)[came])     # q - y
    gE = np.zeros_like(grown.E)
    for word, part in zip(heard, gx.reshape(4, 32)):
        gE[word] += part                           # each vector gets its own 32 slopes
    return gE, g1, g2

mine = all_slopes(grown.HEARD, grown.CAME)
theirs = grown.pytorch_slopes(grown.HEARD, grown.CAME)
for name, a, b in zip(["E ", "W1", "W2"], mine, theirs):
    print(name, f"{a.size:7,} slopes, {np.count_nonzero(a):7,} not zero, largest difference {np.abs(a - b).max():.0e}")
print(f"{sum(a.size for a in mine):,} slopes in all")
# --- 8
for name, T, g, places in zip(["E ", "W1", "W2"], [grown.E, grown.W1, grown.W2], mine, grown.few_places()):
    for p in places:
        old = T[p]
        T[p] = old + 1e-5;  up = grown.loss()
        T[p] = old - 1e-5;  down = grown.loss()
        T[p] = old
        nudged = (up - down) / 2e-5
        print(name, f"{str(p):10} nudged {nudged:9.6f}  backward {g[p]:9.6f}", end="  ")
        print(f"relative difference {abs(nudged - g[p]) / abs(g[p]):.0e}")
# --- 9
def tanh(self):
    a, b = math.exp(self.number), math.exp(-self.number)
    t = (a - b) / (a + b)
    return Value(t, (self,), (1 - t * t,))

Value.relu = tanh                     # loss() now uses tanh wherever it says relu
W1 = table([[0.5, 0.], [0., 1.], [1., -3.]])
W2 = table([[2., 0., 1.], [0., 1., 0.], [-1., 1., 0.]])
loss(W1, W2, [Value(2.), Value(1.)], came=2).backward()

t1.grad = t2.grad = None
F.cross_entropy(t2 @ torch.tanh(t1 @ torch.tensor([2., 1.], dtype=torch.float64)), torch.tensor(2)).backward()
print([[round(w.slope, 3) for w in row] for row in W1])
print(t1.grad.numpy().round(3))
