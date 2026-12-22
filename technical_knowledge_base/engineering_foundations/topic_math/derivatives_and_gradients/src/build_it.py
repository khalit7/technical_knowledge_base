# The code printed on the page (section "Build it"). Its real output is out/build_it.txt; check_numbers.py compares both with the page.
# --- 1
import numpy as np

def slopes_by_nudging(loss, table, places, nudge=1e-5):   # 1e-5 is 0.00001
    slopes = []
    for place in places:
        old = table[place]
        table[place] = old + nudge;  up = loss()          # one prediction
        table[place] = old - nudge;  down = loss()        # and another
        table[place] = old                                # put the weight back
        slopes.append((up - down) / (2 * nudge))
    return np.array(slopes)
# --- 2
x = np.array([2., 1.])                                    # heard: 2 cats, 1 dog
W = np.array([[1., 0.], [0., 1.], [1., -2.]])             # rows: cat, dog, sat
y = np.array([0., 0., 1.])                                # the word that came: sat

def predict():
    z = W @ x
    return np.exp(z) / np.exp(z).sum()

formula = np.outer(predict() - y, x)                      # column q - y times row x
all_six = [(i, j) for i in range(3) for j in range(2)]
nudged = slopes_by_nudging(lambda: -np.log(predict()[2]), W, all_six).reshape(3, 2)
print(formula.round(4))
print("largest difference", f"{np.abs(nudged - formula).max():.0e}")
# --- 3
import torch
import torch.nn.functional as F

W_t = torch.tensor(W, requires_grad=True)
F.cross_entropy(W_t @ torch.tensor(x), torch.tensor(2)).backward()
print("largest difference", f"{np.abs(W_t.grad.numpy() - formula).max():.0e}")
# --- 4
import grown                                              # loads the trained tables
from grown import E, W1, W2, HEARD, CAME                  # HEARD: four word numbers, CAME: "moral"

def predict_grown():
    inputs = E[HEARD].reshape(-1)                         # four lists of 32, side by side
    h = np.maximum(W1 @ inputs, 0)                        # 128 units, after relu
    z = W2 @ h                                            # 2,000 scores
    return h, np.exp(z) / np.exp(z).sum()

def grown_loss():
    return -np.log(predict_grown()[1][CAME])

h, q = predict_grown()
print("most likely:", grown.VOCAB[q.argmax()], q.max().round(3), "  loss:", grown_loss().round(1))
# --- 5
theirs = grown.pytorch_slopes()                           # E, W1 and W2 again, from backward()
places = grown.twelve_places()                            # four in each table
for name, table, four, slopes in zip(["E ", "W1", "W2"], [E, W1, W2], places, theirs):
    mine = slopes_by_nudging(grown_loss, table, four)
    for p, a in zip(four, mine):
        print(name, f"{str(p):12} nudged {a:9.6f}   PyTorch {slopes[p]:9.6f}",
              f"  apart {abs(a - slopes[p]):.0e}")
# --- 6
h, q = predict_grown()                                    # one prediction
truth = np.zeros(2000);  truth[CAME] = 1
last = np.outer(q - truth, h)                             # every slope of the last table
print(last.shape, last.size, f"{np.abs(last - theirs[2]).max():.0e}")
