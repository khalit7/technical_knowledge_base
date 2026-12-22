# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np
import torch

tens = np.array([1., 2., 3., 4.])        # length, in tens of words
minutes = np.array([24., 22., 54., 60.])

X = np.column_stack([tens, np.ones(4)])  # one row per message; the ones carry the base
print("numpy  ", np.linalg.lstsq(X, minutes)[0].round(3))
print("torch  ", torch.linalg.lstsq(torch.tensor(X), torch.tensor(minutes)).solution.numpy().round(3))

w, b = 10., 12.                          # the line by eye
for step in range(1000):
    miss = w * tens + b - minutes        # guess minus real
    w, b = w - 0.05 * 2 * (miss * tens).mean(), b - 0.05 * 2 * miss.mean()
print("descent", np.round([w, b], 3))
# --- 2
torch.set_default_dtype(torch.float64)
clues = torch.tensor([[9., 2.], [7., 1.], [5., 3.], [4., 0.], [2., 2.], [1., 1.], [3., 1.], [8., 1.]])
# one row per message: hours, marks
y = torch.tensor([1., 1., 1., 0., 0., 0., 0., 0.])       # urgent: Nadia, Omar, Lena

def average_loss(w, b):
    q = torch.sigmoid(clues @ w + b)
    return -(y * torch.log(q) + (1 - y) * torch.log(1 - q)).mean()

w, b = torch.tensor([0.5, 1.0]), torch.tensor(-7.0)      # the first guess
print(f"start          loss {average_loss(w, b):.3f}")
for step in range(1, 100_001):
    q = torch.sigmoid(clues @ w + b)
    w, b = w - 0.2 * clues.T @ (q - y) / 8, b - 0.2 * (q - y).mean()
    if step in (1, 100, 10_000, 100_000):
        print(f"{step:7,} steps  loss {average_loss(w, b):.3f}  weights",
              w.numpy().round(3), " base", round(b.item(), 3))
# --- 3
from sklearn.linear_model import LogisticRegression

for alpha in (0, 1):                     # 0: no penalty; 1: the default
    m = LogisticRegression(alpha=alpha, tol=1e-8).fit(clues.numpy(), y.numpy())
    print("alpha", alpha, " weights", m.coef_[0].round(3), " base", m.intercept_[0].round(3))
# --- 4
from inbox import make_inbox, split_by_customer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

box = make_inbox(seed=0)                 # 6,000 messages, six clues each
train, held = split_by_customer(box)
X, urgent = box['X'], box['urgent']
new = (X[:, 3] < 30).astype(float)       # column 3: account age in days
more = np.column_stack([X, new, new * X[:, 1], new * X[:, 2]])   # new; new x hours; new x marks

for name, clues in (("six clues     ", X), ("and three more", more)):
    model = make_pipeline(StandardScaler(), LogisticRegression(alpha=0, max_iter=1000))
    model.fit(clues[train], urgent[train])
    right = model.score(clues[held], urgent[held])
    print(f"{name} right on {right:.3f} of the held-out messages")
print(f"always 'not urgent' is right on {(1 - urgent[held]).mean():.3f}")
