"""Where the two opening abstracts stand when the first 10, 20 or 100 of the merged list are put in order; read from the saved vectors and scores, nothing is run again. Looked at after the second review.
  HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/rag/venv/bin/python -B places.py      writes places.json"""
import json, numpy as np, enc, ragw as W
z = [np.load(f'{enc.OUT}/scifact_small_{w}.npz') for w in ('docs', 'claims')]; di, qi = [json.load(open(f'{enc.OUT}/scifact_{w}_ids.json')) for w in ('docs', 'claims')]; a, b = z[0]['start'], z[1]['start']; J = W.run('scifact', 'rrf-minilm'); out = {}; REL = W.scifact().rel
for c, d in (('1379', '27123743'), ('1024', '5373138')):
    l = [x for x, _ in J[c]][:100]; i = qi.index(c); q = z[1]['vectors'][b[i]:b[i + 1]].astype(np.float32); at = {x: di.index(x) for x in l}; S = {'ColBERT-small': {x: float((q @ z[0]['vectors'][a[j]:a[j + 1]].astype(np.float32).T).max(1).sum()) for x, j in at.items()}}
    for n, w in (('small reranker', 'ce-minilm'), ('large reranker', 'qwen3-rr')): S[n] = {y: v for x, y, v in json.load(open(W.path('rerank', w + '.json'))) if x == c}
    r = sorted(l[:10], key=lambda x: -S['large reranker'][x]); other = [r.index(x) + 1 for x in r if x in REL[c] and x != d]
    out[c] = {'other marked abstracts, large reranker over 10': other, 'merged list': l.index(d) + 1, **{n: {str(K): (sorted(l[:K], key=lambda x: -s[x]) + l[K:]).index(d) + 1 for K in (10, 20, 100)} for n, s in S.items()}}
json.dump(out, open(f'{enc.H}/places.json', 'w'), indent=1); print(out)
