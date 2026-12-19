# A weight-stationary systolic array, cycle by cycle (the page's code block; full version: src/sim/systolic.py)
import numpy as np
X = np.arange(1, 21).reshape(5, 4) % 7      # 5 rows of input, each of length 4
W = np.arange(1, 17).reshape(4, 4) % 5      # a 4 x 4 weight tile, one weight per cell
M, K = X.shape; N = W.shape[1]
inp = np.full((K, N), np.nan); psum = np.zeros((K, N)); row = np.full((K, N), -1)
Y = np.zeros((M, N)); reads = K * N        # loading the tile reads each weight once
cycles = K                                  # ...one row of weights per cycle
for t in range(M + K + N - 2):              # the wave: fill, full flow, drain
    new_inp = np.roll(inp, 1, axis=1); new_row = np.roll(row, 1, axis=1)
    for k in range(K):                      # array row k takes element k of each X row, k cycles late
        m = t - k
        new_inp[k, 0] = X[m, k] if 0 <= m < M else np.nan; new_row[k, 0] = m if 0 <= m < M else -1
        reads += 0 <= m < M
    above = np.vstack([np.zeros((1, N)), psum[:-1]])     # partial sums move down one cell
    psum = np.where(new_row >= 0, above + np.nan_to_num(new_inp) * W, 0)
    for n in range(N):                      # finished dot products leave the bottom row
        if new_row[K - 1, n] >= 0: Y[new_row[K - 1, n], n] = psum[K - 1, n]
    inp, row = new_inp, new_row; cycles += 1
print(np.array_equal(Y, X @ W), cycles, reads)   # True 15 36
