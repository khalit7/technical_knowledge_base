"""Step 6. wren answers the 300 test claims from memory (no passages) and from passages: BM25's top 3, MiniLM's, the fusion's, and the marked abstracts alone.
The passage prompts run in lesson 11's order and batches (24), so that its published answers come back word for word; the comparison is in the output.
Then with no way out ("Unable to answer" is not offered): from memory, BM25's top 3, the marked abstracts. Greedy, bfloat16. GPU, about 10 minutes, under the lock (see embed.py).
Writes $RAGW/gen/wren.json {claim id: {how: {ids, answer, prompt_tokens}}}; what is already there is kept, so delete the file to run all again. analyse.py counts. Usage: CUDA_VISIBLE_DEVICES=1 $P answers.py"""
import json, os, torch, ragw as W
torch.set_num_threads(4); s = W.scifact(); R = {k: W.run('scifact', v) for k, v in (('bm25', 'bm25'), ('minilm', 'minilm'), ('rrf-minilm', 'rrf-minilm'))}; jobs = []; P = lambda ids: [(s.docs[d]['title'], s.docs[d]['text']) for d in ids]
L = os.path.expanduser('~/kb_data/evaluation/l11'); old = json.load(open(f'{L}/gen/7b.json'))['answers'] if os.path.exists(f'{L}/gen/7b.json') else {}
for q in s.test:
    for k in R: ids = [d for d, _ in R[k][q][:3]]; jobs.append((q, k, ids, W.prompt(s.claims[q], P(ids), 3)))
    ids = list(s.rel[q])[:3]; jobs.append((q, 'marked', ids, W.prompt(s.claims[q], P(ids), 3)))
def forced(p):
    q = p.replace('"Supported", "Contradicted" or "Unable to answer"', '"Supported" or "Contradicted"').replace('"Supported", "Contradicted" or "Unable to answer based on given passages"', '"Supported" or "Contradicted"'); assert q != p and 'Unable' not in q.split('passage 1:')[0]
    return q
batches = [[(q, 'memory', [], W.prompt(s.claims[q])) for q in s.test], [(q, 'memory, forced', [], forced(W.prompt(s.claims[q]))) for q in s.test], jobs,
           [(q, 'bm25, forced', ids, forced(p)) for q, k, ids, p in jobs if k == 'bm25'], [(q, 'marked, forced', ids, forced(p)) for q, k, ids, p in jobs if k == 'marked']]
G = W.path('gen', 'wren.json'); os.makedirs(W.path('gen'), exist_ok=True); out = json.load(open(G))['answers'] if os.path.exists(G) else {q: {} for q in s.test}; w = None
for batch in batches:
    if all(k in out[q] for q, k, _, _ in batch): print('kept:', batch[0][1]); continue
    w = w or W.Wren()
    for (q, k, ids, _), a in zip(batch, w.answer([j[3] for j in batch])): out[q][k] = {'ids': ids, **a}
    json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'prompt from memory': W.prompt('...'), 'answers': out}, open(G, 'w'), ensure_ascii=False)
for a, b in (('bm25', 'bm25'), ('dense', 'minilm'), ('hybrid', 'rrf-minilm'), ('oracle', 'marked')):
    if old: print(b, 'the same passages', sum(old[q][a]['ids'] == out[q][b]['ids'] for q in s.test), 'the same answer', sum(old[q][a]['answer'] == out[q][b]['answer'] for q in s.test), 'the same verdict', sum(W.verdict(old[q][a]['answer']) == W.verdict(out[q][b]['answer']) for q in s.test), 'of 300')
