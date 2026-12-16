# Silver's student Markov reward process (Lecture 2), gamma = 1: solve V = R + P V exactly.
# Used by the Advanced tab (Class 2 about 1.5, Class 3 about 4.3, Class 1 about -13).
import numpy as np

S = ['Class 1', 'Class 2', 'Class 3', 'Pass', 'Pub', 'Facebook']   # Sleep is terminal, value 0
R = np.array([-2, -2, -2, 10, 1, -1.0])
P = np.zeros((6, 6))
P[0, 1], P[0, 5] = 0.5, 0.5
P[1, 2] = 0.8                      # 0.2 to Sleep
P[2, 3], P[2, 4] = 0.6, 0.4
P[4, 0], P[4, 1], P[4, 2] = 0.2, 0.4, 0.4
P[5, 5], P[5, 0] = 0.9, 0.1        # Pass goes to Sleep with probability 1
V = np.linalg.solve(np.eye(6) - P, R)
for s, v in zip(S, V):
    print(f'{s}: {v:.3f}')
