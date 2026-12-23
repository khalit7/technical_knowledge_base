"""The measurements added after the first review (2026-12-23). Adds "round 1" to l14.json; run after measure.py.   ~/kb_data/db/env/bin/python src/lesson14/round1.py
Same places as measure.py: own files in ~/kb_data/db/lesson14, own PostgreSQL on port 55414 in ~/kb_data/db/lessons/l14; both are deleted at the end."""
import json, os, random, shutil, statistics as st, sys
import duckdb, pyarrow.parquet as pq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True
from dbw import World
F = os.path.expanduser('~/kb_data/db/world/parquet/messages.parquet'); W = os.path.expanduser('~/kb_data/db/lesson14'); os.makedirs(W, exist_ok=True); X = W + '/x.parquet'
J = H + '/l14.json'; D = json.load(open(J)); R = D['round 1'] = {}; m = pq.ParquetFile(F).metadata; N = [m.schema.column(j).name for j in range(7)]; R['order of the columns'] = N


def sizes(f):
    q = pq.ParquetFile(f).metadata; g = range(q.num_row_groups)
    return {'file': os.path.getsize(f), **{q.schema.column(j).name: [sum(q.row_group(i).column(j).total_uncompressed_size for i in g), sum(q.row_group(i).column(j).total_compressed_size for i in g)] for j in range(q.num_columns)}}


# ---- files written in other ways
c = duckdb.connect(); c.execute(f"CREATE TABLE messages AS FROM '{F}'")
for name, opt in (('as printed', ''), ('dictionary limit raised', ', DICTIONARY_SIZE_LIMIT 122880'), ('version 2', ', PARQUET_VERSION v2')): c.execute(f"COPY messages TO '{X}' (FORMAT parquet, COMPRESSION zstd{opt})"); R[name] = sizes(X)
for k in (24576, 24577): c.execute(f"COPY (SELECT (i % {k})::INTEGER AS v FROM range(122880) AS r(i)) TO '{X}' (FORMAT parquet)"); R[f'dictionary with {k} values'] = 'DICTIONARY' in str(pq.ParquetFile(X).metadata.row_group(0).column(0).encodings)
c.execute(f"COPY (FROM messages ORDER BY sender, id) TO '{X}' (FORMAT parquet, COMPRESSION zstd)"); R['sorted by sender'] = sizes(X); os.remove(X)
for col in ('body', 'tokens'): R['different in a full block, ' + col] = list(c.execute(f'SELECT min(d), max(d) FROM (SELECT count(DISTINCT {col}) AS d FROM messages WHERE id <= 81 * 122880 GROUP BY (id - 1) // 122880)').fetchone())
R['dictionaries of tokens, bytes'] = int(c.execute('SELECT sum(d) * 4 FROM (SELECT count(DISTINCT tokens) AS d FROM messages GROUP BY (id - 1) // 122880)').fetchone()[0]); c.close()
# ---- the condition as a text: which pieces; and what the planner makes of the cast
at = {(x := m.row_group(g).column(j)).dictionary_page_offset or x.data_page_offset: (g, N[j], x.total_compressed_size) for g in range(82) for j in range(7)}


def reads(sql, *settings):
    c = duckdb.connect()
    for s in ('SET threads = 1', 'SET enable_external_file_cache = false', *settings, "CALL enable_logging('FileSystem')"): c.execute(s)
    c.execute(sql).fetchall(); return c.execute("SELECT pos, bytes FROM duckdb_logs_parsed('FileSystem') WHERE op = 'READ'").fetchall()


L = reads(f"SELECT count(*), sum(tokens) FROM '{F}' WHERE strftime(sent_at, '%Y-%m-%d') = '2025-09-01'"); p = [at.get(a) for a, _ in L]
R['as a text'] = {'sent_at': sum(x[2] for x in p if x and x[1] == 'sent_at'), 'tokens': sum(x[2] for x in p if x and x[1] == 'tokens'), 'tokens of row groups': sorted(x[0] for x in p if x and x[1] == 'tokens'), 'all': sum(b for _, b in L)}
R['plan of the cast'] = duckdb.connect().execute(f"EXPLAIN SELECT count(*) FROM '{F}' WHERE sent_at::date = '2025-09-01'").fetchall()[0][1]
# ---- a gap set by hand, local file: two pieces in one read, with what lies between
Q = f"SELECT sender, count(*), sum(tokens) FROM '{F}' GROUP BY sender"
R['gap, local file'] = {str(g): [len(L := reads(Q, f'SET parquet_prefetch_column_gap = {g}')), sum(b for _, b in L)] for g in (0, 10 ** 6)}
# ---- PostgreSQL
QD = "SELECT count(*), sum(tokens) FROM messages WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"
with World('pg_big', 55414, '~/kb_data/db/lessons/l14') as w:
    w.conn.prepare_threshold = None; lsn = lambda: w.one('SELECT pg_current_wal_insert_lsn()'); G = R['pg'] = {}
    def log(value, i):
        a = lsn(); w.run('UPDATE messages SET tokens = %d WHERE id = %d' % (value, i)); return int(w.one('SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), %s)', [a]))
    w.run('CHECKPOINT'); G['message 5,000,000: first change after a checkpoint, then again'] = [log(46 - i % 2, 5000000) for i in range(9)]
    random.seed(1)
    for name, lo in (('5,000 random messages of all', 1), ('5,000 random messages of the newest 100,000', 9900001)):
        w.run('CHECKPOINT'); v = [log(50, random.randint(lo, 10 ** 7)) for _ in range(5000)]; G[name] = {'median': st.median(v), 'mean': round(st.mean(v))}
    w.run('CREATE TABLE daily_tokens AS SELECT sent_at::date AS day, sender, count(*) AS message_count, sum(tokens) AS token_sum FROM messages GROUP BY day, sender'); q = 'SELECT sender, sum(token_sum) FROM daily_tokens GROUP BY sender'
    G['summary table'] = {'rows': w.one('SELECT count(*) FROM daily_tokens'), 'pages as made': w.count(q)['pages']}
    w.run('CREATE INDEX messages_sent_at ON messages (sent_at) INCLUDE (tokens)'); w.run('VACUUM messages'); G['one day'] = {'covering index, after VACUUM': w.count(QD)['pages'], 'the cast': w.count("SELECT count(*), sum(tokens) FROM messages WHERE sent_at::date = '2025-09-01'")['pages'], 'messages': w.size('messages')['pages']}
    w.run("UPDATE messages SET tokens = tokens WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"); k = w.count(QD); G['one day']['after changing its rows, no VACUUM'] = [k['pages'], k['heap fetches']]
    w.run('CREATE MATERIALIZED VIEW daily_view AS SELECT sent_at::date AS day, sender, sum(tokens) AS token_sum FROM messages GROUP BY day, sender'); w.run('REFRESH MATERIALIZED VIEW daily_view'); G['view, rows'] = w.one('SELECT count(*) FROM daily_view'); w.remove()
shutil.rmtree(W); json.dump(D, open(J, 'w'), indent=1, ensure_ascii=False)
R.pop('plan of the cast') if len(sys.argv) > 1 else None; print(json.dumps(R, indent=1))
