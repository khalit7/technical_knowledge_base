"""The numbers small enough for paper, and the real sizes of the small GPT. facts() gives the first, sizes() the second. check_world.py works both out a second way."""
import math
from fractions import Fraction as F

X = [1.5, -2, 3, .5, -4, 5, 2.5, -1, 6, -3.5]                      # the ten numbers of lessons 0 to 3
BIAS = 100
LOSSES = [3, 7, 12, 20]                                             # lesson 4, the race
EIGHT = [2, 5, 11, 4, 1, 9, 8, 17]                                  # lesson 4, halving
EXPS, SLOPE = [3, 8, 4, 5], [2, -1, 3, 1]                           # lessons 12, 13, 20: exp(score) of a row, and the slope that comes back
NORM = [2, 4, 10, 20]                                               # lesson 12, LayerNorm
A = [[3, 3, 0, 3, 1, 3, 2], [2, 1, 1, 1, 1, 1, 1], [1, 1, 0, 1, 0, 2, 0], [2, 3, 0, 3, 1, 1, 3]]      # lesson 8: 4 rows x 7
B = [[4, 3, 4, 0, 3, 1], [0, 1, 2, 3, 2, 0], [4, 1, 2, 0, 4, 3], [4, 3, 4, 2, 4, 3], [1, 4, 4, 1, 3, 2], [2, 2, 3, 1, 4, 0], [0, 3, 4, 0, 3, 0]]      # 7 rows x 6 columns
PIECES, VALUES = [[2, 1], [5, 10], [7, 3]], [[18, 12], [8, 23], [28, 6]]     # lesson 16: exp(score) and the value it is mixed with
WEIGHTS, SCALE, VEC = [-.52, .41, .03, .68, -.79, -.18, .22, -.31], .1, [1, 4, 2, 3, 5, 9, 6, 8]      # lesson 17
CARD0, CARD1 = [2, 7, -1, 8], [9, -4, 6, 12]                        # lesson 23
f = lambda v: float(v) if isinstance(v, F) else v
r4 = lambda v: round(v, 4)


def launch(n=10, block=4):
    blocks = -(-n // block); rows = [[b, t, b * block + t, X[b * block + t] if b * block + t < n else None, X[b * block + t] ** 2 if b * block + t < n else None] for b in range(blocks) for t in range(block)]
    return {'x': X, 'squares': [x * x for x in X], 'x plus bias 100': [x + BIAS for x in X], 'thread blocks': blocks, 'threads': blocks * block, 'without work': blocks * block - n, 'rounded down instead': {'thread blocks': n // block, 'numbers left out': n % block},
            'thread block, thread, number, reads, writes': rows}


def launch2(rows=3, cols=6, br=2, bc=4):
    gr, gc = -(-rows // br), -(-cols // bc)
    where = lambda r, c: {'cell (row, column)': [r, c], 'thread block (row, column)': [r // br, c // bc], 'thread (row, column)': [r % br, c % bc], 'place in memory': r * cols + c}
    return {'rows': rows, 'columns': cols, 'thread block': f'{br} rows x {bc} columns', 'grid (rows, columns)': [gr, gc], 'threads': gr * gc * br * bc, 'without work': gr * gc * br * bc - rows * cols, 'one cell': where(1, 5), 'another': where(2, 3)}


def warp(up=4, down=7):
    """a warp of 8 lanes for paper (a real one has 32); lanes with x > 0 need `up` instructions, the others `down`"""
    first = X[:8]; p = sum(x > 0 for x in first); useful = p * up + (8 - p) * down
    return {'numbers': first, 'lanes that take the first arm': p, 'lanes that take the second arm': 8 - p, 'instructions of the arms': [up, down], 'steps of the mixed warp': up + down, 'lane steps': 8 * (up + down), 'useful': useful, 'share': r4(useful / (8 * (up + down)))}


def race():
    a, b, c, d = LOSSES; t1, t2 = a, b; t3 = t2 + c; t4 = t3 + d
    return {'losses': LOSSES, 'right': sum(LOSSES), 'steps': [['A reads', 0], ['B reads', 0], ['A writes', t1], ['B writes', t2], ['C reads', t2], ['C writes', t3], ['D reads', t3], ['D writes', t4]], 'wrong sum': t4, 'lost': a}


def halving(v=EIGHT):
    rounds = [v]
    while len(rounds[-1]) > 1: r = rounds[-1]; rounds.append([r[i] + r[i + len(r) // 2] for i in range(len(r) // 2)])
    return {'rounds': rounds, 'number of rounds': len(rounds) - 1, 'additions': len(v) - 1, 'sum': rounds[-1][0], 'who adds whom': 'thread t adds the number of thread t + half; half = 4, 2, 1'}


def softmax_row():
    top, s = max(EXPS), sum(EXPS); return {'exp of the scores': EXPS, 'scores': [r4(math.log(e)) for e in EXPS], 'sum': s, 'shares': [e / s for e in EXPS], 'largest subtracted first': {'exp': [e / top for e in EXPS], 'sum': s / top}}


def slope_row():
    p = [F(e, sum(EXPS)) for e in EXPS]; s = sum(a * b for a, b in zip(p, SLOPE)); return {'slope that comes back': SLOPE, 'sum of slope x share': f(s), 'slope of each score': [f(a * (g - s)) for a, g in zip(p, SLOPE)]}


def norm_row():
    m = F(sum(NORM), 4); d = [x - m for x in NORM]; v = sum(x * x for x in d) / 4; return {'row': NORM, 'mean': f(m), 'minus the mean': [f(x) for x in d], 'mean of the squares': f(v), 'root': math.sqrt(v), 'result': [r4(x / math.sqrt(v)) for x in d]}


def tiles(tr=2, tc=3):
    M, K, N = len(A), len(B), len(B[0]); C = [[sum(A[r][k] * B[k][c] for k in range(K)) for c in range(N)] for r in range(M)]; blocks = (M // tr) * (N // tc); per = tr * K + K * tc
    return {'A (4 x 7)': A, 'B (7 x 6)': B, 'result (4 x 6)': C, 'multiplications': M * N * K, 'plain: numbers loaded': 2 * M * N * K, 'thread block makes': f'{tr} rows x {tc} columns', 'thread blocks': blocks, 'one thread block loads': [tr * K, K * tc, per], 'tiled: numbers loaded': blocks * per, 'plain over tiled': 2 * M * N * K / (blocks * per)}


def online():
    m, l, o, steps = 0, F(0), F(0), []
    for e, v in zip(PIECES, VALUES):
        new = max([m] + e); shrink = F(m, new); l = l * shrink + sum(F(x, new) for x in e); o = o * shrink + sum(F(x, new) * y for x, y in zip(e, v)); m = new
        steps.append({'exp of the scores': e, 'values': v, 'largest so far (as exp)': m, 'shrink the old by': f(shrink), 'sum': f(l), 'mixture, not divided': f(o)})
    E, V = sum(PIECES, []), sum(VALUES, []); return {'pieces': steps, 'result': f(o / l), 'all at once': f'{sum(a * b for a, b in zip(E, V))} / {sum(E)}'}


def four_bits():
    q = [round(w / SCALE) + 8 for w in WEIGHTS]; back = [round((c - 8) * SCALE, 1) for c in q]; b = [q[i] | q[i + 1] << 4 for i in range(0, 8, 2)]
    return {'weights': WEIGHTS, 'scale': SCALE, 'codes': q, 'back': back, 'bytes': b, 'bytes in hex': [f'{x:02X}' for x in b], 'vector': VEC, 'sum of (code - 8) x vector': sum((c - 8) * x for c, x in zip(q, VEC)), 'result': round(sum(c * x for c, x in zip(back, VEC)), 4), 'result with the exact weights': round(sum(w * x for w, x in zip(WEIGHTS, VEC)), 4),
            'bytes here': {'32 bits': 32, '4 bits': 4, 'the scale': 4}, 'a real group of 32 weights': {'32 bits': 128, '4 bits and a scale': 16 + 4, 'times fewer': 6.4}}


def overlap(copy=5, kernel=8, batches=3):
    return {'copy': copy, 'kernel': kernel, 'batches': batches, 'one stream': batches * (copy + kernel), 'two streams': copy + batches * kernel}


def two_cards():
    s = [a + b for a, b in zip(CARD0, CARD1)]; return {'card 0': CARD0, 'card 1': CARD1, 'sum': s, 'mean': [x / 2 for x in s], 'halves': 'card 0 adds the first two numbers, card 1 the last two; then they exchange the finished halves'}


def tensor_core(): return {'product': '16 x 16 times 16 x 8 gives 16 x 8', 'multiplications': 16 * 16 * 8, 'per lane: halves of A, halves of B, results': [16 * 16 // 32, 16 * 8 // 32, 16 * 8 // 32], "instructions for the GPT's wide layer": 512 * 256 * 1024 // 2048}


def pieces():
    """lesson 7: the card fetches 32-byte pieces"""
    return {'one warp reads': 32 * 4, 'neighbours: pieces, bytes': [4, 128], 'every 2nd number': [8, 256], 'a row apart: pieces, bytes': [32, 1024], 'used of it': 128 / 1024}


def facts():
    return {'launch over 10 numbers': launch(), 'launch over 3 rows and 6 columns': launch2(), 'a warp with two arms': warp(), 'the lost addition': race(), 'sum by halving': halving(), 'pieces of 32 bytes': pieces(), 'matmul in tiles': tiles(), 'softmax row': softmax_row(), 'LayerNorm row': norm_row(), 'slope through softmax': slope_row(),
            'tensor core': tensor_core(), 'online softmax': online(), 'four bits': four_bits(), 'copy and calculate at once': overlap(), 'two cards': two_cards()}


# ---- the small GPT: windows, characters, width, heads, width per head, layers, vocabulary
BATCH, T, C, H, W, LAYERS, V = 8, 64, 256, 4, 64, 4, 43


def sizes():
    n = BATCH * T; op = {}
    def matmul(name, runs, r, k, c, times=1): op[name] = {'shape': f'{f"{times} x " if times > 1 else ""}({r} x {k}) @ ({k} x {c})', 'runs forward': runs, 'runs in a training step': 3 * runs, 'bytes': 4 * times * (r * k + k * c + r * c), 'multiplications': times * r * k * c}
    matmul('q, k, v (qkv)', LAYERS, n, C, 3 * C); matmul('scores (q @ k)', LAYERS, T, W, T, BATCH * H); matmul('mix (p @ v)', LAYERS, T, T, W, BATCH * H); matmul('after attention (proj)', LAYERS, n, C, C); matmul('wide layer (fc)', LAYERS, n, C, 4 * C); matmul('back to 256 (mlp.proj)', LAYERS, n, 4 * C, C); matmul('scores of the characters (head)', 1, n, C, V)
    def other(name, runs, shape, count, reads=1): op[name] = {'shape': shape, 'runs forward': runs, 'bytes': 4 * count * (reads + 1), 'numbers': count}
    other('softmax of the scores', LAYERS, f'{BATCH * H * T} rows of {T}', BATCH * H * T * T); other('LayerNorm', 2 * LAYERS + 1, f'{n} rows of {C}', n * C); other('GELU', LAYERS, f'{n} x {4 * C}', n * 4 * C); other('add (x + ...)', 2 * LAYERS, f'{n} x {C}', n * C, 2)
    linear = {k: v for k, v in op.items() if 'multiplications' in v}; forward = sum(v['multiplications'] * v['runs forward'] for v in linear.values())
    return {'batch': '8 windows of 64 characters, width 256, 4 heads of 64, 4 layers, 43 characters', 'operations': op, 'matmuls forward without attention': 4 * LAYERS + 1, 'matmuls in a training step without attention': 3 * (4 * LAYERS + 1), 'multiplications forward': forward, 'multiplications in a training step': 3 * forward, 'multiplications for one written token (one window, no memory of earlier ones)': forward // BATCH,
            'parameters': 3186944, 'bytes of the parameters': 4 * 3186944, "one window's scores": {'numbers': T * V, 'thread blocks of 256': -(-T * V // 256), 'threads': -(-T * V // 256) * 256, 'without work': -T * V % 256, 'left out when rounded down': T * V % 256}}


if __name__ == '__main__':
    import json; print(json.dumps({'by_hand': facts(), 'sizes': sizes()}, indent=1))
