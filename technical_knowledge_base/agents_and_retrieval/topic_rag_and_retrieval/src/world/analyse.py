"""Step 7. wren's answers counted, from memory against BM25's top 3, claim by claim: out/answers.json. Usage: $P analyse.py"""
import json, ragw as W
from collections import Counter
s = W.scifact(); J = json.load(open(W.path('gen', 'wren.json'))); G = J['answers']; A = s.answerable; NEI = [q for q in s.test if q not in set(A)]
V = {q: {k: W.verdict(a['answer']) for k, a in G[q].items()} for q in s.test}; right = lambda q, k: V[q][k] == s.label(q); HOW = list(G[s.test[0]])
found = lambda q, k: bool(set(G[q][k]['ids']) & set(s.rel[q])); out = {'model': J['model'], 'prompt from memory': J['prompt from memory'], 'claims': {'all': len(s.test), 'answerable': len(A), 'no verdict (NEI)': len(NEI)}, 'always "Supported" on the 188': sum(s.label(q) == 'SUPPORT' for q in A), 'by how': {}}
for k in HOW:
    c = Counter((s.label(q), V[q][k]) for q in s.test)
    out['by how'][k] = {'right of 188': sum(right(q, k) for q in A), 'wrong verdict of 188': sum(not right(q, k) and V[q][k] in ('SUPPORT', 'CONTRADICT') for q in A), 'cannot answer, of 188': sum(V[q][k] == 'NEI' for q in A), 'other of 188': sum(V[q][k] == 'OTHER' for q in A),
        'supported, right of 124': c['SUPPORT', 'SUPPORT'], 'contradicted, right of 64': c['CONTRADICT', 'CONTRADICT'], 'cannot answer, of the 112 without a verdict': c['NEI', 'NEI'], 'right of 300 (lesson 11 counting)': sum(right(q, k) for q in s.test),
        'verdicts of 300': dict(Counter(V[q][k] for q in s.test)), 'confusion, label > verdict': {f'{a} > {b}': n for (a, b), n in sorted(c.items())}, 'mean prompt tokens': round(sum(G[q][k]['prompt_tokens'] for q in s.test) / 300, 1)}
    if G[A[0]][k]['ids']: out['by how'][k]['a marked abstract in the prompt'] = {'of 188': sum(found(q, k) for q in A), 'and right': sum(found(q, k) and right(q, k) for q in A), 'not in the prompt, and right': sum(not found(q, k) and right(q, k) for q in A)}
def pair(a, b):
    f = [q for q in A if not right(q, a) and right(q, b)]; h = [q for q in A if right(q, a) and not right(q, b)]
    return {'both right': sum(right(q, a) and right(q, b) for q in A), 'fixed': len(f), 'broken': len(h), 'both wrong': sum(not right(q, a) and not right(q, b) for q in A), 'share right, difference': W.paired([right(q, a) for q in A], [right(q, b) for q in A]), 'fixed claims': f, 'broken claims': h}
out['paired on the 188'] = {f'{a} to {b}': pair(a, b) for a, b in (('memory', 'bm25'), ('memory', 'memory, forced'), ('memory, forced', 'bm25, forced'), ('memory, forced', 'marked, forced'), ('bm25', 'bm25, forced'), ('bm25', 'rrf-minilm'), ('bm25', 'marked'), ('memory', 'marked'))}
hurt = out['paired on the 188']['memory to bm25']['broken claims']; rank = {q: next((i for i, (d, _) in enumerate(W.run('scifact', 'bm25')[q], 1) if d in s.rel[q]), None) for q in hurt}
out['where BM25 hurts wren'] = {'count': len(hurt), 'a marked abstract was in the prompt': sum(found(q, 'bm25') for q in hurt), 'became': dict(Counter(V[q]['bm25'] for q in hurt)),
    'claims': [{'id': q, 'claim': s.claims[q], 'label': s.label(q), 'from memory': G[q]['memory']['answer'], 'with BM25 top 3': G[q]['bm25']['answer'], 'marked abstract': [s.docs[d]['title'] for d in s.rel[q]], 'its best rank in BM25': rank[q], 'top 3': [s.docs[d]['title'] for d in G[q]['bm25']['ids']]} for q in hurt]}
W.write('answers', out)
for k, v in out['by how'].items(): print(k, {a: b for a, b in v.items() if a != 'confusion, label > verdict'})
for k, v in out['paired on the 188'].items(): print(k, {a: b for a, b in v.items() if 'claims' not in a})
print({k: v for k, v in out['where BM25 hurts wren'].items() if k != 'claims'})
