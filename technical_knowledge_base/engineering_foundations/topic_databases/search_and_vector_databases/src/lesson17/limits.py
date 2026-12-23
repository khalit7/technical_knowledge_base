"""Polish: do the searches of Emma and Lucia (strict_order, only the vector index) end at a limit? Each of 500 questions is run with pgvector's defaults, and the first 150 again with both limits raised; if the pages differ, a limit had stopped the search. Counts the rows too. Writes l17.json, part 'limits'; the copy is deleted at the end."""
from common17 import *
Q = np.load(DATA + 'questions.npy')[:500]; X = np.load(DATA + 'vectors.npy'); T = json.load(open(DATA + 'texts.json')); R = {}
own = np.array([1] * 1000 + [2] * 10000 + [3 + i for i in range(890) for _ in range(100)]); np.random.default_rng(17).shuffle(own)
with World('blank', PORT, FOLDER + 'm', more=MORE) as w:
    w.run('CREATE EXTENSION vector'); w.run("SET maintenance_work_mem = '1GB'"); w.run('CREATE TABLE passages (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384) STORAGE MAIN NOT NULL)')
    with w.conn.cursor() as c, c.copy('COPY passages FROM STDIN') as cp:
        for i in range(len(T)): cp.write_row((i + 1, int(own[i]), T[i], vec(X[i])))
    w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); w.run('VACUUM ANALYZE passages'); w.run('SET enable_seqscan = off')
    def go(u, qs):
        o = []
        for q in qs:
            p = w.rows(f"EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) SELECT id FROM passages WHERE user_id = {u} ORDER BY embedding <=> '{vec(q)}' LIMIT 10")[0][0][0]['Plan']; s = p['Plans'][0]; assert s['Index Name'] == 'passages_embedding'; o.append([pages(p), int(p['Actual Rows']), s.get('Rows Removed by Filter', 0) + int(p['Actual Rows'])])
        return o
    for u in (1, 3):
        a = go(u, Q); w.run('SET hnsw.max_scan_tuples = 2000000'); t = go(u, Q[:150]); w.run('SET hnsw.scan_mem_multiplier = 1000'); b = go(u, Q[:150]); w.run('RESET hnsw.max_scan_tuples; RESET hnsw.scan_mem_multiplier'); m = np.mean(a, 0)
        R[u] = {'pages, rows, looked at': [round(float(x), 2) for x in m], 'searches with fewer than ten rows, of 500': sum(x[1] < 10 for x in a), 'stopped by a limit, of 150': sum(x[0] != y[0] for x, y in zip(a, b)), 'changed by the 20,000 alone': sum(x[0] != y[0] for x, y in zip(a, t)), 'pages without limits': round(float(np.mean([x[0] for x in b]))), 'pages with, the same 150': round(float(np.mean([x[0] for x in a[:150]])))}
        print(u, R[u], flush=True)
w.remove(); save('limits', R)
