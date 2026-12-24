"""Counts the kept runs. Every range draws the claims AND the seeds, 10,000 times, with the same seeds on both sides (PLAN_2.md). CPU, about a minute. Writes results.json."""
import glob, json, os, re, numpy as np
from data import W, H, BIG
s = W.scifact(); R = {}
for f in sorted(glob.glob(f'{BIG}/scores/*.json')): a, i = re.match(r'(.*)_(\d+)\.json', os.path.basename(f)).groups(); R.setdefault(a.replace('_', ' '), []).append(json.load(open(f)))
def bm(set, st, qs): r = W.run(set, 'bm25'); return {q: W.one([d for d, _ in r[q]], st.rel[q]) for q in qs}
held = list(R['before'][0]['held']); eng = W.BM25(s.texts); nf = W.nfcorpus()
R['bm25 itself'] = [{'test': bm('scifact', s, s.test), 'held': {q: W.one([d for d, _ in eng.search(s.claims[q], 100)], s.rel[q]) for q in held}, 'nfcorpus': bm('nfcorpus', nf, nf.test)}]
AB = {d for q in s.train for d in s.rel[q]}; TOUCH = [q for q in s.test if set(s.rel[q]) & AB]; FREE = [q for q in s.test if q not in set(TOUCH)]
SETS = {'touched': ('test', TOUCH), 'free': ('test', FREE), '300': ('test', s.test), '188': ('test', s.answerable), '135': ('held', held), 'nfcorpus': ('nfcorpus', nf.test)}
def per(a, g, k): t, qs = SETS[g]; return np.mean([[x[t][q][k] for q in qs] for x in R[a]], 0)
def seeds(a, g, k): t, qs = SETS[g]; return [round(float(np.mean([x[t][q][k] for q in qs])), 4) for x in R[a]]
M = ('ndcg@10', 'mrr@10', 'hit@3', 'recall@10', 'recall@100'); out = {'means': {a: {'runs': len(R[a]), **{g: {k: round(float(per(a, g, k).mean()), 4) for k in M} for g in SETS}, 'seeds, ndcg@10': {g: seeds(a, g, 'ndcg@10') for g in SETS}, 'first three of the 188, claims': round(float(per(a, '188', 'hit@3').sum()), 1)} for a in R}, 'paired': {}, 'test claims whose marked abstract is also marked for a training claim': {'touched': len(TOUCH), 'free': len(FREE), 'touched, of the 188': len(set(TOUCH) & set(s.answerable))}}
UNEQ = set()
def grid(a, b, get):                                                                              # b minus a: one row per seed, one column per claim; a model that was not trained has one run
    A, B = (np.array([get(x) for x in R[k]], float) for k in (a, b)); n = min(len(v) for v in (A, B) if len(v) > 1) if max(len(A), len(B)) > 1 else 1
    if len(A) > 1 and len(B) > 1 and len(A) != len(B): UNEQ.add((a, len(A), b, len(B)))
    return B[:n] - A[:n]
def span(D, n=10000):
    """mean of D and its 95% range, drawing rows (seeds) and columns (claims) with replacement"""
    r = np.random.default_rng(0); S, Q = D.shape; W_ = r.multinomial(S, [1 / S] * S, n) / S if S > 1 else np.ones((n, 1)); x = np.concatenate([(w @ D)[np.arange(len(w))[:, None], r.integers(0, Q, (len(w), Q))].mean(1) for w in np.array_split(W_, 10)])
    return {'diff': round(float(D.mean()), 4), 'low': round(float(np.quantile(x, .025)), 4), 'high': round(float(np.quantile(x, .975)), 4), 'seeds': S}
def G_(g, k): t, qs = SETS[g]; return lambda x: [x[t][q][k] for q in qs]
def pair(a, b):                                                                                   # b minus a
    if a in R and b in R: out['paired'][f'{b} minus {a}'] = {f'{g} {k}': span(grid(a, b, G_(g, k))) for g, k in (('300', 'ndcg@10'), ('300', 'recall@10'), ('300', 'mrr@10'), ('300', 'hit@3'), ('188', 'hit@3'), ('188', 'ndcg@10'), ('touched', 'ndcg@10'), ('free', 'ndcg@10'), ('135', 'ndcg@10'), ('nfcorpus', 'ndcg@10'), ('nfcorpus', 'recall@10'))}
for a in R:
    b = 'bge before' if a.startswith('bge ') else 'unpaired before' if a.startswith('unpaired ') else 'before'
    if a != b: pair(b, a)
    if a not in ('plain', 'before', 'bm25 itself') and not a.startswith(('bge', 'unp')): pair('plain', a)
for a, b in (('bm25 itself', 'plain'), ('random', 'self'), ('random', 'cleaned'), ('random', 'bm25'), ('self', 'cleaned'), ('self', 'margin'), ('b8', 'accum'), ('b8', 'b8 x4 updates'), ('b8', 'b128'), ('bm25 itself', 'synthetic'), ('bm25 itself', 'synthetic+real'), ('bm25 itself', 'leak'), ('bm25 itself', 'leak all'), ('synthetic', 'synthetic+real'), ('bge plain', 'bge cleaned'), ('bge plain', 'bge leak'), ('bm25 itself', 'food'), ('food', 'food b8'), ('food', 'food b128'), ('food', 'food accum'), ('food b8', 'food accum'), ('food b8', 'food b128'), ('food', 'food random'), ('food', 'food self'), ('food', 'food cleaned'), ('food random', 'food self'), ('food self', 'food cleaned'), ('food random', 'food cleaned'), ('food', 'food half'), ('food', 'food gentle'), ('bge before', 'bge food')): pair(a, b)
sizes = {a: {f'{g} at {d}': round(float(np.mean([[x[f'{t}@{d}'][q]['ndcg@10'] for q in qs] for x in R[a]])), 4) for g, (t, qs) in (('300', SETS['300']), ('nfcorpus', SETS['nfcorpus'])) for d in (384, 192, 96, 48)} for a in ('before', 'plain', 'matryoshka') if a in R and 'test@48' in R[a][0]}; out['cut vectors'] = sizes
# The same differences when claims that share a marked abstract are drawn together (NFCorpus's questions share nearly all documents, so this cannot be done there).
def groups(qs):
    own, par = {}, {q: q for q in qs}
    def root(q):
        while par[q] != q: q = par[q]
        return q
    for q in qs:
        for d in s.rel[q]:
            if d in own: par[root(q)] = root(own[d])
            else: own[d] = q
    g = {}; [g.setdefault(root(q), []).append(i) for i, q in enumerate(qs)]; return list(g.values())
def linked(a, b, g, k='ndcg@10', n=10000):
    D = grid(a, b, G_(g, k)); G = groups(SETS[g][1]); S = np.array([D[:, i].sum(1) for i in G]).T; C = np.array([len(i) for i in G]); r = np.random.default_rng(0); m = len(D); w = r.multinomial(m, [1 / m] * m, n) / m; p = r.integers(0, len(G), (n, len(G)))
    x = np.concatenate([np.take_along_axis(u @ S, v, 1).sum(1) / C[v].sum(1) for u, v in zip(np.array_split(w, 10), np.array_split(p, 10))]); return {'diff': round(float(D.mean()), 4), 'low': round(float(np.quantile(x, .025)), 4), 'high': round(float(np.quantile(x, .975)), 4), 'groups': len(G)}
out['linked claims drawn together'] = {f'{b} minus {a}, {g}': linked(a, b, g) for a, b, g in (('before', 'leak all', 'touched'), ('before', 'leak all', 'free'), ('before', 'leak all', '300'), ('bm25 itself', 'leak all', '300'), ('plain', 'leak', '300'), ('before', 'plain', '300'), ('plain', 'b128', '300'), ('before', 'food', '300'), ('before', 'food half', '300'), ('before', 'food gentle', '300'), ('bge before', 'bge leak', '300'), ('bge before', 'bge plain', '300'), ('before', 'half', '300'), ('before', 'synthetic', '300')) if a in R and b in R}
cutv = lambda d: lambda x: [x[f'test@{d}'][q]['ndcg@10'] for q in s.test]
out['cut vectors, paired, the 300'] = {f'{b} minus {a} at {d}': span(grid(a, b, cutv(d))) for a, b in (('before', 'matryoshka'), ('plain', 'matryoshka'), ('before', 'plain')) for d in (192, 96, 48)}
# Run A of PLAN_2.md: another half of the library hidden for every seed, so each seed has its own questions: cells that do not exist are NaN, and a draw takes the mean of the cells it has.
N_ = [json.load(open(f)) for f in sorted(glob.glob(f'{BIG}/new_docs/*.json'))]
def cells(arm, tag, base='before'): return np.array([[x[arm][tag][q] - (x[base][tag][q] if base else 0) if q in x[arm][tag] else np.nan for q in nf.test] for x in N_])
def nspan(D, n=10000):
    ok = ~np.isnan(D); Z = np.where(ok, D, 0); r = np.random.default_rng(0); S, Q = D.shape; w = r.multinomial(S, [1 / S] * S, n); c = r.multinomial(Q, [1 / Q] * Q, n); x = ((w @ Z) * c).sum(1) / ((w @ ok.astype(float)) * c).sum(1)
    return {'diff': round(float(D[ok].mean()), 4), 'low': round(float(np.quantile(x, .025)), 4), 'high': round(float(np.quantile(x, .975)), 4), 'each seed': [round(float(np.nanmean(v)), 4) for v in D]}
if N_:
    o = out['new documents'] = {'runs': len(N_), 'training questions, pairs': [[x['questions'], x['pairs']] for x in N_], 'hidden documents': N_[0]['hidden']}
    for w in ('', ', whole library'):
        o['test questions, each seed' + w] = {t: [len(x['before'][t + w]) for x in N_] for t in ('trained', 'new')}
        for arm in ('after', 'averaged'):
            for t in ('trained', 'new'): D = cells(arm, t + w); o[f'{arm}, {t}{w}'] = {'before': round(float(np.nanmean(cells('before', t + w, None))), 4), 'score': round(float(np.nanmean(cells(arm, t + w, None))), 4), 'gain': nspan(D)}
            o[f'{arm}, gain on trained minus gain on new{w}'] = nspan(cells(arm, 'trained' + w) - cells(arm, 'new' + w))
if N_:
    for t in ('trained', 'new'):
        for w in ('', ', whole library'): o[f'averaged minus after, {t}{w}'] = nspan(cells('averaged', t + w, 'after'))
if os.path.exists(f'{H}/shuffled.json'):
    z = json.load(open(f'{H}/shuffled.json')); out['shuffled pairs'] = {'as it is': z['as it is']['mean'], 'as it is, first three of the 188': z['as it is']['first three of the 188'], 'mean vectors subtracted': [z['mean vectors subtracted']['mean'], z['mean vectors subtracted']['first three of the 188']], 'trained on shuffled pairs': [x['mean'] for x in z['shuffled']], 'mean': round(float(np.mean([v for x in z['shuffled'] for v in x['ndcg@10'].values()])), 6)}
    P_ = np.array([[x['ndcg@10'][q] for q in s.test] for x in z['shuffled']]); out['shuffled pairs']['right pairs minus shuffled'] = span(np.array([G_('300', 'ndcg@10')(x) for x in R['unpaired plain']])[:len(P_)] - P_)
json.dump(out, open(f'{H}/results.json', 'w'), indent=1)
if __name__ == '__main__':
    print('unequal seeds, only the common ones compared:', sorted(UNEQ))
    for a, v in out['means'].items(): print(f"{a:16s} n{v['runs']} 300 {v['300']['ndcg@10']:.4f} r10 {v['300']['recall@10']:.3f} 188 {v['188']['ndcg@10']:.4f} top3 {v['first three of the 188, claims']:5.1f} held {v['135']['ndcg@10']:.4f} nf {v['nfcorpus']['ndcg@10']:.4f} seeds {v['seeds, ndcg@10']['300']}")
    for p, v in out['paired'].items(): print(f'{p:32s}', ' | '.join(f"{g} {x['diff']:+.4f} ({x['low']:+.4f} {x['high']:+.4f})" for g, x in v.items() if g in ('touched ndcg@10', 'free ndcg@10', '300 ndcg@10', '188 hit@3', '135 ndcg@10', 'nfcorpus ndcg@10')))
