"""(1) Inserting 1,000 NEW passages (rows 99,001 to 100,000) into a table with 99,000, with and without the vector index: copies of rows that are there already would not do, because pgvector hangs an identical vector onto the entry it has. Three builds. (2) The page's query for near duplicates, first pairs. Writes l17.json, part 'insert'."""
from common17 import *
import html as h, re
X = np.load(DATA + 'vectors.npy'); T = json.load(open(DATA + 'texts.json')); own = np.array([1] * 1000 + [2] * 10000 + [3 + i for i in range(890) for _ in range(100)]); np.random.default_rng(17).shuffle(own); R = {'with': []}
C = '(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384) STORAGE MAIN NOT NULL)'
with World('blank', PORT, FOLDER + 'i', more=MORE) as w:
    w.run("CREATE EXTENSION vector"); w.run("SET maintenance_work_mem = '1GB'")
    for t, a, b in (('passages', 0, 99000), ('newer', 99000, 100000)):
        w.run(f'CREATE TABLE {t} {C}')
        with w.conn.cursor() as c, c.copy(f'COPY {t} FROM STDIN') as cp:
            for i in range(a, b): cp.write_row((i + 1, int(own[i]), T[i], vec(X[i])))
    w.run('CREATE INDEX passages_user ON passages (user_id)'); w.run('VACUUM ANALYZE passages'); w.run('VACUUM ANALYZE newer')
    def ins():
        w.run('CHECKPOINT'); w.run('BEGIN'); p = w.rows('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, FORMAT JSON) INSERT INTO passages SELECT * FROM newer')[0][0][0]['Plan']; w.run('ROLLBACK'); w.run('VACUUM passages'); return {'pages': pages(p), 'dirtied': p['Shared Dirtied Blocks'], 'wal bytes': p['WAL Bytes']}
    R['without'] = ins()
    for k in range(3): w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); R['with'].append(ins()); w.run('DROP INDEX passages_embedding'); print(R, flush=True)
    w.run('INSERT INTO passages SELECT * FROM newer'); w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); w.run('ANALYZE passages')
    P = open(HERE + '/../../index.html').read(); q = [b for b in re.findall(r'<pre class="sw-code">(.*?)</pre>', P, re.S) if 'LATERAL' in b][0]; w.run('SET hnsw.ef_search = 400'); q = h.unescape(re.sub(r'<[^>]+>', '', q)).rstrip().rstrip(';')
    R['pairs'] = [[a, b, round(float(d), 3), T[a - 1][:90], T[b - 1][:90]] for a, b, d in w.rows(q)[:6]]
w.remove(); save('insert', R); print(json.dumps(R, indent=1, ensure_ascii=False))
