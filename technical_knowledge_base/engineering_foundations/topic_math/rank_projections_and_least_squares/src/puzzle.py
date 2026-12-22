# The code printed in the opening. Its real output is out/blocks.json.
# --- 1
import numpy as np

X = np.array([[2., 1.], [0., 1.], [1., 0.]])     # cats and dogs in "cat dog cat", "dog", "cat"
y = np.array([1.8, 0.4, 0.4])                    # seconds each phrase took
try:
    np.linalg.solve(X, y)
except np.linalg.LinAlgError as error:
    print(error)
