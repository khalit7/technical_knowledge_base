"""Every number of lesson 3 that the world's numbers.json does not hold. Writes runs/out.json, one key per part.
    export OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1; nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py [part ...]
Parts: tiny two static static-idf near compass linked merge library names cut scale prefix time (CPU, about 15 minutes in all, most of it in cut and prefix); time-gpu needs a free card, under its lock."""
import json, os, sys, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import ragw as W
OUT = f'{H}/out.json'; s = W.scifact(); r = lambda x, d=4: round(float(x), d); unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
WD = json.loads(open(f'{T}/src/world/world_data.js').read().split('RGW_DATA=')[1].rstrip().rstrip(';')); PASS = {n: p['text'] for n, p in WD['passages'].items()}; CL = {n: c['text'] for n, c in WD['claims'].items()}
_m = {}
def model(n, dev='cpu'):
    import torch; torch.set_num_threads(4)
    if (n, dev) not in _m: _m[n, dev] = W.encoder(n, dev)
    return _m[n, dev]
def enc(*t, by='minilm', pre=''): return W.encode(model(by), t, pre)
def order(c, X): return sorted([[p, r(c @ x)] for p, x in zip(PASS, X)], key=lambda x: -x[1])

def tiny():
    import torch; m = model('minilm'); tok = m.tokenizer; bert = m[0].model if hasattr(m[0], 'model') else m[0].auto_model; E = bert.embeddings.word_embeddings.weight.detach().numpy()
    def walk(t):
        x = tok(t, return_tensors='pt'); ids = x['input_ids'][0]
        with torch.no_grad(): o = bert(**x).last_hidden_state[0].numpy()
        return tok.convert_ids_to_tokens(ids), E[ids.numpy()], o
    w = {**{n: walk(t) for n, t in PASS.items()}, **{'claim ' + n: walk(t) for n, t in CL.items()}}; o = {'words in the vocabulary': len(E), 'layers': bert.config.num_hidden_layers, 'parameters': sum(p.numel() for p in bert.parameters())}
    for n in ('twins', 'claim obesity'):
        t, i, v = w[n]; a = v.mean(0); u = unit(a); assert abs(u - enc(PASS.get(n) or CL['obesity'])[0]).max() < 1e-6
        o[n] = {'tokens': t, 'first 8 of each token vector': [[r(x, 3) for x in y[:8]] for y in v], 'mean, first 8': [r(x) for x in a[:8]], 'length of the mean': r(np.sqrt((a ** 2).sum())), 'unit, first 8': [r(x) for x in u[:8]]}
    # the same word piece in different sentences: its vector before the network, and after it
    occ = [('claim birth-weight', 'weight'), ('menopause', 'weight'), ('placenta', 'weight')]; g = lambda k, x, L: unit(w[k][L][w[k][0].index(x)])
    o['weight, cosines after the network'] = {f'{a[0]} / {b[0]}': r(g(*a, 2) @ g(*b, 2), 3) for i, a in enumerate(occ) for b in occ[i + 1:]}; assert all(np.array_equal(g(*occ[0], 1), g(*b, 1)) for b in occ)
    o['weight, first 8'] = {'before, in every sentence': [r(x, 3) for x in w['menopause'][1][w['menopause'][0].index('weight')][:8]], **{'after, ' + k: [r(x, 3) for x in w[k][2][w[k][0].index('weight')][:8]] for k, _ in occ}}
    # no network at all: average the word pieces' starting vectors
    st = lambda k: unit(np.mean([v for x, v in zip(w[k][0], w[k][1]) if x not in ('[CLS]', '[SEP]')], 0)); o['no network'] = {c: order(st('claim ' + c), [st(p) for p in PASS]) for c in CL}
    X, Q = enc(*PASS.values()), enc(*CL.values()); q, p, z = Q[list(CL).index('obesity')], X[list(PASS).index('twins')], X[list(PASS).index('gut')]
    o['by hand'] = {'claim, first 3': [r(x, 3) for x in q[:3]], 'twins, first 3': [r(x, 3) for x in p[:3]], 'gut, first 3': [r(x, 3) for x in z[:3]], 'sum of the first 3 products, twins': r(q[:3] @ p[:3]), 'sum of the first 3 products, gut': r(q[:3] @ z[:3]),
                    'running sum, twins': {k: r(q[:k] @ p[:k]) for k in (1, 2, 3, 10, 50, 100, 200, 300, 384)}, 'running sum, gut': {k: r(q[:k] @ z[:k]) for k in (1, 2, 3, 10, 50, 100, 200, 300, 384)}, 'cosine, twins': r(q @ p), 'cosine, gut': r(q @ z)}
    pairs = [('obesity', 'body-mass index'), ('environmental', 'environment'), ('determined', 'influences'), ('birth weight', 'birthweight'), ('prison', 'jail'), ('obesity', 'river'), ('obesity', 'prison'), ('Bcl2', 'BCL-2')]; o['pairs'] = [[a, b, r(np.dot(*enc(a, b)), 3)] for a, b in pairs]
    sw = 'The risk of female prisoners harming themselves is ten times that of male prisoners.'; ng = 'Obesity is not determined solely by environmental factors.'; o['opposites'] = {'self-harm, turned round': [sw, r(np.dot(*enc(CL['self-harm'], sw)))], 'obesity, with not': [ng, r(np.dot(*enc(CL['obesity'], ng)))]}
    o['unit vectors, first 8'] = {**{n: [r(v, 3) for v in x[:8]] for n, x in zip(PASS, X)}, 'claim': [r(v, 3) for v in q[:8]]}
    assert abs(q @ p - WD['cosine']['minilm']['obesity']['twins']) < 2e-4; return o

def two():
    """One vector for two subjects: twins and jail written as one passage, among the other six."""
    q = enc(CL['obesity'])[0]; o = {'alone': order(q, enc(*PASS.values()))}
    for a, b in (('twins', 'jail'), ('jail', 'twins')): o[f'{a} then {b}'] = r(q @ enc(PASS[a] + ' ' + PASS[b])[0])
    o['self-harm with twins then jail'] = r(enc(CL['self-harm'])[0] @ enc(PASS['twins'] + ' ' + PASS['jail'])[0]); o['all eight in one'] = {c: r(enc(t)[0] @ enc(' '.join(PASS.values()))[0]) for c, t in CL.items()}; return o

def static():
    """The full library without the network: the mean of the word pieces' starting vectors (no [CLS], no [SEP]), first 256 pieces, as MiniLM reads them."""
    m = model('minilm'); tok = m.tokenizer; bert = m[0].model if hasattr(m[0], 'model') else m[0].auto_model; E = bert.embeddings.word_embeddings.weight.detach().numpy()
    f = lambda ts: unit(np.stack([E[i[1:-1]].mean(0) for i in tok(list(ts), truncation=True, max_length=256)['input_ids']])); ids = list(s.texts); X, Q = f(s.texts.values()), f([s.claims[q] for q in s.test]); a = {q: W.one([d for d, _ in l], s.rel[q]) for q, l in zip(s.test, W.search(Q, X, ids, 1000))}; R = W.run('scifact', 'minilm'); b = {q: W.one([d for d, _ in R[q]], s.rel[q]) for q in s.test}
    return {'ndcg@10 (300)': r(np.mean([x['ndcg@10'] for x in a.values()])), 'first 3 of the 188': int(sum(a[q]['hit@3'] for q in s.answerable)), 'paired nDCG@10 (300), network minus none': W.paired([a[q]['ndcg@10'] for q in s.test], [b[q]['ndcg@10'] for q in s.test])}

def static_idf():
    """The same without the network, but each piece's row counts by how rare the piece is in the library (idf, lesson 1's formula)."""
    from collections import Counter
    m = model('minilm'); tok = m.tokenizer; bert = m[0].model if hasattr(m[0], 'model') else m[0].auto_model; E = bert.embeddings.word_embeddings.weight.detach().numpy(); ids = list(s.texts)
    df = Counter(x for i in tok(list(s.texts.values()))['input_ids'] for x in set(i[1:-1])); w = np.array([np.log(1 + (len(ids) - df[i] + .5) / (df[i] + .5)) for i in range(len(E))])
    f = lambda ts: unit(np.stack([(E[i[1:-1]] * w[i[1:-1]][:, None]).sum(0) for i in tok(list(ts), truncation=True, max_length=256)['input_ids']])); a = {q: W.one([d for d, _ in l], s.rel[q]) for q, l in zip(s.test, W.search(f([s.claims[q] for q in s.test]), f(s.texts.values()), ids, 1000))}
    return {'ndcg@10 (300)': r(np.mean([x['ndcg@10'] for x in a.values()])), 'first 3 of the 188': int(sum(a[q]['hit@3'] for q in s.answerable))}

def near():
    """The token "weight" after the network, in three sentences, against the vector of a short phrase. PHRASES were tried in this order; the page shows three of them and says so."""
    import torch; m = model('minilm'); tok = m.tokenizer; bert = m[0].model if hasattr(m[0], 'model') else m[0].auto_model; o = {}
    def word(t):
        x = tok(t, return_tensors='pt'); i = tok.convert_ids_to_tokens(x['input_ids'][0]).index('weight')
        with torch.no_grad(): return unit(bert(**x).last_hidden_state[0].numpy())[i]
    V = {'claim': word(CL['birth-weight']), 'menopause': word(PASS['menopause']), 'placenta': word(PASS['placenta'])}
    for p in ('a placenta', 'the weight of a placenta', 'a newborn baby', 'the weight of a newborn baby', 'an overweight woman', 'the body weight of an adult', 'body fat', 'obesity', 'the size of the placenta', 'infant size at birth', 'birth', 'body', 'fat', 'baby', 'placenta', 'pregnancy', 'adult'): v = enc(p)[0]; o[p] = {k: r(v @ x, 3) for k, x in V.items()}
    return o

def compass():
    """Section 10's worked case. Four passages as arrows of length 1: with 2 numbers north and south are never both in the top two, whatever the question; with 3 numbers every pair can be."""
    from itertools import combinations
    two_ = {'north': (0, 1), 'east': (1, 0), 'south': (0, -1), 'west': (-1, 0)}; three = {'north': (0, .8, .6), 'east': (.8, 0, -.6), 'south': (0, -.8, .6), 'west': (-.8, 0, -.6)}; n = list(two_); g = np.random.default_rng(0); o = {}
    def tops(P, Q):
        S = Q @ np.array([P[x] for x in n]).T; i = np.argsort(-S, 1)[:, :2]; return sorted({'+'.join(sorted((n[a], n[b]))) for a, b in i})
    a = np.deg2rad(np.arange(0, 360, .01) + .005); o['2 numbers, 36,000 questions round the circle: pairs that come first'] = tops(two_, np.c_[np.cos(a), np.sin(a)])
    o['3 numbers: pairs that come first'] = tops(three, unit(g.normal(size=(20000, 3)))); assert len(o['3 numbers: pairs that come first']) == 6 and len(o['2 numbers, 36,000 questions round the circle: pairs that come first']) == 4
    most = 0                                         # any four arrows, not only these: on a circle at most four of the six pairs
    for _ in range(300): v = unit(g.normal(size=(4, 2))); most = max(most, len(tops(dict(zip(n, v)), np.c_[np.cos(a[::20]), np.sin(a[::20])])))
    o['2 numbers, 300 random sets of four arrows: most pairs reached'] = most; q = np.array([0, 0, 1.]); o['3 numbers, question (0, 0, 1)'] = {x: r(np.dot(q, three[x]), 2) for x in n}; o['2 numbers, question (0.6, 0.8)'] = {x: r(np.dot((.6, .8), two_[x]), 2) for x in n}
    assert all(abs(np.linalg.norm(v) - 1) < 1e-9 for v in three.values()); return o

# Claims that share a marked abstract are one group; whole groups are drawn (lesson 2's method).
def groups(qs):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in qs:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in qs])
def weights(qs): j = groups(qs); k = j.max() + 1; g = np.random.default_rng(0); return np.stack([np.bincount(g.integers(0, k, k), minlength=k)[j] for _ in range(10000)]).astype(float)
pack = lambda m, v: {'diff': r(m), 'low': r(np.percentile(v, 2.5)), 'high': r(np.percentile(v, 97.5))}

def linked():
    """Every comparison again with claims that share a marked abstract drawn together (lesson 2's method, same seed), beside the plain range."""
    sys.path.insert(0, f'{T}/src/lesson0'); import re, training_claims as TC; new = TC.sets()[2]; bm = W.BM25(s.texts); o = {}; allq = list(dict.fromkeys(s.test + new)); F = {'bm25': {q: W.one([d for d, _ in bm.search(s.claims[q], 1000)], s.rel[q]) for q in allq}}
    for n in ('minilm', 'bge'):
        d, X = W.vectors('scifact', n, 'docs'); qi, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qi)}; F[n] = {q: W.one([x for x, _ in l], s.rel[q]) for q, l in zip(allq, W.search(Q[[at[q] for q in allq]], X, d, 1000))}
    name = lambda q: any(re.search(r'\d', w) and re.search('[A-Za-z]', w) or len(re.findall('[A-Z]', w)) > 1 for w in re.findall(r'[\w-]+', s.claims[q]))
    for lab, qs in (('300', s.test), ('188', s.answerable), ('320', new)):
        w = weights(qs); a = np.array([name(q) for q in qs]); o[lab] = {'claims': len(qs), 'groups': int(groups(qs).max() + 1), 'with a name': int(a.sum())}
        for n in ('minilm', 'bge'):
            for m in ('hit@3', 'ndcg@10'):
                x = np.array([F[n][q][m] - F['bm25'][q][m] for q in qs]); f = lambda k: (w[:, k] @ x[k]) / w[:, k].sum(1)
                o[lab][f'{n}, {m}'] = {'linked': pack(x.mean(), f(a | True)), 'plain': W.paired(np.zeros(len(x)), x), 'with a name': pack(x[a].mean(), f(a)), 'without': pack(x[~a].mean(), f(~a)), 'with minus without': pack(x[a].mean() - x[~a].mean(), f(a) - f(~a))}
    U = [len({d for d, _ in W.run('scifact', 'bm25')[q][:3]} | {d for d, _ in W.run('scifact', 'minilm')[q][:3]}) for q in s.answerable]; J = W.run('scifact', 'rrf-minilm')
    o['two first threes together, passages on average'] = r(np.mean(U), 2); o['joined list, first 3 of the 188'] = int(sum(W.one([d for d, _ in J[q]], s.rel[q])['hit@3'] for q in s.answerable)); return o

def merge():
    """Why the two lists merged and cut to three (reciprocal rank fusion, the world's rrf-minilm run) hold fewer claims than BM25 alone; how the 17 phrases of part near behave; how many claims have one marked abstract; the prefix ranges with linked claims."""
    B, M, J = ([{d: i for i, (d, _) in enumerate(W.run('scifact', n)[q], 1)} for q in s.answerable] for n in ('bm25', 'minilm', 'rrf-minilm')); o = {'lost': [], 'gained': []}; best = lambda t, q: min(t.get(d, 9999) for d in s.rel[q])
    for q, b, m, j in zip(s.answerable, B, M, J):
        x = [best(t, q) for t in (b, m, j)]
        if (min(x[:2]) <= 3) != (x[2] <= 3): o['lost' if x[2] > 3 else 'gained'].append({'claim': q, 'marked, place in bm25, minilm, merged': x, 'places in bm25 and minilm of those above it': [[b.get(d), m.get(d)] for d in list(j)[:x[2] - 1]]})
    home = {'a placenta': 'placenta', 'the weight of a placenta': 'placenta', 'a newborn baby': 'claim', 'the weight of a newborn baby': 'claim', 'an overweight woman': 'menopause', 'the body weight of an adult': 'menopause', 'body fat': 'menopause', 'obesity': 'menopause', 'the size of the placenta': 'placenta', 'infant size at birth': 'claim', 'birth': 'claim', 'body': 'menopause', 'fat': 'menopause', 'baby': 'claim', 'placenta': 'placenta', 'adult': 'menopause'}      # 'pregnancy' has no obvious home
    n = near(); ok = [p for p, h in home.items() if max(n[p], key=n[p].get) == h]; o['phrases'] = {'tried': len(n), 'with an obvious home': len(home), 'closest to it': len(ok), 'not': [p for p in home if p not in ok]}
    o['claims with one marked abstract, of 300'] = sum(len(s.rel[q]) == 1 for q in s.test); w = weights(s.test); o['prefix, without minus with, linked'] = {}
    for k in ('bge', 'qwen3'):
        d, X = W.vectors('scifact', k, 'docs'); base = W.run('scifact', k); Q = W.encode(model(k), [s.claims[q] for q in s.test], '', 16); x = np.array([W.one([y for y, _ in l], s.rel[q])['ndcg@10'] - W.one([y for y, _ in base[q]], s.rel[q])['ndcg@10'] for q, l in zip(s.test, W.search(Q, X, d, 100))]); o['prefix, without minus with, linked'][k] = pack(x.mean(), (w @ x) / w.sum(1))
    return o

RUNS = ('bm25', 'minilm', 'bge', 'qwen3')
def place(run, q):
    l = [d for d, _ in run[q]]; return min([l.index(d) + 1 for d in s.rel[q] if d in l] or [9999])
def library():
    R = {n: W.run('scifact', n) for n in RUNS}; o = {}; KS = ('hit@3', 'hit@10', 'recall@3', 'recall@10', 'ndcg@10')
    for name, ids in (('300', s.test), ('188', s.answerable)):
        M = {n: [W.one([d for d, _ in R[n][q]], s.rel[q]) for q in ids] for n in RUNS}
        o[name] = {n: {**{k: r(np.mean([x[k] for x in M[n]])) for k in KS}, 'in the first 3': int(sum(x['hit@3'] for x in M[n])), 'in the first 10': int(sum(x['hit@10'] for x in M[n]))} for n in RUNS}
        o[name]['paired, minus bm25'] = {n: {k: W.paired([x[k] for x in M['bm25']], [x[k] for x in M[n]]) for k in KS} for n in RUNS[1:]}
        for n in RUNS[1:]:
            a, b = ({q: place(R[x], q) <= 3 for q in ids} for x in ('bm25', n)); o[name][f'first 3, bm25 and {n}'] = {'both': sum(a[q] and b[q] for q in ids), 'words only': sum(a[q] and not b[q] for q in ids), 'meaning only': sum(b[q] and not a[q] for q in ids), 'neither': sum(not a[q] and not b[q] for q in ids)}
    o['one only (188), place of the first marked abstract'] = [[q, *(place(R[n], q) for n in RUNS), s.claims[q], [s.docs[d]['title'] for d in s.rel[q]]] for q in s.answerable if (place(R['bm25'], q) <= 3) != (place(R['minilm'], q) <= 3)]
    o['the three claims'] = {c: {n: {d: next((i for i, x in enumerate(R[n][q], 1) if x[0] == d), None) for d in s.rel[q]} for n in RUNS} for c, q in (('self-harm', '1270'), ('obesity', '873'), ('birth-weight', '1379'))}
    o['obesity, first five'] = {n: [[s.docs[d]['title'], r(x, 3), d in s.rel['873']] for d, x in R[n]['873'][:5]] for n in RUNS}; o['CTCF, first five'] = {n: [[s.docs[d]['title'], r(x, 3), d in s.rel['1024']] for d, x in R[n]['1024'][:5]] for n in RUNS}
    return o

def names():
    """A pattern seen on the 188 (claims with a name such as CTCF or PPM1D do worse by meaning), tested on the 320 unused training claims of lesson 0's plan. A name: a piece of the claim with a digit in it or two capitals."""
    import re, training_claims as TC
    main = TC.sets()[2]; name = lambda q: any(re.search(r'\d', w) and re.search('[A-Za-z]', w) or len(re.findall('[A-Z]', w)) > 1 for w in re.findall(r'[\w-]+', s.claims[q])); bm = W.BM25(s.texts); o = {'claims': len(main)}
    for n in ('minilm', 'bge'):
        dids, X = W.vectors('scifact', n, 'docs'); qids, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qids)}
        for lab, ids in (('188', s.answerable), ('320 unused', main)):
            L = W.search(Q[[at[q] for q in ids]], X, dids, 1000); A = {q: W.one([d for d, _ in bm.search(s.claims[q], 1000)], s.rel[q]) for q in ids}; B = {q: W.one([d for d, _ in l], s.rel[q]) for q, l in zip(ids, L)}; e = o.setdefault(f'{n}, {lab}', {})
            for g, sub in (('all', ids), ('with a name', [q for q in ids if name(q)]), ('without', [q for q in ids if not name(q)])):
                e[g] = {'claims': len(sub), **{k: {'bm25': r(np.mean([A[q][k] for q in sub])), n: r(np.mean([B[q][k] for q in sub])), 'paired': W.paired([A[q][k] for q in sub], [B[q][k] for q in sub])} for k in ('hit@3', 'ndcg@10')}}
                e[g]['words only, meaning only'] = [int(sum(A[q]['hit@3'] > B[q]['hit@3'] for q in sub)), int(sum(B[q]['hit@3'] > A[q]['hit@3'] for q in sub))]
    return o

def cut():
    m = model('minilm'); tok = m.tokenizer; ids = list(s.texts); n = {d: len(tok(t)['input_ids']) for d, t in s.texts.items()}; o = {'abstracts over 256 tokens': sum(x > 256 for x in n.values()), 'median tokens': int(np.median(list(n.values()))), 'longest': max(n.values())}
    def end(d, i): return len(tok(s.docs[d]['title'] + ' ' + ' '.join(x.strip() for x in s.sentences[d][:i + 1]))['input_ids']) - 1           # the token at which sentence i ends, [CLS] counted
    ev = [(q, d, i) for q in s.answerable for d, es in s.evidence[q].items() for i in {i for e in es for i in e['sentences']}]; o['evidence sentences of the 188'] = len(ev); o['of them ending after token 256'] = sum(end(d, i) > 256 for q, d, i in ev); first = {}
    for q, d, i in ev: first[q, d] = min(first.get((q, d), 9999), end(d, i))
    o['claim and abstract pairs with evidence'] = len(first); o['pairs whose first evidence sentence ends after 256'] = sum(x > 256 for x in first.values())
    o['twins'] = {'tokens': n['27393799'], 'our sentence ends at': end('27393799', 8), 'our sentence starts after': end('27393799', 7)}; o['CTCF'] = {d: [n[d], first.get(('1024', d))] for d in s.rel['1024']}
    qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; Qt = Q[[at[q] for q in s.test]]; base = None; q = Q[at['873']]
    o['obesity claim'] = {'whole abstract, first 256 tokens': r(q @ enc(s.texts['27393799'])[0]), 'the sentence alone': r(q @ enc(PASS['twins'])[0])}
    for L in (64, 128, 256, 512):
        m.max_seq_length = L; X = W.encode(m, s.texts.values()); run = {c: l for c, l in zip(s.test, W.search(Qt, X, ids, 1000))}; e = [W.one([d for d, _ in run[c]], s.rel[c]) for c in s.test]; k = {c: x for c, x in zip(s.test, e)}
        o[f'read {L}'] = {'ndcg@10 (300)': r(np.mean([x['ndcg@10'] for x in e])), 'first 3 of the 188': int(sum(k[c]['hit@3'] for c in s.answerable)), 'twins abstract at': [d for d, _ in run['873']].index('27393799') + 1}; o.setdefault('_', {})[L] = [x['ndcg@10'] for x in e]; print(L, o[f'read {L}'], flush=True)
    m.max_seq_length = 256; v = o.pop('_'); o['paired nDCG@10 (300), 512 minus 256'] = W.paired(v[256], v[512]); o['256 minus 128'] = W.paired(v[128], v[256]); return o

def scale():
    """What an unrelated pair scores: 20,000 random claim and abstract pairs (not marked for each other), and the best and the marked abstract of each of the 300 claims."""
    g = np.random.default_rng(0); o = {}
    for n in W.EMBEDDERS:
        d, X = W.vectors('scifact', n, 'docs'); qi, Q = W.vectors('scifact', n, 'claims'); at = {q: i for i, q in enumerate(qi)}; ix = {x: i for i, x in enumerate(d)}; S = Q[[at[q] for q in s.test]] @ X.T
        a, b = g.integers(0, 300, 20000), g.integers(0, len(d), 20000); keep = [d[j] not in s.rel[s.test[i]] for i, j in zip(a, b)]; v = S[a, b][keep]; mk = np.array([S[i, ix[x]] for i, q in enumerate(s.test) for x in s.rel[q]]); top = S.max(1)
        o[n] = {'random pairs': int(len(v)), 'random, median': r(np.median(v), 3), 'random, 1% above': r(np.quantile(v, .99), 3), 'marked, median': r(np.median(mk), 3), 'best of each claim, median': r(np.median(top), 3), 'claims whose best is over .7': int((top > .7).sum()), 'best over .7 and not marked': int(sum(t > .7 and d[j] not in s.rel[q] for t, j, q in zip(top, S.argmax(1), s.test)))}
    return o

def prefix():
    """The prefix left out on the claims only. The abstracts have none in either case."""
    o = {}; tests = [s.claims[q] for q in s.test]
    for n in ('bge', 'qwen3'):
        d, X = W.vectors('scifact', n, 'docs'); base = W.run('scifact', n); a = [W.one([x for x, _ in base[q]], s.rel[q])['ndcg@10'] for q in s.test]; Q = W.encode(model(n), tests, '', 16); b = [W.one([x for x, _ in l], s.rel[q])['ndcg@10'] for q, l in zip(s.test, W.search(Q, X, d, 100))]
        o[n] = {'with': r(np.mean(a)), 'without': r(np.mean(b)), 'without minus with': W.paired(a, b), 'the prefix': W.prefix(n)}; print(n, o[n], flush=True)
    return o

def timing(dev):
    import torch; o = {'machine': {'cpu': 'AMD Ryzen 9 9950X, 4 threads', 'cuda': 'RTX 5090'}[dev]}; qs = [s.claims[q] for q in s.test[:100]]
    for n in W.EMBEDDERS:
        m = model(n, dev); pre = W.prefix(n); W.encode(m, qs[:10], pre, 1); rep = []
        for _ in range(5):
            t = []
            for x in qs: a = time.perf_counter(); W.encode(m, [x], pre, 1); t.append(1000 * (time.perf_counter() - a))
            rep.append(float(np.median(t)))
        o[n] = {'encode one claim, ms: median of 100, five repeats': [round(x, 2) for x in rep]}
    for n in W.EMBEDDERS:
        d, X = W.vectors('scifact', n, 'docs'); _, Q = W.vectors('scifact', n, 'claims'); X = np.ascontiguousarray(X); t = []
        if dev == 'cpu':
            if n == 'minilm':
                bm = W.BM25(s.texts); u = []
                for x in qs: a = time.perf_counter(); bm.search(x, 10); u.append(1000 * (time.perf_counter() - a))
                o['BM25 in plain Python (the course\'s own), one claim, ms, median of 100'] = round(float(np.median(u)), 2)
            for q in Q[:200]: a = time.perf_counter(); k = X @ q; j = np.argpartition(-k, 10)[:10]; j = j[np.argsort(-k[j])]; t.append(1000 * (time.perf_counter() - a))
            o[n]['compare with all 5,183 and keep 10, ms, median of 200'] = round(float(np.median(t)), 3); o[n]['bytes'] = X.nbytes
    return o
def time_(): return timing('cpu')
def time_gpu(): return timing('cuda')
PARTS = {'tiny': tiny, 'two': two, 'static': static, 'static-idf': static_idf, 'near': near, 'compass': compass, 'linked': linked, 'merge': merge, 'library': library, 'names': names, 'cut': cut, 'scale': scale, 'prefix': prefix, 'time': time_, 'time-gpu': time_gpu}
if __name__ == '__main__':
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for p in sys.argv[1:] or [x for x in PARTS if x != 'time-gpu']:
        out[p] = PARTS[p](); json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False); print('wrote', p, flush=True)
