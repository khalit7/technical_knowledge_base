# The code printed in section 3. Its real output is out/blocks.json.
# --- 1
import numpy as np
from grown import E, W1, W2, places

# 1,000 places in the stories; 32-bit numbers, as in training
last_four, _ = places('held', 1000)
inputs = E[last_four].reshape(1000, 128).astype(np.float32)
hidden = np.maximum(inputs @ W1.T.astype(np.float32), 0)
scores = hidden @ W2.T.astype(np.float32)
print(scores.shape)
print(np.linalg.matrix_rank(scores), np.linalg.matrix_rank(scores, tol=0))
