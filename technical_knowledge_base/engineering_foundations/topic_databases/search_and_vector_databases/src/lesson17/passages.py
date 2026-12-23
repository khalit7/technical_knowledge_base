"""100,000 real paragraphs with their vectors: exact and approximate search, the filter, building, both kinds of search on questions with a known answer. Writes l17.json, part 'passages'. N questions unless said otherwise."""
from common17 import *
R = {}; N = 500; X = np.load(DATA + 'vectors.npy'); T = json.load(open(DATA + 'texts.json')); Q = np.load(DATA + 'questions.npy'); QT = json.load(open(DATA + 'questions.json')); V = [vec(q) for q in Q[:N]]
own = np.array([1] * 1000 + [2] * 10000 + [3 + i for i in range(890) for _ in range(100)]); np.random.default_rng(17).shuffle(own); mean = lambda a, d=2: round(float(np.mean(a)), d); med = lambda a: float(np.median(a))
S = lambda v, wh='', k=10: f"SELECT id FROM passages{wh} ORDER BY embedding <=> '{v}' LIMIT {k}"; share = lambda got, want: mean([len(set(a) & set(b)) / len(b) for a, b in zip(got, want)], 3)
def load(w, storage):
    w.run(f'CREATE TABLE passages (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384){storage} NOT NULL)')
    with w.conn.cursor() as c, c.copy('COPY passages FROM STDIN') as cp:
        for i in range(len(T)): cp.write_row((i + 1, int(own[i]), T[i], vec(X[i])))
    w.run('VACUUM ANALYZE passages')
def batch(w, f, n=N): r = [run(w, f(v)) for v in V[:n]]; return [a for a, _ in r], [pages(p) for _, p in r], r[0][1]
def row(got, pg, p, want): return {'rows': mean([len(g) for g in got]), 'none': mean([not g for g in got], 3), 'recall': share(got, want), 'pages': mean(pg, 0), 'way': way(p)}
with World('blank', PORT, FOLDER + 'p', more=MORE) as w:
    w.run('CREATE EXTENSION vector'); w.run("SET maintenance_work_mem = '1GB'")
    load(w, ''); w.run('SET enable_indexscan = off'); R['exact, vectors of long rows in the side table'] = pages(run(w, S(V[0]))[1]); w.run('RESET enable_indexscan'); w.run('DROP TABLE passages')
    load(w, ' STORAGE MAIN'); R['table'] = w.size('passages'); R['bytes of a vector'] = w.one('SELECT pg_column_size(embedding) FROM passages LIMIT 1')
    truth, pg, p = batch(w, S); R['exact'] = {'pages': sorted(set(pg)), 'way': way(p), 'plan': plan(w, S(V[0]))}; t = []
    for v in V[:15]: a = time.time(); w.rows(S(v)); t.append(time.time() - a)
    R['exact']['ms'] = round(med(t) * 1000, 1); print('exact', R['exact'], flush=True)
    U = {3: 100, 1: 1000, 2: 10000}; mine = {}; w.run('CREATE INDEX passages_user ON passages (user_id)')
    R['filter exact'] = {}
    for u in U: g, pg, p = batch(w, lambda v: S(v, f' WHERE user_id = {u}')); mine[u] = g; R['filter exact'][u] = row(g, pg, p, g)
    w.run('DROP INDEX passages_user'); IDX = 'CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'; R['builds'] = []
    for k in range(3):     # the build draws random numbers: three builds
        if k: w.run('DROP INDEX passages_embedding')
        t = time.time(); w.run(IDX); b = {'s': round(time.time() - t, 1), 'size': w.size('passages_embedding'), 'ef': {}}
        for ef in (10, 40, 100, 200, 400) if k == 2 else (10, 40, 200): w.run(f'SET hnsw.ef_search = {ef}'); g, pg, p = batch(w, S); b['ef'][ef] = row(g, pg, p, truth) | {'all ten': mean([set(a) == set(c) for a, c in zip(g, truth)], 3)}
        w.run('RESET hnsw.ef_search'); R['builds'].append(b); print(b, flush=True)
    R['hnsw plan'] = plan(w, S(V[0])); t = []
    for v in V[:200]: a = time.time(); w.rows(S(v)); t.append(time.time() - a)
    R['hnsw ms'] = round(med(t[100:]) * 1000, 2)
    # single questions, for the examples of the page
    g, _, _ = batch(w, S); R['one'] = [{'q': QT[i]['q'], 'i': i, 'got': g[i], 'truth': truth[i], 'found': len(set(g[i]) & set(truth[i]))} for i in range(120) if len(QT[i]['q']) < 75]
    # the filter: only the vector index
    R['filter'] = {}; R['settings'] = dict(w.rows("SELECT name, setting FROM pg_settings WHERE name LIKE 'hnsw%' OR name LIKE 'ivfflat%'"))
    for m in ('off', 'strict_order', 'relaxed_order'):
        w.run(f'SET hnsw.iterative_scan = {m}'); R['filter'][m] = {}
        for u in U:
            r = [run(w, S(v, f' WHERE user_id = {u}')) for v in V]; R['filter'][m][u] = row([a for a, _ in r], [pages(p) for _, p in r], r[0][1], mine[u]) | {'looked at': mean([p['Plans'][0].get('Rows Removed by Filter', 0) + len(a) for a, p in r], 0), 'per question': [len(a) for a, _ in r[:120]] if u == 1 else None}
            print(m, u, R['filter'][m][u] | {'per question': 0}, flush=True)
    # both indexes: what the planner takes
    w.run('RESET hnsw.iterative_scan'); w.run('CREATE INDEX passages_user ON passages (user_id)'); w.run('ANALYZE passages'); R['planner'] = {}
    C = lambda v, u: f"WITH mine AS MATERIALIZED (SELECT id, embedding FROM passages WHERE user_id = {u}) SELECT id FROM mine ORDER BY embedding <=> '{v}' LIMIT 10"
    for u in U:
        sql = S(V[0], f' WHERE user_id = {u}'); a = {'chosen': plan(w, sql)}; w.run('SET enable_indexscan = off'); a['other'] = plan(w, sql); w.run('RESET enable_indexscan'); w.run('SET random_page_cost = 1.1'); a['random_page_cost 1.1'] = way(run(w, sql)[1]); w.run('RESET random_page_cost')
        g, pg, p = batch(w, lambda v: S(v, f' WHERE user_id = {u}')); a['chosen counts'] = row(g, pg, p, mine[u]); g, pg, p = batch(w, lambda v: C(v, u)); a['first the user'] = row(g, pg, p, mine[u]); R['planner'][u] = a; print(u, a['chosen counts'], a['first the user'], flush=True)
    R['first the user plan'] = plan(w, C(V[0], 1)); R['full scan price'] = None
    # one index for one user
    R['partial'] = {}
    for u in (1, 2):
        w.run(f'CREATE INDEX passages_embedding_{u} ON passages USING hnsw (embedding vector_cosine_ops) WHERE user_id = {u}'); w.run('DROP INDEX passages_user'); g, pg, p = batch(w, lambda v: S(v, f' WHERE user_id = {u}')); R['partial'][u] = row(g, pg, p, mine[u]) | {'size': w.size(f'passages_embedding_{u}')}; w.run('CREATE INDEX passages_user ON passages (user_id)'); print('partial', u, R['partial'][u], flush=True)
        w.run(f'DROP INDEX passages_embedding_{u}')
    # a deleted passage is gone at once, also from the vector index
    top = run(w, S(V[0]))[0]; w.rows('DELETE FROM passages WHERE id = %s RETURNING id', [top[0]]); after, p = run(w, S(V[0])); R['deleted'] = {'before': top, 'after': after, 'way': way(p)}; w.rows('INSERT INTO passages VALUES (%s, %s, %s, %s) RETURNING id', [top[0], int(own[top[0] - 1]), T[top[0] - 1], vec(X[top[0] - 1])])
    # another model with vectors of the same length: no error, and nothing that means anything
    O = np.load(DATA + 'other.npy'); g = [run(w, S(vec(o)))[0] for o in O[:N]]; R['other model'] = {'questions': len(g), 'of the ten nearest': share(g, truth)}; print(R['other model'], flush=True)
    # inserting 1,000 passages: pages visited, with and without the vector index
    INS = 'INSERT INTO passages SELECT id + 1000000, user_id, body, embedding FROM passages WHERE id BETWEEN 50001 AND 51000'; R['insert'] = {}; base = 0
    for label in ('with', 'without'):
        if label == 'without': w.run('DROP INDEX passages_embedding'); w.run('VACUUM passages')
        w.run('CHECKPOINT'); w.run('BEGIN'); p = w.rows('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, FORMAT JSON) ' + INS)[0][0][0]['Plan']; w.run('ROLLBACK'); R['insert'][label] = {'pages': pages(p), 'dirtied': p['Shared Dirtied Blocks'], 'wal bytes': p['WAL Bytes']}
    print(R['insert'], flush=True)
    # the build when the graph does not fit into the memory it may use (the default, 64 MB)
    w.run('VACUUM passages'); w.run("SET maintenance_work_mem = '64MB'"); note = []; w.conn.add_notice_handler(lambda d: note.append(d.message_primary)); t = time.time(); w.run(IDX); R['build with 64 MB'] = {'s': round(time.time() - t, 1), 'notice': note}
    # pages per vector with 1,536 numbers, on random vectors
    w.run('CREATE TABLE wide (e vector(1536))'); rng = np.random.default_rng(1); w.rows("INSERT INTO wide SELECT (SELECT array_agg(random()) FROM generate_series(1, 1536) WHERE g > 0)::vector FROM generate_series(1, 2000) g RETURNING 1"); w.run('CREATE INDEX wide_e ON wide USING hnsw (e vector_cosine_ops)'); R['1536 numbers'] = {'vectors': 2000, 'index pages': w.size('wide_e')['pages']}
w.stop(); save('passages', R); print(json.dumps({k: R[k] for k in ('exact', 'hnsw plan', 'planner', 'first the user plan', 'partial', 'deleted', 'insert', 'build with 64 MB', '1536 numbers', 'hnsw ms')}, indent=1).replace('\\n', '\n'))
