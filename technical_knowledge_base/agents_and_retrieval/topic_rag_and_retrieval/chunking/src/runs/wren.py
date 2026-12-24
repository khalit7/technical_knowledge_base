"""Back to wren's library: does cutting help on abstracts? Writes out/wren.json. CPU, about 10 minutes."""
from chunks import *
s = W.scifact(); tok = tokenizer(); n = lambda t: len(tok(t, add_special_tokens=False)['input_ids']); r4 = lambda x: round(float(x), 4)
def cut(i):
    out, cur = [], []
    for x in s.sentences[i]:
        if cur and n(' '.join(cur + [x])) > 100: out.append(' '.join(cur)); cur = []
        cur.append(x.strip())
    return out + [' '.join(cur)]
D = {i: cut(i) if i in s.sentences and s.sentences[i] else [s.docs[i]['text']] for i in s.docs}; flat = [(i, k) for i in D for k in range(len(D[i]))]; ids = list(D); out = dict(abstracts=len(D), pieces=len(flat), one_piece=sum(len(v) == 1 for v in D.values()))
# claims that share a marked abstract form one group
G = {q: q for q in s.answerable}
def top(q):
    while G[q] != q: q = G[q]
    return q
seen = {}
for q in s.answerable:
    for d in s.rel[q]:
        if d in seen: G[top(q)] = top(seen[d])
        seen[d] = q
group = [top(q) for q in s.answerable]; out['groups'] = len(set(group))
for m in ('minilm', 'bge'):
    e = W.encoder(m); f = f'{BIG}/wren_{m}.npy'; X = np.load(f) if os.path.exists(f) else W.encode(e, [s.docs[i]['title'] + '. ' + D[i][k] for i, k in flat]); np.save(f, X); qi, QV = W.vectors('scifact', m, 'claims'); row = {q: k for k, q in enumerate(qi)}; first = {i: [] for i in ids}
    for j, (i, _) in enumerate(flat): first[i].append(j)
    st = [first[i][0] for i in ids]; R, old = {}, W.run('scifact', m)
    for q in s.test: z = np.maximum.reduceat(X @ QV[row[q]], st); o = np.argsort(-z, kind='stable')[:100]; R[q] = [(ids[j], float(z[j])) for j in o]
    h = lambda r: [any(d in s.rel[q] for d, _ in r[q][:3]) for q in s.answerable]; a, b = h(old), h(R); i, d = '873', '27393799'      # the obesity claim and the abstract that the world's passage twins comes from
    out[m] = {'first three, one vector': sum(a), 'first three, pieces': sum(b), 'difference, points': paired(group, a, b), 'nDCG@10 of 300, one vector': W.evaluate(old, s.rel, s.test)['ndcg@10'], 'nDCG@10 of 300, pieces': W.evaluate(R, s.rel, s.test)['ndcg@10'],
        'place of the twins abstract': [next(k for k, x in enumerate(r['873'], 1) if x[0] == d) if any(x[0] == d for x in r['873']) else None for r in (old, R)], 'its best piece': s.docs[d]['title'] + ' | ' + D[d][int(np.argmax([X[j] @ QV[row['873']] for j in first[d]]))], 'its score': r4(max(X[j] @ QV[row['873']] for j in first[d])), 'its pieces': len(D[d])}
    print(m, out[m], flush=True)
write('wren', out)
