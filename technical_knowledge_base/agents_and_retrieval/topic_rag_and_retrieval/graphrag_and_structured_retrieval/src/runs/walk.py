"""Walking the links (lesson 14's library and questions). walk.py build | seeds | rank <practice|count> <a|b> | choose
build: the graph as sparse matrix (computer; the pairs of near names on the card where there is one). seeds: wren names the things of each question (server). rank: the first 200 paragraphs for each question."""
import collections, json, os, sys, time, numpy as np, scipy.sparse as S
import graph as G; from graph import W, BIG; from names import Names, near, vectors, r1, r2
L14 = os.path.expanduser('~/kb_data/rag/l14'); SEEDS = """Which names stand in the question: of people, places, works, groups, events? Copy each one exactly as it stands there. Leave out general words such as "city", "film" or "date". Write one name on each line, at most 5, and nothing else.

Question: In which town was the singer born who recorded "Copper Rain" with Ada Lindqvist?
Copper Rain
Ada Lindqvist

Question: {q}"""
def names(text): return [x for x in (l.strip(' -*."') for l in text.split('\n')) if x][:5]
def inside(L, q): return [x for x in L if r1(x) and f' {r1(x)} ' in f' {r1(q)} '] or [q]     # only names that do stand in the question; if there are none, the question itself
def questions(part): return json.load(open(L14 + '/hotpot_questions.json'))[part]
def build():
    T = G.load('hotpot'); N = Names(T, 'hotpot', 2); K = sorted(set(N.key.values())); P = list(T); ix = {k: i for i, k in enumerate(K)}; n = len(K); t = time.time(); X = vectors('hotpot', K, 'r2'); t1 = time.time(); syn = near(X, .85, 20); t2 = time.time(); rel, has = collections.Counter(), collections.Counter()
    for p, d in enumerate(P):
        for a, _, b in T[d]:
            i, j = ix[N.key[a]], ix[N.key[b]]; has[i, p] = has[j, p] = 1
            if i != j: rel[min(i, j), max(i, j)] += 1
    r = [(i, j, w) for (i, j), w in rel.items()] + [(i, n + p, 1) for (i, p) in has] + [(i, j, c) for i, j, c in syn]; a, b, w = map(np.array, zip(*r)); M = S.coo_matrix((w.astype(np.float32), (a, b)), shape=(n + len(P),) * 2).tocsr(); M = M + M.T; M = (M @ S.diags(1 / np.maximum(np.asarray(M.sum(0)).ravel(), 1e-9))).tocsr(); S.save_npz(f'{BIG}/gen/walk.npz', M.astype(np.float32)); df = np.bincount([i for i, _ in has], minlength=n); np.save(f'{BIG}/gen/walk_df.npy', df); json.dump({'names': K, 'paragraphs': P}, open(f'{BIG}/gen/walk.json', 'w'), ensure_ascii=False)
    o = {'paragraphs': len(P), 'relations': sum(map(len, T.values())), 'things': n, 'in more than one paragraph': int((df > 1).sum()), 'links between things': len(rel), 'thing to paragraph': len(has), 'near names (0.85)': len(syn), 'seconds for the vectors of the names': round(t1 - t, 1), 'seconds for near names': round(t2 - t1, 1)}; json.dump(o, open('out/walk_graph.json', 'w'), indent=1); print(o)
def seeds():
    q = questions('practice') + questions('count'); r = G.many([(x['id'], SEEDS.format(q=x['question'])) for x in q], 80); json.dump({k: {'names': names(v['text']), 'read': v['read'], 'written': v['written']} for k, v in r.items()}, open(f'{BIG}/gen/seeds.json', 'w'), indent=1, ensure_ascii=False); print(len(r), [json.load(open(f'{BIG}/gen/seeds.json'))[x['id']]['names'] for x in q[:80]])
class Walk:
    def __init__(s):
        s.M = S.load_npz(f'{BIG}/gen/walk.npz'); o = json.load(open(f'{BIG}/gen/walk.json')); s.K, s.P = o['names'], o['paragraphs']; s.ix = {k: i for i, k in enumerate(s.K)}; s.pix = {p: i for i, p in enumerate(s.P)}; s.df = np.load(f'{BIG}/gen/walk_df.npy'); s.X = np.load(f'{BIG}/gen/names.hotpot.r2.npy'); s.enc = None
    def link(s, names):
        """each name to a thing of the graph: the same name if it is there, else the nearest by meaning"""
        out = []
        for x in names:
            k = r2(x)
            if not k: continue
            if k in s.ix: out.append((x, s.ix[k], 1.0)); continue
            if s.enc is None: import torch; torch.set_num_threads(4); s.enc = W.encoder('minilm')
            c = s.X @ W.encode(s.enc, [k])[0]; j = int(np.argmax(c)); out.append((x, j, round(float(c[j]), 3)))
        return out
    def walk(s, names, first=(), half=.5, steps=30):
        """weights of all things and paragraphs. first: paragraphs of the merged list, for variant b"""
        n = len(s.K); r = np.zeros(s.M.shape[0], np.float32); L = s.link(names)
        for _, i, _ in L: r[i] += 1 / max(1, s.df[i])            # a name that few paragraphs hold counts for more
        if r.sum(): r /= r.sum()
        for k, p in enumerate(first): r[n + s.pix[p]] += .05 / (k + 1)
        if not r.sum(): return r, L
        r /= r.sum(); p = r.copy()
        for _ in range(steps): p = half * r + (1 - half) * (s.M @ p)
        return p, L
    def rank(s, names, first=(), k=200): p, L = s.walk(names, first); v = p[len(s.K):]; t = np.argsort(-v, kind='stable')[:k]; return [s.P[j] for j in t if v[j] > 0], L
def merged(part):
    """lesson 14's own search for the question, first 200, kept"""
    f = f'{BIG}/gen/merged.{part}.json'
    if os.path.exists(f): return json.load(open(f))
    sys.path.insert(0, G.T + '/agentic_retrieval/src/runs'); os.environ['L14_LIBRARY'] = 'hotpot'; import library as L; l = L.Library('hotpot'); o = {q['id']: l.find(q['question'], 200) for q in questions(part)}; json.dump(o, open(f, 'w'), ensure_ascii=False); return o
def rank(part, v):
    w = Walk(); sd = json.load(open(f'{BIG}/gen/seeds.json')); m = merged(part); t = time.time(); o = {}
    for q in questions(part): l, L = w.rank(inside(sd[q['id']]['names'], q['question']), m[q['id']][:20] if v == 'b' else ()); o[q['id']] = {'ids': l, 'links': [[x, w.K[i], c] for x, i, c in L]}
    s = time.time() - t; json.dump(o, open(f'{BIG}/gen/walk.{part}.{v}.json', 'w'), ensure_ascii=False)
    for ty in ('bridge', 'comparison'): Q = [q for q in questions(part) if q['type'] == ty]; print(part, v, ty, len(Q), 'both came', {k: [sum(set(q['gold']) <= set(o[q['id']]['ids'][:k]) for q in Q), 'one search', sum(set(q['gold']) <= set(m[q['id']][:k]) for q in Q)] for k in (2, 3, 6, 15, 50)}, 'seconds a question', round(s / len(o), 2), flush=True)
if __name__ == '__main__': {'build': build, 'seeds': seeds, 'rank': rank}[sys.argv[1]](*sys.argv[2:])
