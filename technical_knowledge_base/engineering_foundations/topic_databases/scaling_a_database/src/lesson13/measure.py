"""The runs of lesson 13: python -B measure.py [names] writes l13.json (all: about 6 minutes). PostgreSQL 18.7 through the course's dbw.py, everything on this one machine.
  copies   a primary (55413) and two standbys (55423, 55424): reads and writes counted on each, a missed own write, forced and not, and read_own.py
  limits   pgbench on the primary: rough numbers of this computer
  months   a copy of the 10 million messages, plain and by month: pages, DELETE against DROP, locks, errors
  night    single INSERTs and DELETEs, and a writer beside the nightly job
  way      the existing table becomes partitions while a program writes: planned switch, to_months.sql, DROP
  back     four dated messages through the three steps, and the ways back
  waybig   to_months.sql on the 10 million messages, command by command
  pages15  where the pages of one chat lie in 15 partitions
  newserver  the newest months go to a table by month on a second server, by logical replication
  keys     loads and moved rows, counted with DuckDB in the course's Parquet files
  shards   four servers (55423 to 55426) with shards.py, then a fifth (55413): questions, writes, what is lost, moving 9 of 48 groups
Folder: L13_FOLDER (default ~/kb_data/db/lesson13), its servers are stopped by the process id of their own folder and deleted at the end."""
import json, os, random, re, shutil, statistics, subprocess, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); WD = os.path.abspath(H + '/../../../src/world'); sys.path[:0] = [WD, H]; sys.dont_write_bytecode = True
import psycopg
from dbw import World, BIN, TEMPLATES, port_free, tool
F = os.path.expanduser(os.environ.get('L13_FOLDER', '~/kb_data/db/lesson13')); BASE = int(os.environ.get('L13_PORT', 55413)); PORTS = [BASE] + [BASE + d for d in (10, 11, 12, 13)]; OUT = {}
SMALL = open(WD + '/small.sql').read(); ALL = []
def real(name): return re.sub(r'\b(55413|5542[3-6])\b', lambda m: str(int(m[0]) - 55413 + BASE), open(f'{H}/{name}').read())


class Srv(World):
    """A server in F/<name>/data that exists already."""
    def __init__(self, name, port): self.folder = f'{F}/{name}'; self.data = self.folder + '/data'; self.port = port; self.db = 'chat'; self._conn = None; ALL.append(self)
def fresh(name, port, template):
    w = World(template, port, f'{F}/{name}'); ALL.append(w); return w
def standby(p, name, port):
    r = Srv(name, port); assert port_free(port); shutil.rmtree(r.folder, ignore_errors=True); os.makedirs(r.folder); tool('pg_basebackup', '-h', '127.0.0.1', '-p', p.port, '-U', 'postgres', '-D', r.data, '-c', 'fast', '-R', '-X', 'stream'); r.start(); return r
def until(w, sql, want=True, secs=30):
    end = time.time() + secs
    while w.one(sql) != want:
        if time.time() > end: raise RuntimeError(sql)
        time.sleep(.002)
def same(p, *R):
    x = p.one('SELECT pg_current_wal_lsn()::text'); [until(r, f"SELECT pg_last_wal_replay_lsn() >= '{x}'::pg_lsn") for r in R]
def end():
    for w in reversed(ALL): w.remove()
    ALL.clear()
def err(c, sql, args=None):
    try: k = c.execute(sql, args); return {'ok': k.statusmessage}
    except psycopg.Error as e: return {'code': e.sqlstate, 'error': e.diag.message_primary, 'detail': e.diag.message_detail}
def small_db(w, sql=SMALL):
    with psycopg.connect(w.dsn('postgres'), autocommit=True) as c: c.execute('CREATE DATABASE small')
    c = psycopg.connect(w.dsn('small'), autocommit=True); c.execute(sql); return c
LSN = lambda w, f='pg_current_wal_insert_lsn': w.one(f"SELECT pg_wal_lsn_diff({f}(), '0/0')::bigint")


def copies():
    o = OUT['copies'] = {}; p = fresh('prim', PORTS[0], 'pg_small'); p.run('CREATE INDEX messages_chat_id ON messages (chat_id)'); small_db(p).close(); R = [standby(p, 'stand1', PORTS[1]), standby(p, 'stand2', PORTS[2])]; S = [p] + R; same(p, *R)
    Q = 'SELECT id, sender, body FROM messages WHERE chat_id = %s ORDER BY sent_at DESC LIMIT 50'; rnd = random.Random(1); chats = [rnd.randrange(1, 10001) for _ in range(3000)]
    scans = lambda w: w.one("SELECT idx_scan FROM pg_stat_user_indexes WHERE indexrelname = 'messages_chat_id'"); before = [scans(w) for w in S]; C = [w.connect() for w in S]; ans = [C[i % 3].execute(Q, [k]).fetchall() for i, k in enumerate(chats)]
    [c.close() for c in C]; time.sleep(1.2); o['reads answered'] = [scans(w) - b for w, b in zip(S, before)]; assert all(a == p.rows(Q, [k]) for a, k in list(zip(ans, chats))[:300])
    n = [w.one('SELECT count(*) FROM messages') for w in S]; l0 = LSN(p); top = p.one('SELECT max(id) FROM messages')
    for i in range(1000): p.conn.execute("INSERT INTO messages VALUES (%s, %s, NULL, 'user', 'And brown rice?', 4, now())", [top + 1 + i, chats[i]])
    l1 = LSN(p); same(p, *R); o['messages added'] = [w.one('SELECT count(*) FROM messages') - a for w, a in zip(S, n)]; o['log bytes of the 1,000 writes'] = l1 - l0; o['received by the standbys'] = [LSN(r, 'pg_last_wal_receive_lsn') - l0 for r in R]; o['size of messages, bytes'] = [w.size('messages')['bytes'] for w in S]
    o['write on a standby'] = err(R[0].connect(), "INSERT INTO models VALUES (4, 'tiny', 1)")
    # forced: the standby has received the message and has not repeated it
    sm = [psycopg.connect(w.dsn('small'), autocommit=True) for w in S]; A = 'SELECT count(*) FROM messages WHERE chat_id = 1'; get = lambda c: c.execute(A).fetchone()[0]
    before = [get(c) for c in sm]; p.run("SELECT pg_logical_emit_message(true, 'flush', '')"); same(p, *R); R[0].rows('SELECT pg_wal_replay_pause()'); until(R[0], "SELECT pg_get_wal_replay_pause_state()", 'paused'); f = o['forced'] = {'before': before}; pos0 = LSN(p)
    sm[0].execute("INSERT INTO messages VALUES (9, 1, 6, 'user', 'And red rice?', 4, now())"); at = p.one('SELECT pg_current_wal_lsn()::text'); f['log written, bytes'] = LSN(p) - pos0; time.sleep(.3)
    f['after'] = [get(c) for c in sm]; f['pg_stat_replication'] = p.rows('SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), flush_lsn)::int, pg_wal_lsn_diff(pg_current_wal_insert_lsn(), replay_lsn)::int FROM pg_stat_replication ORDER BY replay_lsn'); f['has it repeated the write?'] = R[0].one(f"SELECT pg_last_wal_replay_lsn() >= '{at}'::pg_lsn"); f['positions'] = [at, R[0].one('SELECT pg_last_wal_replay_lsn()::text')]
    dump = tool('pg_waldump', '-p', p.data + '/pg_wal', '-s', f['positions'][1], '-e', at).stdout.splitlines(); size = lambda l: int(re.search(r'tot\):\s+\d+/\s*(\d+)', l)[1]); f['in this stretch of the log'] = {'the row, bytes': [size(l) for l in dump if 'Heap ' in l and 'INSERT' in l], 'records with a whole page, bytes': sum(size(l) for l in dump if 'FPW' in l), 'other records, bytes': sum(size(l) for l in dump if 'FPW' not in l)}
    R[0].rows('SELECT pg_wal_replay_resume()'); same(p, *R); f['resumed'] = [get(c) for c in sm]; [c.close() for c in sm]
    # not forced: write on the primary, read on the standby at once
    g = {}; exec(real('read_own.py'), g); write, read = g['write'], g['read']; INS = "INSERT INTO messages VALUES (%s, %s, NULL, 'user', 'Did it arrive?', 4, now())"; ONE = 'SELECT id FROM messages WHERE id = %s'; i = p.one('SELECT max(id) FROM messages'); o['free'] = []
    class Count:                                  # counts what the primary is asked to read
        def __init__(s, c): s.c = c; s.n = 0
        def execute(s, q, a=None): s.n += q == ONE; return s.c.execute(q, a)
    for _ in range(3):
        row = {}
        for way in ('any standby', 'with the position'):
            miss = 0; c = g['primary'] = Count(g['primary'].c if isinstance(g['primary'], Count) else g['primary'])
            for k in range(1000): i += 1; x = write(INS, [i, chats[k]]); miss += not read(ONE, [i], x if way != 'any standby' else None)
            row[way] = {'missing': miss, 'asked the primary': c.n}
        o['free'].append(row)
    o['delay, ms: missing of 300'] = {}
    for ms in (0, 1, 2, 5, 10, 20, 50):
        miss = 0
        for k in range(300): i += 1; write(INS, [i, chats[k]]); time.sleep(ms / 1000); miss += not read(ONE, [i])
        o['delay, ms: missing of 300'][ms] = miss
    # a server that answers before the log is on the disk: the page's position, and the position of what is written out
    raw = g['primary'].c; raw.execute('SET synchronous_commit = off'); o['synchronous_commit = off'] = {}
    for name, f1 in (('pg_current_wal_insert_lsn', None), ('pg_current_wal_lsn', 'SELECT pg_current_wal_lsn()::text')):
        miss = 0; c = g['primary'] = Count(raw)
        for k in range(300): i += 1; x = write(INS, [i, chats[k]]) if not f1 else (raw.execute(INS, [i, chats[k]]), raw.execute(f1).fetchone()[0])[1]; miss += not read(ONE, [i], x)
        o['synchronous_commit = off'][name] = {'of': 300, 'missing': miss, 'asked the primary': c.n}
    raw.execute('RESET synchronous_commit'); g['primary'] = Count(raw)
    R[0].rows('SELECT pg_wal_replay_pause()'); until(R[0], "SELECT pg_get_wal_replay_pause_state()", 'paused'); c = g['primary'] = Count(g['primary'].c); miss = 0
    for k in range(20): i += 1; x = write(INS, [i, chats[k]]); miss += not read(ONE, [i], x)
    o['paused, with the position'] = {'of': 20, 'missing': miss, 'asked the primary': c.n}; R[0].rows('SELECT pg_wal_replay_resume()'); g['primary'].c.close(); g['standby'].close(); end()


def limits():
    o = OUT['limits'] = {}; p = fresh('prim', PORTS[0], 'pg_small'); p.run('CREATE INDEX messages_chat_id ON messages (chat_id); CREATE SEQUENCE ids START 1000001'); p.run('CHECKPOINT'); os.makedirs(F, exist_ok=True)
    T = {'reads': '\\set c random(1, 10000)\nSELECT id, sender, body FROM messages WHERE chat_id = :c ORDER BY sent_at DESC LIMIT 50;\n', 'writes': "\\set c random(1, 10000)\nINSERT INTO messages SELECT nextval('ids'), :c, NULL, 'user', repeat('x', 500), 100, now();\n"}
    for k, s in T.items():
        open(f'{F}/{k}.sql', 'w').write(s); v = []
        for _ in range(3): r = tool('pgbench', '-h', '127.0.0.1', '-p', p.port, '-U', 'postgres', '-n', '-M', 'prepared', '-c', 32, '-j', 32, '-T', 5, '-f', f'{F}/{k}.sql', 'chat'); v.append(round(float(re.search(r'tps = ([\d.]+)', r.stdout)[1])))
        o[k + ' per second, 32 clients'] = v; os.remove(f'{F}/{k}.sql')
    o['cpus'] = os.cpu_count(); o['load before'] = os.getloadavg(); end()


MONTHS = [(2025, m) for m in range(3, 13)] + [(2026, m) for m in range(1, 6)]; nxt = lambda y, m: (y + m // 12, m % 12 + 1); d1 = lambda t: '%d-%02d-01' % t
def months():
    o = OUT['months'] = {}; w = fresh('big', PORTS[0], 'pg_big'); w.run("SET maintenance_work_mem = '1GB'")
    # by hand: the eight messages in two days
    c = small_db(w); c.execute("CREATE TABLE by_day (LIKE messages, PRIMARY KEY (id, sent_at)) PARTITION BY RANGE (sent_at); CREATE TABLE day_2 PARTITION OF by_day FOR VALUES FROM ('2026-03-02') TO ('2026-03-03'); CREATE TABLE day_3 PARTITION OF by_day FOR VALUES FROM ('2026-03-03') TO ('2026-03-04'); INSERT INTO by_day SELECT * FROM messages")
    o['small'] = {t: [r[0] for r in c.execute(f'SELECT id FROM {t} ORDER BY id')] for t in ('day_2', 'day_3')}; o['small plan'] = [r[0] for r in c.execute("EXPLAIN (COSTS OFF) SELECT SUM(tokens) FROM by_day WHERE sent_at >= '2026-03-03' AND sent_at < '2026-03-04'")]; o['small sum'] = c.execute("SELECT SUM(tokens) FROM by_day WHERE sent_at >= '2026-03-03' AND sent_at < '2026-03-04'").fetchone()[0]; c.close()
    o['only id'] = err(w.connect(), 'CREATE TABLE x (id INTEGER PRIMARY KEY, sent_at TIMESTAMPTZ NOT NULL) PARTITION BY RANGE (sent_at)')
    sql = open(H + '/by_month.sql').read(); w.run(sql)
    for t in MONTHS:
        if t not in ((2026, 1), (2026, 2)): w.run(f"CREATE TABLE messages_{t[0]}_{t[1]:02d} PARTITION OF messages_by_month FOR VALUES FROM ('{d1(t)}') TO ('{d1(nxt(*t))}')")
    o['refused reference'] = err(w.connect(), 'ALTER TABLE messages_by_month ADD FOREIGN KEY (reply_to) REFERENCES messages_by_month (id)'); o['no partition'] = err(w.connect(), "INSERT INTO messages_by_month VALUES (10000001, 1, NULL, 'user', 'hello', 2, '2026-06-01')"); 
    w.run('ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey; CREATE INDEX messages_chat_id ON messages (chat_id)'); t = time.time(); w.run('INSERT INTO messages_by_month SELECT * FROM messages'); o['filling, s'] = round(time.time() - t); w.run('VACUUM (ANALYZE) messages_by_month'); w.run('VACUUM (ANALYZE) messages')
    o['same id twice'] = err(w.connect(), "BEGIN; INSERT INTO messages_by_month SELECT id, chat_id, reply_to, sender, body, tokens, '2026-05-30' FROM messages WHERE id = 1; ROLLBACK")
    part = lambda t: 'messages_%d_%02d' % t; o['partitions'] = {part(t): w.one(f'SELECT count(*) FROM {part(t)}') for t in MONTHS}; o['pages'] = {part(t): w.size(part(t))['pages'] for t in MONTHS}
    Q = {'month': "SELECT SUM(tokens) FROM {} WHERE sent_at >= '2026-01-01' AND sent_at < '2026-02-01'", 'chat': 'SELECT * FROM {} WHERE chat_id = 500025', 'chat, with its months': "SELECT * FROM {} WHERE chat_id = 500025 AND sent_at >= '%s' AND sent_at < '%s'", 'id': 'SELECT * FROM {} WHERE id = 5000000', 'all': 'SELECT SUM(tokens) FROM {}'}
    lo, hi = w.rows('SELECT min(sent_at), max(sent_at) FROM messages WHERE chat_id = 500025')[0]; o['chat 500025'] = [str(lo), str(hi)]; Q['chat, with its months'] %= (d1((lo.year, lo.month)), d1(nxt(hi.year, hi.month)))
    def look(q, t): r = w.count(Q[q].format(t)); pl = w.explain(Q[q].format(t)); return {'pages': r['pages'], 'rows': r['rows'], 'tables read': len({x for x in re.findall(r' on (messages\w*)', pl) if not x.endswith('_idx')}), 'answer': str(w.one(Q[q].format(t)))[:20] if q in ('month', 'all') else ''}
    o['plain'] = {q: look(q, 'messages') for q in Q}; o['by month'] = {q: look(q, 'messages_by_month') for q in Q}; o['plan by month'] = w.explain(Q['month'].format('messages_by_month')); w.run('CREATE INDEX messages_sent_at ON messages (sent_at)'); o['plain, index on sent_at'] = {'month': look('month', 'messages')}; o['its plan'] = w.explain(Q['month'].format('messages')); o['index on sent_at, bytes'] = w.size('messages_sent_at')['bytes']; w.run('DROP INDEX messages_sent_at'); w.run('CREATE TABLE shuffled AS SELECT * FROM messages ORDER BY hashint4(id); CREATE INDEX ON shuffled (sent_at)'); w.run('VACUUM (ANALYZE) shuffled'); o['rows in random order, index on sent_at'] = {**look('month', 'shuffled'), 'plan': w.explain(Q['month'].format('shuffled')).split('\n')[2:5], 'table pages': w.size('shuffled')['pages']}; w.run('DROP TABLE shuffled')
    # the oldest month goes: DELETE and VACUUM on the one table
    tot = lambda t: w.one('SELECT pg_total_relation_size(%s)', [t]); allp = lambda: w.one("SELECT sum(pg_total_relation_size(relid))::bigint FROM pg_partition_tree('messages_by_month')"); cost = o['oldest month'] = {}
    w.run('CHECKPOINT'); a, l, t = tot('messages'), LSN(w), time.time(); cost['DELETE'] = {'tag': w.run("DELETE FROM messages WHERE sent_at < '2025-04-01'"), 'log bytes': LSN(w) - l, 'secs': round(time.time() - t, 1)}; l = LSN(w); w.run('VACUUM messages'); cost['VACUUM'] = {'log bytes': LSN(w) - l}; cost['one table, bytes before and after'] = [a, tot('messages')]
    # locks of the DROP, then the drop itself
    LOCKS = "SELECT relation::int, mode FROM pg_locks WHERE pid = pg_backend_pid() AND locktype = 'relation' AND mode IN ('AccessExclusiveLock', 'ShareUpdateExclusiveLock', 'ShareRowExclusiveLock') ORDER BY 1"
    def locks():
        name = dict(w.rows('SELECT oid::int, relname FROM pg_class')); c = w.connect(); c.execute('BEGIN'); c.execute('DROP TABLE messages_2025_03'); got = c.execute(LOCKS).fetchall(); c.execute('ROLLBACK'); c.close(); return sorted([name.get(k, k), m] for k, m in got)
    o['locks of DROP'] = locks()
    # a reader with an open transaction; DROP waits, and a third session behind it
    waits = lambda pid: w.one('SELECT cardinality(pg_blocking_pids(%s)) > 0', [pid]); n1 = 'SELECT count(*) FROM messages_2026_05'; q = o['queue'] = {}
    NEW = {'reads messages': 'SELECT * FROM messages_by_month WHERE id = 9999998', 'writes a message': "INSERT INTO messages_by_month VALUES (10000001, 1, NULL, 'user', 'hello', 2, '2026-05-30')", 'reads chats': 'SELECT * FROM chats WHERE id = 3', 'writes a chat': "INSERT INTO chats VALUES (2000001, 1, 1, 'new', now())"}
    def attempt(name, sql, hold='SELECT * FROM messages_by_month WHERE id = 9999999'):
        a = w.connect(); a.execute('BEGIN'); a.execute(hold); b = w.connect(); b.execute("SET lock_timeout = '8s'"); res = []; th = threading.Thread(target=lambda: res.append(err(b, sql))); th.start(); time.sleep(.5); bw = waits(b.info.backend_pid); held = w.rows("SELECT relation::regclass::text, mode, granted FROM pg_locks WHERE pid = %s AND locktype = 'relation' AND relation IN ('chats'::regclass, 'messages_by_month'::regclass) ORDER BY 1, 2", [b.info.backend_pid]); q[name] = {'open transaction': hold, 'it waits': bw, 'its locks while it waits': held}
        for k, x in NEW.items():
            c = w.connect(); c.execute("SET lock_timeout = '1s'"); c.execute('BEGIN'); z = err(c, x); q[name]['a third session ' + k] = 'ok' if 'ok' in z else z['code'] + ' ' + z['error']; c.close()
        a.execute('ROLLBACK'); th.join(); q[name]['then'] = res[0]; [x.close() for x in (a, b)]
    attempt('DROP', 'DROP TABLE messages_2025_03')
    def refill():      # a DROP went through after the reader had finished: the month comes back from the course's Parquet file
        import duckdb; f = F + '/m.csv'; duckdb.sql(f"COPY (SELECT id, chat_id, reply_to, sender, body, tokens, sent_at FROM '{TEMPLATES}/parquet/messages.parquet' WHERE sent_at < '2025-04-01') TO '{f}' (HEADER false)"); w.run("CREATE TABLE IF NOT EXISTS messages_2025_03 PARTITION OF messages_by_month FOR VALUES FROM ('2025-03-01') TO ('2025-04-01')")
        with w.conn.cursor().copy('COPY messages_by_month FROM STDIN (FORMAT csv)') as cp, open(f, 'rb') as fh:
            while b := fh.read(1 << 20): cp.write(b)
        os.remove(f); assert w.one('SELECT count(*) FROM messages_2025_03') == 777563
    refill()
    # the same with a lock_timeout shorter than the reader: what state is the partition in?
    a = w.connect(); a.execute('BEGIN'); a.execute('SELECT * FROM messages_by_month WHERE id = 9999999'); b = w.connect(); b.execute("SET lock_timeout = '1s'"); D = 'ALTER TABLE messages_by_month DETACH PARTITION messages_2025_03 '
    pend = lambda: w.rows("SELECT inhdetachpending FROM pg_inherits WHERE inhrelid = 'messages_2025_03'::regclass"); u = o['detach given up'] = {'timeout': err(b, D + 'CONCURRENTLY'), 'pending': pend(), 'parent counts it': w.one("SELECT count(*) FROM messages_by_month WHERE sent_at < '2025-04-01'"), 'again': err(b, D + 'CONCURRENTLY')}; a.execute('COMMIT'); u['finalize'] = err(b, D + 'FINALIZE'); u['then'] = pend(); a.close(); b.close()
    w.run("ALTER TABLE messages_by_month ATTACH PARTITION messages_2025_03 FOR VALUES FROM ('2025-03-01') TO ('2025-04-01')")
    attempt('DETACH CONCURRENTLY', 'ALTER TABLE messages_by_month DETACH PARTITION messages_2025_03 CONCURRENTLY')
    o['locks of DROP after DETACH'] = locks(); trig = lambda: w.one("SELECT count(*) FROM pg_trigger WHERE tgrelid = 'chats'::regclass AND tgconstrrelid = 'messages_2025_03'::regclass"); o['triggers on chats for the old month'] = trig()
    attempt('DROP after DETACH, someone has read chats', 'DROP TABLE messages_2025_03', 'SELECT * FROM chats WHERE id = 2'); refill()
    attempt('DETACH CONCURRENTLY, someone has written a chat', 'ALTER TABLE messages_by_month DETACH PARTITION messages_2025_03 CONCURRENTLY', "INSERT INTO chats VALUES (2000002, 1, 1, 'open', now())")
    w.run("ALTER TABLE messages_by_month ATTACH PARTITION messages_2025_03 FOR VALUES FROM ('2025-03-01') TO ('2025-04-01')"); w.run('CHECKPOINT'); a, l = allp(), LSN(w)
    script = lambda: tool('psql', '-X', '-h', '127.0.0.1', '-p', w.port, '-U', 'postgres', '-d', 'chat', '-f', H + '/drop_month.sql', ok=False, cwd=F)
    # the script while a transaction stays open, then again after FINALIZE
    c = w.connect(); c.execute('BEGIN'); c.execute('SELECT * FROM messages_by_month WHERE id = 9999999'); x = script(); o['script, given up'] = {'exit code': x.returncode, 'says': x.stderr.strip().split('\n')[-1].split('ERROR:')[-1].strip(), 'month still there': w.one('SELECT count(*) FROM messages_2025_03')}; c.execute('ROLLBACK'); c.close()
    w.run('ALTER TABLE messages_by_month DETACH PARTITION messages_2025_03 FINALIZE'); w.run("ALTER TABLE messages_by_month ATTACH PARTITION messages_2025_03 FOR VALUES FROM ('2025-03-01') TO ('2025-04-01')"); w.run('CHECKPOINT'); a, l = allp(), LSN(w)
    x = script(); o['script'] = {'exit code': x.returncode, 'says': x.stdout.split('\n'), 'lines in the file': sum(1 for _ in open(F + '/messages_2025_03.csv')), 'month still there': w.one("SELECT to_regclass('messages_2025_03')")}; os.remove(F + '/messages_2025_03.csv'); cost['DROP'] = {'log bytes': LSN(w) - l}; cost['by month, bytes before and after'] = [a, allp()]
    # CONCURRENTLY refuses
    c = w.connect(); c.execute('BEGIN'); D4 = 'ALTER TABLE messages_by_month DETACH PARTITION messages_2025_04 CONCURRENTLY'; o['refuses'] = {'in a transaction': err(c, D4)}; c.execute('ROLLBACK'); w.run('CREATE TABLE messages_rest PARTITION OF messages_by_month DEFAULT'); o['refuses']['with a DEFAULT partition'] = err(c, D4); c.close()
    # the old table becomes one partition as it is
    at = o['ATTACH'] = {}; w.run("CREATE TABLE whole (LIKE messages) PARTITION BY RANGE (sent_at)"); file = lambda: w.one("SELECT pg_relation_filenode('messages')"); reads = lambda: w.one("SELECT pg_stat_get_blocks_fetched('messages'::regclass)"); A = "ALTER TABLE whole ATTACH PARTITION messages FOR VALUES FROM (MINVALUE) TO ('2026-06-01')"
    for name in ('without a CHECK', 'with a CHECK'):
        if name == 'with a CHECK': w.run("ALTER TABLE messages ADD CONSTRAINT old CHECK (sent_at < '2026-06-01') NOT VALID"); w.run('ALTER TABLE messages VALIDATE CONSTRAINT old')
        time.sleep(1.2); f0, r0, l = file(), reads(), LSN(w); w.run(A); time.sleep(1.2); at[name] = {'same file': file() == f0, 'pages read': reads() - r0, 'log bytes': LSN(w) - l}; w.run('ALTER TABLE whole DETACH PARTITION messages')
    end()


def night():
    """The nightly job, message by message: rates of single INSERTs and single DELETEs, and how long a new message waits beside 32 connections that delete. The same beside one large DELETE."""
    o = OUT['night'] = {}; w = fresh('big', PORTS[0], 'pg_big'); w.run('ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey'); w.run('CREATE INDEX messages_chat_id ON messages (chat_id); CREATE SEQUENCE ids START 20000001')
    T = {'insert': "\\set c random(1, 1000000)\nINSERT INTO messages SELECT nextval('ids'), :c, NULL, 'user', repeat('abcdefghi ', 90), 200, now();\n", 'delete': '\\set i random(1000000, 10000000)\nDELETE FROM messages WHERE id = :i;\n'}
    for k, x in T.items(): open(f'{F}/{k}.sql', 'w').write(x)
    cmd = lambda k, secs: ['-h', '127.0.0.1', '-p', w.port, '-U', 'postgres', '-n', '-M', 'prepared', '-c', 32, '-j', 32, '-T', secs, '-f', f'{F}/{k}.sql', 'chat']; tps = lambda r: round(float(re.search(r'tps = ([\d.]+)', r.stdout)[1]))
    for k in T: w.run('CHECKPOINT'); o[f'single {k}s per second, 32 connections, three times'] = [tps(tool('pgbench', *cmd(k, 5))) for _ in range(3)]
    NEWM = "INSERT INTO messages VALUES (nextval('ids'), %s, NULL, 'user', %s, 200, now())"; body = 'abcdefghi ' * 90; rnd = random.Random(2); c = w.connect()
    def writer(stop):
        t = []
        while not stop(): z = time.perf_counter(); c.execute(NEWM, [rnd.randrange(1, 1000000), body]); t.append((time.perf_counter() - z) * 1000); time.sleep(.002)
        t.sort(); return {'messages': len(t), 'median ms': round(t[len(t) // 2], 2), '99 of 100 within ms': round(t[len(t) * 99 // 100], 2)}
    def beside(f):
        done = []; th = threading.Thread(target=lambda: (f(), done.append(1))); th.start(); time.sleep(.3); r = writer(lambda: done); th.join(); return r
    def big(m): z = w.connect(); z.execute(f"DELETE FROM messages WHERE sent_at < '2025-{m:02d}-01'"); z.close()
    o['one new message at a time, three times'] = [{'alone': (lambda e: writer(lambda: time.time() > e))(time.time() + 4), 'beside 32 connections that delete one by one': beside(lambda: tool('pgbench', *cmd('delete', 4))), 'beside one large DELETE': beside(lambda: big(m))} for m in (6, 8, 10)]
    c.close(); [os.remove(f'{F}/{k}.sql') for k in T]; end()


def way():
    """The existing table gets partitions while four connections write (two save messages, two start a chat and save its message in one transaction): a planned switch to a standby, then to_months.sql on it, then the old partition goes."""
    o = OUT['way'] = {}; w = fresh('old', PORTS[0], 'pg_small'); w.run('CREATE INDEX messages_chat_id ON messages (chat_id)'); r = standby(w, 'larger', PORTS[1]); S = {'server': w, 'day': '2026-05-31', 'stop': False}; top = w.one('SELECT max(id) FROM messages'); logs = [[] for _ in range(4)]
    def writer(k):
        i, c, on = top + 1 + k, None, None; L = logs[k]; b = f'writer {k}'
        while not S['stop']:
            z = time.perf_counter(); day = S['day']; refused = []
            while True:      # the same message again and again, until a server has answered "done" (or says that it has it already)
                try:
                    if c is None or on is not S['server']: c and c.close(); on = S['server']; c = on.connect()
                    chat = 5000000 + i if k > 1 else 1 + i % 5000
                    with c.transaction():
                        if k > 1: c.execute("INSERT INTO chats VALUES (%s, 1, 1, 'writer', %s)", [chat, day])
                        c.execute("INSERT INTO messages VALUES (%s, %s, NULL, 'user', %s, 2, %s)", [i, chat, b, day])
                    break
                except psycopg.errors.UniqueViolation: break
                except psycopg.OperationalError as e:
                    refused.append(e.sqlstate or 'no connection')
                    if c is not None and c.closed or e.sqlstate is None or e.sqlstate[:2] in ('57', '08'): c = None
                    time.sleep(.01)
                except psycopg.Error as e: refused.append(e.sqlstate + ' ' + (e.diag.message_primary or '')); time.sleep(.01)
            L.append((i, time.perf_counter() - z, refused, day)); i += 4; time.sleep(.001)
        c and c.close()
    T = [threading.Thread(target=writer, args=[k]) for k in range(4)]; [t.start() for t in T]; mark = lambda: [len(x) for x in logs]
    def since(a, note=None): x = [e for L, m in zip(logs, a) for e in L[m:]]; R = [q for e in x for q in e[2]]; return {'messages': len(x), 'refused tries': len(R), 'the refusals': sorted(set(R)), 'longest wait, ms': round(max(e[1] for e in x) * 1000)}
    script = lambda s: tool('psql', '-X', '-e', '-h', '127.0.0.1', '-p', S['server'].port, '-U', 'postgres', '-d', 'chat', '-f', s, ok=False, cwd=F)
    try:
        time.sleep(1); o['program'] = 'two connections save messages, two start a chat and save its message in one transaction'; o['before'] = since([0] * 4); a = mark(); t = time.time()
        w.stop(); o['the standby is still a standby'] = r.one('SELECT pg_is_in_recovery()'); r.run('SELECT pg_promote()'); until(r, 'SELECT pg_is_in_recovery()', False); S['server'] = r; o['switch, s'] = round(time.time() - t, 2); time.sleep(1); o['during the switch'] = since(a)
        r.run('CHECKPOINT'); own = lambda: r.one("SELECT pg_relation_filenode(to_regclass('messages_old'))")
        # an index CONCURRENTLY with a lock_timeout beside an open transaction that has written
        h = r.connect(); h.execute('BEGIN'); h.execute("UPDATE messages SET tokens = 1 WHERE id = 5"); b = r.connect(); b.execute("SET lock_timeout = '2s'"); o['index with the limit, beside an open transaction'] = err(b, 'CREATE UNIQUE INDEX CONCURRENTLY messages_id_time ON messages (id, sent_at)'); o['valid'] = r.one("SELECT indisvalid FROM pg_index WHERE indexrelid = 'messages_id_time'::regclass"); h.execute('ROLLBACK'); b.execute('SET lock_timeout = 0'); b.execute('DROP INDEX CONCURRENTLY messages_id_time')
        # the exchange beside an open transaction that has read: it gives up as a whole
        full = open(H + '/to_months.sql').read(); i = full.index('BEGIN;'); f1, f2 = F + '/one.sql', F + '/two.sql'; open(f1, 'w').write(full[:i]); open(f2, 'w').write("\\set ON_ERROR_STOP on\nSET lock_timeout = '2s';\n" + full[i:]); node = r.one("SELECT pg_relation_filenode('messages')")
        a = mark(); x = script(f1); o['index and CHECK'] = {'exit code': x.returncode, 'says': [q for q in x.stdout.split('\n') if q.isupper()], 'errors': x.stderr, **since(a)}
        h.execute('BEGIN'); h.execute('SELECT * FROM messages WHERE id = 5'); a = mark(); x = script(f2); time.sleep(.3); o['exchange beside a reader'] = {'exit code': x.returncode, 'says': x.stderr.strip().split('ERROR:')[-1].strip(), 'messages is still one table': r.one("SELECT relkind::text FROM pg_class WHERE oid = 'messages'::regclass") == 'r', **since(a)}; h.execute('ROLLBACK'); h.close(); b.close()
        a = mark(); r0 = r.one("SELECT pg_stat_get_blocks_fetched('messages'::regclass)"); t = time.time(); x = script(f2); o['exchange'] = {'secs with psql': round(time.time() - t, 3), 'exit code': x.returncode, 'errors': x.stderr, 'says': x.stdout.split('\n')}; time.sleep(.5); o['exchange'].update(since(a)); o['exchange']['same file'] = own() == node
        a = mark(); S['day'] = '2026-06-01'; time.sleep(1); o['in June'] = since(a)
        S['stop'] = True; [t.join() for t in T]; E = [e for L in logs for e in L]; have = {q[0] for q in r.rows("SELECT id FROM messages WHERE body LIKE 'writer%'")}; o['all'] = {'messages': len(E), 'missing': len({e[0] for e in E} - have), 'rows': r.one("SELECT count(*) FROM messages WHERE body LIKE 'writer%'"), 'new chats': r.one("SELECT count(*) FROM chats WHERE id > 5000000"), 'sent with a new chat': sum(len(L) for L in logs[2:]), 'refused tries': sum(len(e[2]) for e in E)}
        o['deadlocks'] = r.one("SELECT deadlocks FROM pg_stat_database WHERE datname = 'chat'")
        o['where'] = {q: r.one(f'SELECT count(*) FROM {q}') for q in ('messages', 'messages_old', 'messages_2026_06')}
        r.run('ALTER TABLE messages DETACH PARTITION messages_old CONCURRENTLY'); r.run('DROP TABLE messages_old'); o['the old partition has gone'] = r.one('SELECT count(*) FROM messages')
    finally: S['stop'] = True; [t.join() for t in T]
    end()


def back():
    """Four dated messages through the three steps, the date in the CHECK, the lock of ADD CHECK, the same id twice, and every way back that the text names."""
    o = OUT['back'] = {}; w = fresh('old', PORTS[0], 'pg_small'); w.run('CREATE INDEX messages_chat_id ON messages (chat_id)'); r = standby(w, 'larger', PORTS[1]); full = open(H + '/to_months.sql').read(); i = full.index('BEGIN;'); psql = lambda s, t: tool('psql', '-X', '-h', '127.0.0.1', '-p', s.port, '-U', 'postgres', '-d', 'chat', '-v', 'ON_ERROR_STOP=1', '-c' if not t.endswith('.sql') else '-f', t, ok=False, cwd=F)
    f1, f2 = F + '/one.sql', F + '/two.sql'; open(f1, 'w').write(full[:i]); open(f2, 'w').write("\\set ON_ERROR_STOP on\nSET lock_timeout = '2s';\n" + full[i:])
    four = {900001: '2026-01-03', 900002: '2026-05-20', 900003: '2026-05-30', 900004: '2026-06-02'}
    def save(s, k, day=None): return err(s.conn, "INSERT INTO messages VALUES (%s, 1, NULL, 'user', 'dated', 2, %s)", [k, day or four[k]])
    where = lambda s: {four[a]: b for a, b in s.rows("SELECT id, tableoid::regclass::text FROM messages WHERE body = 'dated' ORDER BY id")}
    def switch(a, b): t = time.time(); a.stop(); b.run('SELECT pg_promote()'); until(b, 'SELECT pg_is_in_recovery()', False); return round(time.time() - t, 2)
    save(w, 900001); same(w, r); switch(w, r); save(r, 900002); o['after step 1'] = where(r)
    # the way back after step 1: the old server follows the new one, then the same switch the other way round
    open(w.data + '/standby.signal', 'w').close(); open(w.data + '/postgresql.auto.conf', 'a').write(f"\nprimary_conninfo = 'host=127.0.0.1 port={r.port} user=postgres'\n"); w.start(); same(r, w); o['the old server as a standby has'] = where(w); switch(r, w); o['back after step 1'] = {'primary again': w.one('SELECT NOT pg_is_in_recovery()'), 'has': where(w), 'accepts': save(w, 900009, '2026-05-21')}; w.run('DELETE FROM messages WHERE id = 900009'); r.remove(); ALL.remove(r)
    # the lock of ADD CHECK beside an open transaction, and VALIDATE beside it
    h = w.connect(); h.execute('BEGIN'); h.execute('SELECT 1 FROM messages WHERE id = 5'); b = w.connect(); b.execute("SET lock_timeout = '2s'"); got = []; ADD = "ALTER TABLE messages ADD CONSTRAINT until_june CHECK (sent_at < '2026-06-01') NOT VALID"
    th = threading.Thread(target=lambda: got.append(err(b, ADD))); th.start(); time.sleep(.3); c = w.connect(); t = time.time(); c.execute("SELECT 1 FROM messages WHERE id = 6"); o['ADD CHECK beside an open transaction'] = {'a reader waits, s': round(time.time() - t, 1)}; th.join(); o['ADD CHECK beside an open transaction']['then'] = got[0]; h.execute('ROLLBACK'); o['ADD CHECK alone'] = err(b, ADD)
    h.execute('BEGIN'); h.execute("UPDATE messages SET tokens = 2 WHERE id = 5"); o['VALIDATE beside a transaction that has written'] = err(b, 'ALTER TABLE messages VALIDATE CONSTRAINT until_june'); h.execute('ROLLBACK')
    # the date comes near: a row of June is refused; a later CHECK first, then the old one goes
    o['a row of June before the exchange'] = save(w, 900004); o['a later date'] = [err(b, "ALTER TABLE messages ADD CONSTRAINT until_july CHECK (sent_at < '2026-07-01') NOT VALID"), err(b, 'ALTER TABLE messages VALIDATE CONSTRAINT until_july'), err(b, 'ALTER TABLE messages DROP CONSTRAINT until_june')]; o['the row of June then'] = save(w, 900004); w.run('DELETE FROM messages WHERE id = 900004')
    # before COMMIT: undone, and the preparations taken back
    b.execute('ALTER TABLE messages DROP CONSTRAINT until_july'); x = psql(w, f1); n0 = w.one('SELECT count(*) FROM messages'); d0 = w.rows("SELECT conname::text, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'messages'::regclass ORDER BY 1"); open(F + '/undo.sql', 'w').write(open(f2).read().replace('COMMIT;', 'ROLLBACK;')); y = psql(w, F + '/undo.sql'); o['ROLLBACK'] = {'exit codes': [x.returncode, y.returncode], 'as before': d0 == w.rows("SELECT conname::text, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'messages'::regclass ORDER BY 1") and n0 == w.one('SELECT count(*) FROM messages') and w.one("SELECT to_regclass('messages_old') IS NULL")}
    def exchange(): z = psql(w, f2); assert z.returncode == 0, z.stderr; save(w, 900003); save(w, 900004)
    exchange(); o['after step 2, on 3 June'] = where(w)
    o['the same id and time again'] = save(w, 900004); o['the same id, another time'] = save(w, 900004, '2026-06-03'); w.run("DELETE FROM messages WHERE id = 900004 AND sent_at = '2026-06-03'")
    # after COMMIT: the rows of June go back into the old table, which gets its name again
    n1 = w.one('SELECT count(*) FROM messages'); UNDO = "SET lock_timeout = '2s'; BEGIN; LOCK TABLE chats IN SHARE ROW EXCLUSIVE MODE; LOCK TABLE messages IN ACCESS EXCLUSIVE MODE; ALTER TABLE messages DETACH PARTITION messages_old; ALTER TABLE messages_old DROP CONSTRAINT until_june; INSERT INTO messages_old SELECT * FROM messages; DROP TABLE messages; ALTER TABLE messages_old RENAME TO messages; COMMIT"
    t = time.time(); z = psql(w, UNDO); o['back after COMMIT'] = {'exit code': z.returncode, 'errors': z.stderr, 'secs with psql': round(time.time() - t, 2), 'one table again': w.one("SELECT relkind = 'r' FROM pg_class WHERE oid = 'messages'::regclass"), 'no row lost': n1 == w.one('SELECT count(*) FROM messages'), 'has': where(w)}
    # forward again, then step 3 with a file, and the way back from the file
    w.run("DELETE FROM messages WHERE id IN (900003, 900004)"); w.run('ALTER TABLE messages DROP CONSTRAINT messages_id_time'); w.run('ALTER TABLE messages ADD PRIMARY KEY (id)'); w.run('ALTER TABLE messages ADD CONSTRAINT messages_reply_to_fkey FOREIGN KEY (reply_to) REFERENCES messages (id)'); z = psql(w, f1); assert z.returncode == 0, z.stderr; exchange()
    n2, n3 = w.one('SELECT count(*) FROM messages_old'), w.one('SELECT count(*) FROM messages'); w.run('ALTER TABLE messages DETACH PARTITION messages_old CONCURRENTLY'); z = psql(w, "\\copy messages_old TO 'messages_old.csv' (FORMAT csv)"); w.run('DROP TABLE messages_old'); o['after step 3'] = where(w)
    w.run("CREATE TABLE messages_old PARTITION OF messages FOR VALUES FROM (MINVALUE) TO ('2026-06-01')"); z = psql(w, "\\copy messages_old FROM 'messages_old.csv' (FORMAT csv)"); o['back from the file'] = {'says': z.stdout.strip(), 'all rows': [n2, n3] == [w.one('SELECT count(*) FROM messages_old'), w.one('SELECT count(*) FROM messages')], 'has': where(w)}
    [x.close() for x in (h, b, c)]; end()


def waybig():
    """to_months.sql on the 10 million messages: how long each command takes."""
    w = fresh('big', PORTS[0], 'pg_big'); w.run("CREATE INDEX messages_chat_id ON messages (chat_id)"); w.run('VACUUM (ANALYZE) messages'); q = '\n'.join(l.split('--')[0] for l in open(H + '/to_months.sql').read().split('\n') if l[:4] != '\\set'); c = w.connect(); o = OUT['waybig'] = {'commands, ms': []};
    for x in [y.strip() for y in q.split(';') if y.strip()]:
        if x == 'BEGIN': t0 = time.time()
        t = time.time(); c.execute(x); o['commands, ms'].append([' '.join(x.split())[:60], round((time.time() - t) * 1000, 1)])
        if x == 'COMMIT': o['transaction, ms'] = round((time.time() - t0) * 1000, 1); c.close()
    o['new key, bytes per row'] = round(w.size('messages_id_time')['bytes'] / 1e7, 1); o['table pages'] = w.size('messages_old')['pages']; end()


def pages15():
    """Where the 49 pages of one chat lie in the 15 partitions."""
    w = fresh('big', PORTS[0], 'pg_big'); w.run("SET maintenance_work_mem = '1GB'"); w.run(open(H + '/by_month.sql').read())
    for t in MONTHS:
        if t not in ((2026, 1), (2026, 2)): w.run(f"CREATE TABLE messages_{t[0]}_{t[1]:02d} PARTITION OF messages_by_month FOR VALUES FROM ('{d1(t)}') TO ('{d1(nxt(*t))}')")
    w.run('INSERT INTO messages_by_month SELECT * FROM messages'); w.run('VACUUM (ANALYZE) messages_by_month'); OUT['pages15'] = {'pages': w.count('SELECT * FROM messages_by_month WHERE chat_id = 500025')['pages'], 'plan': w.explain('SELECT * FROM messages_by_month WHERE chat_id = 500025').split('\n')}; end()


def newserver():
    """The change to partitions on a new server: logical replication copies only the newest months into a table by month, and goes on with new rows."""
    o = OUT['newserver'] = {}; w = fresh('old', PORTS[0], 'pg_small'); w.stop(); w.start({'wal_level': 'logical'}); n = fresh('new', PORTS[1], 'blank'); W = "sent_at >= '2025-10-01'"
    n.run("CREATE TABLE messages (id INTEGER NOT NULL, chat_id INTEGER NOT NULL, reply_to INTEGER, sender TEXT NOT NULL, body TEXT NOT NULL, tokens INTEGER, sent_at TIMESTAMPTZ NOT NULL, PRIMARY KEY (id, sent_at)) PARTITION BY RANGE (sent_at)")
    for t in MONTHS[7:] + [(2026, 12)]: n.run(f"CREATE TABLE messages_{t[0]}_{t[1]:02d} PARTITION OF messages FOR VALUES FROM ('{d1(t)}') TO ('{d1(nxt(*t))}')")
    w.run(f'CREATE PUBLICATION trial FOR TABLE messages WHERE ({W})'); o['old key: UPDATE on the old server'] = err(w.connect(), 'UPDATE messages SET tokens = 1 WHERE id = 5'); w.run('DROP PUBLICATION trial'); w.run('CREATE UNIQUE INDEX messages_id_time ON messages (id, sent_at)'); w.run('ALTER TABLE messages REPLICA IDENTITY USING INDEX messages_id_time'); w.run(f'CREATE PUBLICATION recent FOR TABLE messages WHERE ({W})'); n.run(f"CREATE SUBSCRIPTION recent CONNECTION '{w.dsn()}' PUBLICATION recent")
    until(n, "SELECT srsubstate::text FROM pg_subscription_rel", 'r', 60); o['old server, new server'] = [w.one('SELECT count(*) FROM messages'), n.one('SELECT count(*) FROM messages')]; o['wanted'] = w.one(f'SELECT count(*) FROM messages WHERE {W}')
    k = w.one(f'SELECT max(id) FROM messages'); w.run(f"INSERT INTO messages VALUES ({k + 1}, 1, NULL, 'user', 'new', 1, '2026-05-30')"); w.run(f'UPDATE messages SET tokens = 7 WHERE id = {k}'); until(n, f'SELECT count(*) FROM messages WHERE id = {k + 1}', 1); until(n, f'SELECT tokens FROM messages WHERE id = {k}', 7); o['a new row and a change arrive'] = True
    n.run('DROP SUBSCRIPTION recent'); end()


def keys():
    import duckdb
    o = OUT['keys'] = {}; c = duckdb.connect(); P = TEMPLATES + '/parquet'; c.sql(f"CREATE VIEW m AS SELECT m.id, m.chat_id, m.sent_at, c.user_id FROM '{P}/messages.parquet' m JOIN '{P}/chats.parquet' c ON c.id = m.chat_id")
    K = {'user': 'user_id % 4', 'chat': 'chat_id % 4', 'month': "(year(sent_at) * 12 + month(sent_at)) % 4"}; WEEK = "sent_at >= '2026-02-22' AND sent_at < '2026-03-01'"; o['week'] = c.sql(f'SELECT count(*) FROM m WHERE {WEEK}').fetchall()[0][0]
    for k, e in K.items(): o[k] = {'stored': [r[0] for r in c.sql(f'SELECT count(*) FROM m GROUP BY {e} ORDER BY {e}').fetchall()], 'last week': [r[1] for r in c.sql(f'SELECT s, count(*) FILTER (WHERE {WEEK}) FROM (SELECT {e} s, sent_at FROM m) GROUP BY s ORDER BY s').fetchall()]}
    o['servers per chat list, by chat'] = c.sql(f"SELECT avg(n), count(*) FILTER (WHERE n = 4), count(*) FROM (SELECT count(DISTINCT id % 4) n FROM '{P}/chats.parquet' GROUP BY user_id)").fetchall()[0]
    o['largest user'] = c.sql('SELECT user_id, count(*) FROM m GROUP BY 1 ORDER BY 2 DESC LIMIT 1').fetchall()[0]; o['user to chat, moved'] = c.sql('SELECT count(*) FROM m WHERE user_id % 4 <> chat_id % 4').fetchall()[0][0]
    o['4 to 5, moved'] = c.sql('SELECT count(*) FROM m WHERE user_id % 4 <> user_id % 5').fetchall()[0][0]; mv = moved(); g = dict(c.sql('SELECT user_id % 48, count(*) FROM m GROUP BY 1').fetchall()); o['groups moved'] = mv; o['48 groups, moved'] = sum(g[x] for x in mv); new = {x: 4 if x in mv else x % 4 for x in g}; o['48 groups, after'] = [sum(v for x, v in g.items() if new[x] == s) for s in range(5)]; o['groups after'] = [list(new.values()).count(s) for s in range(5)]
    o['total'] = c.sql('SELECT count(*) FROM m').fetchall()[0][0]


def moved():
    """Which of the 48 groups go to server 4: always the last group of the server that has most (the lowest number first)."""
    has = {s: [g for g in range(48) if g % 4 == s] for s in range(4)}; out = []
    while len(out) + 1 <= min(map(len, has.values())) and max(map(len, has.values())) > len(out): s = max(has, key=lambda k: (len(has[k]), -k)); out.append(has[s].pop())
    return sorted(out)


DDL = SMALL.split('INSERT INTO users')[0].replace('  sent_at    TIMESTAMPTZ NOT NULL\n', '  sent_at    TIMESTAMPTZ NOT NULL,\n  user_id    INTEGER NOT NULL REFERENCES users(id)\n').replace('email      TEXT NOT NULL', 'email      TEXT NOT NULL UNIQUE') + 'CREATE INDEX ON chats (user_id); CREATE INDEX ON messages (chat_id);'
PARTS = {'users': 'SELECT * FROM users WHERE id {}', 'models': 'SELECT * FROM models', 'chats': 'SELECT * FROM chats WHERE user_id {}', 'messages': 'SELECT m.*, c.user_id FROM messages m JOIN chats c ON c.id = m.chat_id WHERE c.user_id {} ORDER BY m.id', 'credits': 'SELECT * FROM credits WHERE user_id {}'}
def carry(a, b, table, sql):
    with a.cursor().copy(f'COPY ({sql}) TO STDOUT') as x, b.cursor().copy(f'COPY {table} FROM STDIN') as y:
        for d in x: y.write(d)
def shards():
    o = OUT['shards'] = {}; src = fresh('src', PORTS[0], 'pg_small'); W = [fresh(f'shard{k}', PORTS[k + 1], 'blank') for k in range(4)]; a = src.connect()
    for k, w in enumerate(W):
        w.run(DDL); [carry(a, w.conn, t, s.format(f'% 4 = {k}')) for t, s in PARTS.items()]; w.run('VACUUM (ANALYZE)')
    cnt = lambda t: [w.one(f'SELECT count(*) FROM {t}') for w in W]; o['stored'] = {t: cnt(t) for t in PARTS}; g = {}; exec(real('shards.py'), g)
    asked = []
    class Seen:
        def __init__(s, c, k): s.c = c; s.k = k
        def execute(s, q, a=None): asked.append(s.k); return s.c.execute(q, a)
    raw = g['servers'][:]; g['servers'][:] = [Seen(c, k) for k, c in enumerate(raw)]
    def ask(f): asked.clear(); r = f(); return r, sorted(asked)
    one = lambda q, a=None: src.rows(q, a); q = o['questions'] = {}; LIST = 'SELECT id, title FROM chats WHERE user_id = %s ORDER BY started_at DESC LIMIT 20'
    r, s = ask(lambda: g['chat_list'](7)); assert r == one(LIST, [7]); q['chat list of user 7'] = {'rows': len(r), 'servers': s}; o['chat list 7'] = r[:3]
    ch = one('SELECT c.id, count(*) FROM chats c JOIN messages m ON m.chat_id = c.id WHERE c.user_id = 7 GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 1')[0]; M = 'SELECT id, body FROM messages WHERE chat_id = %s ORDER BY sent_at, id'
    r, s = ask(lambda: g['one'](7, M, [ch[0]])); assert len(r) == ch[1]; q['one chat, with its user'] = {'chat': ch[0], 'rows': len(r), 'servers': s}; r, s = ask(lambda: g['every'](M, [ch[0]])); assert len(r) == ch[1]; q['one chat, without its user'] = {'rows': len(r), 'servers': s, 'rows from each': [len(w.rows(M, [ch[0]])) for w in W]}
    r, s = ask(g['tokens_per_day']); assert r == {d: t or 0 for d, t in one('SELECT sent_at::date, SUM(tokens) FROM messages GROUP BY 1')}; q['tokens per day'] = {'days': len(r), 'servers': s, 'rows from each': [len(w.rows('SELECT sent_at::date, SUM(tokens) FROM messages GROUP BY 1')) for w in W]}; q['email'] = {'servers': ask(lambda: g['every']('SELECT id FROM users WHERE email = %s', [one('SELECT email FROM users WHERE id = 7')[0][0]]))[1]}
    b = cnt('messages'); l = [LSN(w) for w in W]; asked.clear(); rnd = random.Random(1); chats = one('SELECT id, user_id FROM chats ORDER BY id'); top = src.one('SELECT max(id) FROM messages')
    for i in range(1000): x, u = chats[rnd.randrange(len(chats))]; g['server_of'](u).execute("INSERT INTO messages VALUES (%s, %s, NULL, 'user', 'And brown rice?', 4, now(), %s)", [top + 1 + i, x, u])
    o['messages added'] = [y - x for x, y in zip(b, cnt('messages'))]; o['log bytes'] = [LSN(w) - x for w, x in zip(W, l)]; [w.run(f'DELETE FROM messages WHERE id > {top}') for w in W]
    new = "INSERT INTO users VALUES (%s, 'Ada', 'ada@example.com', 'free', 'Paris', 'France', '2026-03-04')"; o['same email'] = [err(W[u % 4].connect(), new, [u]) for u in (1001, 1002, 1005)]; [w.run("DELETE FROM users WHERE email = 'ada@example.com'") for w in W]
    import hashlib; num = lambda t: int(hashlib.md5(t.encode()).hexdigest(), 16) % 4; ad = 'ada@example.com'; [w.run('CREATE TABLE emails (email TEXT PRIMARY KEY, user_id INTEGER NOT NULL)') for w in W]; o['claimed email'] = {'server': num(ad), 'answers': [err(W[num(ad)].connect(), 'INSERT INTO emails VALUES (%s, %s)', [ad, u]) for u in (1001, 1002)]}
    # by hand: the small tables on two servers, user_id % 2
    ins = 'INSERT INTO users' + SMALL.split('INSERT INTO users')[1]; full = small_db(src); S = [small_db(w, DDL) for w in W[:2]]
    for k, c in enumerate(S): [carry(full, c, t, s.format(f'% 2 = {k}')) for t, s in PARTS.items()]
    h = o['by hand'] = {'messages': [[r[0] for r in c.execute('SELECT id FROM messages ORDER BY id')] for c in S], 'chats': [[r[0] for r in c.execute('SELECT id FROM chats ORDER BY id')] for c in S], 'per day': [[(str(d), n) for d, n in c.execute('SELECT sent_at::date, count(*) FROM messages GROUP BY 1 ORDER BY 1')] for c in S], 'sum, count, avg': [[float(x) for x in c.execute('SELECT SUM(tokens), COUNT(tokens), AVG(tokens) FROM messages').fetchone()] for c in S], 'credits': [c.execute('SELECT * FROM credits ORDER BY 1').fetchall() for c in S]}
    # Karim gives Lucia 20 credits; Lucia's server dies between the two commits
    bal = lambda: [S[0].execute('SELECT balance FROM credits WHERE user_id = 2').fetchone()[0], S[1].execute('SELECT balance FROM credits WHERE user_id = 3').fetchone()[0], sum(c.execute('SELECT SUM(balance) FROM credits').fetchone()[0] for c in S)]
    t = o['gift'] = {'before': bal()}; t['karim'] = err(S[0], 'UPDATE credits SET balance = balance - 20 WHERE user_id = 2'); W[1].kill_hard(); t['lucia'] = {'class': None}
    try: S[1].execute('UPDATE credits SET balance = balance + 20 WHERE user_id = 3')
    except psycopg.Error as e: t['lucia'] = {'class': type(e).__name__, 'error': str(e).split('\n')[0]}
    W[1].start(); S[1] = psycopg.connect(W[1].dsn('small'), autocommit=True); t['after'] = bal(); S[0].execute('UPDATE credits SET balance = 90 WHERE user_id = 2')
    # the repair: the gift is written down with Karim's change, and delivered until it is noted as done; the note on Lucia's server stops a second one
    S[0].execute('CREATE TABLE gifts (id INTEGER PRIMARY KEY, to_user INTEGER NOT NULL, amount INTEGER NOT NULL, delivered BOOLEAN NOT NULL DEFAULT false)'); S[1].execute('CREATE TABLE gifts_received (id INTEGER PRIMARY KEY)')
    S[0].execute('BEGIN'); S[0].execute('UPDATE credits SET balance = balance - 20 WHERE user_id = 2'); S[0].execute('INSERT INTO gifts VALUES (1, 3, 20)'); S[0].execute('COMMIT'); W[1].kill_hard(); r = t['repaired'] = {'server down': None}
    def deliver(crash=False):
        for i, to, n in S[0].execute('SELECT id, to_user, amount FROM gifts WHERE NOT delivered').fetchall():
            S[1].execute('BEGIN'); new = S[1].execute('INSERT INTO gifts_received VALUES (%s) ON CONFLICT DO NOTHING RETURNING id', [i]).fetchone()
            if new: S[1].execute('UPDATE credits SET balance = balance + %s WHERE user_id = %s', [n, to])
            S[1].execute('COMMIT')
            if crash: return 'stopped before it could note "delivered"'
            S[0].execute('UPDATE gifts SET delivered = true WHERE id = %s', [i])
    try: deliver()
    except psycopg.Error as e: r['server down'] = type(e).__name__
    W[1].start(); S[1] = psycopg.connect(W[1].dsn('small'), autocommit=True); r['on the way'] = bal(); deliver(True); r['delivered, not noted'] = bal(); deliver(); r['delivered again'] = bal(); r['open gifts'] = S[0].execute('SELECT count(*) FROM gifts WHERE NOT delivered').fetchone()[0]; [c.close() for c in S + [full]]
    # a fifth server: 9 of 48 groups move
    lists = {u: one(LIST, [u]) for u in range(1, 1001)}; tokens = src.one('SELECT SUM(tokens) FROM messages'); src.remove(); ALL.remove(src); a.close(); five = fresh('shard4', PORTS[0], 'blank'); five.run(DDL); mv = moved(); before = cnt('messages'); by = ','.join(map(str, mv)); H48 = f'% 48 IN ({by})'
    carry(W[0].conn, five.conn, 'models', PARTS['models'])
    for t in ('users', 'chats', 'messages', 'credits'):
        for w in W: carry(w.conn, five.conn, t, f"SELECT * FROM {t} WHERE {'id' if t == 'users' else 'user_id'} {H48} ORDER BY 1")
    for w in W: [w.run(f"DELETE FROM {t} WHERE {'id' if t == 'users' else 'user_id'} {H48}") for t in ('credits', 'messages', 'chats', 'users')]
    W.append(five); g['servers'] = W; exec(open(H + '/groups.py').read(), g); assert all(g['server_of'](u) is W[u % 4] for u in range(1, 1001))
    for x in mv: g['server_of_group'][x] = 4
    m = o['fifth server'] = {'before': before, 'after': cnt('messages'), 'users after': cnt('users')}; m['moved'] = m['after'][4]; m['lists that differ'] = sum(g['server_of'](u).rows(LIST, [u]) != l for u, l in lists.items()); assert sum(w.one('SELECT SUM(tokens) FROM messages') for w in W) == tokens; [c.close() for c in raw]; end()


if __name__ == '__main__':
    J = H + '/l13.json'; OUT.update(json.load(open(J)) if os.path.exists(J) else {}); names = [x for x in sys.argv[1:]] or ['copies', 'limits', 'months', 'night', 'way', 'back', 'waybig', 'pages15', 'newserver', 'keys', 'shards']
    try:
        for n in names: t = time.time(); globals()[n](); json.dump(OUT, open(J, 'w'), indent=1, default=str); print(n, round(time.time() - t), 's', flush=True)
    finally:
        for w in reversed(ALL):
            try: w.remove()
            except Exception as e: print('stop:', e)
    os.path.isdir(F) and not any(os.path.exists(f'{F}/{d}/data') for d in os.listdir(F)) and shutil.rmtree(F)
