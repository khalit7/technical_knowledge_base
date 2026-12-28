"""Our own forward pass of the released maze transformer (arXiv 2612.41432, weights/networks/maze.npz,
MIT licence, repo commit faa5fa4), written from the paper's Appendix B.1 and the architecture note of its
Figure 15 (ARCH.md), not from the authors' runner (which we read but did not execute).

usage:
  python3 maze_forward.py export <maze.npz>            writes inputs/maze_weights.json (the 922 nonzero weights)
  python3 maze_forward.py check  [n]                   full attention against 5x5 local attention, and both against
                                                       our own breadth-first search, on n random mazes we generate
  python3 maze_forward.py mazehard <test.csv> [a b]    the released weights on Maze-Hard test mazes a..b (local attention)
  python3 maze_forward.py trace                        writes inputs/trace_small.json, the per-loop state of the
                                                       small maze the Reading tab steps through

Only numpy. Every number is float64 (the paper ran Maze-Hard in float32 and says 32- and 64-bit runs end in the same
state on all 1,000 development mazes, Appendix B.3)."""
import json, sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHARS = '# SGo'                      # ids 0..4 (maze.json "charset")
NAMES = ['emb.row', 'emb.col', 'emb.char', 'L0.Wq', 'L0.Wk', 'L0.Wv', 'L0.Wo', 'L0.W1', 'L0.b1', 'L0.W2', 'L0.b2', 'out.W', 'out.b']


def load_json(path=os.path.join(HERE, 'inputs', 'maze_weights.json')):
    J = json.load(open(path))
    W = {}
    for k in NAMES:
        s = tuple(J[k]['shape']); a = np.zeros(int(np.prod(s)))
        for i, v in J[k]['nz']: a[i] = v
        W[k] = a.reshape(s)
    return W


def export(npz):
    z = np.load(npz, allow_pickle=False)
    out = {}
    for k in NAMES:
        s = [int(x) for x in z[k + '.shape']]
        nz = [[int(i), float(v)] for i, v in zip(z[k + '.idx'], z[k + '.val']) if v != 0]
        out[k] = {'shape': s, 'nz': nz}
    tot = sum(int(np.prod(o['shape'])) for o in out.values()); nnz = sum(len(o['nz']) for o in out.values())
    out['_note'] = 'The nonzero entries of maze.npz (github.com/mbzuai-oryx/LoopedWSP, commit faa5fa4, MIT licence): [flat index, value]. %d weights, %d nonzero.' % (tot, nnz)
    json.dump(out, open(os.path.join(HERE, 'inputs', 'maze_weights.json'), 'w'), separators=(',', ':'))
    print('weights', tot, 'nonzero', nnz)


def embed(W, grid):
    H, Wd = len(grid), len(grid[0])
    h = np.zeros((H * Wd, 35))
    for r in range(H):
        for c in range(Wd):
            h[r * Wd + c] = W['emb.row'][r] + W['emb.col'][c] + W['emb.char'][CHARS.index(grid[r][c])]
    return h


def block_full(W, h):
    """One loop as ARCH.md states it: 4 heads of width 8 over every token, max subtracted, then the ReLU MLP."""
    Q, K, V = h @ W['L0.Wq'], h @ W['L0.Wk'], h @ W['L0.Wv']
    att = np.zeros_like(h)
    for k in range(4):
        sl = slice(8 * k, 8 * k + 8)
        S = Q[:, sl] @ K[:, sl].T / np.sqrt(8)
        S -= S.max(1, keepdims=True); A = np.exp(S); A /= A.sum(1, keepdims=True)
        att += A @ V[:, sl] @ W['L0.Wo'][sl]
    h = h + att
    return h + np.maximum(h @ W['L0.W1'] + W['L0.b1'], 0) @ W['L0.W2'] + W['L0.b2']


def block_local(W, h, H, Wd, noise=None):
    """The same loop with attention restricted to each cell's 5x5 neighbourhood (the paper's shortcut, Appendix D)."""
    Q, K, V = h @ W['L0.Wq'], h @ W['L0.Wk'], h @ W['L0.Wv']
    att = np.zeros_like(h)
    rr, cc = np.divmod(np.arange(H * Wd), Wd)
    nb = []
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r2, c2 = rr + dr, cc + dc
            ok = (r2 >= 0) & (r2 < H) & (c2 >= 0) & (c2 < Wd)
            nb.append((np.where(ok, r2 * Wd + c2, 0), ok))
    idx = np.stack([a for a, _ in nb], 1); ok = np.stack([b for _, b in nb], 1)
    for k in range(4):
        sl = slice(8 * k, 8 * k + 8)
        S = np.einsum('nd,nmd->nm', Q[:, sl], K[idx][:, :, sl]) / np.sqrt(8)
        S = np.where(ok, S, -np.inf)
        S -= S.max(1, keepdims=True); A = np.exp(S); A /= A.sum(1, keepdims=True)
        att += np.einsum('nm,nmd->nd', A, V[idx][:, :, sl]) @ W['L0.Wo'][sl]
    if noise is not None: att = att + noise(att.shape) * (np.abs(W['L0.Wo']).sum(0) > 0)   # only the 20 buffer numbers the heads write
    h = h + att
    return h + np.maximum(h @ W['L0.W1'] + W['L0.b1'], 0) @ W['L0.W2'] + W['L0.b2']


def readout(W, h, H, Wd):
    ids = (h @ W['out.W'] + W['out.b']).argmax(1)
    return [''.join(CHARS[i] for i in ids[r * Wd:(r + 1) * Wd]) for r in range(H)]


def run(W, grid, local=True, R=None, stop=True, noise=None):
    H, Wd = len(grid), len(grid[0]); n = H * Wd
    R = 2 * n if R is None else R
    h = embed(W, grid); loops = 0
    for t in range(R):
        h2 = block_local(W, h, H, Wd, noise) if local else block_full(W, h)
        loops = t + 1
        if stop and np.array_equal(h2, h): break
        h = h2
    return readout(W, h, H, Wd), h, loops


def bfs_answer(grid):
    """Reference: distances from G, then from S always step to the first neighbour (down, left, right, up) one closer."""
    H, Wd = len(grid), len(grid[0])
    S = G = None
    for r in range(H):
        for c in range(Wd):
            if grid[r][c] == 'S': S = (r, c)
            if grid[r][c] == 'G': G = (r, c)
    d = {G: 0}; q = [G]
    for u in q:
        for dr, dc in ((1, 0), (0, -1), (0, 1), (-1, 0)):
            v = (u[0] + dr, u[1] + dc)
            if 0 <= v[0] < H and 0 <= v[1] < Wd and grid[v[0]][v[1]] != '#' and v not in d:
                d[v] = d[u] + 1; q.append(v)
    if S not in d: return None, None
    out = [list(row) for row in grid]; u = S
    while u != G:
        for dr, dc in ((1, 0), (0, -1), (0, 1), (-1, 0)):
            v = (u[0] + dr, u[1] + dc)
            if v in d and d[v] == d[u] - 1: u = v; break
        if u != G: out[u[0]][u[1]] = 'o'
    return [''.join(r) for r in out], d[S]


def random_maze(rng, H, Wd, p=0.42):
    while True:
        g = [['#' if rng.random() < p else ' ' for _ in range(Wd)] for _ in range(H)]
        cells = [(r, c) for r in range(H) for c in range(Wd) if g[r][c] == ' ']
        if len(cells) < 2: continue
        a, b = rng.choice(len(cells), 2, replace=False)
        g[cells[a][0]][cells[a][1]] = 'S'; g[cells[b][0]][cells[b][1]] = 'G'
        g = [''.join(r) for r in g]
        ans, D = bfs_answer(g)
        if ans is not None and D >= (H + Wd) // 2: return g, ans, D


def check(n=12):
    W = load_json(); rng = np.random.default_rng(7); res = []
    for i in range(n):
        H = [8, 10, 12, 15][i % 4]
        g, ans, D = random_maze(rng, H, H)
        of, hf, lf = run(W, g, local=False)
        ol, hl, ll = run(W, g, local=True)
        same = np.array_equal(hf, hl)
        res.append({'side': H, 'D': D, 'loops_to_fixed': ll, 'full_eq_local_state': bool(same), 'max_state_diff': float(np.abs(hf - hl).max()), 'exact_vs_bfs': of == ans and ol == ans})
        print(res[-1])
    json.dump(res, open(os.path.join(HERE, 'inputs', 'check_random.json'), 'w'), indent=1)
    assert all(r['exact_vs_bfs'] for r in res)


def mazehard(path, a=0, b=1000):
    import csv
    W = load_json(); rows = list(csv.DictReader(open(path)))[a:b]; ok = 0; loops = []; same_ref = 0
    logp = os.path.join(HERE, 'inputs', 'mazehard_%d_%d.json' % (a, b))
    for i, r in enumerate(rows):
        q = r['question']; g = [q[k * 30:(k + 1) * 30] for k in range(30)]
        ref = r['answer']; ans = [ref[k * 30:(k + 1) * 30] for k in range(30)]
        out, h, L = run(W, g, local=True)
        bfs, D = bfs_answer(g)
        # solved = the marked cells form a shortest path (as the paper scores it); also: equal to the reference answer
        ok += int(out == bfs and len([1 for row in out for ch in row if ch == 'o']) == D - 1)
        same_ref += int(out == ans); loops.append(L)
        if i % 50 == 0: print(a + i, ok, same_ref, L, flush=True)
    res = {'mazes': len(rows), 'range': [a, b], 'shortest_path_marked': ok, 'equal_to_reference_answer': same_ref, 'loops_to_fixed_state': {'min': min(loops), 'median': float(np.median(loops)), 'max': max(loops)}}
    json.dump(res, open(logp, 'w'), indent=1); print(res)


def robust(n=10, side=15):
    """Two perturbations (ours, not the paper's runs): (1) the paper's blend W = (1 - lam) W_written + lam W_random, with
    W_random Gaussian with standard deviation 0.02, a common initialisation (the paper does not state the distribution it
    blends in); (2) Gaussian noise of size sigma added to every number the heads copy,
    in every loop. Scored on n of our random mazes of the given side, R = 2n loops, exact match with our BFS."""
    W0 = load_json(); rng = np.random.default_rng(11)
    mazes = [random_maze(rng, side, side) for _ in range(n)]
    out = {'side': side, 'mazes': n, 'blend': [], 'noise': []}
    for lam in [1e-5, 1e-4, 1e-3, 1e-2]:
        for seed in range(3):
            r2 = np.random.default_rng(100 + seed)
            W = {k: (1 - lam) * v + lam * r2.normal(0, 0.02, v.shape) for k, v in W0.items()}
            ok = sum(run(W, g)[0] == a for g, a, D in mazes)
            out['blend'].append({'lam': lam, 'seed': seed, 'solved': ok}); print(out['blend'][-1], flush=True)
    for sig in [0.01, 0.03, 0.05, 0.08, 0.12, 0.2]:
        r2 = np.random.default_rng(7)
        ok = 0; dev = 0.0
        for g, a, D in mazes:
            o, h, L = run(W0, g, noise=lambda sh: r2.normal(0, sig, sh), stop=False, R=2 * D + 4)
            ok += o == a; dev = max(dev, float(np.abs(h[:, 7:15] - np.round(h[:, 7:15])).max()))
        out['noise'].append({'sigma': sig, 'solved': int(ok), 'max_flag_offset': dev}); print(out['noise'][-1], flush=True)
    json.dump(out, open(os.path.join(HERE, 'inputs', 'robust.json'), 'w'), indent=1)


def fixtures():
    """Reference outputs for check_forward.mjs: our random mazes, the per-loop search flags and the final state."""
    W = load_json(); rng = np.random.default_rng(21); out = []
    for H, Wd in ((7, 9), (12, 12), (20, 16)):
        g, ans, D = random_maze(rng, H, Wd)
        h = embed(W, g); flags = []
        for t in range(2 * H * Wd):
            h2 = block_local(W, h, H, Wd)
            if np.array_equal(h2, h): break
            h = h2; flags.append(''.join(str(int(round(x))) for x in h[:, 7:15].ravel()))
        out.append({'grid': g, 'answer': readout(W, h, H, Wd), 'D': D, 'loops': len(flags), 'flags': flags,
                    'state_sum': float(np.abs(h).sum()), 'state_head': [float(x) for x in h[:3].ravel()]})
    json.dump(out, open(os.path.join(HERE, 'inputs', 'fwd_ref.json'), 'w'), separators=(',', ':'))
    print([(o['D'], o['loops']) for o in out])


def trace():
    """The small maze the Reading tab steps through: every loop's search state, from the real weights."""
    W = load_json()
    g = ['#   #   ',
         '  # # # ',
         ' ##   # ',
         ' S  # G ',
         '## ## # ',
         '   #    ']
    H, Wd = len(g), len(g[0])
    h = embed(W, g); states = []
    def snap(h):
        return [[int(round(x)) for x in h[i, 7:15]] for i in range(H * Wd)]
    states.append(snap(h))
    for t in range(2 * H * Wd):
        h2 = block_local(W, h, H, Wd)
        if np.array_equal(h2, h): break
        h = h2; states.append(snap(h))
        assert np.abs(h[:, 7:15] - np.round(h[:, 7:15])).max() == 0
    ans, D = bfs_answer(g)
    out = readout(W, h, H, Wd)
    assert out == ans, (out, ans)
    json.dump({'grid': g, 'D': D, 'states': states, 'answer': out, '_note': 'written by maze_forward.py trace from the released weights; per loop and cell: m0 m1 m2 (distance mod 3), pointer down left right up, path'}, open(os.path.join(HERE, 'inputs', 'trace_small.json'), 'w'), separators=(',', ':'))
    print('loops until nothing changes', len(states) - 1, 'D', D)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'export': export(sys.argv[2])
    elif cmd == 'check': check(int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    elif cmd == 'mazehard': mazehard(sys.argv[2], *(int(x) for x in sys.argv[3:5]))
    elif cmd == 'trace': trace()
    elif cmd == 'robust': robust()
    elif cmd == 'fixtures': fixtures()
