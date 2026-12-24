"""The CR claim (212) and the cSMAC claim (1385) through every repair: places, cosines, titles. CPU. Writes out/example.json"""
from common import *
import search as Z
import torch; torch.set_num_threads(2)
s, S = sets(); A = answers('scifact'); R = json.load(open(BIG + '/runs_scifact.json')); w = json.load(open(W.path('gen', 'wren.json')))['answers']; did, X = W.vectors('scifact', 'minilm', 'docs'); V = np.load(BIG + '/vec_scifact_minilm.npz'); ids = S['300'] + S['260']; bm = W.BM25(s.texts); M = W.encoder('minilm'); out = {}
def pl(l, i): p = [l.index(d) + 1 for d in s.rel[i] if d in l]; return min(p) if p else None
for i in ('212', '1385', '539'):
    d = list(s.rel[i])[0]; j = ids.index(i); x = X[list(did).index(d)]; ws = Z.lines(A['wordings|' + i])
    o = out[i] = {'claim': s.claims[i], 'label': s.label(i), 'marked': [d, s.docs[d]['title']], 'rewrite': A['rewrite|' + i], 'wordings': ws, 'passage': A['hyde|' + i], 'place': {n: {k: pl(R[n][k][i], i) for k in R[n]} for n in R}, 'cosine with the marked abstract': {k: round(float(V[k][j] @ x), 3) for k in ('claim', 'rewrite', 'hyde alone', 'hyde + claim')}, 'cosine claim, passage': round(float(V['claim'][j] @ V['hyde alone'][j]), 3),
        'wordings, places': [[pl([d for d, _ in bm.search(t, 1000)], i), pl([d for d, _ in W.search(W.encode(M, [t]), X, did, 1000)[0]], i)] for t in [s.claims[i]] + ws], 'first three': {k: [[d, s.docs[d]['title'], d in s.rel[i]] for d in R['merged'][k][i][:3]] for k in ('claim', 'rewrite', 'hyde alone', 'hyde + claim')}, 'wren': {k: w[i][k]['answer'] for k in ('rrf-minilm', 'marked')}}
write('example', out); print(json.dumps(out['212'], indent=0, ensure_ascii=False)); print(out['1385']['place'], out['1385']['cosine with the marked abstract'], out['1385']['first three']['hyde alone'])
n = W.nfcorpus(); RN = json.load(open(BIG + '/runs_nfcorpus.json')); q = next(i for i in n.test if n.claims[i] == 'fenugreek'); f = lambda k: next((r for r, d in enumerate(RN['merged'][k][q], 1) if d in n.rel[q]), None); print('fenugreek', f('claim'), f('rewrite'), answers('nfcorpus')['rewrite|' + q])
