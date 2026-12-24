"""Section 3 of PLAN.md: is the chunk with the answer among the first three? CPU. Writes out/followups.json"""
from common import *
import torch; torch.set_num_threads(4)
F = json.load(open(BIG + '/followups.json')); C, Q, A = F['chunks'], F['count'], answers('followups'); texts = {str(i): c['head'] + '. ' + c['text'].replace('CANNOTANSWER', '').strip() for i, c in enumerate(C)}; ids = list(texts)   # QuAC ends every section with that word
asked = lambda q: [c for j, c in enumerate(q['context']) if c.rstrip().endswith('?')]
kinds = {'alone': [q['question'] for q in Q], 'pasted': [' '.join(asked(q) + [q['question']]) for q in Q], 'wren': [A['follow|' + q['id']] for q in Q], 'person': [q['person'] for q in Q]}
S = None
if os.path.exists(BIG + '/switched.answers.json'):
    from ask import switched
    Z = answers('switched'); S = switched(Q); kinds['switched, pasted'] = [' '.join(asked(q) + [q['question']]) for q in S]; kinds['switched, wren'] = [Z['follow|' + q['id']] for q in S]
bm = W.BM25(texts); M = W.encoder('minilm'); X = W.encode(M, list(texts.values())); R = {}; P = {}
for k, ts in kinds.items():
    b = [[d for d, _ in bm.search(t, 1000)] for t in ts]; v = [[d for d, _ in l] for l in W.search(W.encode(M, ts), X, ids, 1000)]; R[k] = {'bm25': b, 'minilm': v, 'merged': [[d for d, _ in W.rrf([x, y], depth=100)] for x, y in zip(b, v)]}
    P[k] = {n: [l.index(str(q['gold'])) + 1 if str(q['gold']) in l else 9999 for l, q in zip(ls, Q)] for n, ls in R[k].items()}; S3 = {n: [any(C[int(d)]['doc'] == q['doc'] for d in l[:3]) for l, q in zip(ls, Q)] for n, ls in R[k].items()}; P[k]['section'] = S3
out = {'questions': len(Q), 'found': {k: {n: sum(x <= 3 for x in P[k][n]) for n in ('bm25', 'minilm', 'merged')} for k in kinds}, 'right section': {k: {n: sum(P[k]['section'][n]) for n in ('bm25', 'minilm', 'merged')} for k in kinds}, 'diff per 100': {}}
hit = lambda k, n: np.array([x <= 3 for x in P[k][n]], float)
for a, b in (('alone', 'wren'), ('alone', 'pasted'), ('pasted', 'wren'), ('wren', 'person')) + ((('pasted', 'switched, pasted'), ('wren', 'switched, wren'), ('switched, pasted', 'switched, wren')) if S else ()): out['diff per 100'][f'{a} -> {b}'] = {n: [round(100 * x, 1) for x in rng(hit(b, n) - hit(a, n))] + [int((hit(b, n) > hit(a, n)).sum()), int((hit(b, n) < hit(a, n)).sum())] for n in ('bm25', 'minilm', 'merged')}
n_ = lambda t: ' '.join(re.findall(r'\w+', t.lower())); same = np.array([n_(a) == n_(q['question']) for a, q in zip(kinds['wren'], Q)]); ps = np.array([n_(q['person']) == n_(q['question']) for q in Q])
out['wren left word for word'] = int(same.sum()); out['person left word for word'] = int(ps.sum()); out['both'] = int((same & ps).sum()); out['alone already found, merged'] = int(hit('alone', 'merged').sum())
out['words, middle'] = {k: int(np.median([len(t.split()) for t in ts])) for k, ts in kinds.items()}
json.dump({'place': {k: {n: P[k][n] for n in ('bm25', 'minilm', 'merged')} for k in P}, 'top3': {k: [l[:3] for l in R[k]['merged']] for k in R}}, open(BIG + '/followups_places.json', 'w')); write('followups', out); print(json.dumps(out, indent=0))
