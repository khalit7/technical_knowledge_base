"""Round 2: the walk through a vector index. (1) The small net of section 6: eight points in the plane, a list of three. (2) The real one: 100,000 passages in the vector index of pgvector 1.0.0; every page of the index is read with pageinspect, the same walk is done here in Python, list of 40, for the 500 questions, and its pages are compared with the pages that EXPLAIN counts. Writes l17.json, part 'walk'. The copy is deleted at the end."""
from common17 import *
import heapq, struct
R = {}


def walk(start, k, dist, links):
    """start: list of (distance, vector) already found. Returns the list, and for each step what was opened, what was new, the list after it."""
    seen = {p for _, p in start}; todo = list(start); heapq.heapify(todo); best = sorted(start); log = []
    while todo:
        d, p = heapq.heappop(todo)
        if len(best) >= k and d > best[-1][0]: break
        new = [q for q in links(p) if q not in seen]; seen.update(new); nd = sorted(zip(dist(new), new)) if new else []
        for x in nd:
            if len(best) < k or x[0] < best[-1][0]: heapq.heappush(todo, x); best = sorted(best + [x])[:k]
        log.append([p, nd, list(best)])
    return best, log


P = {'A': (-3.5, 1.5), 'B': (-1.5, 2.2), 'C': (-2.5, -1.5), 'D': (.3, 2), 'E': (1, 2.6), 'F': (1.5, 1), 'G': (2.3, .3), 'H': (-1, -1)}; L = ['AB', 'AC', 'BD', 'BE', 'DE', 'DF', 'EG', 'FG', 'CH']
ds = {p: float(np.hypot(*xy)) for p, xy in P.items()}; best, log = walk([(ds['A'], 'A')], 3, lambda ps: [ds[p] for p in ps], lambda p: [(a + b).replace(p, '') for a, b in L if p in a + b])
R['small'] = {'points': P, 'links': L, 'distance': {p: round(d, 1) for p, d in ds.items()}, 'steps': [[p, [[q, round(d, 1)] for d, q in n], [[q, round(d, 1)] for d, q in b]] for p, n, b in log], 'found': [q for _, q in best], 'true': sorted(ds, key=ds.get)[:3]}
print(json.dumps(R['small']['steps'])); print(R['small']['found'], R['small']['true'], R['small']['distance'])

Q = np.load(DATA + 'questions.npy')[:500]; X = np.load(DATA + 'vectors.npy'); T = json.load(open(DATA + 'texts.json'))
with World('blank', PORT, FOLDER + 'k', more=MORE) as w:
    w.run('CREATE EXTENSION vector; CREATE EXTENSION pageinspect'); w.run("SET maintenance_work_mem = '1GB'"); w.run('CREATE TABLE passages (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384) STORAGE MAIN NOT NULL)')
    with w.conn.cursor() as c, c.copy('COPY passages FROM STDIN') as cp:
        for i in range(len(T)): cp.write_row((i + 1, 1, T[i], vec(X[i])))
    w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); w.run('VACUUM ANALYZE passages')
    n = w.one("SELECT pg_relation_size('passages_embedding') / 8192"); el, nb, V = {}, {}, {}; tid = lambda b, o: (lambda h, l, p: ((h << 16) | l, p))(*struct.unpack_from('<HHH', b, o)); m = 16
    for a in range(1, n, 1000):
        for blk, pg in w.rows(f"SELECT g, get_raw_page('passages_embedding', g) FROM generate_series({a}, {min(a + 999, n - 1)}) AS g"):
            for j in range((struct.unpack_from('<H', pg, 12)[0] - 24) // 4):
                lp = struct.unpack_from('<I', pg, 24 + 4 * j)[0]; o = lp & 0x7fff
                if not lp >> 17: continue
                if pg[o] == 1: el[blk, j + 1] = (pg[o + 1], tid(pg, o + 64)); V[blk, j + 1] = np.frombuffer(pg, '<f4', 384, o + 80)
                else: c = struct.unpack_from('<H', pg, o + 2)[0]; nb[blk, j + 1] = [tid(pg, o + 4 + 6 * i) for i in range(c)]
    print('vectors', len(el), 'lists', len(nb), flush=True); top = max(v[0] for v in el.values()); meta = w.rows("SELECT get_raw_page('passages_embedding', 0)")[0][0]; entry = struct.unpack_from('<IH', meta, 24 + 16); print('levels', top, 'entry', entry, el.get(entry), flush=True)
    real = []
    for q in Q:
        dist = lambda ps: (1 - np.stack([V[p] for p in ps]) @ q).tolist()
        def links(lc):
            def f(p):
                lev, t = el[p]; s = (lev - lc) * m; return [x for x in nb[t][s:s + (2 * m if lc == 0 else m)] if x in el]
            return f
        cur = [(dist([entry])[0], entry)]; up = 1
        for lc in range(el[entry][0], 0, -1): cur, lg = walk(cur, 1, dist, links(lc)); up += len(lg) + sum(len(x[1]) for x in lg)
        cur, lg = walk(cur, 40, dist, links(0)); g, p = run(w, f"SELECT id FROM passages ORDER BY embedding <=> '{vec(q)}' LIMIT 10")
        real.append([len(lg), sum(len(x[1]) for x in lg), up, pages(p)])
    a = np.array(real); R['real'] = {k: round(float(v), 1) for k, v in zip(('opened', 'compared', 'upper layers', 'pages'), a.mean(0))}; R['real'].update({'largest difference, pages': int(np.abs(a[:, 0] + a[:, 1] + a[:, 2] + 10 - a[:, 3]).max()), 'mean difference': float((a[:, 3] - a[:, :3].sum(1)).mean()), 'layers': top + 1, 'questions': len(a), 'index pages': n}); print(R['real'])
w.remove(); save('walk', R)
