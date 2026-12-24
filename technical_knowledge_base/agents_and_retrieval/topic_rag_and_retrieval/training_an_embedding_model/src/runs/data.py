"""Which claims may be used for what. Rule of lesson 0 (src/lesson0/training_claims.py, sets), applied to all 809 training claims and not only to the 505 with a verdict.
clean: no marked abstract in common with any of the 300 test claims, stems overlap under 0.7 with each of them, not the same words as an earlier claim.
Claims linked by a marked abstract stay together: 'train' or 'held' (held out, for choosing settings)."""
import os, random, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path.insert(0, f'{T}/src/world')
import ragw as W
BIG = os.path.expanduser('~/kb_data/rag/l4')
def groups(ids, rel):
    """Lists of claims that are linked, directly or through others, by a marked abstract."""
    root = {}
    def f(x):
        while root.setdefault(x, x) != x: x = root[x]
        return x
    for q in ids:
        for d in rel[q]: root[f('d' + d)] = f('q' + q)
    g = {}
    for q in ids: g.setdefault(f('q' + q), []).append(q)
    return list(g.values())
def split():
    s = W.scifact(); test_abs = {d for q in s.test for d in s.rel[q]}; w = {q: set(W.words(s.claims[q])) for q in s.train + s.test}; seen = set(); clean, why = [], {'shares a marked abstract with a test claim': 0, 'only words close to a test claim': 0, 'the same words as an earlier claim': 0}
    for q in s.train:
        key = ' '.join(re.findall('[a-z0-9]+', s.claims[q].lower()))
        if set(s.rel[q]) & test_abs: why['shares a marked abstract with a test claim'] += 1
        elif any(len(w[q] & w[t]) / len(w[q] | w[t]) >= .7 for t in s.test): why['only words close to a test claim'] += 1
        elif key in seen: why['the same words as an earlier claim'] += 1
        else: clean.append(q)
        seen.add(key)
    gs = groups(clean, s.rel); random.Random(0).shuffle(gs); held = []
    for g in gs:
        if len(held) + len(g) <= 135: held += g
    h = set(held); held = [q for q in clean if q in h]; train = [q for q in clean if q not in h]
    assert not {d for q in train for d in s.rel[q]} & {d for q in held + s.test for d in s.rel[q]}
    return s, clean, train, held, why
if __name__ == '__main__':
    s, clean, train, held, why = split(); print(len(s.train), 'training claims;', why, '; clean', len(clean), '= train', len(train), '+ held out', len(held), '; pairs', sum(len(s.rel[q]) for q in train), 'abstracts', len({d for q in train for d in s.rel[q]}), 'groups in train', len(groups(train, s.rel)))
