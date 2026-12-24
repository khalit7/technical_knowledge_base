"""The page's own code (ann.py) on wren's library: 5,183 abstracts and 300 test claims, MiniLM's 384 numbers. Recall@10 against exact search and vectors measured per claim (counted).
Plain Python, a few minutes. Writes wren_run.json.   usage: python -B wren_run.py"""
import json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../../../src/world']
import ann as A, ragw as W
_, X = W.vectors('scifact', 'minilm', 'docs'); _, C = W.vectors('scifact', 'minilm', 'claims'); Q = C[:300]; T = np.argsort(-(Q @ X.T), 1)[:, :10]; rec = lambda f: round(float(np.mean([len(set(map(int, a)) & set(map(int, b))) / 10 for a, b in zip(f, T)])), 4)
out = {'n': len(X), 'claims': len(Q)}; cells = 72; t = time.time()
Xs = X.astype(np.float32); orig = A.np.random.default_rng
cen, lists = A.build_ivf(Xs, cells, rounds=10); out['ivf'] = dict(cells=cells, smallest=min(map(len, lists)), largest=max(map(len, lists)), build_s=round(time.time() - t, 1), at={})
for np_ in (1, 2, 4, 8, 16, 32):
    near = [np.linalg.norm(cen - q, axis=1).argsort()[:np_] for q in Q]; out['ivf']['at'][np_] = dict(recall=rec([A.search_ivf(Xs, cen, lists, q, 10, np_) for q in Q]), measured=round(cells + float(np.mean([sum(len(lists[c]) for c in n) for n in near])), 1))
print(out['ivf'], flush=True); json.dump(out, open(HERE + '/wren_run.json', 'w'), indent=1); t = time.time()
links = A.build_graph(Xs, 16, 64); out['graph'] = dict(M=16, ef_build=64, build_s=round(time.time() - t, 1), mean_links=round(sum(map(len, links.values())) / len(X), 2), at={})
real = np.linalg.norm
for ef in (10, 20, 40, 80):
    cnt = 0; f = []
    def norm(*a, **k):
        global cnt; cnt += 1; return real(*a, **k)
    np.linalg.norm = norm; cnt = 0; f = [[i for _, i in A.search_graph(Xs, links, 0, q, ef)[:10]] for q in Q]; np.linalg.norm = real; out['graph']['at'][ef] = dict(recall=rec(f), measured=round(cnt / 300, 1))
print(out['graph']); json.dump(out, open(HERE + '/wren_run.json', 'w'), indent=1)
