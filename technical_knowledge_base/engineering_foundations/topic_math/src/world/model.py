"""The running world of the Math course: the reference code (NumPy, float64). Spec: README.md.

One model, two sizes. Input vector x, weight matrices Ws = [W] or [W1, W2, ...], scores z, probabilities q:

    h = relu(W1 x),   z = W2 h,   q = softmax(z),   loss = -ln q[true word]

The three-word model is Ws = [W] (no hidden layer). The grown model is Ws = [W1, W2] and an embedding table E
that turns four word numbers into x. forward, backward and update are the same functions for both: nothing here
knows how large the matrices are. No biases anywhere, so every weight is an entry of a matrix.

Shapes: in the text a vector is a column (z = W x). In code a batch X holds one example per ROW, as PyTorch does,
so the same product is written X @ W.T. A single example is a batch of one row.
"""
import numpy as np

# ---------------------------------------------------------------- the model, any size


def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))          # subtracting the largest score changes nothing (lesson 1) and avoids overflow (lesson 18)
    return e / e.sum(axis=-1, keepdims=True)


def log_softmax(z):
    m = z.max(axis=-1, keepdims=True)
    return z - m - np.log(np.exp(z - m).sum(axis=-1, keepdims=True))


def relu(a):
    return np.maximum(a, 0.0)


def one_hot(y, V):
    return np.eye(V)[np.asarray(y)]


def forward(X, Ws):
    """X: (n, d) rows are examples. Returns scores Z (n, V) and what backward needs: the input of every layer, before-relu values."""
    inputs, before = [], []
    H = np.atleast_2d(np.asarray(X, float))
    for k, W in enumerate(Ws):
        inputs.append(H)
        A = H @ W.T
        before.append(A)
        H = relu(A) if k < len(Ws) - 1 else A
    return H, (inputs, before)


def losses(X, Ws, y):
    """One loss per example, in nats: -ln q[true word]."""
    Z, _ = forward(X, Ws)
    return -log_softmax(Z)[np.arange(len(Z)), np.atleast_1d(y)]


def backward(X, Ws, Y):
    """Gradient of the mean loss for every weight matrix, and for X. Y: (n, V), each row the target distribution (one-hot, or p)."""
    Z, (inputs, before) = forward(X, Ws)
    G = (softmax(Z) - np.atleast_2d(Y)) / len(Z)           # q - y: the gradient for the scores, averaged over the examples
    grads = [None] * len(Ws)
    for k in reversed(range(len(Ws))):
        if k < len(Ws) - 1:
            G = G * (before[k] > 0)                        # relu lets the gradient through where its input was positive
        grads[k] = G.T @ inputs[k]                         # for one example: (gradient of the output) times (input) transposed
        G = G @ Ws[k]                                      # on to the layer below
    return grads, G


def update(Ws, grads, step):
    return [W - step * g for W, g in zip(Ws, grads)]


# ---------------------------------------------------------------- the embedding table of the grown model

def embed(E, C):
    """C: (n, 4) word numbers. The four words' vectors side by side: (n, 4 d)."""
    return E[C].reshape(len(C), -1)


def embed_backward(E, C, GX):
    """Each word's vector collects the gradient of every place that used it."""
    g = np.zeros_like(E)
    np.add.at(g, C, GX.reshape(*C.shape, E.shape[1]))
    return g


def grown_loss(P, C, y):
    return losses(embed(P['E'], C), [P['W1'], P['W2']], y)


def grown_grads(P, C, y):
    (g1, g2), GX = backward(embed(P['E'], C), [P['W1'], P['W2']], one_hot(y, P['W2'].shape[0]))
    return {'E': embed_backward(P['E'], C, GX), 'W1': g1, 'W2': g2}


# ---------------------------------------------------------------- measures

def entropy(p):
    p = np.asarray(p, float)
    s = p[p > 0]
    return float(-(s * np.log(s)).sum())


def cross_entropy(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    m = p > 0
    return float(-(p[m] * np.log(q[m])).sum())


def kl(p, q):
    return cross_entropy(p, q) - entropy(p)


# ---------------------------------------------------------------- one random stream, the same in world.js

def rng(seed):
    """mulberry32: returns a function giving numbers in [0, 1). Bit for bit the same as MW.rng in world.js."""
    a = seed & 0xFFFFFFFF

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = imul(a ^ (a >> 15), a | 1)
        t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return (t ^ (t >> 14)) / 4294967296
    return nxt


def draw(p, u):
    """The word whose slice of [0, 1) contains u (inverse of the running total)."""
    t = 0.0
    for i, pi in enumerate(p):
        t += pi
        if u < t:
            return i
    return len(p) - 1


# ---------------------------------------------------------------- the world, by hand

WORDS = ['cat', 'dog', 'sat']
CAT, DOG, SAT = 0, 1, 2

# Stage 1: the three-word model. x counts the words heard so far: (times "cat", times "dog").
x = np.array([2., 1.])                                     # heard "cat dog cat"
W = np.array([[1., 0.], [0., 1.], [1., -2.]])              # rows cat, dog, sat
y = SAT                                                    # the true next word

# Stage 2: the two-layer model: the same x, the same scores (2, 1, 0), one hidden layer of three units.
W1 = np.array([[.5, 0.], [0., 1.], [1., -3.]])
W2 = np.array([[2., 0., 1.], [0., 1., 0.], [-1., 1., 0.]])

# Stage 3: eight examples: four after "cat dog cat", four after "dog".
X8 = np.array([[2., 1.]] * 4 + [[0., 1.]] * 4)
y8 = np.array([CAT, DOG, SAT, SAT, CAT, CAT, DOG, SAT])

# Stage 4: the toddler's habit: the true distribution of the next word depends on the last word only. Rows: last word cat, dog, sat.
# After "cat" it is "sat" half the time; after "dog" or "sat" it is "cat" half the time; everything else is a quarter.
HABIT = np.array([[1/4, 1/4, 1/2], [1/2, 1/4, 1/4], [1/2, 1/4, 1/4]])
CONTEXTS = np.array([[2., 1.], [0., 1.]])                  # "cat dog cat" and "dog", each half the time
P_CONTEXT = np.array([1/2, 1/2])
P_NEXT = HABIT[[CAT, DOG]]                                 # the truth p(next word | context)

# Stage 5: the rival: one weight changed, sat's dog weight -2 -> -1.
W_RIVAL = np.array([[1., 0.], [0., 1.], [1., -1.]])

# Stage 6: the mood: a cause nobody sees. After "cat dog cat" a playful or a sleepy toddler, each half the time.
MOODS = ['playful', 'sleepy']
P_MOOD = np.array([1/2, 1/2])
P_WORD_MOOD = np.array([[3/8, 3/8, 1/4], [1/8, 1/8, 3/4]])  # averages to (1/4, 1/4, 1/2): stage 4's truth
# Four sessions of eight words, one unseen mood each, as counts of (cat, dog, sat): for EM.
SESSIONS = np.array([[1., 1., 6.], [1., 1., 6.], [3., 3., 2.], [3., 3., 2.]])
EM_START = np.array([[.3, .3, .4], [.2, .2, .6]])

# Guest: the small Gaussian. Hidden z ~ N(0, 1), seen x = z + noise of variance 1/4, and x = 1.5 was seen.
SG = {'x': 1.5, 'noise_var': .25, 'guess_mean': .5, 'guess_var': .25}
# Guest: the bowl. loss(a, b) = (1/2)(1 a^2 + 10 b^2), start (10, 1).
BOWL = np.array([1., 10.])
BOWL_START = np.array([10., 1.])
