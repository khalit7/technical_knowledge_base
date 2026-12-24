"""Merging names. names.py <library>: how many things each rule leaves, and 40 random pairs that only this rule joins, to be judged by hand (out/pairs_todo.json). MiniLM on the CPU (or CUDA with DEVICE=cuda)."""
import collections, json, os, random, re, sys, numpy as np
import graph as G; from graph import W, BIG
def r1(s): s = re.sub(r"[^\w\s]|_", ' ', s.lower().replace("'s ", ' ')); s = ' '.join(s.split()); return re.sub(r'^(the|a|an) ', '', s) or s
def r2(s): s = r1(s); w = s.split(' '); l = w[-1] if w else ''; w[-1:] = [l[:-3] + 'y' if len(l) > 5 and l.endswith('ies') else l[:-1] if len(l) > 3 and l.endswith('s') and not l.endswith(('ss', 'us', 'is')) else l]; return ' '.join(w)
def vectors(name, keys, tag):
    f = f'{BIG}/gen/names.{name}.{tag}'
    if os.path.exists(f + '.npy') and json.load(open(f + '.json')) == keys: return np.load(f + '.npy')
    import torch; torch.set_num_threads(4); m = W.encoder('minilm', os.environ.get('DEVICE', 'cpu')); o = sorted(range(len(keys)), key=lambda i: len(keys[i])); X = np.zeros((len(keys), 384), np.float32); X[o] = W.encode(m, [keys[i] for i in o], batch=512); np.save(f + '.npy', X); json.dump(keys, open(f + '.json', 'w')); return X
def near(X, t, k=30):
    """pairs (i, j, cosine), i < j, with cosine >= t; the k nearest of each name are looked at. On the card where there is one."""
    import torch; d = 'cuda' if torch.cuda.is_available() else 'cpu'; Y = torch.from_numpy(X).to(d); out = {}
    for a in range(0, len(X), 4096):
        s, j = (Y[a:a + 4096] @ Y.T).topk(min(k, len(X)), dim=1); s, j = s.cpu().numpy(), j.cpu().numpy()
        for r, c in zip(*np.nonzero(s >= t)):
            x, y = a + int(r), int(j[r, c])
            if x != y: out[(min(x, y), max(x, y))] = float(s[r, c])
    return [(i, j, c) for (i, j), c in sorted(out.items())]
def union(n, pairs):
    up = list(range(n))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for i, j, *_ in pairs: up[max(top(i), top(j))] = min(top(i), top(j))
    return [top(i) for i in range(n)]
class Names:
    """surface name -> thing. rule 0: as written, 1, 2 or 3 (see PLAN.md); .show[thing] = the name written most often"""
    def __init__(s, triples, name, rule=2, t=.9):
        n = collections.Counter(x for L in triples.values() for a, _, b in L for x in (a, b)); f = [lambda x: x, r1, r2, r2][rule]; s.key = {x: f(x) for x in n}
        if rule == 3: K = sorted(set(s.key.values())); X = vectors(name, K, 'r2'); u = union(len(K), near(X, t)); m = {k: K[i] for k, i in zip(K, u)}; s.key = {x: m[k] for x, k in s.key.items()}
        c = collections.defaultdict(collections.Counter)
        for x, k in s.key.items(): c[k][x] += n[x]
        s.show = {k: v.most_common(1)[0][0] for k, v in c.items()}; s.forms = c
if __name__ == '__main__':
    name = sys.argv[1]; T = G.load(name); out = {'texts': len(T), 'relations': sum(map(len, T.values())), 'texts without a relation': sum(not v for v in T.values()), 'rules': {}}; N = [Names(T, name, r) for r in range(4)]; todo = {}
    for r in range(4):
        docs = collections.defaultdict(set); [docs[N[r].key[x]].add(i) for i, L in T.items() for a, _, b in L for x in (a, b)]; big = max(N[r].forms.values(), key=len)
        out['rules'][r] = {'things': len(docs), 'in more than one text': sum(len(v) > 1 for v in docs.values()), 'most names for one thing': [len(big), [x for x, _ in big.most_common(12)]]}
        if r:
            g = collections.defaultdict(list); [g[k].append(x) for x, k in N[r].key.items()]; P = [(a, b) for v in g.values() for i, a in enumerate(v) for b in v[i + 1:] if N[r - 1].key[a] != N[r - 1].key[b]]
            if r == 3: K = sorted(set(N[2].key.values())); X = vectors(name, K, 'r2'); P = [(N[2].show[K[i]], N[2].show[K[j]], round(c, 3)) for i, j, c in near(X, .9)]     # joined directly, not through a chain
            out['rules'][r]['pairs'] = len(P); random.Random(17).shuffle(P); todo[r] = P[:40]
    json.dump(out, open(f'out/names_{name}.json', 'w'), indent=1, ensure_ascii=False); json.dump(todo, open(f'{BIG}/gen/pairs_{name}.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False)[:3000])
