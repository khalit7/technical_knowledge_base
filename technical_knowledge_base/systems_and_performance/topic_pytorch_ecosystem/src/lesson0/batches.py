import numpy as np

text = open("alice.txt").read()                 # the page, 1,329 characters
chars = sorted(set(text))                       # the 43 different ones
ids = np.array([chars.index(c) for c in text])  # the text as numbers, 0 to 42
rng = np.random.default_rng(0)                  # the same places on every run


def batch():
    start = rng.integers(0, len(ids) - 64, size=8)         # 8 places
    x = np.concatenate([ids[s:s + 64] for s in start])     # 8 x 64 = 512
    y = np.concatenate([ids[s + 1:s + 65] for s in start]) # the next ones
    return x, y


def small_random():                             # for section 7
    return np.random.default_rng(1).normal(0, 0.1, (43, 43)).astype("float32")
