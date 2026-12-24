"""Times for one claim on the processor, 4 threads, and the bytes each kind of search keeps (PLAN.md, question 7). Needs enc.py's files.
  OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B timing.py      writes timing.json"""
import json, os, time, numpy as np, scipy.sparse as sp, torch, enc, ragw as W
s = W.scifact(); ids = list(s.texts); texts = list(s.texts.values()); qs = s.test[:200]; claims = [s.claims[q] for q in qs]; out = {'where': 'AMD Ryzen 9 9950X, 4 threads, other work running beside it; one claim at a time, 200 claims (rerankers 30)', 'ms': {}, 'store': {}}
def clock(f, xs, warm=5):
    for x in xs[:warm]: f(x)
    t = []
    for x in xs: a = time.perf_counter(); f(x); t.append(1000 * (time.perf_counter() - a))
    return [round(float(np.median(t)), 2), round(float(np.percentile(t, 10)), 2), round(float(np.percentile(t, 90)), 2)]
def put(n, v): out['ms'][n] = v; print(n, v, flush=True)
# words, as a sparse matrix like the sparse models': one row a word, one column an abstract, the BM25 weight in each cell
bm = W.BM25(s.texts); terms = {w: i for i, w in enumerate(sorted({w for t in texts for w in W.words(t)}))}; rows, cols, vals = [], [], []; N = len(texts); tok = [W.words(t) for t in texts]; ln = np.array([len(t) for t in tok]); avg = ln.mean(); from collections import Counter
df = Counter(w for t in tok for w in set(t))
for d, t in enumerate(tok):
    for w, n in Counter(t).items(): idf = np.log(1 + (N - df[w] + .5) / (df[w] + .5)); rows.append(terms[w]); cols.append(d); vals.append(idf * n * 1.9 / (n + .9 * (1 - .4 + .4 * ln[d] / avg)))
B = sp.csr_matrix((np.array(vals, np.float32), (rows, cols)), shape=(len(terms), N)); out['store']['bm25'] = {'entries': B.nnz, 'MB': round(8 * B.nnz / 1e6, 1)}
def add(M, k, w):
    x = np.zeros(N, np.float32)
    for i, v in zip(k, w): a, b = M.indptr[i], M.indptr[i + 1]; x[M.indices[a:b]] += v * M.data[a:b]
    return x
def bm25(c): t = [terms[w] for w in W.words(c) if w in terms]; x = add(B, t, [1.] * len(t)); return np.argsort(-x)[:100]
same = np.mean([ids[bm25(c)[0]] == bm.search(c, 1)[0][0] for c in claims]); out['bm25 matrix gives the same first abstract'] = float(same); put('bm25', clock(bm25, claims))
for n in ('minilm', 'bge'):
    m = W.encoder(n, 'cpu'); _, X = W.vectors('scifact', n, 'docs'); X = np.asarray(X, np.float32); q = [W.encode(m, [c], W.prefix(n)) for c in claims]
    put(f'{n}, encode', clock(lambda c: W.encode(m, [c], W.prefix(n)), claims)); put(f'{n}, compare', clock(lambda v: np.argsort(-(X @ np.asarray(v, np.float32).ravel()))[:100], q)); out['store'][n] = {'entries': N, 'MB': round(4 * X.size / 1e6, 1)}
for n in ('small', 'v2'):
    z = np.load(f'{enc.OUT}/scifact_{n}_docs.npz'); V, a = z['vectors'].astype(np.float32), z['start']; m = enc.load(n); q = [np.asarray(m.encode_query([c], show_progress_bar=False)[0], np.float32) for c in claims]; first = [np.sort(bm25(c)) for c in claims]
    put(f'{n}, encode', clock(lambda c: m.encode_query([c], show_progress_bar=False), claims)); put(f'{n}, whole library', clock(lambda v: np.argsort(-np.maximum.reduceat(v @ V.T, a[:-1], axis=1).sum(0))[:100], q))
    def few(x): v, f = x; P = np.concatenate([V[a[d]:a[d + 1]] for d in f]); c = np.cumsum([0] + [a[d + 1] - a[d] for d in f]); return np.argsort(-np.maximum.reduceat(v @ P.T, c[:-1], axis=1).sum(0))
    put(f'{n}, 100 abstracts', clock(few, list(zip(q, first)))); out['store'][n] = {'entries': int(a[-1]), 'MB': round(2 * V.size / 1e6, 1), 'bytes an abstract': round(2 * V.size / N)}
from sentence_transformers import CrossEncoder
ce = CrossEncoder(W.snapshot(**W.RERANKERS['ce-minilm']), device='cpu', max_length=512); put('small reranker, 100 abstracts', clock(lambda c: ce.predict([(c, texts[d]) for d in bm25(c)], batch_size=32, show_progress_bar=False), claims[:30], 1))
for n in ('splade', 'splade-doc'):
    M = sp.load_npz(f'{enc.OUT}/scifact_{n}_docs.npz').T.tocsr().astype(np.float32); m = enc.load(n); q = sp.load_npz(f'{enc.OUT}/scifact_{n}_claims.npz').tocsr()
    put(f'{n}, encode', clock(lambda c: m.encode_query([c], show_progress_bar=False), claims)); put(f'{n}, add up', clock(lambda i: np.argsort(-add(M, q[i].indices, q[i].data))[:100], list(range(200)))); out['store'][n] = {'entries': M.nnz, 'MB': round(8 * M.nnz / 1e6, 1)}
json.dump(out, open(f'{enc.H}/timing.json', 'w'), indent=1); print(out['store'], out['bm25 matrix gives the same first abstract'])
