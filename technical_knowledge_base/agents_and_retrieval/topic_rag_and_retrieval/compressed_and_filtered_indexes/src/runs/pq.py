"""Product quantisation as printed on the page (blocks between BEGIN and END). Used by codes.py, so the page's code is the code that was measured."""
# BEGIN learn
import numpy as np

def nearest(P, C):  # for each row of P: its nearest codeword
    return (P @ C.T - (C ** 2).sum(1) / 2).argmax(1)

# once, on a sample of stored vectors
def learn(X, m, rounds=25, seed=0):
    rng = np.random.default_rng(seed); books = []
    # one codebook for each piece
    for P in np.split(X, m, axis=1):
        C = P[rng.choice(len(P), 256, replace=False)].copy()
        for _ in range(rounds):  # k-means, as in lesson 5
            home = nearest(P, C)
            for c in range(256):
                mine = P[home == c]
                if len(mine): C[c] = mine.mean(0)
        books.append(C)
    return np.stack(books)  # m codebooks of 256 codewords
# END learn
# BEGIN search
def encode(X, books):  # once for each stored vector
    P = np.split(X, len(books), axis=1)
    code = [nearest(p, C) for p, C in zip(P, books)]
    return np.stack(code, 1).astype(np.uint8)

def search(codes, X, books, q, k, shortlist):
    m = len(books)
    pieces = np.split(q, m)
    # the lookup table, m x 256
    table = np.stack([C @ p for C, p in zip(books, pieces)])
    # m look-ups for each row
    score = table[np.arange(m), codes].sum(1)
    short = np.argpartition(-score, shortlist)[:shortlist]
    exact = X[short] @ q  # the full vectors, short list only
    return short[(-exact).argsort()[:k]]
# END search
