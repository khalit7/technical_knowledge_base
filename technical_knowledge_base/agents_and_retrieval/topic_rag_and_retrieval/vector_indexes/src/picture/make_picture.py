"""The lesson's picture: 40 points, one question, five cells, one graph, all from ann.py. Seed 4204 and the question were chosen with find.py so that every effect the text names can be seen.
Writes picture.json and ../parts/50_js_vx_pic.js (window.VXP). Points are numbered from 1 in the order in which they went into the graph.   usage: python -B make_picture.py"""
import json, os, numpy as np
import ann as A, find as F
HERE = os.path.dirname(os.path.abspath(__file__)); SEED, Q, M, EFB, K = 4204, np.array([15, 31]), 3, 8, 3
X = F.points(np.random.default_rng(SEED)); r1 = lambda v: round(float(v), 1); D = lambda a, b: float(np.linalg.norm(X[a] - X[b])); dq = np.linalg.norm(X - Q, axis=1); one = lambda l: [int(i) + 1 for i in l]
out = dict(points=X.tolist(), q=Q.tolist(), dq=[r1(d) for d in dq], exact=one(dq.argsort()[:K]))
# cells
C, L = A.build_ivf(X, 5, seed=SEED); C0 = X[np.random.default_rng(SEED).choice(len(X), 5, replace=False)].astype(float); hist = [C0]
for _ in range(20):
    h = ((X[:, None] - hist[-1]) ** 2).sum(-1).argmin(1); hist.append(np.array([X[h == c].mean(0) for c in range(5)]))
assert np.allclose(hist[-1], C); rounds = next(i for i in range(1, 21) if np.allclose(hist[i], hist[i - 1])) - 1
home = lambda C: [int(c) for c in ((X[:, None] - C) ** 2).sum(-1).argmin(1)]
dc = np.linalg.norm(C - Q, axis=1); near = [int(c) for c in dc.argsort()]
out['ivf'] = dict(start=C0.tolist(), home0=home(C0), centres=[[round(float(a), 2) for a in c] for c in C], home=home(C), sizes=[len(l) for l in L], rounds=rounds, dc=[r1(d) for d in dc], near=near,
                  found={str(n): one(A.search_ivf(X, C, L, Q, K, n)) for n in (1, 2, 5)}, measured={str(n): 5 + sum(len(L[c]) for c in near[:n]) for n in (1, 2, 5)})
# graph
links = A.build_graph(X, M, EFB); G = {i + 1: one(v) for i, v in links.items()}
def tr(links, ef):
    b, seen, opened, t = F.trace(X, links, Q, ef); assert [i for _, i in b] == [i for _, i in A.search_graph(X, links, 0, Q, ef)]
    return dict(ef=ef, found=one(i for _, i in b), measured=len(seen), opened=one(opened), steps=[dict(open=s['open'] + 1, new=[[j + 1, d] for j, d in s['new']], list=[[j + 1, d] for j, d in s['list']], dropped=one(s['dropped'])) for s in t])
out['graph'] = dict(M=M, efb=EFB, links=G, mean=round(sum(map(len, links.values())) / 40, 2), walk=tr(links, 1), list=tr(links, 3))
# one insert: point 24 into the graph of the first 23
p = 23; before = A.build_graph(X[:p], M, EFB); found = A.search_graph(X, before, 0, X[p], EFB); keep = A.pick(X, found, M); ver = []
for d, c in found:
    b = [a for a in keep if a != c and D(p, a) < d and D(a, c) < d]; assert (c in keep) != bool(b)
    ver.append(dict(p=c + 1, d=r1(d), keep=c in keep, by=b[0] + 1 if b else None, dby=r1(D(b[0], c)) if b else None))
after = A.build_graph(X[:p + 1], M, EFB)
out['insert'] = dict(point=p + 1, before={i + 1: one(v) for i, v in before.items()}, candidates=ver, keep=one(keep), nearest3=one(np.linalg.norm(X[:p] - X[p], axis=1).argsort()[:3]), nine_before=one(before[8]), nine_after=one(after[8]))
# the same points with the 3 nearest instead of the rule
cg = F.closest_graph(X); reach = F.reach(cg); assert len(F.reach(links)) == 40
out['closest'] = dict(links={i + 1: one(v) for i, v in cg.items()}, cut_off=[i + 1 for i in range(40) if i not in reach], list=tr(cg, 3))
# the longest links and when they were made
L_ = sorted(((D(a, b), a + 1, b + 1) for a, v in links.items() for b in v), reverse=True); out['long'] = [[r1(d), a, b] for d, a, b in L_[:8]]; out['median_link'] = r1(np.median([l[0] for l in L_]))
def capped(X, cap):
    """ann.build_graph with another limit on the links a point may hold: HNSW allows 2 x M on the bottom layer, M above it"""
    links = {0: []}
    for p in range(1, len(X)):
        links[p] = A.pick(X, A.search_graph(X, links, 0, X[p], EFB), M)
        for a in links[p]:
            links[a].append(p)
            if len(links[a]) > cap: links[a] = A.pick(X, sorted((float(np.linalg.norm(X[a] - X[b])), b) for b in links[a]), cap)
    return links
assert capped(X, 2 * M) == links
# layers: each point is also drawn one floor up with chance 1/M; each floor is a graph of its own
rng = np.random.default_rng(3); lev = np.minimum(np.floor(-np.log(rng.random(40)) / np.log(M)).astype(int), 2); lev[0] = 2; floors = [[i for i in range(40) if lev[i] >= l] for l in range(3)]; fl = []; start = 0; total = 0
for l in (2, 1, 0):
    ids = floors[l]; g = capped(X[ids], M if l else 2 * M); b, seen, opened, t = F.trace(X[ids], {**{0: []}, **g}, Q, 1 if l else 3) if ids[0] == start else (None,) * 4
    if b is None:                                          # enter this floor at the point where the floor above ended
        s = ids.index(start); dist = lambda i: float(np.linalg.norm(X[ids][i] - Q)); best = [(dist(s), s)]; seen, opened = {s}, []; ef = 1 if l else 3
        while (todo := [i for _, i in best if i not in opened]):
            opened.append(todo[0]); new = [j for j in g[todo[0]] if j not in seen]; seen |= set(new); best = sorted(best + [(dist(j), j) for j in new])[:ef]
        b = best
    fl.append(dict(floor=l, points=one(ids), links={ids[i] + 1: [ids[j] + 1 for j in v] for i, v in g.items()}, opened=[ids[i] + 1 for i in opened], measured=len(seen), end=[ids[i] + 1 for _, i in b])); total += len(seen) - (l < 2); start = ids[b[0][1]]
out['layers'] = dict(floors=fl, measured=total)
json.dump(out, open(f'{HERE}/picture.json', 'w'), separators=(',', ':'))
open(f'{HERE}/../parts/50_js_vx_pic.js', 'w').write('// written by src/picture/make_picture.py; do not edit by hand\nwindow.VXP=' + json.dumps(out, separators=(',', ':')) + ';\n')
for k in ('exact', 'ivf', 'insert', 'long', 'median_link', 'layers'): print(k, json.dumps(out[k])[:1500])
print('walk', json.dumps(out['graph']['walk'])); print('list', json.dumps(out['graph']['list'])); print('mean links', out['graph']['mean']); print('closest', out['closest']['cut_off'], out['closest']['list']['found'], out['closest']['list']['measured'])
