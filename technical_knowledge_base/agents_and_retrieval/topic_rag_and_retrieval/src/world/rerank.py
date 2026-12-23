"""Step 5. Two rerankers over the top 100 of BM25, of Qwen3-Embedding and of the fusion of BM25 and MiniLM. Every pair is scored once and kept ($RAGW/rerank), then runs and out/rerank.json.
GPU, 5 minutes, under the lock (see embed.py); with the kept scores there, seconds on the CPU. Usage: CUDA_VISIBLE_DEVICES=1 $P rerank.py"""
import json, os, torch, ragw as W
torch.set_num_threads(4); s = W.scifact(); qs = s.test; first = {n: W.run('scifact', n) for n in ('bm25', 'qwen3', 'rrf-minilm')}; os.makedirs(W.path('rerank'), exist_ok=True)
pairs = [(q, d) for q in qs for d in dict.fromkeys(d for r in first.values() for d, _ in r[q][:100])]; print(len(pairs), 'pairs', flush=True)
def ce(name):
    from sentence_transformers import CrossEncoder
    m = CrossEncoder(W.snapshot(**W.RERANKERS[name]), device='cuda', max_length=512, activation_fn=torch.nn.Identity())
    return [float(x) for x in m.predict([(s.claims[q], s.texts[d]) for q, d in pairs], batch_size=128, show_progress_bar=False)]
def qwen(name):
    import rerank_qwen; return rerank_qwen.Reranker().score([(s.claims[q], s.texts[d]) for q, d in pairs], log=True)
res = {'pairs scored': len(pairs), 'all': {}, 'answerable': {}}
for name, f in (('ce-minilm', ce), ('qwen3-rr', qwen)):
    p = W.path('rerank', name + '.json')
    if not os.path.exists(p): v = f(name); json.dump([[q, d, x] for (q, d), x in zip(pairs, v)], open(p, 'w'))
    sc = {}
    for q, d, x in json.load(open(p)): sc.setdefault(q, {})[d] = x
    for a, r in first.items():
        for depth in (30, 100):
            v = {q: sorted(((d, sc[q][d]) for d, _ in r[q][:depth]), key=lambda x: -x[1]) for q in qs}; k = f'{a}+{name}' + ('' if depth == 100 else '-30'); W.save_run('scifact', k, v)
            for g, c in (('all', qs), ('answerable', s.answerable)): res[g][k] = W.evaluate(v, s.rel, c)
            print(k, {m: res['all'][k][m] for m in ('ndcg@10', 'mrr@10', 'hit@3', 'recall@10', 'recall@100')}, flush=True)
def N(n): r = W.run('scifact', n); return [W.one([d for d, _ in r[q]], s.rel[q])['ndcg@10'] for q in qs]
res['paired nDCG@10'] = {f'{b} minus {a}': W.paired(N(a), N(b)) for a, b in (('bm25', 'bm25+ce-minilm'), ('bm25', 'bm25+qwen3-rr'), ('qwen3', 'qwen3+ce-minilm'), ('qwen3', 'qwen3+qwen3-rr'), ('rrf-minilm', 'rrf-minilm+ce-minilm'), ('rrf-minilm', 'rrf-minilm+qwen3-rr'))}
W.write('rerank', res)
