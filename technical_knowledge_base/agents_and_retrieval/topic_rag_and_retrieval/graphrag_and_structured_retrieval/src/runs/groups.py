"""Groups of things that hang together, a report for each. groups.py find | report | shake | seeds   (find, shake and seeds on the computer, report on the server of gpu.sh)"""
import collections, json, os, random, sys, time
import graph as G; from graph import W, BIG; from names import Names; import igraph, leidenalg
RULE = json.load(open('out/rule.json'))['scifact'] if os.path.exists('out/rule.json') else 2
def build(T, N):
    """edges {(thing, thing): number of relations}, relations [(thing, words, thing, text id)]"""
    R = [(N.key[a], r, N.key[b], i) for i, L in T.items() for a, r, b in L if N.key[a] != N.key[b]]; E = collections.Counter(tuple(sorted((a, b))) for a, _, b, _ in R); return E, R
def find(E, res=1.0, limit=400, seed=17):
    V = sorted({x for e in E for x in e}); ix = {v: i for i, v in enumerate(V)}; g = igraph.Graph(n=len(V), edges=[(ix[a], ix[b]) for a, b in E]); g.es['w'] = list(E.values()); g.vs['name'] = V; parts = g.connected_components(); big = parts.giant()
    def cut(h): return [h.induced_subgraph(c) for c in leidenalg.find_partition(h, leidenalg.RBConfigurationVertexPartition, weights='w', resolution_parameter=res, n_iterations=-1, seed=seed)]
    out = []
    for h in cut(big): out += cut(h) if h.vcount() > limit else [h]
    return [sorted(h.vs['name']) for h in out], {'things': g.vcount(), 'links': g.ecount(), 'connected parts': len(parts), 'things in the largest part': big.vcount(), 'links in the largest part': big.ecount()}
CAP = 6000   # tokens that one report call may read
TOK = None
def tokens(s):
    global TOK
    if TOK is None: from transformers import AutoTokenizer; TOK = AutoTokenizer.from_pretrained(W.snapshot(*W.GENERATOR))
    return len(TOK.encode(s))
def fill(lines, limit):
    out, n = [], 0
    for l in lines:
        n += tokens(l) + 1
        if n > limit: break
        out.append(l)
    return out
REPORT = """Below are {what} from a library of biomedical abstracts. They belong together. Write a short report on them for somebody who does not know the library.
First line: a title of at most ten words. Then at most 150 words: what these studies are about, what they found, and where they disagree. Name the findings, not only the subjects. Use only what stands below.

{lines}"""
def inputs(C, N, R):
    g = {x: n for n, c in enumerate(C) for x in c}; deg = collections.Counter(x for a, _, b, _ in R for x in (a, b)); L = collections.defaultdict(list)
    for a, r, b, i in R:
        if a in g and g.get(a) == g.get(b): L[g[a]].append((-(deg[a] + deg[b]), f'{N.show[a]} | {r} | {N.show[b]}', i))
    return {n: sorted(set(v)) for n, v in L.items()}
if __name__ == '__main__':
    T = G.load('scifact'); N = Names(T, 'scifact', RULE); E, R = build(T, N)
    if sys.argv[1] == 'find':
        t = time.time(); C, o = find(E); o['seconds'] = round(time.time() - t, 1); L = inputs(C, N, R); K = [n for n in range(len(C)) if len(C[n]) >= 5]; K.sort(key=lambda n: -len(C[n]))
        o |= {'relations': len(R), 'groups': len(C), 'groups with a report': len(K), 'things in a group, median': sorted(len(C[n]) for n in K)[len(K) // 2], 'largest': len(C[K[0]]), 'texts behind a group, median': sorted(len({i for *_, i in L[n]}) for n in K)[len(K) // 2], 'texts behind at least one group': len({i for n in K for *_, i in L[n]})}
        json.dump([{'things': C[n], 'relations': [[l, i] for _, l, i in L[n]]} for n in K], open(f'{BIG}/gen/groups.json', 'w'), ensure_ascii=False); json.dump(o, open('out/groups.json', 'w'), indent=1); print(o)
        for n in K[:12]: print(len(C[n]), len(L[n]), [l for _, l, _ in L[n][:3]])
    if sys.argv[1] == 'report':
        J = json.load(open(f'{BIG}/gen/groups.json')); jobs, used = [], []
        for n, g in enumerate(J): l = fill([x for x, _ in g['relations']], CAP); used.append(len(l)); jobs.append((n, REPORT.format(what='relations (thing | relation | thing)', lines='\n'.join(l))))
        t = time.time(); r = G.many(jobs, 600); s = time.time() - t; json.dump([{'n': n, 'used': used[n], **r[n]} for n in range(len(J))], open(f'{BIG}/gen/reports.graph.json', 'w'), ensure_ascii=False); print('reports', len(r), round(s, 1), 's, read', sum(x['read'] for x in r.values()), 'written', sum(x['written'] for x in r.values()), 'cut', sum(x['finish'] == 'length' for x in r.values()))
        json.dump({'reports': len(r), 'seconds': round(s, 1), 'read': sum(x['read'] for x in r.values()), 'written': sum(x['written'] for x in r.values()), 'all relations fitted': sum(u == len(g['relations']) for u, g in zip(used, J))}, open('out/reports_graph.json', 'w'), indent=1)
    if sys.argv[1] == 'shake':
        A = {frozenset(c) for c in find(E)[0] if len(c) >= 5}; ids = random.Random(17).sample(sorted(T), 20); o = []
        for i in ids:
            E2, _ = build({k: v for k, v in T.items() if k != i}, N); B = {frozenset(c) for c in find(E2)[0] if len(c) >= 5}; gone = {x for a, _, b in T[i] for x in (N.key[a], N.key[b])}
            o.append({'text': i, 'relations': len(T[i]), 'groups that hold one of its things': sum(bool(c & gone) for c in A), 'groups no longer the same': len(A - B), 'after': len(B)}); print(o[-1], flush=True)
        json.dump({'groups': len(A), 'runs': o}, open('out/shake.json', 'w'), indent=1)
    if sys.argv[1] == 'seeds':     # nothing taken out, only the seed of Leiden's random start differs; how far a group moved: its best overlap (shared things / all things of both) with a new group
        A = [frozenset(c) for c in find(E)[0] if len(c) >= 5]; o = []; best = lambda a, B: max(len(a & b) / len(a | b) for b in B); most = lambda a, B: max(len(a & b) for b in B) / len(a)     # most: the largest part of a group that stayed together, in whatever new group
        for seed in range(101, 121): B = [frozenset(c) for c in find(E, seed=seed)[0] if len(c) >= 5]; j = [best(a, B) for a in A]; m = [most(a, B) for a in A]; o.append({'seed': seed, 'less than half stayed together': sum(x < .5 for x in m), 'groups no longer the same': len(set(A) - set(B)), 'after': len(B), 'share less than half their things': sum(x < .5 for x in j), 'share nine in ten or more': sum(x >= .9 for x in j)}); print(o[-1], flush=True)
        json.dump({'groups': len(A), 'the same seed again': len(set(A) - {frozenset(c) for c in find(E)[0] if len(c) >= 5}), 'runs': o}, open('out/seeds.json', 'w'), indent=1)
