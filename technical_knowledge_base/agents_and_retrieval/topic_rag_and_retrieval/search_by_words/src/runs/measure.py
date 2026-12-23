"""Every number of lesson 1 that is not already in the world's numbers.json. CPU only, a few minutes.
usage: OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/rag/venv/bin/python -B measure.py [part ...]   (parts: tiny library example steps tokens grid variants fields misses spelling time review)
Writes out.json (one key per part; parts can be rerun one by one). Ranks and counts repeat exactly; seconds do not."""
import collections, json, math, os, re, statistics as st, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '..', 'src', 'world')]
import ragw as W, bm25 as L
OUT = f'{HERE}/out.json'; out = json.load(open(OUT)) if os.path.exists(OUT) else {}
s = W.scifact(); T, A = s.test, s.answerable; r4 = lambda x: round(float(x), 4)
IDS = list(s.texts); M = lambda q: s.rel[q]
tiny = json.load(open(f'{W.HERE}/numbers.json'))['tiny']['values']
world = json.loads(open(f'{W.HERE}/world_data.js').read().split('RGW_DATA=')[1].rstrip().rstrip(';').replace('<\\/', '</'))
TP = {n: p['text'] for n, p in world['passages'].items()}; TC = {n: c['text'] for n, c in world['claims'].items()}

def hits(run, ids, ks=(1, 3, 10, 100)):
    return {f'hit@{k}': sum(any(d in M(q) for d in run[q][:k]) for q in ids) for k in ks}
def full(run):
    e = W.evaluate(run, s.rel, T); return {'of 300': hits(run, T), 'of 188': hits(run, A), 'ndcg@10 (300)': e['ndcg@10'], 'recall@100 (300)': e['recall@100']}
def per(run, ids, m): return [W.one(run[q], s.rel[q])[m] for q in ids]
def pair(a, b, ms=('hit@3', 'hit@10', 'ndcg@10')): return {**{m: W.paired(per(a, T, m), per(b, T, m)) for m in ms}, **{m + ' (188)': W.paired(per(a, A, m), per(b, A, m)) for m in ms[:2]}}
def rank_by(bm, weights, claims=None):
    """Runs from a matrix of word weights (passages x words), one score per claim word, ties in the order of the collection."""
    r = {}
    for q in (claims or T):
        js = [bm.vocab[t] for t in bm.words(s.claims[q]) if t in bm.vocab]
        x = np.asarray(weights[:, js].sum(axis=1)).ravel() if js else np.zeros(bm.N)
        top = np.argsort(-x, kind='stable')[:100]; r[q] = [IDS[i] for i in top if x[i] > 0]
    return r

def part_tiny():
    ix = L.build_index(TP, W.words); post, length, avg = ix; o = {'words in the index': len(post), 'entries': sum(map(len, post.values())), 'words in all': sum(length.values()), 'in one passage only': sum(len(v) == 1 for v in post.values()), 'shared': {w: v for w, v in sorted(post.items()) if len(v) > 1 or max(v.values()) > 1}, 'claims': {}}
    for c, t in TC.items():
        ws = W.words(t); mine = L.search(t, ix, W.words, 8); assert [[d, r4(x)] for d, x in mine] == tiny['claims'][c]['ranking']['bm25'], c
        N = len(TP); idf = lambda w: math.log(1 + (N - len(post[w]) + .5) / (len(post[w]) + .5)); f = {
            'count': lambda w, d, n: 1, 'rare counts more': lambda w, d, n: idf(w), 'every mention counts': lambda w, d, n: idf(w) * n, 'repeats count less (k1 0.9)': lambda w, d, n: idf(w) * n * 1.9 / (n + .9),
            'BM25 (k1 0.9, b 0.4)': lambda w, d, n: idf(w) * n * 1.9 / (n + .9 * (.6 + .4 * length[d] / avg)), "Lucene's (k1 1.2, b 0.75)": lambda w, d, n: idf(w) * n * 2.2 / (n + 1.2 * (.25 + .75 * length[d] / avg))}
        o['claims'][c] = {'entries read': sum(len(post.get(w, {})) for w in ws), 'steps': {k: sorted(([d, r4(x)] for d, x in ((d, sum(g(w, d, post[w][d]) for w in ws if d in post.get(w, {}))) for d in TP) if x), key=lambda x: -x[1]) for k, g in f.items()}}
    prison = math.log(1 + 6.5 / 2.5); o['prison in needs, by mentions'] = {n: r4(prison * n * 1.9 / (n + .9 * (.6 + .4 * 11 / 12))) for n in (1, 2, 3, 5, 10, 100)}
    return o

def part_library():
    post, length, avg = L.build_index(s.texts, W.words); n = sorted((len(v) for v in post.values()), reverse=True); raw = [len(re.findall(r'[a-z0-9]+', t.lower())) for t in s.texts.values()]
    read = {q: sum(len(post.get(w, {})) for w in W.words(s.claims[q])) for q in T}; met = {q: len(set().union(*[post.get(w, {}).keys() for w in W.words(s.claims[q])])) for q in T}
    lens = sorted(length.values()); rows = lambda ws: {w: len(post.get(w, {})) for w in ws}
    return {'abstracts': len(length), 'words before stop words': sum(raw), 'words after': sum(length.values()), 'share that are stop words': r4(1 - sum(length.values()) / sum(raw)), 'average length': r4(avg), 'shortest, 10%, median, 90%, longest': [lens[0], *[int(np.percentile(lens, p)) for p in (10, 50, 90)], lens[-1]],
            'different words': len(post), 'entries': sum(n), 'in one abstract only': sum(x == 1 for x in n), 'in more than half': sum(x > len(length) / 2 for x in n), 'longest lists': sorted(((w, len(v)) for w, v in post.items()), key=lambda x: -x[1])[:12],
            'claim words, mean': r4(np.mean([len(W.words(s.claims[q])) for q in T])), 'entries read per claim, mean': r4(np.mean(list(read.values()))), 'median': int(st.median(read.values())), 'abstracts met per claim, mean': r4(np.mean(list(met.values()))), 'median abstracts met': int(st.median(met.values())),
            'df of the tiny claims words': {c: rows(dict.fromkeys(W.words(t))) for c, t in TC.items()}, 'idf': {c: {w: r4(math.log(1 + (5183 - x + .5) / (x + .5))) for w, x in rows(dict.fromkeys(W.words(t))).items()} for c, t in TC.items()}}

def part_example():
    """The three tiny claims, and claim 1099 of the old page, on the full library."""
    bm = W.BM25(s.texts); Tf = bm.tf.tocsr(); o = {}
    for name, q in (('self-harm', '1270'), ('birth-weight', '1379'), ('obesity', '873'), ('statins', '1099')):
        ws = W.words(s.claims[q]); full_ = bm.search(s.claims[q], 5183); ids = [d for d, _ in full_]; rows = []
        show = list(dict.fromkeys(ids[:5] + [d for d in M(q) if d in ids]))
        for d in show:
            i = bm.ids.index(d); rows.append({'abstract': d, 'title': s.docs[d]['title'], 'rank': ids.index(d) + 1, 'score': r4(dict(full_)[d]), 'marked': d in M(q), 'length': bm.len[i], 'parts': {t: [int(bm.tf[i, bm.vocab[t]]), r4(bm.W[i, bm.vocab[t]])] for t in dict.fromkeys(ws) if t in bm.vocab and bm.tf[i, bm.vocab[t]]}})
        o[name] = {'claim': q, 'text': s.claims[q], 'label': s.label(q), 'words': ws, 'found': len(ids), 'df': {t: int(bm.df[bm.vocab[t]]) if t in bm.vocab else 0 for t in dict.fromkeys(ws)}, 'idf': {t: r4(bm.idf[bm.vocab[t]]) for t in dict.fromkeys(ws) if t in bm.vocab}, 'rows': rows}
    top = [bm.search(s.claims[q], 1)[0][1] for q in T]; right = [bm.search(s.claims[q], 1)[0][0] in M(q) for q in T]
    o['best score over the 300'] = {'lowest': r4(min(top)), 'median': r4(st.median(top)), 'highest': r4(max(top)), 'marked first, median': r4(st.median(x for x, y in zip(top, right) if y)), 'not marked first, median': r4(st.median(x for x, y in zip(top, right) if not y))}
    return o

def part_steps():
    """The scoring of the lesson, one repair at a time, on the full library."""
    import scipy.sparse as sp
    bm = W.BM25(s.texts); t = bm.tf.tocoo(); n = t.data; idf = bm.idf[t.col]; ln = np.array(bm.len, float)[t.row] / bm.avg; mk = lambda v: sp.csc_matrix((v, (t.row, t.col)), shape=t.shape)
    V = {'count': np.ones_like(n), 'rare counts more': idf, 'every mention counts': idf * n, 'repeats count less (k1 0.9)': idf * n * 1.9 / (n + .9), 'BM25 (k1 0.9, b 0.4)': idf * n * 1.9 / (n + .9 * (.6 + .4 * ln)), "Lucene's (k1 1.2, b 0.75)": idf * n * 2.2 / (n + 1.2 * (.25 + .75 * ln))}
    R = {k: rank_by(bm, mk(v)) for k, v in V.items()}; ref = W.run('scifact', 'bm25'); assert all(R['BM25 (k1 0.9, b 0.4)'][q][:10] == [d for d, _ in ref[q]][:10] for q in T)
    noplus = rank_by(bm, mk(idf * n / (n + .9 * (.6 + .4 * ln)))); ks = list(V); o = {k: full(r) for k, r in R.items()}
    o['paired (over the 300; (188): over the 188)'] = {f'{b} minus {a}': pair(R[a], R[b]) for a, b in [*zip(ks, ks[1:]), (ks[1], ks[3]), (ks[0], ks[4])]}; o['same top 10 without (k1 + 1)'] = sum(noplus[q][:10] == R[ks[4]][q][:10] for q in T)
    ties = {q: (lambda x: int((x == x.max()).sum()))(np.asarray(mk(V['count'])[:, [bm.vocab[w] for w in bm.words(s.claims[q]) if w in bm.vocab]].sum(axis=1)).ravel()) for q in T}
    o['count: abstracts tied for first, median and mean'] = [st.median(ties.values()), r4(st.mean(ties.values()))]; o['count: claims with a tie for first'] = sum(v > 1 for v in ties.values()); o['count: ties'] = {n_: ties[q] for n_, q in (('self-harm', '1270'), ('birth-weight', '1379'), ('obesity', '873'))}
    o['why counting fails'] = {q: {'claim': s.claims[q], 'ties': ties[q], 'marked rank, count': next((i for i, d in enumerate(R[ks[0]][q], 1) if d in M(q)), None), 'marked rank, idf': next((i for i, d in enumerate(R[ks[1]][q], 1) if d in M(q)), None), 'first by count': s.docs[R[ks[0]][q][0]]['title'][:120], 'first by idf': s.docs[R[ks[1]][q][0]]['title'][:120]} for q in A if len(s.claims[q]) < 75}
    return o

CUT = {"wren's: lower case, stop words out, Porter stems": dict(), 'no stemming': dict(stem=False), 'stop words kept': dict(stop=False), 'neither': dict(stem=False, stop=False), 'one-character words dropped': dict(least=2)}
def cutter(stem=True, stop=True, least=1): return lambda t: [W.stem(w) if stem else w for w in re.findall(r'[a-z0-9]+', t.lower()) if (not stop or w not in W.STOP) and len(w) >= least]
def part_tokens():
    o = {}; R = {}
    for k, kw in CUT.items():
        bm = W.BM25(s.texts, words=cutter(**kw)); R[k] = rank_by(bm, bm.W); o[k] = {**full(R[k]), 'different words': len(bm.vocab), 'entries': int(bm.tf.nnz)}
    first = next(iter(CUT)); o['paired (over the 300; (188): over the 188)'] = {f"wren's minus {k}": pair(R[k], R[first]) for k in list(CUT)[1:]}
    one = [q for q in T if re.search(r'(?<![a-z0-9])[a-z0-9](?![a-z0-9])', s.claims[q].lower()) and any(len(w) == 1 and w not in W.STOP for w in re.findall(r'[a-z0-9]+', s.claims[q].lower()))]
    neg = [q for q in T if re.search(r'\b(no|not)\b', s.claims[q].lower())]; o['claims with a one-character word (not a stop word)'] = [len(one), [s.claims[q] for q in one[:4]]]; o['claims with no or not'] = [len(neg), [s.claims[q] for q in neg[:4]]]
    o['stems'] = {w: W.stem(w) for w in 'prison prisoner prisoners prisoned decrease decreases decreased decreasing environment environmental environmentally develop development developing obese obesity birth birthweight organ organic organism organization university universe universal general generic generate cancer cancers statin statins woman women men man'.split()}
    o['cut'] = {t: W.words(t) for t in ('Type 1 Diabetes', 'IL-6', 'H2A.Z', 'X causes Y', 'X does not cause Y', 'vitamin A', 'Statins decrease blood cholesterol.')}
    col = collections.defaultdict(set)
    for t in s.texts.values():
        for w in re.findall(r'[a-z0-9]+', t.lower()): col[W.stem(w)].add(w)
    o['one stem, many words'] = {k: sorted(col[k]) for k in ('organ', 'univers', 'gener', 'prison', 'environ', 'environment', 'obes', 'develop', 'decreas')}
    return o

def part_grid():
    K, B = [.2, .4, .6, .9, 1.2, 1.5, 2, 3, 5], [0, .2, .4, .6, .75, .9, 1]; o = {'test': {}, 'train': {}}; R = {}
    for k1 in K:
        for b in B:
            bm = W.BM25(s.texts, k1, b)
            for sp, ids in (('test', T), ('train', s.train)):
                r = rank_by(bm, bm.W, ids); o[sp][f'{k1:g}|{b:g}'] = r4(np.mean([W.one(r[q], s.rel[q])['ndcg@10'] for q in ids]))
                if sp == 'test': R[f'{k1:g}|{b:g}'] = r
    bt = max(o['train'], key=o['train'].get); bs = max(o['test'], key=o['test'].get); o.update({'best on train': [bt, o['train'][bt], o['test'][bt]], 'best on test': [bs, o['test'][bs]], "wren's": o['test']['0.9|0.4'], "Lucene's": o['test']['1.2|0.75']})
    o['paired'] = {'best on train minus wren': pair(R['0.9|0.4'], R[bt]), "Lucene's minus wren": pair(R['0.9|0.4'], R['1.2|0.75']), 'b 0.4 minus b 0, at k1 0.9': pair(R['0.9|0'], R['0.9|0.4']), 'k1 0.9 minus k1 0.2, at b 0.4': pair(R['0.2|0.4'], R['0.9|0.4']), 'k1 0.9 minus k1 5, at b 0.4': pair(R['5|0.4'], R['0.9|0.4'])}
    return o

def part_variants():
    import bm25s
    tok = [W.words(t) for t in s.texts.values()]; q = [W.words(s.claims[x]) for x in T]; o = {}
    for m in ('lucene', 'robertson', 'atire', 'bm25l', 'bm25+'):
        b = bm25s.BM25(method=m, k1=.9, b=.4); b.index(tok, show_progress=False); i, _ = b.retrieve(q, k=100, show_progress=False, n_threads=1); o[m] = full({x: [IDS[j] for j in i[a]] for a, x in enumerate(T)})
    o['bm25s'] = bm25s.__version__; return o

def part_fields():
    """BM25F: title and body as two fields, each with its own average length, added before the saturation. Weight chosen on train."""
    import scipy.sparse as sp
    bm = W.BM25(s.texts); F = {}
    for f in ('title', 'text'):
        x = [W.words(d[f]) for d in s.docs.values()]; ln = np.array([len(a) for a in x], float); r, c, v = [], [], []
        for i, a in enumerate(x):
            for w, n in collections.Counter(a).items(): r.append(i); c.append(bm.vocab[w]); v.append(n)
        F[f] = (np.array(r), np.array(c), np.array(v, float), ln, ln.mean())
    def run(w, b, ids):
        m = sum(sp.csc_matrix((wt * F[f][2] / (1 - bf + bf * F[f][3][F[f][0]] / F[f][4]), (F[f][0], F[f][1])), shape=bm.tf.shape) for f, wt, bf in (('title', w, b), ('text', 1, .4))).tocoo()
        return rank_by(bm, sp.csc_matrix((m.data * 1.9 / (m.data + .9) * bm.idf[m.col], (m.row, m.col)), shape=m.shape), ids)
    g = {}
    for w in (0, .5, 1, 2, 3, 5):
        for b in (.2, .4, .75): r = run(w, b, s.train); g[f'{w}|{b}'] = r4(np.mean([W.one(r[q], s.rel[q])['ndcg@10'] for q in s.train]))
    best = max(g, key=g.get); w, b = map(float, best.split('|')); R = run(w, b, T); base = {q: [d for d, _ in l] for q, l in W.run('scifact', 'bm25').items()}
    return {'mean length': {f: r4(F[f][4]) for f in F}, 'train': g, 'chosen (title weight | b of the title)': best, 'test': full(R), 'minus one field': pair(base, R)}

def part_misses():
    bm = W.BM25(s.texts); o = {}; rows = []
    for q in A:
        ids = [d for d, _ in bm.search(s.claims[q], 5183)]; ws = set(W.words(s.claims[q])); best = min((ids.index(d) + 1 if d in ids else 99999, d) for d in s.evidence[q] if s.evidence[q][d])
        have = set(W.words(s.texts[best[1]])); rows.append({'claim': q, 'text': s.claims[q], 'rank': best[0], 'share of claim words in it': r4(len(ws & have) / len(ws)), 'missing': sorted(ws - have), 'title': s.docs[best[1]]['title'][:140], 'evidence': [s.sentences[best[1]][i].strip() for i in s.evidence[q][best[1]][0]['sentences']][:2]})
    o['share of the claim words found in the evidence abstract, mean'] = {k: r4(np.mean([x['share of claim words in it'] for x in rows if f(x['rank'])])) for k, f in (('rank 1 to 3', lambda r: r <= 3), ('4 to 10', lambda r: 3 < r <= 10), ('below 10', lambda r: r > 10))}
    o['how many'] = {'rank 1 to 3': sum(x['rank'] <= 3 for x in rows), '4 to 10': sum(3 < x['rank'] <= 10 for x in rows), 'below 10': sum(x['rank'] > 10 for x in rows)}; o['no word in common'] = sum(x['share of claim words in it'] == 0 for x in rows)
    o['worst'] = sorted(rows, key=lambda x: -x['rank'])[:14]; return o

def part_spelling():
    """What the cutting costs: the same claim, spelled another way. Tiny world and full library."""
    bm = W.BM25(s.texts); ix = L.build_index(TP, W.words); df = lambda w: int(bm.df[bm.vocab[w]]) if w in bm.vocab else 0; o = {}
    def rank(claim, q):
        l = [d for d, _ in bm.search(claim, 5183)]; return sorted((l.index(d) + 1 if d in l else None, d, s.docs[d]['title']) for d in M(q))
    for n, q, a, b in (('birthweight', '1379', 'birth weight', 'birthweight'), ('BCL-2', '1088', 'Bcl2', 'BCL-2'), ('environment', '873', 'environmental factors', 'the environment')):
        c = s.claims[q]; assert a in c; v = c.replace(a, b); o[n] = {'as written': c, 'changed': v, 'words': [W.words(c), W.words(v)], 'marked ranks as written': rank(c, q), 'marked ranks changed': rank(v, q)}
        if c in TC.values(): o[n]['tiny'] = {'as written': [[d, r4(x)] for d, x in L.search(c, ix, W.words, 8)], 'changed': [[d, r4(x)] for d, x in L.search(v, ix, W.words, 8)]}
    o['df'] = {w: df(w) for w in 'birthweight birth weight bcl2 bcl 2 environ environment polym nutrit reduc cardiovascular mortal chek2 breast cancer associ statin'.split()}
    c = s.claims['960']; o['polymeal'] = {'claim': c, 'words': W.words(c), 'df': {w: df(w) for w in W.words(c)}, 'idf': {w: r4(bm.idf[bm.vocab[w]]) for w in W.words(c) if w in bm.vocab}, 'marked': [s.docs[d]['title'] for d in M('960')]}
    cnt = np.asarray((bm.tf > 0)[:, [bm.vocab[w] for w in W.words(c) if w in bm.vocab]].sum(axis=1)).ravel(); o['polymeal']['abstracts by number of claim words'] = dict(sorted(collections.Counter(int(x) for x in cnt).items())); o['polymeal']['top by count'] = [[s.docs[IDS[i]]['title'], int(cnt[i]), [w for w in W.words(c) if w in bm.vocab and bm.tf[i, bm.vocab[w]]], IDS[i] in M('960')] for i in np.argsort(-cnt, kind='stable')[:8]]
    o['polymeal']['bm25'] = [[s.docs[d]['title'], r4(x), d in M('960')] for d, x in bm.search(c, 3)]
    o['the same query'] = [W.words('CHEK2 is not associated with breast cancer.'), W.words('CHEK2 is associated with breast cancer.')]
    return o

def part_time():
    """Rough: this machine, one thread, five repeats of the same 100 claims, milliseconds per claim. Other jobs may be running."""
    qs = [s.claims[q] for q in T[:100]]; ix = L.build_index(s.texts, W.words); sets = {d: set(W.words(t)) for d, t in s.texts.items()}; bm = W.BM25(s.texts)
    def prepared(c):
        w = W.words(c); return sorted(((d, sum(x in h for x in w)) for d, h in sets.items()), key=lambda x: -x[1])[:10]
    def go(f, qs, n=5):
        ms = []
        for _ in range(n):
            t = time.perf_counter(); [f(c) for c in qs]; ms.append(1000 * (time.perf_counter() - t) / len(qs))
        return {'median': r4(st.median(ms)), 'all': [r4(x) for x in ms]}
    t = time.perf_counter(); L.build_index(s.texts, W.words); b = time.perf_counter() - t
    return {'read and cut every abstract, per claim': go(lambda c: L.scan(c, s.texts, W.words), qs[:5]), 'every abstract, words prepared before': go(prepared, qs), 'the index, plain Python (bm25.py)': go(lambda c: L.search(c, ix, W.words, 10), qs), 'the index, scores computed before (scipy)': go(lambda c: bm.search(c, 10), qs), 'building the index once, seconds': r4(b), 'machine': 'AMD Ryzen 9 9950X, one thread, Python ' + sys.version.split()[0]}

def part_review():
    """What the first review asked for: letters outside a to z, stop words by abstract, the work of three ways in one unit, ties in the first three."""
    post, length, avg = L.build_index(s.texts, W.words); raw = {d: set(re.findall(r'[a-z0-9]+', t.lower())) for d, t in s.texts.items()}; o = {}
    odd = collections.Counter(); has = 0
    for t in s.texts.values():
        f = {c for c in t if c.isalpha() and ord(c) > 127}; has += bool(f); odd.update(f)
    o['abstracts with a letter outside a to z'] = has; o['the letters'] = odd.most_common(12); o['cut'] = {t: W.words(t) for t in ('TGF-\u03b2', 'TGF-\u03b1', 'na\u00efve')}
    o['stop words, abstracts with it'] = dict(sorted(((w, sum(w in r for r in raw.values())) for w in W.STOP), key=lambda x: -x[1]))
    n = [len(W.words(s.claims[q])) for q in T]; o['checks per claim'] = {'claim words, mean': r4(np.mean(n)), 'every abstract: 5,183 x claim words': round(5183 * float(np.mean(n))), 'the index: entries': round(float(np.mean([sum(len(post.get(w, {})) for w in W.words(s.claims[q])) for q in T])))}
    lo = hi = 0; ex = 0.
    for q in A:   # count score, ties broken at random: the chance that a marked abstract is among the first three
        x = collections.Counter(d for w in W.words(s.claims[q]) for d in post.get(w, {})); g = collections.Counter(x.values()); m = sorted((x[d] for d in M(q) if x[d]), reverse=True)
        if not m: continue
        best = m[0]; above = sum(c for v, c in g.items() if v > best); room = 3 - above; tied = g[best]; k = m.count(best); lo += tied - k < room; hi += room > 0
        if room > 0:   # lower marked abstracts can only matter when this group is smaller than the room, and then the best is already in
            ex += 1 - (math.comb(tied - k, room) / math.comb(tied, room) if room <= tied else 0.)
    o['count, first three of the 188, ties at random'] = {'expected': r4(ex), 'least': lo, 'most': hi}
    # section 5: the Polymeal claim with idf alone, every abstract; section 10: both spellings in one claim, and synonyms by hand
    N = len(s.texts); idf = lambda w: math.log(1 + (N - len(post[w]) + .5) / (len(post[w]) + .5)); x = collections.Counter(); c3 = collections.Counter()
    for w in W.words(s.claims['960']):
        for d in post.get(w, {}): x[d] += idf(w); c3[d] += 1
    order = sorted(x.items(), key=lambda y: -y[1]); three = [d for d in c3 if c3[d] == 3]; o['polymeal, idf alone'] = {'first five': [[s.docs[d]['title'][:90], r4(v), c3[d], d in M('960')] for d, v in order[:5]], 'rank of the marked abstract': [i for i, (d, _) in enumerate(order, 1) if d in M('960')], 'abstracts with three words': len(three), 'best of the others with three': r4(max(x[d] for d in three if d not in M('960')))}
    bm = W.BM25(s.texts); ix = L.build_index(TP, W.words)
    def marked(claim, q): l = [d for d, _ in bm.search(claim, 5183)]; return sorted((l.index(d) + 1, d) for d in M(q) if d in l)
    b, ob = s.claims['1379'], s.claims['873']; V = {'birth weight': (b, '1379'), 'birthweight': (b.replace('birth weight', 'birthweight'), '1379'), 'both spellings': (b.replace('birth weight', 'birth weight birthweight'), '1379'), 'obesity': (ob, '873'), 'obesity, body-mass index': (ob.replace('Obesity', 'Obesity body-mass index'), '873'), 'obesity, body-mass index, environment': (ob.replace('Obesity', 'Obesity body-mass index').replace('environmental', 'environmental environment'), '873')}
    o['rewritten claims'] = {k: {'claim': c, 'marked ranks': marked(c, q), 'first three': [s.docs[d]['title'][:90] for d, _ in bm.search(c, 3)], 'tiny': [[d, r4(v)] for d, v in L.search(c, ix, W.words, 8)]} for k, (c, q) in V.items()}
    f = lambda n_, ln: n_ * 1.9 / (n_ + .9 * (.6 + .4 * ln / avg)); o['statin, 7 mentions against 1 in the same abstract (111 tokens)'] = r4(f(7, 111) / f(1, 111))
    return o

parts = {k[5:]: v for k, v in list(globals().items()) if k.startswith('part_')}
for p in sys.argv[1:] or parts:
    t = time.time(); out[p] = parts[p](); json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False); print(p, round(time.time() - t, 1), 's', flush=True)
