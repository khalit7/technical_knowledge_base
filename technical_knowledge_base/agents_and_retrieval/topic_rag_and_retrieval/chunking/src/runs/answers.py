"""Do wren's answers improve? QASPER's own score for an answer: the share of words that answer and reference have in common (F1), the best over the annotators' answers; "yes" and "no" are compared as words. Writes out/answers.json."""
import string
from collections import Counter
from chunks import *
def norm(s):
    s = ''.join(c for c in s.lower() if c not in string.punctuation); return re.sub(r'\b(a|an|the)\b', ' ', s).split()
def f1(a, b):
    a, b = norm(a), norm(b); n = sum((Counter(a) & Counter(b)).values()); return 2 * n / (len(a) + len(b)) if n else 0.
P, Q, half, _ = load(); A = json.load(open(BIG + '/answers.answers.json')); names = sorted({k.split('|')[0] for k in A}); H = {h: [q for q in Q if h == 'all' or q['paper'] in half[h]] for h in ('report', 'choose', 'all')}
S = {n: {q['id']: max(f1(A[f"{n}|{q['id']}"], g) for g in q['answers']) for q in Q} for n in names}; out = dict(f1={n: {h: round(100 * float(np.mean([S[n][q['id']] for q in H[h]])), 1) for h in H} for n in names}, diff={})
for a, b in (('windows-200', 'own-200'), ('own-200', 'own-200+line'), ('own-200', 'marked paragraphs'), ('own-200', 'whole paper'), ('start', 'own-200'), ('nothing', 'own-200')):
    if a in S and b in S: out['diff'][f'{a} -> {b}'] = {h: paired([q['paper'] for q in H[h]], [S[a][q['id']] for q in H[h]], [S[b][q['id']] for q in H[h]]) for h in H}
q = next(q for q in Q if q['paper'] == '1908.05828' and 'source' in q['question']); out['example'] = {n: A[f"{n}|{q['id']}"] for n in names}; out['cost'] = json.load(open(BIG + '/answers.cost.json'))
rk = json.load(open(f'{BIG}/rank/bge/own-200.json'))['rank']; hit = [found(read(P[q['paper']], rk[q['id']], 1000)[0], q) for q in H['report']]; out['own-200, F1 by found'] = {str(v): [sum(h == v for h in hit), round(100 * float(np.mean([S['own-200'][q['id']] for q, h in zip(H['report'], hit) if h == v])), 1)] for v in (True, False)}
write('answers', out); print(json.dumps(out, indent=0)[:3500])
