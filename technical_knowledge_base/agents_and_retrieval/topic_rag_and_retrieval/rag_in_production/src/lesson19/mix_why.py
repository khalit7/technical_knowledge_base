"""Why do the counts of mix.py fall as they do? First random order only. CPU, seconds.  python -B mix_why.py   writes out/mix_why.json
For each share of new vectors: the claims with at least one marked abstract among the vectors of the question's own model, how many of those are found, and how many of the first three places go to such vectors."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../../../src/world')
import numpy as np, ragw as W
s = W.scifact(); ids, A = W.vectors('scifact', 'minilm', 'docs'); _, B = W.vectors('scifact', 'bge', 'docs'); qi, QA = W.vectors('scifact', 'minilm', 'claims'); _, QB = W.vectors('scifact', 'bge', 'claims')
at = {x: i for i, x in enumerate(qi)}; T = s.answerable; J = [at[c] for c in T]; out = {'claims': len(T), 'claims with more than one marked abstract': sum(len(s.rel[c]) > 1 for c in T)}
for f in (1, 5, 9):
    m = np.random.default_rng(0).permutation(len(ids))[:round(f / 10 * len(ids))]; X = A.copy(); X[m] = B[m]; new = {ids[i] for i in m}; out[f'share {f / 10}'] = r = {}
    for name, Q, own in (('old question', QA, lambda d: d not in new), ('new question', QB, lambda d: d in new)):
        top = [[ids[i] for i in t] for t in np.argsort(-(Q[J] @ X.T), axis=1, kind='stable')[:, :3]]
        r[name] = {'a marked abstract among its own vectors': sum(any(own(d) for d in s.rel[c]) for c in T), 'found': sum(any(d in s.rel[c] for d in t) for c, t in zip(T, top)), 'found by a vector of its own model': sum(any(d in s.rel[c] and own(d) for d in t) for c, t in zip(T, top)), 'places of the first three with its own vectors': sum(own(d) for t in top for d in t)}
json.dump(out, open('out/mix_why.json', 'w'), indent=1); print(json.dumps(out, indent=1))
