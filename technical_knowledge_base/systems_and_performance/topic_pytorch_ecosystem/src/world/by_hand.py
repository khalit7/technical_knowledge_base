"""The by-hand example of the course, exactly: every number a reader can work out on paper. Fractions and logarithms only, no NumPy, no PyTorch.
check_world.py works everything out again with NumPy and with PyTorch."""
from fractions import Fraction as Fr
from math import exp, log

TEXT = 'seehesees'                                  # "see he sees", written without the spaces: 9 characters, 8 pairs
CHARS = ['e', 'h', 's']                             # number 0, 1, 2
IDS = [CHARS.index(c) for c in TEXT]
X = [IDS[0:4], IDS[4:8]]                            # (2, 4): 2 windows of 4 characters
Y = [IDS[1:5], IDS[5:9]]                            # the characters that come next
EXPS = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]            # exp(score): whole numbers, so that softmax gives plain fractions
SCORES = [[log(v) for v in row] for row in EXPS]    # row: the character now; column: the next one
STEP = 4                                            # step size
GRID = [[10, 20, 30], [40, 50, 60]]                 # the (2, 3) tensor for bytes and strides, float32


def facts():
    pairs = [(a, b) for xs, ys in zip(X, Y) for a, b in zip(xs, ys)]
    P = [[Fr(v, sum(row)) for v in row] for row in EXPS]
    counts = [[pairs.count((i, j)) for j in range(3)] for i in range(3)]
    losses = [-log(P[a][b]) for a, b in pairs]
    slopes = [[(sum(counts[i]) * P[i][j] - counts[i][j]) / 8 for j in range(3)] for i in range(3)]      # mean over the 8 positions
    new = [[SCORES[i][j] - STEP * float(slopes[i][j]) for j in range(3)] for i in range(3)]
    newP = [[exp(v) / sum(map(exp, row)) for v in row] for row in new]
    after = [-log(newP[a][b]) for a, b in pairs]
    r = lambda m, d=4: [[round(v, d) for v in row] for row in m]
    s = lambda m: [[str(v) for v in row] for row in m]
    half = []                                                      # two ranks: each takes the mean over its own window
    for xs, ys in zip(X, Y):
        own = list(zip(xs, ys))
        half.append([[(xs.count(i) * P[i][j] - own.count((i, j))) / 4 for j in range(3)] for i in range(3)])
    out = {
        'text': TEXT, 'characters': dict(zip(CHARS, range(3))), 'ids': IDS, 'x': X, 'y': Y,
        'x as text': [TEXT[0:4], TEXT[4:8]], 'y as text': [TEXT[1:5], TEXT[5:9]],
        'shapes': {'x': [2, 4], 'y': [2, 4], 'table': [3, 3], 'scores': [2, 4, 3], 'losses': [2, 4]},
        'exp of the table': EXPS, 'table': r(SCORES), 'probabilities': s(P), 'pairs counted': counts,
        'probability given to the right character': [str(P[a][b]) for a, b in pairs],
        'losses': [round(v, 4) for v in losses], 'loss (mean of 8)': round(sum(losses) / 8, 4), 'loss of knowing nothing, ln 3': round(log(3), 4),
        'slopes': s(slopes), 'slopes, decimal': [[float(v) for v in row] for row in slopes], 'slopes after backward twice': [[float(2 * v) for v in row] for row in slopes],
        'step size': STEP, 'new table': r(new), 'new probabilities': r(newP), 'new losses': [round(v, 4) for v in after], 'new loss': round(sum(after) / 8, 4),
        'slopes of rank 0, first window': s(half[0]), 'slopes of rank 1, second window': s(half[1]),
        'one position alone, e then h': {'note': "x 'e', y 'h'; the loss of this one position, not the mean", 'score': round(log(6), 4), 'exp': 6, 'exp of the other two': 4, 'share': 0.6, 'loss': round(-log(0.6), 4),
                                         'slope of the share': round(-1 / 0.6, 4), 'slope of the exp': round(-1 / 0.6 * 4 / 100, 4), 'slope of the score': round(-1 / 0.6 * 4 / 100 * 6, 4)},
        'grid': {'values': GRID, 'dtype': 'float32', 'shape': [2, 3], 'bytes': 24, 'strides, elements': [3, 1], 'strides, bytes': [12, 4], 'transposed shape': [3, 2], 'transposed strides, elements': [1, 3],
                 'element [1, 2]': {'value': 60, 'place': 1 * 3 + 2, 'byte': (1 * 3 + 2) * 4}, 'transposed, read row by row': [GRID[j][i] for i in range(3) for j in range(2)],
                 'bytes of 10.0 (little-endian)': '00 00 20 41'},
        'broadcast': {'a': '(8,), 1 to 8', 'b': '(8, 1), the same numbers', 'a - b': [8, 8], 'mean of squares, wrong': '21/2', 'mean of squares, right': 0}}
    return out


if __name__ == '__main__':
    for k, v in facts().items():
        print(k + ':', v)
