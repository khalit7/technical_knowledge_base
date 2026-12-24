"""After the reranker (Qwen3-Reranker-0.6B, the world's rerank_qwen.py). GPU, under the lock. Every pair is scored once: <BIG>/rerank_claim.json (it reads the claim) and rerank_both.json (it reads claim and passage). The test claims' pairs of the world's own run are taken over."""
from common import *
if __name__ == '__main__':
    import torch; torch.set_num_threads(4); import rerank_qwen
    s, S = sets(); R = json.load(open(BIG + '/runs_scifact.json')); H = answers('scifact'); rr = None
    old = {(q, d): x for q, d, x in json.load(open(W.path('rerank', 'qwen3-rr.json')))}
    def need(which):
        P = {}
        for g, names in (('300', list(R)), ('260', ['bm25', 'merged'])):
            for i in S[g]:
                for n in names:
                    for k in (('claim', 'hyde + claim', 'wordings', 'rewrite') if which == 'claim' else ('claim',)):
                        if which == 'both' and n not in ('bm25', 'merged'): continue
                        for d in R[n][k][i][:100]: P[(i, d)] = 1
        return list(P)
    for which in ('claim', 'both'):
        p = f'{BIG}/rerank_{which}.json'
        if os.path.exists(p): continue
        P = need(which); sc = {x: old[x] for x in P if which == 'claim' and x in old}; todo = [x for x in P if x not in sc]; print(which, len(P), 'pairs,', len(todo), 'to score', flush=True); rr = rr or rerank_qwen.Reranker()
        v = rr.score([(s.claims[i] if which == 'claim' else s.claims[i] + ' ' + H['hyde|' + i], s.texts[d]) for i, d in todo], log=True); sc.update(zip(todo, v)); json.dump([[i, d, x] for (i, d), x in sc.items()], open(p, 'w'))
