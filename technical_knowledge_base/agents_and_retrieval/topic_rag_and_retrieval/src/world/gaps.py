"""Why Qwen3-Embedding's recall@100 on NFCorpus is 0.014 under the published one: the same model with one setting changed at a time. GPU, 4 minutes, under the lock (see embed.py). Writes out/gaps.json."""
import torch, ragw as W
s = W.nfcorpus(); out = {'published (MTEB)': {'ndcg@10': 0.36709, 'recall@10': 0.1787, 'recall@100': 0.34117, 'mrr@10': 0.56316}}
def go(name, dtype=torch.float32, max_len=1024, prefix=W.prefix('qwen3', 'nfcorpus'), text=lambda d: (d['title'] + ' ' + d['text']).strip()):
    m = W.encoder('qwen3', 'cuda', dtype); m.max_seq_length = max_len; X = W.encode(m, [text(d) for d in s.docs.values()], '', 16); Q = W.encode(m, [s.claims[q] for q in s.test], prefix); del m; torch.cuda.empty_cache()
    r = W.evaluate(dict(zip(s.test, W.search(Q, X, list(s.docs)))), s.rel, s.test); out[name] = {k: r[k] for k in ('ndcg@10', 'recall@10', 'recall@100', 'mrr@10')}; print(name, out[name], flush=True)
go('ours'); go('documents cut at 8,192 tokens, not 1,024', max_len=8192); go('float16', dtype=torch.float16); go('a space after "Query:"', prefix=W.prefix('qwen3', 'nfcorpus') + ' '); go('the instruction for web search', prefix='Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:'); go('no instruction', prefix=''); go('text without the title', text=lambda d: d['text'])
W.write('gaps', out)
