"""Data for the page's figures, all from the million: (1) k-means on two numbers of 600 stored vectors, 16 codewords; (2) the first reads of a disk search on the worked question; (3) signs of the question and of four paragraphs; (4) one random 4 KB read of this machine's SSD, past the page cache.
Writes out/pictures.json.   usage: python -B pictures.py [keep]   (keep: the SSD timing of the last run stays)"""
import html, json, mmap, os, sys, time, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6')); N, D, i = 1_000_000, 384, 427
X = np.memmap(f'{L5}/docs.f32', np.float32, 'r', shape=(N, D)); q = np.fromfile(f'{L5}/queries.f32', np.float32, 1000 * D).reshape(-1, D)[i]; T = np.load(f'{L5}/truth_1000000.npy')[i, :10]; s = pd.read_parquet(f'{L5}/sample.parquet', columns=['title']); title = lambda r: html.unescape(s['title'][int(r)]); o = {}
# 1 the codebook of a piece of two numbers
P = np.asarray(X[np.sort(np.random.default_rng(6).choice(N, 600, replace=False)), :2]); C = P[np.random.default_rng(3).choice(600, 16, replace=False)].copy(); steps = [C.copy()]; near = lambda C: ((P[:, None] - C) ** 2).sum(-1).argmin(1); rounds = 0; err = [float(((P - C[near(C)]) ** 2).sum(1).mean() ** .5)]
while True:
    h = near(C); M = np.stack([P[h == c].mean(0) if (h == c).any() else C[c] for c in range(16)]); rounds += 1
    if np.allclose(M, C): break
    C = M; steps.append(C.copy()); err.append(float(((P - C[near(C)]) ** 2).sum(1).mean() ** .5))
x = np.asarray(X[T[0], :2]); o['kmeans'] = dict(points=np.round(P, 4).tolist(), start=np.round(steps[0], 4).tolist(), one=np.round(steps[1], 4).tolist(), end=np.round(C, 4).tolist(), rounds=rounds, error=[round(e, 4) for e in (err[0], err[1], err[-1])], x=np.round(x, 4).tolist(), word=int(((C - x) ** 2).sum(1).argmin()))
# 2 the disk search: codes steer (48 bytes), one read opens one paragraph
B = np.load(f'{L6}/pq48_books.npy'); K = np.load(f'{L6}/pq48_codes.npy', mmap_mode='r'); L = np.memmap(f'{L6}/links.i32', np.int32, 'r', shape=(N, 33)); tab = np.stack([b @ p for b, p in zip(B, np.split(q, 48))]); est = lambda p: float(tab[np.arange(48), K[p]].sum())
def disk(size, trace=None):
    lst = [[est(0), 0, False]]; seen = {0}; full = {}; reads = 0
    while any(not e[2] for e in lst):
        e = next(e for e in lst if not e[2]); e[2] = True; u = e[1]; reads += 1; full[u] = float(X[u] @ q); new = [int(v) for v in L[u, 1:1 + L[u, 0]] if int(v) not in seen]; seen.update(new)
        lst = sorted(lst + [[est(v), v, False] for v in new], key=lambda a: -a[0])[:size]
        if trace is not None: trace.append(dict(read=title(u), full=round(full[u], 3), est=round(e[0], 3), links=int(L[u, 0]), new=len(new), list=[[title(v), round(a, 3), z] for a, v, z in lst[:6]], seen=len(seen), best=[[title(v), round(f, 3)] for v, f in sorted(full.items(), key=lambda a: -a[1])[:3]]))
    r = sorted(full, key=lambda v: -full[v])[:10]; return dict(size=size, reads=reads, estimates=len(seen), found=len(set(r) & set(int(t) for t in T)), top=[title(v) for v in r])
tr = []; o['disk'] = dict(run=disk(40, tr), longer=disk(240), trace=tr[:12], last=tr[-1]['list'], first_true=[k + 1 for k, t in enumerate(tr) if t['read'] in [title(v) for v in T]])
# 3 signs
rnd = int(np.random.default_rng(11).choice(N)); bq = q > 0; o['signs'] = dict(q=''.join('01'[int(b)] for b in bq), rows=[dict(title=title(t), bits=''.join('01'[int(b)] for b in X[t] > 0), differ=int(((X[t] > 0) != bq).sum()), cosine=round(float(X[t] @ q), 3)) for t in (T[0], T[1], T[2], T[4], rnd)])
old = json.load(open(f'{HERE}/out/pictures.json'))['read'] if 'keep' in sys.argv else None
# 4 the SSD: O_DIRECT goes past the page cache; 5 passes of 400 random reads of 4 KB in a 1.5 GB file, one at a time
f = os.open(f'{L5}/docs.f32', os.O_RDONLY | os.O_DIRECT); buf = mmap.mmap(-1, 4096); rng = np.random.default_rng(1); med = []; allv = []
for _ in range(5):
    v = []
    for off in rng.integers(0, N * D * 4 // 4096, 400): t0 = time.perf_counter(); os.preadv(f, [buf], int(off) * 4096); v.append((time.perf_counter() - t0) * 1e6)
    med.append(round(float(np.median(v)), 1)); allv += v
o['read'] = dict(microseconds_median_of_each_pass=med, median=round(float(np.median(allv)), 1), p95=round(float(np.percentile(allv, 95)), 1), load=os.getloadavg());
o['read']['one comparison in memory, microseconds (exact scan, 1 thread)'] = round(33.254 * 1000 / 1e6, 4)
o['read'] = old or o['read']; json.dump(o, open(f'{HERE}/out/pictures.json', 'w'), ensure_ascii=False); print({k: v for k, v in o['kmeans'].items() if k in ('rounds', 'error', 'x', 'word')}); print(json.dumps(o['disk'], ensure_ascii=False)); print([(r['title'], r['differ'], r['cosine']) for r in o['signs']['rows']]); print(o['read'])
