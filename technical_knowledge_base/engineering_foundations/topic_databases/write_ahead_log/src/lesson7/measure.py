"""Every number of lesson 7, on PostgreSQL 18.7. python measure.py [names]  -> l7.json (about 2 minutes for all; one server at a time on port 55407).
Servers are started through the world's dbw.py, in a folder of their own outside the repository, and removed after each run.
The crash is the world's (src/world/crash.py): SIGKILL to the server's main process. It empties the server's own memory; the operating system lives on,
so what it cannot show is a power cut: neither a missing fsync nor a half-written page."""
import glob, json, os, random, re, statistics, struct, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True
from dbw import World, BIN
import crash as W
HOME = '~/kb_data/db/lessons/l7'; PORT = 55407; EXT = ('pageinspect', 'pg_walinspect', 'pg_buffercache')
CHARGES = 'CREATE TABLE charges (message_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, amount INTEGER NOT NULL)'   # lesson 2's table (by_hand.py, CHARGES)
CLEAN = lambda l: re.sub(r'^\S+ \S+ \S+ \[\d+\] ', '', l)


def server(template='empty', bare=False, **more):
    w = World(template, PORT, HOME, more=more); w.more = more
    if not bare: extensions(w)
    return w
def extensions(w):
    for e in EXT: w.run('CREATE EXTENSION IF NOT EXISTS ' + e)
pos = lambda w: w.one('SELECT pg_current_wal_insert_lsn()::text')
def b(lsn): h, l = lsn.split('/'); return (int(h, 16) << 32) + int(l, 16)
def file(w, t): return w.data + '/' + w.one('SELECT pg_relation_filepath(%s)', [t])
def disk_lsn(path, page): raw = open(path, 'rb').read()[page * 8192:][:8]; hi, lo = struct.unpack('<II', raw); return f'{hi:X}/{lo:X}'   # the first 8 bytes of a page, read without the server
def mem_lsn(w, t, page): return w.one('SELECT (page_header(get_raw_page(%s, %s))).lsn::text', [t, page])
def records(w, a, z):
    names = {f"{r[1]}": r[0] for r in w.rows('SELECT relname, pg_relation_filenode(oid) FROM pg_class WHERE pg_relation_filenode(oid) IS NOT NULL')}; out = []
    for s, e, rm, ty, n, fpi, ref in w.rows('SELECT start_lsn::text, end_lsn::text, resource_manager, record_type, record_length, fpi_length, block_ref FROM pg_get_wal_records_info(%s, %s)', [a, z]):
        out.append({'start': s, 'end': e, 'what': rm + ' ' + ty, 'bytes': n, 'image bytes': fpi, 'pages': [(names.get(f, f), fork, int(p)) for f, fork, p in re.findall(r'rel \d+/\d+/(\d+) fork (\w+) blk (\d+)', ref or '')]})
    return out
def restart(w):
    """Starts a killed server and returns what it wrote while it recovered."""
    mark = len(w.log()); w.start(w.more); return [CLEAN(l) for l in w.log()[mark:].split('\n') if re.search('interrupted|not properly|redo|invalid record|checkpoint complete|ready to accept', l)]
def span(lines): t = '\n'.join(lines); s = re.search(r'redo starts at (\S+)', t); e = re.search(r'checkpoint complete.* lsn=(\S+), redo', t); return {'redo starts at': s and s[1], 'log ends at': e and e[1], 'bytes': b(e[1]) - b(s[1]) if s and e else 0}
def flushes(w): w.run('SELECT pg_stat_force_next_flush()'); return int(w.one("SELECT SUM(fsyncs) FROM pg_stat_io WHERE object = 'wal'"))


def puzzle():
    """The world's killed server again, with more questions asked."""
    w = server(bare=True)
    try:
        w.run(W.MAKE); w.run('CHECKPOINT'); path = file(w, 'notes'); a, c = w.connect(), w.connect()
        c.execute('BEGIN'); c.execute("INSERT INTO notes SELECT -i, 'never committed' FROM generate_series(1, 500) i"); f0 = flushes(w); answered = 0
        for i in range(1, 1001): answered += a.execute(f"INSERT INTO notes VALUES ({i}, 'note {i}')").statusmessage == 'INSERT 0 1'
        time.sleep(1.1); a.execute('SELECT pg_stat_force_next_flush()'); a.execute('SELECT 1'); f1 = flushes(w)
        seen = w.one('SELECT COUNT(*) FROM notes'); w.kill_hard(); pages, zeros, rows = W.rows_in_file(path); blank = not any(open(path, 'rb').read())
        end = subprocess.run([f'{BIN}/pg_controldata', '-D', w.data], capture_output=True, text=True).stdout; redo = re.search(r'REDO location:\s+(\S+)', end)[1]
        dump = subprocess.run([f'{BIN}/pg_waldump', '-p', w.data + '/pg_wal', '-s', redo], capture_output=True, text=True).stdout; kinds = {}
        for rm, ty in re.findall(r'(?m)^rmgr: (\w+).*?desc: (\w+)', dump): kinds[f'{rm} {ty}'] = kinds.get(f'{rm} {ty}', 0) + 1
        log = restart(w); extensions(w); got = [r[0] for r in w.rows('SELECT id FROM notes ORDER BY id')]; n = w.one("SELECT pg_relation_size('notes') / 8192")
        inside = w.one("SELECT SUM(n) FROM (SELECT (SELECT COUNT(*) FROM heap_page_items(get_raw_page('notes', p)) WHERE lp_len > 0) AS n FROM generate_series(0, %s - 1) p) q", [n])
        return {'answered': answered, 'flushes': f1 - f0, 'seen before the kill': seen, 'file after the kill': {'pages': pages, 'zeros': zeros, 'every byte is zero': blank, 'rows': rows}, 'records in the log': kinds, 'recovery': span(log), 'server messages': log, 'rows after': len(got), 'first and last': [got[0], got[-1]], 'negative ids': sum(i < 0 for i in got),
                'pages after': int(n), 'row versions in the pages after': int(inside)}
    finally: w.remove()


def not_kept():
    """What a crash empties although nothing was lost: an unlogged table, the counters, pg_stat_statements."""
    w = server(shared_preload_libraries='pg_stat_statements')
    try:
        w.run('CREATE EXTENSION pg_stat_statements'); w.run('CREATE UNLOGGED TABLE scratch AS SELECT i FROM generate_series(1, 100) i'); w.run('CREATE TABLE st (i INTEGER)'); c = w.connect(); c.execute('INSERT INTO st SELECT generate_series(1, 50)'); c.execute('SELECT pg_stat_force_next_flush()'); c.execute('SELECT 1'); w.run('CHECKPOINT')
        ask = lambda: {'rows of an unlogged table': w.one('SELECT COUNT(*) FROM scratch'), 'pg_stat_statements has CREATE UNLOGGED': w.one("SELECT COUNT(*) FROM pg_stat_statements WHERE query LIKE 'CREATE UNLOGGED%'"), 'rows inserted into st, as counted': w.one("SELECT n_tup_ins FROM pg_stat_user_tables WHERE relname = 'st'"), 'rows of messages': w.one('SELECT COUNT(*) FROM messages')}
        before = ask(); w.kill_hard(); restart(w); return {'before': before, 'after': ask()}
    finally: w.remove()


def charge():
    """Lesson 2's charge (message 8, Karim, 32 credits): its records, then one of its three pages written back, then the kill, then the recovery page by page.
    full_page_writes is off here, so that no page image hides the comparison of positions (section 6 of the lesson)."""
    w = server(full_page_writes='off')
    try:
        w.run(CHARGES); a = w.connect(); P = [('charges', 0), ('charges_pkey', 1), ('credits', 0)]
        for m, u, x in ((2, 1, 90), (5, 3, 28)): a.execute(f'BEGIN; INSERT INTO charges VALUES ({m}, {u}, {x}); UPDATE credits SET balance = balance - 0 WHERE user_id = {u}; COMMIT')
        w.rows('SELECT * FROM charges'); w.rows('SELECT * FROM credits'); w.run('CHECKPOINT'); paths = {t: file(w, t) for t, _ in P}; old = {t: disk_lsn(paths[t], p) for t, p in P}
        steps = [pos(w)]; flushed = [w.one('SELECT pg_current_wal_flush_lsn()::text')]
        for s in ('BEGIN', 'INSERT INTO charges VALUES (8, 2, 32)', 'UPDATE credits SET balance = balance - 32 WHERE user_id = 2', 'COMMIT'): a.execute(s); steps.append(pos(w)); flushed.append(w.one('SELECT pg_current_wal_flush_lsn()::text'))
        rec = records(w, steps[0], steps[-1]); mem = {t: mem_lsn(w, t, p) for t, p in P}; before = {t: disk_lsn(paths[t], p) for t, p in P}
        ev = w.rows("SELECT e.* FROM pg_buffercache, LATERAL pg_buffercache_evict(bufferid) e WHERE relfilenode = pg_relation_filenode('credits') AND relforknumber = 0 AND relblocknumber = 0"); late = pos(w)
        w.kill_hard(); dead = {t: disk_lsn(paths[t], p) for t, p in P}; log = restart(w); after = {t: mem_lsn(w, t, p) for t, p in P}; o = b(steps[0]); rel = lambda d: {k: b(v) - o for k, v in d.items()}
        return {'log position when the charge began': steps[0], 'positions after BEGIN, INSERT, UPDATE, COMMIT': [b(s) - o for s in steps[1:]], 'flushed up to, before and after each': [b(s) - o for s in flushed], 'records': [{**r, 'from': b(r['start']) - o, 'to': b(r['end']) - o} for r in rec],
                'page position on disk before': rel(before), 'page position in memory after the commit': rel(mem), 'evicted, flushed': ev[0], 'log grew by the eviction': b(late) - b(steps[-1]), 'page position on disk after the kill': rel(dead), 'page position after recovery': rel(after),
                'balance after': w.one('SELECT balance FROM credits WHERE user_id = 2'), 'charges after': w.rows('SELECT * FROM charges ORDER BY 1'), 'recovery': span(log), 'server messages': log}
    finally: w.remove()


def rule():
    """The write-ahead rule seen at work: a commit that did not wait for the flush, then its page is forced out."""
    w = server()
    try:
        w.run('CHECKPOINT'); out = []
        for _ in range(3):
            a = w.connect(); a.execute('SET synchronous_commit = off'); a.execute('UPDATE credits SET balance = balance WHERE user_id = 2')
            r = a.execute("SELECT pg_current_wal_flush_lsn()::text, pg_current_wal_insert_lsn()::text, (page_header(get_raw_page('credits', 0))).lsn::text").fetchone()
            a.execute("SELECT pg_buffercache_evict(bufferid) FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('credits') AND relforknumber = 0 AND relblocknumber = 0"); f = a.execute('SELECT pg_current_wal_flush_lsn()::text').fetchone()[0]
            out.append({'log on disk up to': b(r[0]) - b(r[2]), "the page's position": 0, 'log on disk after the page was written': b(f) - b(r[2])}); time.sleep(.5)
        return out
    finally: w.remove()


def yourself():
    """The psql session of the aside "Read the log yourself", with psql's own output."""
    w = server()
    try: w.run('DROP EXTENSION pg_walinspect'); w.run('UPDATE credits SET balance = balance WHERE user_id = 2'); w.rows('SELECT * FROM credits'); return w.psql(open(H + '/read_the_log.sql').read())
    finally: w.remove()


def one_flush():
    """One transaction that changes the balances of 1, 100, 1,000 users, each with room for the new row on its page: pages changed, bytes of log, flushes."""
    w = server('pg_small'); out = []
    try:
        w.run('ALTER TABLE credits SET (fillfactor = 30)'); w.run('VACUUM FULL credits'); w.run('ALTER TABLE credits RESET (fillfactor)'); w.rows('SELECT * FROM credits'); a = w.connect(); pid = a.info.backend_pid; fl = lambda: a.execute('SELECT pg_stat_force_next_flush()') and w.one("SELECT SUM(fsyncs) FROM pg_stat_get_backend_io(%s) WHERE object = 'wal'", [pid])
        for n in (1, 100, 1000):
            time.sleep(1.1); f0 = fl(); s = pos(w); a.execute(f'UPDATE credits SET balance = balance + 1 WHERE user_id <= {n}'); z = pos(w); f1 = fl(); r = records(w, s, z); kinds = {}
            for x in r: kinds[x['what']] = kinds.get(x['what'], 0) + 1
            blocks = w.one('SELECT COUNT(DISTINCT (relfilenode, relforknumber, relblocknumber)) FROM pg_get_wal_block_info(%s, %s)', [s, z]); out.append({'rows changed': n, 'pages changed': blocks, 'bytes of those pages': blocks * 8192, 'bytes of log': b(z) - b(s), 'of these images': sum(x['image bytes'] for x in r), 'records': kinds, 'flushes': int(f1 - f0)})
        return out
    finally: w.remove()


def checkpoints():
    """The same 20,000 changes of random messages (200 transactions of 100), with 0, 3 or 19 checkpoints in between; killed when the next one would be due."""
    rnd = random.Random(7); work = [[rnd.randint(1, 100_000) for _ in range(100)] for _ in range(200)]; out = []
    for images, extra in (('on', 0), ('on', 3), ('on', 19), ('on', 'just before the kill'), ('off', 0), ('off', 3), ('off', 19)):
        w = server('pg_small', wal_keep_size='1GB', full_page_writes=images)                       # keeps the old log so that it can be counted; it changes no count
        try:
            total = w.one('SELECT SUM(tokens) FROM messages') + sum(len(set(ids)) for ids in work); nulls = {r[0] for r in w.rows('SELECT id FROM messages WHERE tokens IS NULL')}; total -= sum(len(set(ids) & nulls) for ids in work); every = 200 // (extra + 1) if isinstance(extra, int) else 200; w.run('CHECKPOINT'); s = pos(w); n0 = w.one('SELECT buffers_written FROM pg_stat_checkpointer'); a = w.connect()
            for i, ids in enumerate(work, 1):
                a.execute('UPDATE messages SET tokens = tokens + 1 WHERE id = ANY(%s)', [ids])
                if i % every == 0 and i < 200: w.run('CHECKPOINT')
            if not isinstance(extra, int): w.run('CHECKPOINT')
            z = pos(w); time.sleep(.2); n1 = w.one('SELECT buffers_written FROM pg_stat_checkpointer'); im = w.rows('SELECT COALESCE(SUM(fpi_length), 0)::bigint, COUNT(*) FILTER (WHERE fpi_length > 0) FROM pg_get_wal_records_info(%s, %s)', [s, z])[0]
            w.kill_hard(); log = restart(w); el = re.search(r'elapsed: ([\d.]+) s', '\n'.join(log)); ck = re.search(r'wrote (\d+) buffers', '\n'.join(log))
            out.append({'full_page_writes': images, 'checkpoints in between': extra, 'pages written back by them': n1 - n0, 'bytes of log': b(z) - b(s), 'of these images': int(im[0]), 'records with an image': im[1], 'log to replay after the kill': span(log)['bytes'], 'replay, seconds': el and float(el[1]), 'pages written after the replay': ck and int(ck[1]), 'nothing lost': w.one('SELECT SUM(tokens) FROM messages') == total})
        finally: w.remove()
    return out


def image():
    """One page of credits, nearly full, changed five times after a checkpoint: bytes of each change."""
    w = server('pg_small')
    try:
        u = 60; w.run('UPDATE credits SET balance = balance + 0 WHERE user_id BETWEEN 1 AND 40'); sql = f'UPDATE credits SET balance = balance - 1 WHERE user_id = {u}'; a = w.connect()
        for _ in range(3): a.execute(sql)
        where = w.one(f'SELECT ctid::text FROM credits WHERE user_id = {u}'); w.rows('SELECT COUNT(*) FROM credits'); w.run('CHECKPOINT'); p = [pos(w)]
        for _ in range(5): a.execute(sql); p.append(pos(w))
        w.run('CHECKPOINT'); p2 = pos(w); a.execute(sql); p3 = pos(w); free = w.rows("SELECT lower, upper FROM page_header(get_raw_page('credits', 0))")[0]
        return {'row at': [where, w.one(f'SELECT ctid::text FROM credits WHERE user_id = {u}')], 'pages of credits': w.size('credits')['pages'], 'free bytes in the middle of the page': free[1] - free[0], 'changes': [records(w, x, y) for x, y in zip(p, p[1:])], 'bytes of each': [b(y) - b(x) for x, y in zip(p, p[1:])], 'after the next checkpoint': records(w, p2, p3)}
    finally: w.remove()


def group():
    """Many clients that each change one user's balance: commits and flushes counted by the server, three runs each."""
    open(os.path.expanduser(HOME) + '.sql', 'w').write('\\set u random(1, 1000)\nUPDATE credits SET balance = balance + 1 WHERE user_id = :u;\n'); w = server('pg_small'); out = []
    try:
        w.run('VACUUM credits')
        for clients in (1, 4, 16, 32):
            runs = []
            for _ in range(3):
                f0 = flushes(w); r = subprocess.run([f'{BIN}/pgbench', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres', '-n', '-T', '3', '-c', str(clients), '-j', str(min(clients, 8)), '-f', os.path.expanduser(HOME) + '.sql', 'chat'], capture_output=True, text=True).stdout
                n = int(re.search(r'actually processed: (\d+)', r)[1]); time.sleep(.3); runs.append({'commits': n, 'flushes': flushes(w) - f0, 'commits per second': round(float(re.search(r'tps = ([\d.]+)', r)[1]))})
            out.append({'clients': clients, 'runs': runs, 'commits per flush, median': round(statistics.median(x['commits'] / x['flushes'] for x in runs), 1), 'commits per second, median': statistics.median(x['commits per second'] for x in runs)})
        return out
    finally: w.remove(); os.remove(os.path.expanduser(HOME) + '.sql')


def asynchronous():
    """synchronous_commit = off: 30,000 transactions of two rows each (one in each table), then the kill, five times; 1,000 of them, twice: alone, and followed by one normal commit."""
    out = {'30,000': [], '1,000': [], '1,000, then one normal commit': []}
    for name, n, runs in (('30,000', 30000, 5), ('1,000', 1000, 3), ('1,000, then one normal commit', 1000, 3)):
        for _ in range(runs):
            w = server()
            try:
                w.run('CREATE TABLE usage (n INTEGER, tokens INTEGER)'); w.run('CREATE TABLE totals (n INTEGER, tokens INTEGER)'); w.run('CHECKPOINT'); a = w.connect(); a.execute('SET synchronous_commit = off'); f0 = flushes(w); t = time.time()
                for i in range(1, n + 1): a.execute(f'BEGIN; INSERT INTO usage VALUES ({i}, 5); INSERT INTO totals VALUES ({i}, 5); COMMIT')
                sec = time.time() - t
                if 'then' in name: a.execute('SET synchronous_commit = on'); a.execute('BEGIN; INSERT INTO usage VALUES (0, 5); INSERT INTO totals VALUES (0, 5); COMMIT')
                w.kill_hard(); restart(w); x, y = ([r[0] for r in w.rows(f'SELECT n FROM {q} WHERE n > 0 ORDER BY n')] for q in ('usage', 'totals'))
                out[name].append({'answered': n, 'kept': len(x), 'lost': n - len(x), 'the same in both tables': x == y, 'the first ones': x == list(range(1, len(x) + 1)), 'seconds': round(sec, 2)})
            finally: w.remove()
    return out


def load():
    """100,000 messages put into an empty table with a primary key and an index on chat_id: bytes of table, indexes, log. And one insert after a checkpoint, record by record (Advanced)."""
    w = server('pg_small')
    try:
        w.run('CREATE TABLE copy (LIKE messages); ALTER TABLE copy ADD PRIMARY KEY (id); CREATE INDEX copy_chat ON copy (chat_id)'); w.run('CHECKPOINT'); s = pos(w); w.run('INSERT INTO copy SELECT * FROM messages ORDER BY id'); z = pos(w)
        t, k, c = (w.size(x)['bytes'] for x in ('copy', 'copy_pkey', 'copy_chat')); out = {'rows': 100000, 'table': t, 'indexes': k + c, 'log': b(z) - b(s), 'images': int(w.one('SELECT SUM(fpi_length) FROM pg_get_wal_records_info(%s, %s)', [s, z]))}
        w.run('DROP TABLE copy'); w.run('CREATE INDEX messages_chat ON messages (chat_id)'); w.run('VACUUM messages'); ins = "INSERT INTO messages SELECT 200000 + {0}, 77, NULL, 'user', 'How do I cook rice?', 6, now()"; a = w.connect(); a.execute(ins.format(0)); w.run('VACUUM messages'); w.run('CHECKPOINT')
        p = [pos(w)]
        for i in (1, 2): a.execute(ins.format(i)); p.append(pos(w))
        out['one insert after a checkpoint'] = records(w, p[0], p[1]); out['the next insert'] = records(w, p[1], p[2]); return out
    finally: w.remove()


def scattered():
    """1,000 random messages of the 10 million changed right after a checkpoint, then the same 1,000 again; with images off, on, and compressed (Advanced)."""
    ids = random.Random(7).sample(range(1, 10_000_001), 1000); out = []
    for more in ({'full_page_writes': 'off'}, {}, {'wal_compression': 'pglz'}, {'wal_compression': 'lz4'}, {'wal_compression': 'zstd'}):
        w = server('pg_big', **more)
        try:
            w.run('CHECKPOINT'); p = [pos(w)]
            for _ in range(2): w.rows('UPDATE messages SET tokens = tokens + 1 WHERE id = ANY(%s) RETURNING 1', [ids]); p.append(pos(w))
            out.append({'settings': more, 'first': b(p[1]) - b(p[0]), 'again': b(p[2]) - b(p[1]), 'pages': w.one('SELECT COUNT(DISTINCT (relfilenode, relblocknumber)) FROM pg_get_wal_block_info(%s, %s)', [p[0], p[1]])})
        finally: w.remove()
    return out


def unfinished():
    """Karim's charge without its COMMIT, but with all its pages in the files (a checkpoint while the transaction is open); then the kill. Same settings as charge()."""
    w = server(full_page_writes='off')
    def versions(raw):                                                     # the rows of user 2 in the first page of credits, read from the file without the server
        out = []; low = struct.unpack_from('<H', raw, 12)[0]
        for i in range(24, low, 4):
            x = struct.unpack_from('<I', raw, i)[0]; off, n = x & 0x7fff, x >> 17
            if (x >> 15) & 3 == 1 and n:
                d = off + raw[off + 22]; u, bal = struct.unpack_from('<ii', raw, d); xmin, xmax = struct.unpack_from('<II', raw, off)
                if u == 2: out.append({'balance': bal, 'written by': xmin, 'ended by': xmax})
        return out
    try:
        w.run(CHARGES); a = w.connect()
        for m, u, x in ((2, 1, 90), (5, 3, 28)): a.execute(f'BEGIN; INSERT INTO charges VALUES ({m}, {u}, {x}); UPDATE credits SET balance = balance - 0 WHERE user_id = {u}; COMMIT')
        w.rows('SELECT * FROM charges'); w.rows('SELECT * FROM credits'); w.run('CHECKPOINT'); p = file(w, 'credits'); before = versions(open(p, 'rb').read())
        a.execute('BEGIN'); a.execute('INSERT INTO charges VALUES (8, 2, 32)'); a.execute('UPDATE credits SET balance = balance - 32 WHERE user_id = 2'); inside = a.execute('SELECT balance FROM credits WHERE user_id = 2').fetchone()[0]; mine = int(a.execute('SELECT pg_current_xact_id()::text').fetchone()[0])
        w.run('CHECKPOINT'); w.kill_hard(); dead = versions(open(p, 'rb').read()); log = restart(w)
        return {'balance seen by the open transaction': inside, 'its number': mine, "Karim's rows in the file before": before, "Karim's rows in the file after the kill": dead, 'SELECT after the restart': w.rows('SELECT balance FROM credits WHERE user_id = 2'), 'charges after the restart': w.rows('SELECT * FROM charges ORDER BY 1'), 'rows in the page of charges': w.one("SELECT COUNT(*) FROM heap_page_items(get_raw_page('charges', 0)) WHERE lp_len > 0"), "Karim's rows in the file after the restart": versions(open(p, 'rb').read()), 'server messages': log}
    finally: w.remove()


def pile():
    """synchronous_commit = off, killed after 21,000 to 30,000 transactions of two rows: how much log had not been written at the kill, and what was lost."""
    out = []
    for n in range(21000, 31000, 1000):
        w = server()
        try:
            w.run('CREATE TABLE usage (n INTEGER, tokens INTEGER)'); w.run('CREATE TABLE totals (n INTEGER, tokens INTEGER)'); w.run('CHECKPOINT'); a, c = w.connect(), w.connect(); a.execute('SET synchronous_commit = off'); q = 'SELECT pg_current_wal_insert_lsn()::text, pg_current_wal_lsn()::text, pg_current_wal_flush_lsn()::text'; s = b(c.execute(q).fetchone()[0]); t = time.time()
            for i in range(1, n + 1): a.execute(f'BEGIN; INSERT INTO usage VALUES ({i}, 5); INSERT INTO totals VALUES ({i}, 5); COMMIT')
            sec = time.time() - t; x = [b(v) for v in c.execute(q).fetchone()]; w.kill_hard(); restart(w); kept = [r[0] for r in w.rows('SELECT n FROM usage ORDER BY n')]
            out.append({'answered': n, 'seconds': round(sec, 2), 'bytes of log for each': round((x[0] - s) / n, 1), 'bytes not written': x[0] - x[1], 'bytes not flushed': x[0] - x[2], 'lost': n - len(kept), 'the first ones': kept == list(range(1, len(kept) + 1)), 'the same in both tables': kept == [r[0] for r in w.rows('SELECT n FROM totals ORDER BY n')]})
        finally: w.remove()
    return out


def charge_real():
    """The charge with lesson 2's own table: foreign keys and ON CONFLICT DO NOTHING; page images off as in charge(), and on, right after a checkpoint."""
    out = []
    for images in ('off', 'on'):
        w = server(full_page_writes=images)
        try:
            w.run(CHARGES.replace('KEY,', 'KEY REFERENCES messages (id),').replace('user_id INTEGER NOT NULL', 'user_id INTEGER NOT NULL REFERENCES users (id)')); a = w.connect(); q = 'BEGIN; INSERT INTO charges VALUES ({}, {}, {}) ON CONFLICT (message_id) DO NOTHING; UPDATE credits SET balance = balance - {} WHERE user_id = {}; COMMIT'
            for m, u, x in ((2, 1, 90), (5, 3, 28)): a.execute(q.format(m, u, x, 0, u))
            for t in ('charges', 'credits', 'messages', 'users'): w.rows('SELECT * FROM ' + t)
            w.run('CHECKPOINT'); s = pos(w); a.execute(q.format(8, 2, 32, 32, 2)); z = pos(w); r = records(w, s, z); out.append({'full_page_writes': images, 'bytes of log': b(z) - b(s), 'pages': len({tuple(p) for x in r for p in x['pages']}), 'records': [[x['what'], x['bytes']] for x in r]})
        finally: w.remove()
    return out


def groups():
    """16 clients: which of them are answered together? Answers less than 0.4 ms apart form a burst; how many clients does a burst share with the next one, and with the next but one?"""
    f = os.path.expanduser(HOME); open(f + '.sql', 'w').write('\\set u random(1, 1000)\nUPDATE credits SET balance = balance + 1 WHERE user_id = :u;\n'); w = server('pg_small'); T = []
    try:
        w.run('VACUUM credits'); subprocess.run([f'{BIN}/pgbench', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres', '-n', '-T', '3', '-c', '16', '-j', '4', '-l', '--log-prefix', f + '.plog', '-f', f + '.sql', 'chat'], capture_output=True)
        for p in glob.glob(f + '.plog*'):
            for l in open(p): x = l.split(); T.append((int(x[4]) * 10**6 + int(x[5]), (p, x[0])))
            os.remove(p)
        T.sort(); g = [[T[0]]]
        for x in T[1:]: g.append([x]) if x[0] - g[-1][-1][0] > 400 else g[-1].append(x)
        S = [{y[1] for y in k} for k in g]; share = lambda d: round(100 * statistics.mean(len(p & q) / min(len(p), len(q)) for p, q in zip(S, S[d:])), 2)
        return {'commits': len(T), 'bursts': len(g), 'commits in a burst': round(len(T) / len(g), 1), 'clients shared with the next, %': share(1), 'with the next but one, %': share(2)}
    finally: w.remove(); os.remove(f + '.sql')


def kinds():
    """What the log of three runs consists of: the 20,000 random changes without page copies, all 100,000 messages in one statement right after a checkpoint, and one transaction of pile()."""
    def table(w, a, z): return {r[0]: [int(r[1]), int(r[2]), int(r[3])] for r in w.rows("SELECT resource_manager || ' ' || record_type, COUNT(*), SUM((record_length + 7) / 8 * 8), SUM(fpi_length) FROM pg_get_wal_records_info(%s, %s) GROUP BY 1 ORDER BY 3 DESC", [a, z])}
    out = {}; rnd = random.Random(7); work = [[rnd.randint(1, 100_000) for _ in range(100)] for _ in range(200)]
    for name, more in (('20,000 random', {'full_page_writes': 'off'}), ('100,000 at once', {}), ('one of pile', {})):
        w = server('pg_small', **more)
        try:
            w.run('CREATE TABLE usage (n INTEGER, tokens INTEGER)'); w.run('CREATE TABLE totals (n INTEGER, tokens INTEGER)'); w.run('CHECKPOINT'); a = w.connect()
            if name == 'one of pile': a.execute('INSERT INTO usage VALUES (0, 5)'); a.execute('INSERT INTO totals VALUES (0, 5)')
            s = pos(w)
            if name == '20,000 random':
                for ids in work: a.execute('UPDATE messages SET tokens = tokens + 1 WHERE id = ANY(%s)', [ids])
            elif name == 'one of pile': a.execute('BEGIN; INSERT INTO usage VALUES (1, 5); INSERT INTO totals VALUES (1, 5); COMMIT')
            else: a.execute('UPDATE messages SET tokens = tokens + 1')
            z = pos(w); out[name] = {'bytes of log': b(z) - b(s), 'count, bytes, of these images': table(w, s, z)}
        finally: w.remove()
    return out


def flushes_big():
    """One transaction that changes all 100,000 messages: flushes by its own session and by all processes."""
    w = server('pg_small'); out = []
    try:
        a = w.connect(); pid = a.info.backend_pid
        def own(): a.execute('SELECT pg_stat_force_next_flush()'); a.execute('SELECT 1'); return int(w.one("SELECT SUM(fsyncs) FROM pg_stat_get_backend_io(%s) WHERE object = 'wal'", [pid]))
        for _ in range(3):
            w.run('CHECKPOINT'); time.sleep(1.1); t0, f0, s = flushes(w), own(), pos(w); a.execute('UPDATE messages SET tokens = tokens + 1'); z, f1 = pos(w), own(); time.sleep(1.1); out.append({'bytes of log': b(z) - b(s), 'flushes by the session': f1 - f0, 'flushes by all': flushes(w) - t0})
        return out
    finally: w.remove()


def recovery_time():
    """How long the reading of a longer log takes: 100,000 messages changed again and again, one checkpoint at the start, then the kill."""
    out = []
    for rounds in (5, 20):
        w = server('pg_small', max_wal_size='8GB', checkpoint_timeout='1h')
        try:
            w.run('CHECKPOINT')
            for _ in range(rounds): w.run('UPDATE messages SET tokens = tokens + 1')
            w.kill_hard(); t = time.time(); mark = len(w.log()); w.start(w.more); sec = time.time() - t; l = w.log()[mark:]; out.append({**span(l.split('\n')), 'redo, seconds': float(re.search(r'redo done.*elapsed: ([\d.]+)', l)[1]), 'start, seconds': round(sec, 2)})
        finally: w.remove()
    return out


def checkpoint_start():
    """After how much log does the server begin a checkpoint by itself (max_wal_size = 1 GB)?"""
    w = server()
    try:
        w.run('CHECKPOINT'); s = b(w.one('SELECT redo_lsn::text FROM pg_control_checkpoint()'))
        for i in range(150):
            w.run("SELECT pg_logical_emit_message(false, 'x', repeat('y', 8000000))")
            if 'checkpoint starting: wal' in w.log(): return {'max_wal_size': w.one('SHOW max_wal_size'), 'megabytes of log since the last': round((b(pos(w)) - s) / 1e6)}
    finally: w.remove()


def waiting():
    """The same balances as group(), with 1 and 32 clients, waiting for the flush or not; three runs of 3 seconds each."""
    f = os.path.expanduser(HOME) + '.sql'; open(f, 'w').write('\\set u random(1, 1000)\nUPDATE credits SET balance = balance + 1 WHERE user_id = :u;\n'); w = server('pg_small'); out = []
    try:
        w.run('VACUUM credits')
        for clients in (1, 32):
            for mode in ('on', 'off'):
                v = [round(float(re.search(r'tps = ([\d.]+)', subprocess.run([f'{BIN}/pgbench', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres', '-n', '-T', '3', '-c', str(clients), '-j', str(min(clients, 8)), '-f', f, 'chat'], capture_output=True, text=True, env={**os.environ, 'PGOPTIONS': '-c synchronous_commit=' + mode}).stdout)[1])) for _ in range(3)]
                out.append({'clients': clients, 'synchronous_commit': mode, 'commits per second': v, 'median': statistics.median(v)})
        return out
    finally: w.remove(); os.remove(f)


def load_ways():
    """The 100,000 messages of load() put into an empty table in three ways: bytes of log."""
    w = server('pg_small'); out = []; f = os.path.expanduser(HOME) + '.csv'
    try:
        w.run(f"COPY (SELECT * FROM messages ORDER BY id) TO '{f}'")
        for name, cmd, first in (('INSERT ... SELECT', 'INSERT INTO copy SELECT * FROM messages ORDER BY id', True), ('COPY', f"COPY copy FROM '{f}'", True), ('COPY, then the indexes', f"COPY copy FROM '{f}'", False)):
            w.run('DROP TABLE IF EXISTS copy'); w.run('CREATE TABLE copy (LIKE messages)'); idx = lambda: (w.run('ALTER TABLE copy ADD PRIMARY KEY (id)'), w.run('CREATE INDEX copy_chat ON copy (chat_id)'))
            if first: idx()
            w.run('CHECKPOINT'); s = pos(w); w.run(cmd); first or idx(); z = pos(w); out.append({'how': name, 'log': b(z) - b(s), 'table': w.size('copy')['bytes'], 'indexes': w.size('copy_pkey')['bytes'] + w.size('copy_chat')['bytes']})
        return out
    finally: w.remove(); os.path.exists(f) and os.remove(f)


if __name__ == '__main__':
    f = H + '/l7.json'; D = json.load(open(f)) if os.path.exists(f) else {}
    for k in sys.argv[1:] or ['puzzle', 'not_kept', 'charge', 'rule', 'yourself', 'one_flush', 'checkpoints', 'image', 'group', 'asynchronous', 'load', 'scattered', 'unfinished', 'pile', 'charge_real', 'groups', 'kinds', 'flushes_big', 'recovery_time', 'checkpoint_start', 'waiting', 'load_ways']:
        t = time.time(); D[k] = globals()[k](); print(k, round(time.time() - t, 1), 's'); json.dump(D, open(f, 'w'), indent=1, default=str)
