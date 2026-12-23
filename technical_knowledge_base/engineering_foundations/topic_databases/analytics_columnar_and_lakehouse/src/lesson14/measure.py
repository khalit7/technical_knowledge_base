"""Every number of lesson 14 (Analytics: column stores). Writes l14.json. About a minute and a half.
  ~/kb_data/db/env/bin/python src/lesson14/measure.py
Reads the world's Parquet files (never writes there); its own copies go to ~/kb_data/db/lesson14 and are deleted at the end; its own PostgreSQL 18.7 (port 55414,
a copy of the world's big template in ~/kb_data/db/lessons/l14) is stopped and deleted at the end.
Bytes read come from DuckDB's own log of file accesses (duckdb_logs_parsed('FileSystem')), checked against the operating system's count (/proc/self/io)."""
import contextlib, datetime as dt, io, json, os, shutil, statistics as st, subprocess, sys, time
import duckdb, numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/world')
sys.dont_write_bytecode = True
from dbw import World
P = os.path.expanduser('~/kb_data/db/world/parquet'); W = os.path.expanduser('~/kb_data/db/lesson14'); os.makedirs(W, exist_ok=True)
F = P + '/messages.parquet'; R = {}; T0 = time.time()
lap = lambda s: print(f'{time.time() - T0:6.1f} s  {s}', flush=True)
sysread = lambda: int(open('/proc/self/io').read().split('rchar: ')[1].split()[0])


def ask(sql, threads=1, reads=False):
    """Runs sql in a fresh DuckDB, no cache of file parts; returns the rows, the bytes read from files, and the reads as [position, bytes]."""
    c = duckdb.connect(); c.execute(f'SET threads = {threads}'); c.execute('SET enable_external_file_cache = false'); c.execute("CALL enable_logging('FileSystem')")
    a = sysread(); rows = c.execute(sql).fetchall(); b = sysread() - a
    L = c.execute("SELECT pos, bytes FROM duckdb_logs_parsed('FileSystem') WHERE op = 'READ' ORDER BY pos").fetchall(); n = sum(x[1] for x in L)
    assert abs(b - n) < 5000, (b, n)
    r = {'rows': [[str(v) if isinstance(v, (dt.date, dt.datetime)) else v for v in x] for x in rows[:20]], 'bytes': n, 'reads': len(L)}
    if reads: r['ranges'] = [list(x) for x in L]
    return r


def clock(f, n=5):
    f(); t = []
    for _ in range(n): a = time.perf_counter(); f(); t.append((time.perf_counter() - a) * 1000)
    return round(st.median(t), 1)


# ---- 1. the file, from its footer
m = pq.ParquetFile(F).metadata; names = [m.schema.column(j).name for j in range(7)]; col = {n: {'encoded': 0, 'compressed': 0} for n in names}; groups = []
for g in range(m.num_row_groups):
    r = m.row_group(g); one = {'rows': r.num_rows, 'sizes': []}
    for j, n in enumerate(names):
        x = r.column(j); col[n]['encoded'] += x.total_uncompressed_size; col[n]['compressed'] += x.total_compressed_size; col[n]['encoding'] = x.encodings[0]; one['sizes'].append(x.total_compressed_size)
        one['bloom'] = one.get('bloom', 0) + (x.bloom_filter_length or 0)
    s = r.column(6).statistics; one['from'], one['to'] = str(s.min), str(s.max); s = r.column(0).statistics; one['ids'] = [s.min, s.max]; groups.append(one)
size = os.path.getsize(F); chunks = sum(c['compressed'] for c in col.values()); bloom = sum(g.pop('bloom') for g in groups)
R['file'] = {'bytes': size, 'rows': m.num_rows, 'row groups': m.num_row_groups, 'rows per group': m.row_group(0).num_rows, 'rows in the last': m.row_group(81).num_rows, 'made by': m.created_by, 'chunks': chunks, 'footer': m.serialized_size, 'bloom filters': bloom, 'rest': size - chunks - m.serialized_size - bloom}
q = duckdb.connect().execute(f"SELECT sum(strlen(body) + 4), sum(strlen(sender) + 4), count(reply_to) * 4, count(tokens) * 4, count(DISTINCT tokens), count(DISTINCT body), count(DISTINCT sender) FROM '{F}'").fetchone()
plain = dict(id=40000000, chat_id=40000000, reply_to=q[2], sender=q[1], body=q[0], tokens=q[3], sent_at=80000000)   # 4 bytes a number, 8 a time, a text its bytes and 4 for its length (Parquet's PLAIN)
for n in names: col[n]['plain'] = int(plain[n])
R['columns'] = col; R['groups'] = groups; R['different values'] = {'tokens': q[4], 'body': q[5], 'sender': q[6]}
tail = open(F, 'rb').read()[-8:]; R['tail'] = {'length': int.from_bytes(tail[:4], 'little'), 'magic': tail[4:].decode()}
assert R['tail']['length'] == m.serialized_size
lap('the file')

# ---- 2. what a question reads
PUZZLE = "SELECT sender, count(*), sum(tokens) FROM '{f}' GROUP BY sender ORDER BY sender"
R['puzzle'] = ask(PUZZLE.format(f=F), reads=True)
assert R['puzzle']['bytes'] == 262144 + col['sender']['compressed'] + col['tokens']['compressed']
# With several threads DuckDB sometimes takes the two pieces of a row group in one longer read, and body, which lies between them, comes along: 20 runs each.
start = {m.row_group(g).column(3).dictionary_page_offset: m.row_group(g).column(5).dictionary_page_offset + m.row_group(g).column(5).total_compressed_size for g in range(82)}
R['puzzle, repeated'] = {}
for th in (1, 3, 32):
    runs = [ask(PUZZLE.format(f=F), th, reads=True) for _ in range(20)]; long = [x for r in runs for x in r['ranges'] if x[1] > 200000 and x[1] != 262144]
    R['puzzle, repeated'][str(th)] = {'bytes, sorted': sorted(r['bytes'] for r in runs), 'longer reads': len(long), 'of them exactly sender to tokens': sum(start.get(a) == a + b for a, b in long)}
print(json.dumps(R['puzzle, repeated']))
DAY = "SELECT count(*), sum(tokens) FROM '{f}' WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"
R['day'] = ask(DAY.format(f=F), reads=True); R['by id'] = ask(f"SELECT * FROM '{F}' WHERE id = 5000000", reads=True)
con = duckdb.connect(); con.execute('SET enable_external_file_cache = false'); con.execute("CALL enable_logging('FileSystem')"); con.execute(f"SELECT * FROM '{F}'").to_arrow_table()
R['star'] = con.execute("SELECT sum(bytes)::BIGINT, count(*) FROM duckdb_logs_parsed('FileSystem') WHERE op = 'READ'").fetchone(); con.close()
MODEL = "SELECT o.model_name, count(*) AS message_count, sum(m.tokens) AS token_sum FROM {m} AS m JOIN {c} AS c ON c.id = m.chat_id JOIN {o} AS o ON o.id = c.model_id GROUP BY o.model_name ORDER BY token_sum DESC"
MD = MODEL.format(m=f"'{F}'", c=f"'{P}/chats.parquet'", o=f"'{P}/models.parquet'"); R['models'] = ask(MD)
lap('what is read')

# ---- 3. order: the same rows, the same settings, shuffled; and a file sorted by sender
O = '(FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 122880)'; S = W + '/shuffled.parquet'
duckdb.sql(f"COPY (SELECT * FROM '{F}' ORDER BY hash(id), id) TO '{S}' {O}"); lap('shuffled')
def ranges(f):
    m = pq.ParquetFile(f).metadata; return [(x.min, x.max) for x in (m.row_group(g).column(6).statistics for g in range(m.num_row_groups))]
def opened(rs, a, b): return sum(lo < b and hi >= a for lo, hi in rs)
ra, rb = ranges(F), ranges(S); D0 = dt.datetime(2025, 9, 1); one = dt.timedelta(days=1); days = [dt.datetime(2025, 3, 1) + i * one for i in range(365)]
per = [opened(ra, d, d + one) for d in days]
R['order'] = {'day, by time': opened(ra, D0, D0 + one), 'day, shuffled': opened(rb, D0, D0 + one), 'row groups shuffled': len(rb), 'shuffled bytes': os.path.getsize(S), 'shuffled, day': ask(DAY.format(f=S)), 'ranges shuffled': [[str(a), str(b)] for a, b in rb],
              'groups per day, 1 March 2025 to 28 February 2026': {str(k): per.count(k) for k in sorted(set(per))}, 'chunk sizes shuffled': {n: sum(pq.ParquetFile(S).metadata.row_group(g).column(j).total_compressed_size for g in range(len(rb))) for j, n in enumerate(names)}}
os.remove(S)
B = W + '/by_sender.parquet'; duckdb.sql(f"COPY (SELECT * FROM '{F}' ORDER BY sender, id) TO '{B}' {O}"); mb = pq.ParquetFile(B).metadata
R['sorted by sender'] = {n: sum(mb.row_group(g).column(j).total_compressed_size for g in range(mb.num_row_groups)) for j, n in enumerate(names)}; R['sorted by sender']['day opens'] = opened(ranges(B), D0, D0 + one); os.remove(B); lap('sorted by sender')

# ---- 4. vectors: how often is a function called that DuckDB hands its values to?
def count_calls():
    calls = []
    def add_nothing(x): calls.append(len(x)); return x
    c = duckdb.connect(); c.execute('SET threads = 1'); c.create_function('add_nothing', add_nothing, ['INTEGER'], 'INTEGER', type='arrow', null_handling='special')
    total = c.execute(f"SELECT sum(add_nothing(tokens)) FROM '{F}'").fetchone()[0]; return {'calls': len(calls), 'values': sum(calls), 'largest': max(calls), 'smaller than the largest': [x for x in calls if x < max(calls)][:5], 'sum': total}
R['vectors'] = count_calls()
t = pq.read_table(F, columns=['tokens'])['tokens'].drop_null().to_numpy().astype(np.int64)
def one_by_one():
    s = 0
    for v in t: s += v
    return s
def by_vector():
    s = 0
    for i in range(0, len(t), 2048): s += t[i:i + 2048].sum()
    return s
a = time.perf_counter(); x = one_by_one(); b = time.perf_counter(); assert x == by_vector() == R['vectors']['sum']
R['python'] = {'one by one, ms': round((b - a) * 1000), 'vectors of 2,048, ms': clock(by_vector), 'values': len(t), 'numpy': np.__version__}; lap('vectors')

# ---- 5. times of DuckDB
def timed(sql, th):
    c = duckdb.connect(); c.execute(f'SET threads = {th}'); c.execute('SET enable_external_file_cache = false'); return clock(lambda: c.execute(sql).fetchall(), 7)
R['duckdb ms'] = {'puzzle': {str(k): timed(PUZZLE.format(f=F), k) for k in (1, 3, 32)}, 'models': {str(k): timed(MD, k) for k in (1, 3, 32)}}
R['duckdb ms']['default threads'] = duckdb.connect().execute("SELECT current_setting('threads')").fetchone()[0]; lap('times')

# ---- 6. one message changed: a new file
c = duckdb.connect(); c.execute("CALL enable_logging('FileSystem')"); N = W + '/changed.parquet'
c.execute(f"COPY (SELECT * REPLACE (CASE WHEN id = 5000000 THEN 46 ELSE tokens END AS tokens) FROM '{F}') TO '{N}' (FORMAT parquet, COMPRESSION zstd)")
R['change one'] = {'bytes of the new file': os.path.getsize(N), 'written, by the log': c.execute("SELECT sum(bytes)::BIGINT FROM duckdb_logs_parsed('FileSystem') WHERE op = 'WRITE'").fetchone()[0]}; c.close(); os.remove(N); lap('one changed')

# ---- 7. PostgreSQL 18.7
Q = 'SELECT sender, count(*), sum(tokens) FROM messages GROUP BY sender ORDER BY sender'; QM = MODEL.format(m='messages', c='chats', o='models')
QD = "SELECT count(*), sum(tokens) FROM messages WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"
folder = '~/kb_data/db/lessons/l14'
with World('pg_big', 55414, folder) as w:
    w.conn.prepare_threshold = None      # psycopg would keep the plan of a statement after five runs, also when a setting changes
    G = R['pg'] = {'puzzle rows': [[a, b, int(c)] for a, b, c in w.rows(Q)], 'models rows': [[a, b, int(c)] for a, b, c in w.rows(QM)], 'day rows': [[a, int(b)] for a, b in w.rows(QD)]}
    assert G['puzzle rows'] == R['puzzle']['rows'] and G['models rows'] == R['models']['rows'] and G['day rows'] == R['day']['rows']
    G['plan'] = w.explain(Q); G['puzzle'] = w.count(Q); G['day'] = w.count(QD); G['models'] = w.count(QM); G['by id'] = w.count('SELECT * FROM messages WHERE id = 5000000'); G['table'] = w.size('messages')
    G['ms'] = {'one process': clock(lambda: w.rows(Q)), 'models, one process': clock(lambda: w.rows(QM), 3)}
    w.run('SET max_parallel_workers_per_gather = 2'); G['ms']['2 more workers'] = clock(lambda: w.rows(Q)); G['plan, workers'] = w.explain(Q); G['ms']['models, 2 more workers'] = clock(lambda: w.rows(QM), 3); w.run('RESET max_parallel_workers_per_gather'); lap('PostgreSQL')
    # what PostgreSQL can do first
    w.run('CREATE INDEX messages_sender ON messages (sender) INCLUDE (tokens)'); X = G['index on sender'] = {'size': w.size('messages_sender'), 'default prices': w.count(Q)}
    w.run('SET random_page_cost = 1.1'); X['price of a jump 1.1'] = w.count(Q); X['ms'] = clock(lambda: w.rows(Q)); X['plan'] = w.explain(Q); w.run('RESET random_page_cost'); w.run('DROP INDEX messages_sender')
    w.run('CREATE INDEX messages_sent_at ON messages (sent_at) INCLUDE (tokens)'); G['index on sent_at'] = {'size': w.size('messages_sent_at'), 'day': w.count(QD), 'plan': w.explain(QD)}
    w.run('CREATE TABLE daily_tokens AS SELECT sent_at::date AS day, sender, count(*) AS message_count, sum(tokens) AS token_sum FROM messages GROUP BY day, sender'); w.run('VACUUM ANALYZE daily_tokens')
    QS = 'SELECT sender, sum(message_count), sum(token_sum) FROM daily_tokens GROUP BY sender ORDER BY sender'; G['summary table'] = {'rows': w.one('SELECT count(*) FROM daily_tokens'), 'pages': w.count(QS)['pages'], 'same answer': [[a, int(b), int(c)] for a, b, c in w.rows(QS)] == G['puzzle rows']}; assert G['summary table']['same answer']; lap('indexes and summary')
    w.run('DROP INDEX messages_sent_at'); w.run('SELECT pg_switch_wal()'); lsn = w.one('SELECT pg_current_wal_insert_lsn()'); w.run('UPDATE messages SET tokens = 46 WHERE id = 5000000'); G['update, log bytes'] = int(w.one('SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), %s)', [lsn])); w.run('UPDATE messages SET tokens = 45 WHERE id = 5000000')
    # the nightly export, one day
    csv, day = W + '/day.csv', W + '/messages_2025-09-01.parquet'; open(csv, 'w').write(w.psql("COPY (SELECT * FROM messages WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02' ORDER BY id) TO STDOUT (FORMAT csv, HEADER)", '-q'))
    duckdb.sql(f"COPY (FROM '{csv}') TO '{day}' (FORMAT parquet, COMPRESSION zstd)"); R['export'] = {'csv': os.path.getsize(csv), 'parquet': os.path.getsize(day), 'rows': duckdb.connect().execute(f"SELECT count(*), sum(tokens) FROM '{day}'").fetchone(), 'types': [str(x[1]) for x in duckdb.connect().execute(f"DESCRIBE SELECT * FROM '{day}'").fetchall()]}
    w.stop(); w.start({'shared_buffers': '3GB'}); w.conn.prepare_threshold = None; w.run('CREATE EXTENSION pg_prewarm'); w.rows("SELECT pg_prewarm('messages')"); G['ms']['one process, all in shared buffers'] = clock(lambda: w.rows(Q)); G['plan, all in shared buffers'] = w.explain(Q); w.remove()
lap('PostgreSQL stopped, copy deleted')

# ---- 8. the eight messages, and the code that the page prints (run as printed)
S8 = json.load(open(H + '/../../../src/world/small.json')); R['versions'] = {'duckdb': duckdb.__version__, 'pyarrow': pa.__version__, 'python': sys.version.split()[0], 'postgresql': '18.7'}
os.chdir(W); os.path.exists('messages.parquet') or [os.symlink(f'{P}/{n}.parquet', f'{n}.parquet') for n in ('messages', 'chats', 'models')]
R['code'] = {}
for f in sorted(os.listdir(H)):
    if f.startswith('code_'): R['code'][f[5:-3]] = subprocess.run([sys.executable, H + '/' + f], capture_output=True, text=True, check=True).stdout.rstrip()
for n in os.listdir(W): os.remove(W + '/' + n)
os.chdir(H); os.rmdir(W); json.dump(R, open(H + '/l14.json', 'w'), indent=1, default=str); lap('done')
