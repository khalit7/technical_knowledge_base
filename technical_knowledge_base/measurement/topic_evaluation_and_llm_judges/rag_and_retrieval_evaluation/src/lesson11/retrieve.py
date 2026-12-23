"""Lesson 11, step 1: wren's retrievers on SciFact (BEIR test = SciFact dev, 300 claims, 5,183 abstracts).
BM25 the way the old page ran it (src/beir_run.py: title + text as one field, Lucene English stopwords, Porter stemmer,
k1 = 0.9, b = 0.4, Lucene idf), the dense run from dense.py (all-MiniLM-L6-v2, cosine), and their reciprocal rank
fusion (k = 60) of their top 1,000 lists. Writes the top 100 of every claim per system to $L11/runs/scifact_runs.json and the summary metrics
(trec_eval definitions, as beir_run.py) to out/retrieval.json.
Usage: L11=~/kb_data/evaluation/l11 $L11/venv/bin/python retrieve.py   (after dense.py)"""
import json, os, re, math, sys
import numpy as np, scipy.sparse as sp
from nltk.stem import PorterStemmer
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
B = f'{L11}/data/beir/scifact'
HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set('a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with'.split())
ps = PorterStemmer(); _c = {}
def stem(w):
    s = _c.get(w)
    if s is None: s = _c[w] = ps.stem(w)
    return s
def toks(t): return [stem(w) for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP]

C = [json.loads(l) for l in open(f'{B}/corpus.jsonl')]
Q = {}
for l in open(f'{B}/queries.jsonl'):
    q = json.loads(l); Q[q['_id']] = q['text']
qrels = {}
for i, l in enumerate(open(f'{B}/qrels/test.tsv')):
    if i == 0: continue
    a, b, s = l.rstrip('\n').split('\t')
    if int(s) > 0: qrels.setdefault(a, {})[b] = int(s)
qids = [q for q in Q if q in qrels]

def bm25(k1=0.9, b=0.4, depth=1000):
    docs = [toks((d.get('title') or '') + ' ' + d['text']) for d in C]
    vocab = {}; rows, cols, vals = [], [], []
    for i, ts in enumerate(docs):
        tf = {}
        for t in ts: tf[t] = tf.get(t, 0) + 1
        for t, c in tf.items():
            j = vocab.setdefault(t, len(vocab)); rows.append(i); cols.append(j); vals.append(c)
    N = len(docs)
    M = sp.coo_matrix((np.array(vals, float), (rows, cols)), shape=(N, len(vocab)))
    dl = np.array([len(t) for t in docs], float); avg = dl.mean()
    df = np.bincount(cols, minlength=len(vocab)).astype(float)
    idf = np.log(1 + (N - df + 0.5) / (df + 0.5))
    W = sp.csr_matrix((M.data * (k1 + 1) / (M.data + k1 * (1 - b + b * dl[M.row] / avg)) * idf[M.col], (M.row, M.col)), shape=M.shape).tocsc()
    out = {}
    for q in qids:
        js = [vocab[t] for t in toks(Q[q]) if t in vocab]
        s = np.asarray(W[:, js].sum(axis=1)).ravel() if js else np.zeros(N)
        top = np.argsort(-s, kind='stable')[:depth]
        out[q] = [C[i]['_id'] for i in top if s[i] > 0]
    return out

def rrf(a, b, k=60, depth=100):
    out = {}
    for q in a:
        sc = {}
        for lst in (a[q], b[q]):
            for r, d in enumerate(lst): sc[d] = sc.get(d, 0) + 1 / (k + r + 1)
        out[q] = [d for d, _ in sorted(sc.items(), key=lambda x: -x[1])][:depth]
    return out

def metrics(run):
    agg = {}
    def add(k, v): agg.setdefault(k, []).append(v)
    for q in qids:
        rel = qrels[q]; ids = run[q]; g = [rel.get(d, 0) for d in ids]
        dcg = sum(x / math.log2(i + 2) for i, x in enumerate(g[:10]))
        idcg = sum(x / math.log2(i + 2) for i, x in enumerate(sorted(rel.values(), reverse=True)[:10]))
        first = next((i + 1 for i, x in enumerate(g) if x > 0), None)
        add('ndcg@10', dcg / idcg); add('mrr@10', 1 / first if first and first <= 10 else 0.0)
        for k in (1, 3, 5, 10, 20, 100):
            add(f'recall@{k}', sum(1 for x in g[:k] if x > 0) / len(rel)); add(f'hit@{k}', float(any(x > 0 for x in g[:k])))
            add(f'p@{k}', sum(1 for x in g[:k] if x > 0) / k)
    return {k: round(float(np.mean(v)), 4) for k, v in agg.items()}

if __name__ == '__main__':
    dense = json.load(open(f'{L11}/runs/dense_minilm.json'))
    full = {'bm25': bm25(), 'dense': {q: dense[q][:1000] for q in qids}}   # fused at depth 1,000, as beir_run.py did
    runs = {'bm25': {q: v[:100] for q, v in full['bm25'].items()}, 'dense': {q: v[:100] for q, v in full['dense'].items()},
            'hybrid': rrf(full['bm25'], full['dense'])}
    os.makedirs(f'{L11}/runs', exist_ok=True)
    json.dump({'qids': qids, 'runs': runs}, open(f'{L11}/runs/scifact_runs.json', 'w'))
    res = {k: metrics(r) for k, r in runs.items()}
    old = json.load(open(f'{HERE}/../inputs/beir_summary.json'))['scifact']['systems']
    for k, o in (('bm25', 'bm25_lucene'), ('dense', 'dense_minilm'), ('hybrid', 'hybrid_rrf')):
        print(k, 'nDCG@10', res[k]['ndcg@10'], 'old', old[o]['ndcg@10'], ' R@100', res[k]['recall@100'], 'old', old[o]['recall@100'])
    json.dump({'set': 'SciFact (BEIR test)', 'claims': len(qids), 'docs': len(C), 'systems': res}, open(f'{HERE}/out/retrieval.json', 'w'), indent=1)
