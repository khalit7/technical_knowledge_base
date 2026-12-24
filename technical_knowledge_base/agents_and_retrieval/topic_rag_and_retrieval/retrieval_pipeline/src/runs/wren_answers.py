"""wren on the merged lists (PLAN.md, question 8). GPU, a few minutes, under a card's lock:
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=1 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B wren_answers.py [count]
Writes $RAGW/../l7/wren_l7.json (every answer) and wren_answers.json (counts); "count" counts again without the model."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [H, f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, ragw as W, fuse, training_claims as TC
s = W.scifact(); new = TC.sets()[2]; G = W.path('..', 'l7', 'wren_l7.json'); old = json.load(open(W.path('gen', 'wren.json')))['answers']; train = json.load(open(W.path('gen', 'wren_train.json')))['answers']; Wt = json.load(open(f'{H}/out.json'))['weight']['minilm']['chosen on the 320']
P = lambda i: [(s.docs[d]['title'], s.docs[d]['text']) for d in i]; three = lambda l: [d for d, _ in l[:3]]
if sys.argv[1:] != ['count']:
    import torch
    torch.set_num_threads(4); B, M, J = (W.run('scifact', n) for n in ('bm25', 'minilm', 'rrf-minilm')); jobs = []; bm = W.BM25(s.texts)
    d, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; NB = {q: bm.search(s.claims[q], 1000) for q in new}; NM = dict(zip(new, W.search(Q[[at[q] for q in new]], X, d, 1000)))
    for q in s.test:
        for k, i in (('bm25', three(B[q])), ('minilm', three(M[q])), ('weighted', three(fuse.weighted(dict(B[q]), dict(M[q]), Wt))), ('marked', list(s.rel[q])[:3])): jobs.append((q, k, i, W.prompt(s.claims[q], P(i), 3)))
    for k in ('rrf', 'weighted'):
        for q in new: i = three(W.rrf([[x for x, _ in NB[q]], [x for x, _ in NM[q]]]) if k == 'rrf' else fuse.weighted(dict(NB[q]), dict(NM[q]), Wt)); jobs.append((q, k, i, W.prompt(s.claims[q], P(i), 3)))
    assert all(old[q][k]['ids'] == i for q, k, i, _ in jobs if q in old and k != 'weighted' and k != 'rrf') and all(train[q]['bm25']['ids'] == three(NB[q]) for q in new)
    out = {q: {} for q in s.test + new}; w = W.Wren()
    for a in range(0, len(jobs), 240):
        for (q, k, i, _), r in zip(jobs[a:a + 240], w.answer([j[3] for j in jobs[a:a + 240]])): out[q][k] = {'ids': i, **r}
        json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'w': Wt, 'done': min(a + 240, len(jobs)), 'of': len(jobs), 'answers': out}, open(G, 'w'), ensure_ascii=False); print('saved', a + 240, flush=True)
F = json.load(open(G)); assert F['done'] == F['of']; n = F['answers']; A = s.answerable; v = lambda x: W.verdict(x['answer'])
V = {'bm25': {**{q: old[q]['bm25'] for q in s.test}, **{q: train[q]['bm25'] for q in new}}, 'rrf': {**{q: old[q]['rrf-minilm'] for q in s.test}, **{q: n[q]['rrf'] for q in new}}, 'weighted': {q: n[q]['weighted'] for q in s.test + new}, 'minilm': {q: old[q]['minilm'] for q in s.test}}
ok = {k: {q: v(x) == s.label(q) for q, x in d.items()} for k, d in V.items()}
def draws(C):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in C:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; j = np.array([j.setdefault(top(('q', q)), len(j)) for q in C]); k = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
res = {'right': {}, 'paired': {}, 'answered again, verdicts that differ of 300': {k: sum(v(old[q][k]) != v(n[q][k]) for q in s.test) for k in ('bm25', 'minilm', 'marked')}, 'the same three abstracts, weighted and rrf, of the 188': sum(set(V['weighted'][q]['ids']) == set(V['rrf'][q]['ids']) for q in A)}
for name, C in (('188', A), ('300', s.test), ('320', new)):
    D = draws(C); res['right'][name] = {k: {'right': sum(ok[k][q] for q in C), 'supported right': sum(ok[k][q] for q in C if s.label(q) == 'SUPPORT'), 'contradicted right': sum(ok[k][q] for q in C if s.label(q) == 'CONTRADICT'), 'unable': sum(v(V[k][q]) == 'NEI' for q in C)} for k in ok if all(q in ok[k] for q in C)}
    for b, a in (('rrf', 'bm25'), ('weighted', 'bm25'), ('weighted', 'rrf')):
        x = np.array([float(ok[b][q]) - float(ok[a][q]) for q in C]); y = D @ x / D.sum(1); p = W.paired(np.zeros(len(x)), x); res['paired'].setdefault(name, {})[f'{b} minus {a}'] = {'diff': round(float(x.mean()), 4), 'plain': [p['low'], p['high']], 'linked': [round(float(np.percentile(y, z)), 4) for z in (2.5, 97.5)], 'gained': int((x > 0).sum()), 'lost': int((x < 0).sum())}
json.dump(res, open(f'{H}/wren_answers.json', 'w'), indent=1); print(json.dumps(res, indent=1))
