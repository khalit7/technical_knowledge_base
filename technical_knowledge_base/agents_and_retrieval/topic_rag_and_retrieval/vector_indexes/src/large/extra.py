"""Step 5 (24 December 2026, after the first review). usage: python -B extra.py build | memory | search | quality | wren
build:   4,096 cells on the million, 4 threads, trained on 64 vectors for each centre (what flat_ivf.py used) and on Faiss's default, 256; three builds each, alternating.
memory:  what a program holds beside the 1,536 MB of vectors after it has loaded the index from its file.
search:  recall, comparisons and time of the default-trained index; at which place in the order of the centres the neighbours' cells stand (the index of flat_ivf.py).
quality: ANN recall against marked paragraphs found at high recall, for IVF (flat_ivf.py's index) and HNSW (ids written by graph.cpp).
wren:    exact search over the 5,183 vectors with 1 and with 4 threads, one claim at a time and 300 together.   Writes out/extra_<step>.json."""
import json, os, sys, time, numpy as np, faiss
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); D, K, NQ, N = 384, 10, 1000, 1_000_000; step = sys.argv[1]
load = lambda: [round(x, 1) for x in os.getloadavg()]; med = lambda v: sorted(v)[len(v) // 2]; out = {'faiss': faiss.__version__, 'load before': load()}
def rss(): return next(int(l.split()[1]) for l in open('/proc/self/status') if l.startswith('VmRSS')) * 1024 / 1e6
docs = lambda: np.fromfile(f'{L5}/docs.f32', np.float32).reshape(-1, D)[:N]; Q = np.fromfile(f'{L5}/queries.f32', np.float32, NQ * D).reshape(-1, D)
def make(X, per):
    ix = faiss.IndexIVFFlat(faiss.IndexFlatIP(D), D, 4096, faiss.METRIC_INNER_PRODUCT); ix.cp.max_points_per_centroid = per; ix.cp.seed = 5
    if per == 64: ix.cp.min_points_per_centroid = 5
    a = time.perf_counter(); ix.train(X); b = time.perf_counter(); ix.add(X); return ix, round(b - a, 2), round(time.perf_counter() - b, 2)
if step == 'build':
    faiss.omp_set_num_threads(4); X = docs(); assert faiss.IndexIVFFlat(faiss.IndexFlatIP(D), D, 4096).cp.max_points_per_centroid == 256; runs = []
    for rep in range(3):
        for per in (64, 256):
            l = load(); ix, t, a = make(X, per); runs.append(dict(points_per_centre=per, train_s=t, add_s=a, total_s=round(t + a, 1), load=l)); print(runs[-1], flush=True)
            if rep == 0: faiss.write_index(ix, f'{L5}/ivf4096_{per}.faiss')
    out.update(threads=4, runs=runs, median_s={str(p): med([r['total_s'] for r in runs if r['points_per_centre'] == p]) for p in (64, 256)})
if step == 'memory':
    a = rss(); ix = faiss.read_index(f'{L5}/ivf4096_64.faiss'); b = rss(); out['ivf_MB_beside_the_vectors'] = round(b - a - N * D * 4 / 1e6); out['ivf_file_MB_beside_the_vectors'] = round((os.path.getsize(f'{L5}/ivf4096_64.faiss') - N * D * 4) / 1e6, 1)
if step == 'search':
    faiss.omp_set_num_threads(1); T = np.load(f'{L5}/truth_1000000.npy')[:NQ, :K]; ix = faiss.read_index(f'{L5}/ivf4096_256.faiss'); out['default'] = []
    for z in (64, 128, 256, 512, 1024):
        p = faiss.SearchParametersIVF(nprobe=z); faiss.cvar.indexIVF_stats.reset(); I = ix.search(Q, K, params=p)[1]; nd = faiss.cvar.indexIVF_stats.ndis / NQ + 4096; ts = []
        for _ in range(3):
            s = time.perf_counter(); [ix.search(Q[i:i + 1], K, params=p) for i in range(200)]; ts.append((time.perf_counter() - s) / 200 * 1e3)
        out['default'].append(dict(nprobe=z, recall=round(float(np.mean([len(set(a) & set(b)) / K for a, b in zip(I, T)])), 4), distances=round(nd, 1), ms=round(med(ts), 3))); print(out['default'][-1], flush=True)
    ix = faiss.read_index(f'{L5}/ivf4096_64.faiss'); X = docs(); C = ix.quantizer; order = np.argsort(C.search(Q, 4096)[1], 1); cell = C.search(X[T.ravel()], 1)[1].reshape(NQ, K); rk = np.take_along_axis(order, cell, 1) + 1
    out['place of the cell of a true neighbour among the centres'] = dict(median=int(np.median(rk)), p75=int(np.percentile(rk, 75)), p90=int(np.percentile(rk, 90)), p95=int(np.percentile(rk, 95)), farthest_of_ten_median=int(np.median(rk.max(1))), rank1=round(float((rk == 1).mean()), 4))
    for z in (32, 256, 1024): np.save(f'{L5}/ivf4096_np{z}_x.npy', ix.search(Q, K, params=faiss.SearchParametersIVF(nprobe=z))[1])
if step == 'quality':
    import pandas as pd
    q = json.load(open(f'{L5}/queries.json')); row = {d: i for i, d in enumerate(pd.read_parquet(f'{L5}/sample.parquet', columns=['_id'])['_id'])}; T = np.load(f'{L5}/truth_1000000.npy')[:NQ, :K]; gold = [[row[d] for d in q['rel'][a]] for a in q['queries'][:NQ]]
    idx = np.random.default_rng(0).integers(0, NQ, (10000, NQ)); ex = np.array([np.mean([g in r for g in gs]) for gs, r in zip(gold, T)]); out['exact'] = float(ex.mean()); out['runs'] = []
    for name, R in [(f'ivf nprobe {z}', np.load(f'{L5}/ivf4096_np{z}_x.npy')) for z in (32, 256, 1024)] + [(f'hnsw ef {e}', np.fromfile(f'{L5}/hnsw_ids_{e}.i32', np.int32).reshape(NQ, K)) for e in (80, 160, 400, 640, 1000)]:
        s = np.array([np.mean([g in r for g in gs]) for gs, r in zip(gold, R)]); d = ex - s; b = d[idx].mean(1) * 100
        out['runs'].append(dict(run=name, ann=round(float(np.mean([len(set(a) & set(b_)) / K for a, b_ in zip(R, T)])), 4), marked=round(float(s.mean()), 4), loss=round(float(d.mean()) * 100, 2), loss95=[round(float(v), 2) for v in np.percentile(b, [2.5, 97.5])])); print(out['runs'][-1])
if step == 'wren':
    sys.path.insert(0, HERE + '/../../../src/world'); import ragw as W
    V = W.vectors('scifact', 'minilm', 'docs')[1]; C = W.vectors('scifact', 'minilm', 'claims')[1][:300]; f = faiss.IndexFlatIP(D); f.add(V)
    for t in (1, 4):
        faiss.omp_set_num_threads(t); one, all_ = [], []; f.search(C, K)
        for _ in range(9):
            s = time.perf_counter(); [f.search(C[i:i + 1], K) for i in range(300)]; one.append((time.perf_counter() - s) / 300 * 1e3); s = time.perf_counter(); f.search(C, K); all_.append((time.perf_counter() - s) / 300 * 1e3)
        out[f'{t} thread{"s" * (t > 1)}'] = dict(one_at_a_time_ms=round(med(one), 3), together_ms=round(med(all_), 3))
out['load after'] = load(); json.dump(out, open(f'{HERE}/out/extra_{step}.json', 'w'), indent=1); print(json.dumps(out))
