"""Step 4. Search by words, by meaning (exact) and both: runs of the top 1,000 in $RAGW/runs, metrics in out/retrieval.json. CPU, 1 minute.
Compares BM25, MiniLM and their fusion with the runs of lesson 11 of the evaluation course, list by list. Usage: $P retrieve.py"""
import json, os, re, ragw as W
def old_setup_bm25(texts):
    """The BM25 of ../data (nDCG@10 0.679): bm25s's 33 stopwords and word pattern (two letters or more), Snowball stems, k1 = 1.2, b = 0.75."""
    import Stemmer; sn = Stemmer.Stemmer('english'); from bm25s.stopwords import STOPWORDS_EN; stop = set(STOPWORDS_EN)
    return W.BM25(texts, 1.2, 0.75, lambda t: sn.stemWords([w for w in re.findall(r'(?u)\b\w\w+\b', t.lower()) if w not in stop]))
out = {}
for s in (W.scifact(), W.nfcorpus()):
    bm = W.BM25(s.texts); qs = s.test; r = {'bm25': {q: bm.search(s.claims[q], 1000) for q in qs}}
    ob = old_setup_bm25(s.texts); r['bm25-old-setup'] = {q: ob.search(s.claims[q], 1000) for q in qs}
    for name in W.EMBEDDERS:
        ids, X = W.vectors(s.name, name, 'docs'); cids, Q = W.vectors(s.name, name, 'claims'); at = {c: i for i, c in enumerate(cids)}
        assert ids == list(s.docs); r[name] = dict(zip(qs, W.search(Q[[at[q] for q in qs]], X, ids)))
    for name in W.EMBEDDERS: r['rrf-' + name] = {q: W.rrf([[d for d, _ in r['bm25'][q]], [d for d, _ in r[name][q]]]) for q in qs}
    out[s.name] = {'all': {}, 'answerable': {}}
    for k, v in r.items():
        W.save_run(s.name, k, v); out[s.name]['all'][k] = W.evaluate(v, s.rel, qs)
        if s.name == 'scifact': out[s.name]['answerable'][k] = W.evaluate(v, s.rel, s.answerable)
        print(s.name, k, {m: out[s.name]['all'][k][m] for m in ('ndcg@10', 'mrr@10', 'hit@3', 'recall@10', 'recall@100')}, flush=True)
    if s.name == 'scifact':
        out[s.name]['paired nDCG@10'] = {f'{b} minus {a}': W.paired(*[[W.one([d for d, _ in r[x][q]], s.rel[q])['ndcg@10'] for q in qs] for x in (a, b)]) for a, b in (('bm25', 'minilm'), ('bm25', 'bge'), ('bm25', 'qwen3'), ('bm25', 'rrf-minilm'), ('minilm', 'rrf-minilm'), ('bge', 'rrf-bge'), ('qwen3', 'rrf-qwen3'))}
        L = os.path.expanduser('~/kb_data/evaluation/l11/runs/scifact_runs.json')
        if os.path.exists(L):
            o = json.load(open(L))['runs']; same = {}
            for a, b in (('bm25', 'bm25'), ('dense', 'minilm'), ('hybrid', 'rrf-minilm')): same[b] = {f'top {k} the same list': sum([d for d, _ in r[b][q]][:k] == o[a][q][:k] for q in qs) for k in (3, 10, 100)}
            out[s.name]['against lesson 11 (of 300 claims)'] = same; print(same)
W.write('retrieval', out)
