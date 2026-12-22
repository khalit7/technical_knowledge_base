import numpy as np

x = np.array([2., 1.])                               # heard: 2 cats, 1 dog
W = np.array([[1., 0.], [0., 1.], [1., -2.]])        # one row per word: cat, dog, sat
y = np.array([0., 0., 1.])                           # the word that came: sat

def predict(W):
    z = W @ x                                        # section 1: the scores
    return np.exp(z) / np.exp(z).sum()               # section 2: softmax

q = predict(W)
print("guess ", q.round(3), " loss", (-np.log(q[2])).round(3))      # section 3
slopes = np.outer(q - y, x)                          # section 4: one slope per weight
W = W - 0.1 * slopes                                 # section 5: the update
q = predict(W)
print("after ", q.round(3), " loss", (-np.log(q[2])).round(3))
print(W.round(3))
