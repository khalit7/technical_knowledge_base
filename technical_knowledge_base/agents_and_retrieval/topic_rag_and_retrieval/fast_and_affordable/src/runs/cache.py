"""Part E of PLAN.md: an answer cache by closeness, on SciFact's claims and on BANKING77's questions (CPU). Writes out/cache.json and ~/kb_data/rag/l20/cache_read.json (wrong hits to read by hand).
BANKING77: github.com/PolyAI-LDN/task-specific-datasets at 57ec275d, CC BY 4.0 (sha256 of train.csv b06e26ac..., test.csv d12d6e3b...)."""
import csv, hashlib
from common import *
B = f'{BIG}/banking'
for f, h in (('train', 'b06e26ac'), ('test', 'd12d6e3b')): assert hashlib.sha256(open(f'{B}/{f}.csv', 'rb').read()).hexdigest().startswith(h)
bank = [(r['text'].strip(), r['category']) for f in ('train', 'test') for r in csv.DictReader(open(f'{B}/{f}.csv'))]
m = W.encoder('minilm'); LIM = [round(.8 + .01 * i, 2) for i in range(20)]
C = s.test + s.train; qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; VS = Q[[at[q] for q in C]]; VB = W.encode(m, [t for t, _ in bank], batch=256)
def verdicts(q): return {d: e[0]['label'] for d, e in s.evidence[q].items() if e}
def same_s(a, b):
    """right: same verdict on a shared abstract; opposite: the other verdict on a shared abstract; both without a verdict on a shared abstract; else about something else"""
    x, y = verdicts(C[a]), verdicts(C[b]); both = set(x) & set(y)
    if both: return 'right' if any(x[d] == y[d] for d in both) else 'opposite'
    if not x and not y and set(s.rel[C[a]]) & set(s.rel[C[b]]): return 'no verdict, same abstract'
    return 'something else'
def same_b(a, b): return 'same subject' if bank[a][1] == bank[b][1] else 'another subject'
def replay(V, rel, seed):
    o = np.random.default_rng(seed).permutation(len(V)); X = V[o]; best, who = np.full(len(o), -1.), np.zeros(len(o), int)
    for i in range(1, len(o), 512):
        S = X[i:i + 512] @ X[:min(i + 512, len(o))].T
        for r in range(len(S)): S[r, i + r:] = -1
        who[i:i + 512] = S.argmax(1); best[i:i + 512] = S.max(1)
    kind = [''] + [rel(o[i], o[who[i]]) for i in range(1, len(o))]
    return {t: {k: sum(1 for i in range(1, len(o)) if best[i] >= t and kind[i] == k) for k in sorted(set(kind[1:]))} for t in LIM}, [(float(best[i]), int(o[i]), int(o[who[i]]), kind[i]) for i in range(1, len(o))]
def misses_only(V, rel, seed):
    """The page's numbers (review round 2): a question that hits is answered from the store and is not stored itself."""
    o = np.random.default_rng(seed).permutation(len(V)); X = V[o]; S = (X @ X.T).astype(np.float32); out = {}
    for t in LIM:
        free = np.zeros(len(o), np.float32); d = {}            # free: 0 if stored, else -9, so that it is never the closest
        for i in range(len(o)):
            if i:
                z = S[i, :i] + free[:i]; j = int(z.argmax())
                if z[j] >= t: k = rel(o[i], o[j]); d[k] = d.get(k, 0) + 1; free[i] = -9
        out[t] = d
    return out
res = {'questions': {'SciFact': len(C), 'BANKING77': len(bank)}, 'subjects of BANKING77': len({c for _, c in bank}), 'exact repeats in BANKING77 (letters and digits only)': len(bank) - len({' '.join(__import__('re').findall('[a-z0-9]+', t.lower())) for t, _ in bank})}; read = {}
for name, V, rel, text in (('SciFact', VS, same_s, lambda i: s.claims[C[i]]), ('BANKING77', VB, same_b, lambda i: bank[i][0])):
    runs = [replay(V, rel, k) for k in range(5)]; kinds = sorted(runs[0][0][.8]); res[name] = {'mean of 5 orders': {str(t): {k: round(float(np.mean([r[0][t][k] for r in runs])), 1) for k in kinds} for t in LIM}, 'five orders at 0.95': [r[0][.95] for r in runs], 'five orders at 0.90': [r[0][.9] for r in runs]}
    bad = [h for h in runs[0][1] if h[3] in ('opposite', 'another subject') and h[0] >= (.95 if name == 'SciFact' else .9)]; random.Random(1).shuffle(bad); mo = [misses_only(V, rel, k) for k in range(5)]; res[name]['only misses are stored, mean of 5 orders'] = {str(t): {k: round(float(np.mean([x[t].get(k, 0) for x in mo])), 1) for k in kinds} for t in LIM}; read[name] = [{'closeness': round(c, 3), 'new': text(a), 'stored': text(b), 'kind': k, **({'subjects': [bank[a][1], bank[b][1]]} if name == 'BANKING77' else {'ids': [C[a], C[b]]})} for c, a, b, k in bad[:50]]
    if name == 'BANKING77':                                                     # added after the 50 were read: 50 hits inside one subject, to see whether one answer would do
        ok = [h for h in runs[0][1] if h[3] == 'same subject' and h[0] >= .9]; random.Random(2).shuffle(ok); read['BANKING77, same subject'] = [{'closeness': round(c, 3), 'new': text(a), 'stored': text(b), 'subject': bank[a][1]} for c, a, b, k in ok[:50]]
    for t in (.8, .85, .9, .95, .97, .99): d = res[name]['mean of 5 orders'][str(t)]; n = sum(d.values()); print(name, t, 'hits', round(n), f'{100 * n / len(V):.1f}%', {k: f'{v:.0f} ({100 * v / max(n, 1):.0f}%)' for k, v in d.items()})
write('cache', res); keep('cache_read', read)
