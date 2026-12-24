"""Old and new vectors in one index. CPU, under a minute.  python -B mix.py   writes out/mix.json
Tiny: the travel note and the question about it, embedded by MiniLM (old) and bge-small (new), both 384 numbers. Large: wren's 5,183 abstracts (vectors of ../../../src/world), re-embedded in place in 20 random orders."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../../../src/world')
import numpy as np, torch, ragw as W, norvane as V
torch.set_num_threads(4); out = {}; L = V.library(0); T = {k: n['title'] + '. ' + n['text'] for k, n in L.items() if n['readers'] == 'everyone'}
q = V.SECOND['travel']; D, Q = {}, {}
for m in ('minilm', 'bge'):
    e = W.encoder(m); D[m] = dict(zip(T, W.encode(e, T.values()))); Q[m] = W.encode(e, [q], prompt=W.prefix(m))[0]
r = {}
for a in Q:
    for b in D: s = {k: float(Q[a] @ v) for k, v in D[b].items()}; o = sorted(s, key=lambda k: -s[k]); r[f'question by {a}, notes by {b}'] = {'travel': round(s['travel'], 3), 'place of travel': o.index('travel') + 1, 'best': [[k, round(s[k], 3)] for k in o[:3]], 'lowest': round(min(s.values()), 3), 'middle': round(float(np.median(list(s.values()))), 3)}
out['tiny'] = {'question': q, 'notes': len(T), 'pairs': r, 'the travel note by both models': round(float(D['minilm']['travel'] @ D['bge']['travel']), 3)}
s = W.scifact(); ids, A = W.vectors('scifact', 'minilm', 'docs'); i2, B = W.vectors('scifact', 'bge', 'docs'); assert ids == i2
qi, QA = W.vectors('scifact', 'minilm', 'claims'); q2, QB = W.vectors('scifact', 'bge', 'claims'); assert qi == q2; at = {x: i for i, x in enumerate(qi)}
out['same abstract by both models, cosine'] = {'mean': float((A * B).sum(1).mean()), 'lowest': float((A * B).sum(1).min()), 'highest': float((A * B).sum(1).max())}
Tt = s.answerable; j = [at[c] for c in Tt]; J = [at[c] for c in s.test]; rows = []
def one(X, Qx, sel, claims):
    S = Qx[sel] @ X.T; top = np.argsort(-S, axis=1, kind='stable')[:, :10]; run = {c: [ids[i] for i in t] for c, t in zip(claims, top)}
    return run
for f in range(0, 11, 1):
    x = {'share': f / 10, 'old question': [], 'new question': [], 'old question ndcg': [], 'new question ndcg': [], 'new vectors in the three, new question': []}
    for seed in range(1 if f in (0, 10) else 20):
        m = np.random.default_rng(seed).permutation(len(ids))[:round(f / 10 * len(ids))]; X = A.copy(); X[m] = B[m]; isnew = {ids[i] for i in m}
        for name, Qx in (('old question', QA), ('new question', QB)):
            run = one(X, Qx, J, s.test); x[name].append(sum(any(d in s.rel[c] for d in run[c][:3]) for c in Tt)); x[name + ' ndcg'].append(W.evaluate(run, s.rel, s.test)['ndcg@10'])
            if name == 'new question': x['new vectors in the three, new question'].append(float(np.mean([d in isnew for c in Tt for d in run[c][:3]])))
    rows.append({k: v if k == 'share' else {'mean': round(float(np.mean(v)), 4), 'lowest': min(v), 'highest': max(v), 'first order': v[0]} for k, v in x.items()}); print(json.dumps(rows[-1]))
out['large'] = rows
out['cosine of a claim with any abstract, middle'] = {k: float(np.median(Qx[J] @ X.T)) for k, Qx, X in (('old old', QA, A), ('new new', QB, B), ('new old', QB, A), ('old new', QA, B))}
json.dump(out, open('out/mix.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'large'}, indent=1))
