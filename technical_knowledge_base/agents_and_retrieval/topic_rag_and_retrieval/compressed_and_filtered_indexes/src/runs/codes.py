"""Smaller codes on lesson 5's million paragraphs: int8, one bit, product quantisation (PQ), and for Advanced RaBitQ and OPQ.
For each code: bytes a vector, ANN recall@10 alone, and the recall when the first S by code are put in order with the full vectors; marked paragraphs found; seconds of one scan.
Ranges, codebooks and rotations are learned on 100,000 stored paragraphs (seed 6), never on questions. 1,000 questions, the truth of lesson 5 ($L5, read only).
usage: python -B codes.py learn | score | time     (4 threads; time: 1 thread, 7 passes)"""
import json, os, sys, time, numpy as np, faiss
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6')); sys.path.insert(0, HERE)
import pq
N, D, NQ = 1_000_000, 384, 1000; faiss.omp_set_num_threads(4)
X = np.memmap(f'{L5}/docs.f32', np.float32, 'r', shape=(N, D)); Q = np.fromfile(f'{L5}/queries.f32', np.float32, NQ * D).reshape(-1, D); T = np.load(f'{L5}/truth_1000000.npy')[:NQ, :10]
CUT = (10, 20, 50, 100, 200, 500, 1000); PIECES = (24, 48, 96, 192)
def sample(): return np.asarray(X[np.sort(np.random.default_rng(6).choice(N, 100_000, replace=False))])
def save(name, v): json.dump(v, open(f'{HERE}/out/{name}.json', 'w'), indent=1); print('wrote', name, flush=True)
def learn():
    S = sample(); np.savez(f'{L6}/int8.npz', lo=S.min(0), hi=S.max(0)); s = {}
    for m in PIECES:
        t = time.time(); B = pq.learn(S, m); C = np.concatenate([pq.encode(np.asarray(X[i:i + 50000]), B) for i in range(0, N, 50000)]); s[m] = round(time.time() - t, 1)
        np.save(f'{L6}/pq{m}_books.npy', B.astype(np.float32)); np.save(f'{L6}/pq{m}_codes.npy', C); C.tofile(f'{L6}/pq{m}.u8'); print(m, s[m], flush=True)
    o = faiss.OPQMatrix(D, 48); o.niter = 20; o.verbose = False; t = time.time(); o.train(S); R = faiss.vector_to_array(o.A).reshape(D, D); np.save(f'{L6}/opq48_R.npy', R); XR = S @ R.T; B = pq.learn(XR, 48)
    C = np.concatenate([pq.encode(np.asarray(X[i:i + 50000]) @ R.T, B) for i in range(0, N, 50000)]); np.save(f'{L6}/opq48_books.npy', B.astype(np.float32)); np.save(f'{L6}/opq48_codes.npy', C); s['opq48'] = round(time.time() - t, 1); save('learn', {'seconds, 4 threads, learning and encoding': s, 'sample': len(S)})
def pq_index(name, m):
    ix = faiss.IndexPQ(D, m, 8, faiss.METRIC_INNER_PRODUCT); faiss.copy_array_to_vector(np.load(f'{L6}/{name}_books.npy').ravel(), ix.pq.centroids); ix.pq.compute_symmetric_centroid_distances() if False else None; ix.is_trained = True
    faiss.copy_array_to_vector(np.load(f'{L6}/{name}_codes.npy').ravel(), ix.codes); ix.ntotal = N; return ix
def int8_index():
    z = np.load(f'{L6}/int8.npz'); ix = faiss.IndexScalarQuantizer(D, faiss.ScalarQuantizer.QT_8bit, faiss.METRIC_INNER_PRODUCT); ix.train(sample())
    for i in range(0, N, 100000): ix.add(np.asarray(X[i:i + 100000]))
    return ix
def bits(A): return np.packbits(A > 0, axis=1)
def bin_index():
    ix = faiss.IndexBinaryFlat(D)
    for i in range(0, N, 100000): ix.add(bits(np.asarray(X[i:i + 100000])))
    return ix
def rabitq_index():
    ix = faiss.index_factory(D, 'RR384,RaBitQ', faiss.METRIC_INNER_PRODUCT); ix.train(sample())
    for i in range(0, N, 100000): ix.add(np.asarray(X[i:i + 100000]))
    return ix
def gold():
    import pandas as pd
    q = json.load(open(f'{L5}/queries.json')); row = {d: i for i, d in enumerate(pd.read_parquet(f'{L5}/sample.parquet', columns=['_id'])['_id'])}
    return [[row[d] for d in q['rel'][a]] for a in q['queries'][:NQ]]
def score():
    G = gold(); rng = np.random.default_rng(0); idx = rng.integers(0, NQ, (10000, NQ)); mk = lambda R: np.array([np.mean([g in r for g in gs]) for gs, r in zip(G, R)]); base = mk(T); out = {'exact': dict(bytes=1536, marked=round(float(base.mean()), 4))}
    def one(name, by, I):
        S = np.stack([(-(np.asarray(X[I[i]]) @ Q[i])).argsort(kind='stable') for i in range(NQ)]); r = dict(bytes=by, alone=round(float(np.mean([len(set(I[i, :10]) & set(T[i])) / 10 for i in range(NQ)])), 4), rescored={}, marked={})
        for c in CUT:
            R = np.stack([I[i][[j for j in S[i] if j < c][:10]] for i in range(NQ)]); r['rescored'][c] = round(float(np.mean([len(set(R[i]) & set(T[i])) / 10 for i in range(NQ)])), 4)
            m = mk(R if c > 10 else I[:, :10]); d = (base - m) * 100; b = d[idx].mean(1); r['marked'][c] = dict(share=round(float(m.mean()), 4), loss=round(float(d.mean()), 2), loss95=[round(float(v), 2) for v in np.percentile(b, [2.5, 97.5])])
        np.save(f'{L6}/top_{name}.npy', I); out[name] = r; print(name, r, flush=True); save('codes', out)
    one('int8', 384, int8_index().search(Q, 1000)[1]); one('bit', 48, bin_index().search(bits(Q), 1000)[1])
    for m in PIECES: one(f'pq{m}', m, pq_index(f'pq{m}', m).search(Q, 1000)[1])
    one('opq48', 48, pq_index('opq48', 48).search(Q @ np.load(f'{L6}/opq48_R.npy').T, 1000)[1]); r = rabitq_index(); one('rabitq', int(faiss.downcast_index(r.index).code_size), r.search(Q, 1000)[1])
    # the printed search gives the same ten as Faiss with the same codebook
    B = np.load(f'{L6}/pq48_books.npy'); C = np.load(f'{L6}/pq48_codes.npy'); I = np.load(f'{L6}/top_pq48.npy'); same = []
    for i in range(20):
        a = pq.search(C, X, B, Q[i], 10, 100); s = I[i, :100]; b = s[(-(np.asarray(X[np.sort(s)]) @ Q[i])).argsort()] if False else s[(-(np.asarray(X[s]) @ Q[i])).argsort()[:10]]; same.append(len(set(a) & set(b)))
    out['printed code, same ten as Faiss'] = f'{sum(x == 10 for x in same)} of 20 questions'; save('codes', out)
def times():
    faiss.omp_set_num_threads(1); f = faiss.IndexFlatIP(D); f.add(np.asarray(X)); nq = 40; out = {'load': os.getloadavg(), 'questions': nq, 'passes': 7}
    def t(name, ix, q, k=100):
        ix.search(q[:5], k); a = []
        for _ in range(7):
            s = time.perf_counter(); [ix.search(q[i:i + 1], k) for i in range(nq)]; a.append((time.perf_counter() - s) / nq * 1e3)
        out[name] = dict(ms=round(sorted(a)[3], 3), lowest=round(min(a), 3), highest=round(max(a), 3)); print(name, out[name], flush=True)
    t('exact', f, Q); t('int8', int8_index(), Q); t('bit', bin_index(), bits(Q))
    for m in PIECES: t(f'pq{m}', pq_index(f'pq{m}', m), Q)
    fs = faiss.IndexPQFastScan(D, 96, 4, faiss.METRIC_INNER_PRODUCT); fs.train(sample()); fs.add(np.asarray(X)); t('pq96x4 fast scan', fs, Q)
    out['pq96x4 fast scan']['recall alone'] = round(float(np.mean([len(set(a) & set(b)) / 10 for a, b in zip(fs.search(Q, 10)[1], T)])), 4); out['load at the end'] = os.getloadavg(); save('scan_times', out)
if __name__ == '__main__': {'learn': learn, 'score': score, 'time': times}[sys.argv[1]]()
