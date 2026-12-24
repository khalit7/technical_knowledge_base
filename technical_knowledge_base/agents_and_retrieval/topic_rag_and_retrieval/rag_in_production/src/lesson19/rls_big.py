"""Row security and an HNSW index, on 5,183 abstracts: the old page's test (../scripts/acl_pg.py, PostgreSQL 17.11, pgvector 0.8.7) again on 18.7 and 1.0.0, for the smallest group (hr, 2%) and for 'legal' (8%).
CPU, no model, about two minutes.  python -B rls_big.py   writes out/rls_big.json"""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = ['../../../src/world', '../scripts']
import numpy as np, ragw as W, server as S
from acl_groups import USERS, group_of
s = W.scifact(); ids, X = W.vectors('scifact', 'bge', 'docs'); qi, Q = W.vectors('scifact', 'bge', 'claims'); at = {q: i for i, q in enumerate(qi)}; g = np.array([group_of(d) for d in ids]); vec = lambda v: '[' + ','.join(f'{x:.7g}' for x in v) + ']'
out = {'versions': S.start()}; SQL = 'SELECT id FROM docs ORDER BY emb <#> %s::vector LIMIT 10'
with S.connect() as c:
    c.execute("CREATE TABLE docs (id text PRIMARY KEY, grp text, body text, emb vector(384)); CREATE ROLE app LOGIN")
    with c.cursor().copy('COPY docs FROM STDIN') as cp:
        for i, d in enumerate(ids): cp.write_row((d, g[i], s.texts[d], vec(X[i])))
    c.execute("CREATE INDEX ON docs USING hnsw (emb vector_ip_ops)"); c.execute('CREATE INDEX ON docs (grp)'); c.execute('ANALYZE docs'); c.execute('GRANT SELECT ON docs TO app'); c.execute('ALTER TABLE docs ENABLE ROW LEVEL SECURITY')
    c.execute("CREATE POLICY p ON docs FOR SELECT USING (grp = ANY (string_to_array(current_setting('app.groups', true), ',')))")
force = ['SET enable_seqscan = off', 'SET enable_bitmapscan = off', 'SET enable_sort = off']
fresh = S.connect('app', prepare_threshold=None); long = S.connect('app')          # psycopg prepares a statement after five runs
long.execute("SELECT set_config('app.groups', 'public,eng,sales,legal,hr', false)")
for q in s.test[:20]: long.execute(SQL, (vec(Q[at[q]]),)).fetchall()                # an administrator uses the connection first
for u in ('hr', 'legal'):
    ok = np.isin(g, USERS[u]); r = out[u] = {'rows it may read': int(ok.sum())}
    for mode, con, sets in (('a new plan for each question', fresh, []), ('one connection, plan reused', long, []), ('hnsw forced', fresh, force), ('hnsw, iterative scan relaxed', fresh, force + ['SET hnsw.iterative_scan = relaxed_order']), ('hnsw, iterative scan strict', fresh, force + ['SET hnsw.iterative_scan = strict_order'])):
        con.execute("SELECT set_config('app.groups', %s, false)", (','.join(USERS[u]),))
        for x in sets: con.execute(x)
        n, rec, bad = [], [], 0
        for q in s.test:
            got = [x[0] for x in con.execute(SQL, (vec(Q[at[q]]),)).fetchall()]; sc = np.where(ok, X @ Q[at[q]], -9); truth = {ids[j] for j in np.argsort(-sc)[:10]}; n.append(len(got)); rec.append(len(truth & set(got)) / 10); bad += sum(g[ids.index(d)] not in USERS[u] for d in got)
        if sets: con.execute('RESET ALL')
        r[mode] = {'rows of 10': round(float(np.mean(n)), 2), 'questions with no row': n.count(0), 'recall@10': round(float(np.mean(rec)), 3), 'forbidden rows': bad}; print(u, mode, r[mode], flush=True)
json.dump(out, open('out/rls_big.json', 'w'), indent=1)
