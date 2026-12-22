# The code printed in sections 1 and 5. Its real output is out/blocks.json.
# --- 1
import numpy as np

habit = np.array([[1/4, 1/4, 1/2],      # after cat: cat, dog, sat
                  [1/2, 1/4, 1/4],      # after dog
                  [1/2, 1/4, 1/4]])     # after sat
P = habit.T                             # one column per last word
q = np.array([1., 0., 0.])              # "cat" was just said
for words_later in range(21):
    if words_later in (0, 1, 2, 3, 4, 20):
        print(f"{words_later:2}", q.round(4))
    q = P @ q
# --- 2
def power(A, steps=50):
    v = np.random.default_rng(0).normal(size=len(A))  # a random start
    for _ in range(steps):
        v = A @ v
        v = v / np.sqrt(v @ v)                    # back to length 1
    return v @ A @ v, v                           # λ, direction

value, v = power(P)
print(value.round(6), (v / v.sum()).round(6))     # scaled to add up to 1

G = np.array([[3., 0.], [4., 5.]])                # a guest
# the second number is explained below
print(power(G)[0].round(3), np.sqrt(power(G.T @ G)[0]).round(3))
