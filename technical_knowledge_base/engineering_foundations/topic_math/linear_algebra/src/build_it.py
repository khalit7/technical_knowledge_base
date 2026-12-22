# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import torch

def my_svd(A):
    values, V = np.linalg.eigh(A.T @ A)          # smallest first
    s, V = np.sqrt(values[::-1]), V[:, ::-1]     # largest first
    return A @ V / s, s, V.T                     # u = A v / s, column by column

U, s, Vt = my_svd(W)
theirs = torch.linalg.svd(torch.tensor(W), full_matrices=False)
print(s.round(6), theirs.S.numpy().round(6))
print(abs((U * s) @ Vt - W).max() < 1e-12)
print(abs(np.sum(U * theirs.U.numpy(), axis=0)).round(6))    # same directions, up to the sign
# --- 2
from grown import E, W1, W2, held_out, loss

heard, came = held_out()                         # 49,699 places in unseen stories
x = E[heard].reshape(-1, 128)
h = np.maximum(x @ W1.T, 0)                      # what the last table receives
U, s, Vt = np.linalg.svd(W2, full_matrices=False)
share = np.cumsum(s**2) / np.sum(s**2)
print(W2.shape, "s from", s[0].round(1), "to", s[-1].round(1))
for k in (128, 120, 112, 96, 64, 32, 8):
    left, right = U[:, :k] * s[:k], Vt[:k]       # the thin pair
    print(f"{k:3}  {left.size + right.size:7,} numbers"
          f"  {share[k-1]:6.1%} of the squares"
          f"  loss {loss(h @ right.T @ left.T, came):.3f}")
# --- 3
X = np.array([[5000, 5000], [5000, 5001], [5001, 5000]], dtype=np.float32)
y = np.array([5500, 5500.5, 5500.6], dtype=np.float32)       # 0.6 per cat, 0.5 per dog
print(X.T @ X)                                   # all four entries equal
try:
    print(np.linalg.solve(X.T @ X, X.T @ y))
except np.linalg.LinAlgError as e:
    print(e)
print(np.linalg.lstsq(X, y)[0])                  # works on X itself
