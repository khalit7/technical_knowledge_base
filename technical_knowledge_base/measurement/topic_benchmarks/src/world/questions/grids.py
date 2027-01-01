"""Three small grid puzzles in the manner of ARC, our own. 0 = empty, 1 to 6 = colours. python3 grids.py prints them."""
import json


def fall(g):       # every coloured cell drops to the bottom of its column; the order in the column stays
    h, w = len(g), len(g[0]); cols = [[g[i][j] for i in range(h) if g[i][j]] for j in range(w)]
    return [[([0] * (h - len(c)) + c)[i] for c in cols] for i in range(h)]


def count(g):      # only the colour that has the most cells stays
    f = [v for r in g for v in r if v]; top = max(set(f), key=f.count)
    return [[v if v == top else 0 for v in r] for r in g]


def frame(g):      # the grid is turned by a quarter to the right, and the corner cells take the colour of the centre
    t = [list(r) for r in zip(*g[::-1])]; n = len(t); c = t[n // 2][n // 2]
    for i in (0, n - 1):
        for j in (0, n - 1): t[i][j] = c
    return t


PUZZLES = [
 dict(id='fall', rule='Every coloured cell falls to the bottom of its column.', f=fall,
      wrong='Move the whole picture down until it touches the bottom: fits example 1 only.', alt=lambda g: [[0] * len(g[0])] * (k := next(i for i, r in enumerate(g[::-1]) if any(r))) + g[:len(g) - k],
      inputs=[[[0, 2, 0], [0, 2, 1], [0, 0, 0]], [[3, 0, 0], [0, 0, 4], [0, 1, 0]], [[1, 0, 2], [0, 0, 0], [3, 0, 0]]], test=[[4, 0, 1], [0, 2, 0], [3, 0, 0]]),
 dict(id='most', rule='Only the colour with the most cells stays.', f=count,
      wrong='Keep the colour of the middle cell: fits example 1 only.', alt=lambda g: [[v if v == g[1][1] else 0 for v in r] for r in g],
      inputs=[[[1, 0, 2], [0, 1, 0], [2, 0, 1]], [[3, 3, 0], [0, 4, 0], [3, 0, 4]], [[0, 5, 5], [1, 0, 1], [5, 0, 5]]], test=[[2, 0, 6], [6, 2, 0], [6, 0, 6]]),
 dict(id='turn', rule='Turn the picture a quarter to the right, then give the four corners the colour of the centre.', f=frame,
      wrong='Only give the corners the colour of the centre: fits example 1 only, where turning changes nothing.', alt=lambda g: [[g[1][1] if i != 1 and j != 1 else v for j, v in enumerate(r)] for i, r in enumerate(g)],
      inputs=[[[0, 2, 0], [2, 1, 2], [0, 2, 0]], [[0, 3, 0], [0, 4, 0], [0, 0, 0]], [[5, 0, 0], [6, 2, 0], [0, 0, 1]]], test=[[0, 1, 0], [0, 3, 2], [4, 0, 0]]),
]


def data(): return [dict(id=p['id'], rule=p['rule'], wrong_rule=p['wrong'], pairs=[[g, p['f'](g)] for g in p['inputs']], test=[p['test'], p['f'](p['test'])]) for p in PUZZLES]


if __name__ == '__main__': print(json.dumps(data()))
