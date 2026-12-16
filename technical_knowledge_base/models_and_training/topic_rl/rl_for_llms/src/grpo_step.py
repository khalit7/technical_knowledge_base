# GRPO's advantages and one gradient step on the first token, for the course world's group of 4 routes (lesson 8, section 4).
# Run from src/: python3 grpo_step.py > grpo_step.out   (numpy only). The page shows the lines between the two markers and this output.
import numpy as np
# --- shown on the page ---
tokens = ['U', 'D', 'L', 'R', 'END']
p = np.array([0.1, 0.3, 0.1, 0.3, 0.2])   # toy first-token probabilities
first = [3, 1, 3, 2]                       # first tokens: R, D, R, L
r = np.array([0., 0., 1., 0.])             # the checker's rewards
A = (r - r.mean()) / (r.std() + 1e-8)      # GRPO advantages
# average over the group: A_i times the log-prob gradient of i's first token
grad = sum(A[i] * (np.eye(5)[first[i]] - p) for i in range(4)) / 4
logits = np.log(p) + 1.0 * grad            # one ascent step, size 1
p_new = np.exp(logits) / np.exp(logits).sum()
show = lambda v: '  '.join(f'{round(x, 3) + 0.0:6.3f}' for x in v)   # + 0.0 turns -0.0 into 0.0
print('advantages            ', show(A))
print('gradient (U D L R END)', show(grad))
print('first token before    ', show(p))
print('first token after     ', show(p_new))
# --- end ---
