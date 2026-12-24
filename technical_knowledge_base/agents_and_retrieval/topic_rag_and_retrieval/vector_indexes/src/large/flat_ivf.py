"""Step 2: exact search and IVF on the large set with Faiss, one thread and one question at a time (as a live service with a single caller would), each timing repeated 3 times, median kept.
Work is counted in distances (vectors compared with the question, centroids included). Recall@10 against the exact 10 (prepare.py truth). Writes out/flat_ivf.json.   usage: python -B flat_ivf.py"""
import json, os, sys, time, numpy as np, faiss
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); sys.path.insert(0, HERE + '/../../../src/world')
import ragw as W
NQ, K = 1000, 10; D = 384
X = np.fromfile(f'{L5}/docs.f32', np.float32).reshape(-1, D); Q = np.fromfile(f'{L5}/queries.f32', np.float32, NQ * D).reshape(-1, D)
def timed(ix, q, params=None, reps=3):
    t = []
    for _ in range(reps):
        s = time.perf_counter()
        for i in range(len(q)): ix.search(q[i:i + 1], K, params=params)
        t.append((time.perf_counter() - s) / len(q) * 1e3)
    return dict(ms=round(sorted(t)[len(t) // 2], 4), ms_min=round(min(t), 4), ms_max=round(max(t), 4))
def recall(I, T): return float(np.mean([len(set(a) & set(b)) / K for a, b in zip(I, T[:, :K])]))
out = {'faiss': faiss.__version__, 'cpu': 'AMD Ryzen 9 9950X, one thread', 'load at the start': os.getloadavg(), 'exact': [], 'ivf': [], 'build': []}
faiss.omp_set_num_threads(1)
# wren's own library first
ids, V = W.vectors('scifact', 'minilm', 'docs'); _, C = W.vectors('scifact', 'minilm', 'claims'); f = faiss.IndexFlatIP(D); f.add(V); f.search(C[:300], K)
out['wren'] = dict(n=len(V), MB=round(V.nbytes / 1e6, 2), **timed(f, C[:300], reps=9))
print(out['wren'], flush=True)
for n in (3906, 15625, 62500, 250000, 1000000):
    T = np.load(f'{L5}/truth_{n}.npy')[:NQ]; f = faiss.IndexFlatIP(D); f.add(X[:n]); nq = NQ if n < 500000 else 200
    r = dict(n=n, MB=round(n * D * 4 / 1e6, 1), **timed(f, Q[:nq]), recall=recall(f.search(Q[:nq], K)[1], T[:nq])); out['exact'].append(r); print(r, flush=True)
    if n == 1000000:
        faiss.omp_set_num_threads(4); s = [0] * 3
        for i in range(3): a = time.perf_counter(); f.search(Q, K); s[i] = time.perf_counter() - a
        out['batch'] = dict(questions=NQ, threads=4, ms_each=round(sorted(s)[1] / NQ * 1e3, 3)); print(out['batch'], flush=True); faiss.omp_set_num_threads(1)
    del f
    lists = {3906: (32, 64, 128, 256), 15625: (64, 128, 256, 512), 62500: (128, 256, 512, 1024, 2048), 250000: (512, 1024, 2048, 4096), 1000000: (1024, 4096, 16384)}[n]
    for nl in lists:
        faiss.omp_set_num_threads(4); q = faiss.IndexFlatIP(D); ix = faiss.IndexIVFFlat(q, D, nl, faiss.METRIC_INNER_PRODUCT); ix.cp.max_points_per_centroid = 64; ix.cp.min_points_per_centroid = 5; ix.cp.seed = 5
        s = time.perf_counter(); ix.train(X[:n]); a = time.perf_counter(); ix.add(X[:n]); b = time.perf_counter(); faiss.omp_set_num_threads(1)
        sz = np.array([ix.invlists.list_size(i) for i in range(nl)]); bld = dict(n=n, nlist=nl, train_s=round(a - s, 2), add_s=round(b - a, 2), threads=4, smallest=int(sz.min()), median=int(np.median(sz)), largest=int(sz.max()), bytes=n * (D * 4 + 8) + nl * D * 4)
        out['build'].append(bld); print(bld, flush=True)
        for np_ in (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
            if np_ > nl // 2: break
            p = faiss.SearchParametersIVF(nprobe=np_); faiss.cvar.indexIVF_stats.reset(); I = ix.search(Q, K, params=p)[1]; nd = faiss.cvar.indexIVF_stats.ndis / NQ + nl
            r = dict(n=n, nlist=nl, nprobe=np_, recall=round(recall(I, T), 4), nearest_found=round(float(np.mean([T[i, 0] in I[i] for i in range(NQ)])), 4), distances=round(nd, 1))
            if n == 1000000 or r['recall'] > .8: r.update(timed(ix, Q if nd < 60000 else Q[:200], p))
            out['ivf'].append(r); print(r, flush=True)
            if r['recall'] > .995: break
        if n == 1000000 and nl == 4096:                                   # which cell holds the true neighbours: rank of each one's cell among the question's cells
            cq = q.search(Q, nl)[1]; rank = np.argsort(cq, 1); cell = q.search(X[T[:, :K].ravel()], 1)[1].reshape(NQ, K); rk = np.take_along_axis(rank, cell, 1)
            out['cell_rank'] = dict(nlist=nl, share_rank1=round(float((rk == 0).mean()), 4), cells_spanned_mean=round(float(np.mean([len(set(c)) for c in cell])), 2), within={str(k): round(float((rk < k).mean()), 4) for k in (1, 2, 4, 8, 16, 32, 64, 128)}); print(out['cell_rank'], flush=True)
            [np.save(f'{L5}/ivf4096_np{z}.npy', ix.search(Q, K, params=faiss.SearchParametersIVF(nprobe=z))[1]) for z in (1, 8, 32)]
        del ix
        json.dump(out, open(f'{HERE}/out/flat_ivf.json', 'w'), indent=1)
out['load at the end'] = os.getloadavg(); json.dump(out, open(f'{HERE}/out/flat_ivf.json', 'w'), indent=1); print('done')
