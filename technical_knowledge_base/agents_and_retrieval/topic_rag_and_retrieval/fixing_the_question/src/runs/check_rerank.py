"""Are the two reranker files whole? Every needed pair is there and has a score (an unscored one would be exactly 0.0). CPU."""
from common import *
s, S = sets(); R = json.load(open(BIG + '/runs_scifact.json'))
for which in ('claim', 'both'):
    x = {(i, d): v for i, d, v in json.load(open(f'{BIG}/rerank_{which}.json'))}; P = {(i, d) for g, names in (('300', list(R)), ('260', ['bm25', 'merged'])) for i in S[g] for n in names if which == 'claim' or n in ('bm25', 'merged') for k in (('claim', 'hyde + claim', 'wordings', 'rewrite') if which == 'claim' else ('claim',)) for d in R[n][k][i][:100]}
    print(which, len(P), 'needed', len(P - set(x)), 'missing', sum(v == 0 for v in x.values()), 'exact zeros')
