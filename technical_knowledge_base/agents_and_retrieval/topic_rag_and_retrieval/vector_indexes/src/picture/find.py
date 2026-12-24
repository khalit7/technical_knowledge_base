"""Looks for 40 points and a question on which every thing the lesson says can be seen (search over seeds; the picture is chosen, not typical, and the page says so)."""
import sys, numpy as np
import ann as A
W, H, N, M, EFC, K = 100, 74, 40, 3, 8, 3
def points(rng):
    cs = np.array([[18, 18], [50, 14], [83, 22], [26, 54], [62, 48], [86, 60]]) + rng.normal(0, 4, (6, 2)); P = []
    while len(P) < N:
        p = np.round(cs[rng.integers(6)] + rng.normal(0, 8.5, 2)).astype(int)
        if 3 <= p[0] <= W - 3 and 3 <= p[1] <= H - 3 and all(np.hypot(*(p - o)) >= 6.2 for o in P): P.append(p)
    return np.array(P)
def reach(links, s=0):
    seen, st = {s}, [s]
    while st:
        for j in links[st.pop()]:
            if j not in seen: seen.add(j); st.append(j)
    return seen
def closest_graph(X):
    old = A.pick; A.pick = lambda X, f, M: [c for _, c in f[:M]]
    try: return A.build_graph(X, M, EFC)
    finally: A.pick = old
def trace(X, links, q, ef):
    dist = lambda i: float(np.linalg.norm(X[i] - q)); best = [(dist(0), 0)]; seen, opened, out = {0}, [], []
    while True:
        todo = [i for _, i in best if i not in opened]
        if not todo: return best, seen, opened, out
        u = todo[0]; opened.append(u); new = [j for j in links[u] if j not in seen]; seen |= set(new); cand = sorted(best + [(dist(j), j) for j in new]); best = cand[:ef]
        out.append(dict(open=u, new=[[j, round(dist(j), 1)] for j in new], list=[[i, round(d, 1)] for d, i in best], dropped=[i for _, i in cand[ef:]]))
if __name__ == '__main__':
    good = []
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        rng = np.random.default_rng(seed); X = points(rng); links = A.build_graph(X, M, EFC)
        if len(reach(links)) < N: continue
        C, L = A.build_ivf(X, 5, seed=seed)
        if min(map(len, L)) < 5: continue
        cg = closest_graph(X); rc = len(reach(cg))
        for _ in range(60):
            q = np.array([rng.integers(8, W - 8), rng.integers(8, H - 8)]); d = np.linalg.norm(X - q, axis=1)
            if d.min() < 5: continue
            o = d.argsort(); top = o[:K]
            if min(np.diff(np.sort(d)[:5])) < .5 or np.linalg.norm(X[0] - q) < 45: continue
            g, s1, o1, t1 = trace(X, links, q, 1)
            if g[0][1] == top[0] or not 3 <= len(o1) <= 6: continue
            b, s4, o4, t4 = trace(X, links, q, 4)
            if [i for _, i in b[:K]] != list(top) or len(o4) > 9 or len(s4) > 26: continue
            i1 = A.search_ivf(X, C, L, q, K, 1); i2 = A.search_ivf(X, C, L, q, K, 2)
            if len(set(i1) & set(top)) != 2 or set(i2) != set(top) or top[0] not in i1: continue
            b3 = trace(X, links, q, 3)[0]
            good.append((rc, seed, q.tolist(), len(o1), len(s4), len(o4), [i for _, i in b3] == list(top))); break
    for g in sorted(good)[:25]: print(g)
