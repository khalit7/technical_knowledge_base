"""Every number about finding: score.py writes out/score.json. Uses the rankings of search.py and late.py."""
from chunks import *
ALLOW = (250, 500, 1000, 2000)
def pieces_until(p, ranked, k): return ranked[:k], sum(p.tokens(a, b) for a, b in ranked[:k])
def row(P, qs, rank, once=False, key='sheets'):
    r = {f'at {t}': [found(read(P[q['paper']], rank[q['id']], t, once)[0], q, key) for q in qs] for t in ALLOW}
    five = [pieces_until(P[q['paper']], rank[q['id']], 5) for q in qs]; r['first 5'] = [found(c, q, key) for (c, _), q in zip(five, qs)]; r['tokens in 5'] = [t for _, t in five]
    r['whole'] = [whole(rank[q['id']], q, key) for q in qs]; return r
def parents(P, qs, rank, up):
    """Each ranked piece is replaced by the larger piece it lies in, every larger piece once."""
    out = {}; C = {i: sorted(CUTS[up](p)) for i, p in P.items()}
    for q in qs:
        c = C[q['paper']]; st = [x[0] for x in c]; seen = []
        for a, b in rank[q['id']]:
            u = c[bisect.bisect_right(st, a) - 1]
            if u not in seen: seen.append(u)
        out[q['id']] = seen
    return out
if __name__ == '__main__':
    P, Q, half, count = load(); H = {h: [i for i, q in enumerate(Q) if q['paper'] in half[h]] for h in half}; H['all'] = list(range(len(Q))); papers = [q['paper'] for q in Q]; R = {}
    for m in ('bge', 'minilm', 'bm25', 'mbert'):
        d = f'{BIG}/rank/{m}'
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []: 
            rk = json.load(open(f'{d}/{f}'))['rank']; n = f[:-5]
            if len(rk) < len(Q): continue
            R[m, n] = row(P, Q, rk)
            if '-over' in n: R[m, n + ' once'] = row(P, Q, rk, True)
            for lo, up in (('sentence', 'paragraph'), ('sentence', 'own-200'), ('own-100', 'section'), ('own-200', 'section'), ('own-50', 'own-400')):
                if n == lo: R[m, f'{lo} > {up}'] = row(P, Q, parents(P, Q, rk, up))
    R['none', 'from the start'] = row(P, Q, {q['id']: [(0, len(P[q['paper']].text))] for q in Q})
    rng = random.Random(0); shuf = {q['id']: rng.sample(CUTS['own-200'](P[q['paper']]), len(CUTS['own-200'](P[q['paper']]))) for q in Q}; R['none', 'own-200, any order'] = row(P, Q, shuf)
    # all 281 papers as one library
    def shared(m, n):
        f = f'{BIG}/rank/{m}/{n}.json'; a = json.load(open(f)).get('shared') if os.path.exists(f) else None
        if not a or len(a) < len(Q): return
        for q in Q:
            left, got = 1000, []
            for i, x, y in a[q['id']]:
                s, u = read(P[i], [(x, y)], left); left -= u; got += s if i == q['paper'] else []
                if left <= 0: break
            assert left <= 0; yield found(got, q)
    for m, n in [(m, n) for m in ('bge', 'minilm') for n in ('windows-200', 'own-200', 'own-200+heading', 'own-200+title', 'own-200+line')] + [('mbert', n + h) for n in ('own-200', 'windows-200') for h in ('', '+late')]:
        v = list(shared(m, n))
        if v: R[m, n + ', shared'] = {'at 1000': v}
    pick = lambda v, h: [v[i] for i in H[h]]
    table = {f'{m}: {n}': {h: {k: (round(float(np.mean(pick(v, h)))) if k == 'tokens in 5' else int(sum(pick(v, h)))) for k, v in r.items()} for h in H} for (m, n), r in R.items()}
    def cmp(m, a, b, k='at 1000'):
        if (m, a) in R and (m, b) in R: return {h: paired(pick(papers, h), pick(R[m, a][k], h), pick(R[m, b][k], h)) for h in H} | {'won': {h: sum(y > x for x, y in zip(pick(R[m, a][k], h), pick(R[m, b][k], h))) for h in H}, 'lost': {h: sum(y < x for x, y in zip(pick(R[m, a][k], h), pick(R[m, b][k], h))) for h in H}}
    pairs = [(m, 'windows-200', 'own-200') for m in ('bge', 'minilm', 'bm25', 'mbert')] + [(m, a, b) for m in ('bge', 'minilm', 'bm25') for a, b in [('own-200', 'own-200+heading'), ('own-200', 'own-200+line'), ('windows-200', 'windows-200+line'), ('windows-200', 'windows-200+heading'), ('windows-200', 'windows-200-over50'), ('windows-200', 'windows-200-over100'),
        ('windows-200', 'windows-200-over50 once'), ('windows-200', 'windows-200-over100 once'), ('windows-200', 'sentences-200'), ('sentences-200', 'own-200'), ('own-200', 'sentence > paragraph'), ('own-200', 'sentence > own-200'), ('own-200', 'own-100 > section'), ('own-200', 'own-200 > section'), ('own-200', 'paragraph'), ('own-200', 'own-100'), ('own-200', 'own-50'), ('own-200', 'own-400'), ('own-200', 'sentence'),
        ('windows-136', 'own-200'), ('windows-200', 'windows-136'), ('windows-200', 'windows-50'), ('windows-200', 'windows-100'), ('windows-200', 'windows-400'), ('own-200+heading', 'own-200+line')]] + [('mbert', n, n + '+late') for n in ('own-200', 'windows-200', 'own-100', 'sentence')]
    pairs += [(m, a + ', shared', b + ', shared') for m in ('bge', 'minilm') for a, b in [('windows-200', 'own-200')] + [('own-200', 'own-200' + x) for x in ('+heading', '+title', '+line')] + [('own-200+title', 'own-200+line')]] + [('mbert', n + ', shared', n + '+late, shared') for n in ('own-200', 'windows-200')] + [(m, 'own-200', 'own-200+title') for m in ('bge', 'minilm', 'bm25')]
    diffs = {f'{m}: {a} -> {b}': {k: cmp(m, a, b, k) for k in ('at 500', 'at 1000', 'at 2000', 'first 5') if k in R[m, a]} for m, a, b in pairs if (m, a) in R and (m, b) in R}
    cuts = {n: dict(pieces=sum(len(CUTS[n](p)) for p in P.values()), tokens=sum(p.tokens(a, b) for p in P.values() for a, b in CUTS[n](p)), median=int(np.median([p.tokens(a, b) for p in P.values() for a, b in CUTS[n](p)]))) for n in CUTS}
    paras = {n: int(sum(whole(CUTS[n](P[q['paper']]), q, 'paragraphs') for q in Q)) for n in CUTS}
    write('score', dict(count=count, questions={h: len(H[h]) for h in H}, papers=dict(choose=len(half['choose']), report=len(half['report']), all=len(P)), tokens=dict(median=int(np.median([p.n for p in P.values()])), total=sum(p.n for p in P.values())), cuts=cuts, table=table, diffs=diffs, paragraphs_whole=paras))
