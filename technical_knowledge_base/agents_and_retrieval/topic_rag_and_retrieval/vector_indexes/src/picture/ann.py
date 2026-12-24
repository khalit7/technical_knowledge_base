"""The lesson's two indexes in plain Python, small enough to read. Used for the 40-point picture (Euclidean distance) and, with check.py, on wren's 5,183 vectors.
What the page prints is cut from here (between the BEGIN and END lines)."""
import numpy as np

# BEGIN ivf
def nearest_centre(X, C):
    return ((X[:, None] - C) ** 2).sum(-1).argmin(1)

def build_ivf(X, cells, rounds=20, seed=0):
    # start: the places of some points
    rng = np.random.default_rng(seed)
    first = rng.choice(len(X), cells, replace=False)
    C = X[first].astype(float)
    for _ in range(rounds):              # k-means
        home = nearest_centre(X, C)      # each point chooses
        for c in range(cells):           # each centre moves
            if (home == c).any(): C[c] = X[home == c].mean(0)
    home = nearest_centre(X, C)
    # stored: the centres, and one list of points for each cell
    return C, [np.where(home == c)[0] for c in range(cells)]

def search_ivf(X, C, lists, q, k, nprobe):
    near = np.linalg.norm(C - q, axis=1).argsort()[:nprobe]
    ids = np.concatenate([lists[c] for c in near])
    d = np.linalg.norm(X[ids] - q, axis=1)
    return ids[d.argsort()[:k]]
# END ivf

# BEGIN search
def search_graph(X, links, start, q, ef):
    dist = lambda i: float(np.linalg.norm(X[i] - q))
    best = [(dist(start), start)]        # the list, nearest first
    seen, opened = {start}, set()
    while True:
        todo = [i for _, i in best if i not in opened]
        if not todo: return best         # all on the list are opened
        opened.add(todo[0])              # open the nearest left
        for j in links[todo[0]]:
            if j not in seen:            # compare each point once
                seen.add(j); best.append((dist(j), j))
        best = sorted(best)[:ef]         # keep ef, forget the others
# END search

# BEGIN build
def pick(X, found, M):                   # the neighbour rule
    keep = []                            # found: sorted pairs
    for d, c in found:
        gap = [np.linalg.norm(X[c] - X[a]) for a in keep]
        if len(keep) < M and all(g >= d for g in gap): keep.append(c)
    return keep

def build_graph(X, M, ef):
    links = {0: []}
    for p in range(1, len(X)):
        links[p] = pick(X, search_graph(X, links, 0, X[p], ef), M)
        for a in links[p]:               # and a link back
            links[a].append(p)
            if len(links[a]) > 2 * M:    # too many: the rule again
                near = sorted((float(np.linalg.norm(X[a] - X[b])), b)
                              for b in links[a])
                links[a] = pick(X, near, 2 * M)
    return links
# END build
