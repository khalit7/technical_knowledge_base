# The code printed in sections 2 and 3. Its real output is out/blocks.json.
# --- 1
import numpy as np

W = np.array([[1., 0.], [0., 1.], [1., -2.]])
U, s, Vt = np.linalg.svd(W, full_matrices=False)
print(U.shape, s.round(3), Vt.shape)
print(Vt.round(3))                       # the rows are v1 and v2
print(abs(U @ np.diag(s) @ Vt - W).max() < 1e-12)
# --- 2
k = 1
W_k = (U[:, :k] * s[:k]) @ Vt[:k]        # the first k tables, added up
print(W_k.round(3))
print(np.linalg.svd(W - W_k, compute_uv=False).round(3))
