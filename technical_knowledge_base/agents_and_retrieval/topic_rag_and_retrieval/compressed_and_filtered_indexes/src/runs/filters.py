"""Which paragraphs are allowed, and the ten nearest among them (exact), for walk.cpp. Writes $L6/f_<name>_{attr,want,truth}.i32 and out/filters.json.
share_<p>: every paragraph gets an owner at random, 100/p owners; question i may see one of them, drawn at random. topic_own / topic_other: 100 owners by subject (k-means cells); the question's own cell, or another one at random.
year: paragraphs whose first year in the text is 2010 or later. dead_<p>: p percent deleted at random: "allowed" are the live ones.   usage: python -B filters.py"""
import json, os, re, numpy as np, faiss
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6'))
N, D, NQ = 1_000_000, 384, 1000; faiss.omp_set_num_threads(4); X = np.fromfile(f'{L5}/docs.f32', np.float32).reshape(N, D); Q = np.fromfile(f'{L5}/queries.f32', np.float32, NQ * D).reshape(-1, D); rng = np.random.default_rng(7); out = {}
def keep(name, attr, want):
    attr = attr.astype(np.int32); want = want.astype(np.int32); T = np.full((NQ, 10), -1, np.int32); sizes = []
    for w in np.unique(want):
        ids = np.where(attr == w)[0]; qs = np.where(want == w)[0]; f = faiss.IndexFlatIP(D); f.add(X[ids]); I = f.search(Q[qs], min(10, len(ids)))[1]; T[qs, :I.shape[1]] = ids[I]; sizes += [len(ids)] * len(qs)
    attr.tofile(f'{L6}/f_{name}_attr.i32'); want.tofile(f'{L6}/f_{name}_want.i32'); T.tofile(f'{L6}/f_{name}_truth.i32')
    out[name] = dict(allowed_mean=round(float(np.mean(sizes)), 1), share=round(float(np.mean(sizes)) / N, 5), smallest=int(min(sizes)), largest=int(max(sizes))); print(name, out[name], flush=True)
order = rng.permutation(N)
for p in (0.1, 0.5, 1, 2, 5, 10, 20, 50):
    k = round(100 / p); keep(f'share_{p}', order % k, rng.integers(0, k, NQ))
km = faiss.Kmeans(D, 100, niter=20, seed=5, spherical=True); km.train(X[rng.choice(N, 100_000, replace=False)]); cell = km.index.search(X, 1)[1].ravel(); own = km.index.search(Q, 1)[1].ravel(); keep('topic_own', cell, own); keep('topic_other', cell, (own + rng.integers(1, 100, NQ)) % 100)
import pandas as pd
t = pd.read_parquet(f'{L5}/sample.parquet', columns=['text'])['text'].fillna(''); y = t.str.extract(r'\b(1[0-9]{3}|20[0-2][0-9])\b')[0].fillna('0').astype(int).to_numpy(); out['paragraphs with a year'] = int((y > 0).sum())
keep('year', (y >= 2010).astype(int), np.ones(NQ, int))
for p in (10, 30, 50): keep(f'dead_{p}', (rng.random(N) >= p / 100).astype(int), np.ones(NQ, int))
X[np.fromfile(f'{L6}/f_dead_50_attr.i32', np.int32) == 1].tofile(f'{L6}/live50.f32')
json.dump(out, open(f'{HERE}/out/filters.json', 'w'), indent=1); print('done')
