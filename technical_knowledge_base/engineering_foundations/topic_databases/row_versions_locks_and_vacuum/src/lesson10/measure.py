"""Every run of lesson 10, on PostgreSQL 18.7 (the course's world, port 55410); writes l10.json. Usage: ~/kb_data/db/env/bin/python -B measure.py [names]
(about 1 minute for all; with names only those runs, the rest of l10.json is kept). Autovacuum is off (the world's setting) except in the run 'autovacuum'.
Long loops of updates run with synchronous_commit = off: it saves waiting for the disk and changes no count."""
import json, os, re, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.abspath(HERE + '/../../../src/world'); sys.path.insert(0, WORLD); sys.dont_write_bytecode = True
from dbw import World
from sessions import play, show
import psycopg
FOLDER, PORT = os.environ.get('L10_FOLDER', '~/kb_data/db/lessons/l10'), int(os.environ.get('L10_PORT', 55410)); A, B, C, X = 'first', 'second', 'third', 'fourth'
RR = 'BEGIN ISOLATION LEVEL REPEATABLE READ'; BAL = lambda u=2: f'SELECT balance FROM credits WHERE user_id = {u}'; ADD = lambda n, u=2: f'UPDATE credits SET balance = balance {"+" if n > 0 else "-"} {abs(n)} WHERE user_id = {u}'
out = json.load(open(HERE + '/l10.json')) if os.path.exists(HERE + '/l10.json') else {}

def fresh(w):
    """The table credits as at the beginning: four rows, one page, nothing dead."""
    w.run('TRUNCATE credits'); w.run('INSERT INTO credits VALUES (1, 500), (2, 90), (3, 240), (4, 150)'); w.run('VACUUM credits')
def page(w, n=0, table='credits'):
    """What lies on the page: one entry per line pointer. flag 1 = a row version, 2 = points to another line, 3 = dead, 0 = free."""
    r = w.rows(f"SELECT lp, lp_off, lp_flags, lp_len, t_xmin::text, t_xmax::text, t_ctid::text, t_infomask, t_infomask2, t_data FROM heap_page_items(get_raw_page('{table}', {n}))"); o = []
    for lp, off, fl, ln, xmin, xmax, ctid, m, m2, d in r:
        e = {'line': lp, 'kind': {0: 'free', 1: 'version', 2: 'points to', 3: 'dead'}[fl]}
        if fl == 2: e['to'] = off
        if fl == 1:
            f = w.rows('SELECT raw_flags FROM heap_tuple_infomask_flags(%s, %s)', [m, m2])[0][0]
            e.update({'at byte': off, 'bytes': ln, 'user': int.from_bytes(d[:4], 'little'), 'balance': int.from_bytes(d[4:8], 'little'), 'made by': int(xmin), 'ended by': int(xmax), 'next': ctid, 'lock only': 'HEAP_XMAX_LOCK_ONLY' in f, 'heap only': 'HEAP_ONLY_TUPLE' in f})
        o.append(e)
    lo, up = w.rows(f"SELECT lower, upper FROM page_header(get_raw_page('{table}', {n}))")[0]
    return {'lines': o, 'free bytes': up - lo}
def vac(w, table='credits'):
    v = w.psql(f'VACUUM (VERBOSE) {table};'); g = lambda p: [int(x) for x in re.search(p, v).groups()]
    a, b, c = g(r'tuples: (\d+) removed, (\d+) remain, (\d+) are dead but not yet removable'); return {'removed': a, 'remain': b, 'not yet removable': c, 'pages': w.size(table)['pages'], 'text': v}
def loop(c, n, sql=ADD(1)):
    c.execute('SET synchronous_commit = off')
    for _ in range(n): c.execute(sql)
def on(w, pid):
    r = w.rows('SELECT state, backend_xid::text, backend_xmin::text FROM pg_stat_activity WHERE pid = %s', [pid])[0]; return dict(zip(['state', 'its number', 'its snapshot begins at'], r))

def versions(w):
    """Sections 1, 2 and 5: Karim's row, version by version, with three readers who took their snapshots at three moments."""
    fresh(w); s = []; a, b = w.connect(), w.connect(); r = [w.connect() for _ in range(3)]; q = open(HERE + '/hidden.sql').read()
    def reader(k): r[k].execute(RR); r[k].execute(BAL()); s[-1].setdefault('snapshots', {})['reader ' + 'ABC'[k]] = r[k].execute('SELECT pg_current_snapshot()::text').fetchone()[0]
    look = lambda what: s.append({'what': what, 'sees': b.execute(BAL()).fetchone()[0], **page(w)})
    look('start'); reader(0); a.execute('BEGIN'); a.execute(ADD(-50)); look('charge 50, open'); s[-1]['writer sees'] = a.execute(BAL()).fetchone()[0]; s[-1]['hidden.sql'] = w.psql(q); s[-1]['hidden.sql, the writer'] = [str(x) for x in a.execute(q).fetchone()]
    a.execute('COMMIT'); look('charge 50, committed'); reader(1); a.execute(ADD(-30)); look('charge 30, committed'); reader(2)
    a.execute('BEGIN'); a.execute(ADD(-10)); a.execute('ROLLBACK'); look('charge 10, rolled back'); s[-1]['the three readers, now'] = [x.execute(BAL()).fetchone()[0] for x in r]
    [x.close() for x in r]; time.sleep(.2); v = vac(w); look('after VACUUM'); s[-1]['vacuum'] = v; a.execute(ADD(5)); look('gift of 5, committed')
    a.execute('BEGIN'); a.execute(BAL() + ' FOR UPDATE'); look('FOR UPDATE, open'); a.execute('COMMIT'); a.close(); b.close(); out['versions'] = s

def exercise(w):
    """Section 2's exercise: Lucia's row after a payment of 35, a payment of 200 that is rolled back, and a gift of 20 that is still open."""
    fresh(w); a, b = w.connect(), w.connect(); a.execute(ADD(-35, 3)); a.execute('BEGIN'); a.execute(ADD(-200, 3)); a.execute('ROLLBACK'); a.execute('BEGIN'); a.execute(ADD(20, 3))
    out['exercise'] = {'seen': b.execute(BAL(3)).fetchone()[0], 'versions': [[l['balance'], l['made by'], l['ended by']] for l in page(w)['lines'] if l.get('user') == 3]}; a.close(); b.close(); print(out['exercise'])

def two(w, name, names, steps):
    again = []
    for _ in range(3): fresh(w); again.append(play(w, names, steps)); bal = [x[0] for x in w.rows('SELECT balance FROM credits ORDER BY user_id')]
    strip = lambda r: re.sub(r'(process|transaction) \d+', '', json.dumps(r)); assert len({strip(r) for r in again}) == 1, name
    out.setdefault('two', {})[name] = {'steps': again[0], 'balances at the end': bal}; print(f'\n{name}\n{show(again[0])}\n   {bal}')

def locks(w):
    two(w, 'wait', [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, ADD(-50)), (B, ADD(-30)), (A, 'COMMIT'), (B, 'COMMIT')])
    two(w, 'who does not wait', [A, B, C], [(A, 'BEGIN'), (B, 'BEGIN'), (A, ADD(-50)), (B, ADD(-30)), (C, BAL()), (C, ADD(5, 3)), (C, "INSERT INTO chats VALUES (6, 2, 1, 'New chat', '2026-03-04 12:00:00')"), (C, 'ROLLBACK'), (A, 'COMMIT'), (B, 'COMMIT'), (C, 'DELETE FROM chats WHERE id = 6')])
    two(w, 'wait, rollback', [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, ADD(-50)), (B, ADD(-30)), (A, 'ROLLBACK'), (B, 'COMMIT'), (A, BAL())])
    two(w, 'wait, rollback, repeatable read', [A, B], [(A, 'BEGIN'), (B, RR), (A, ADD(-50)), (B, ADD(-30)), (A, 'ROLLBACK'), (B, 'COMMIT'), (A, BAL())])
    two(w, 'wait, repeatable read', [A, B], [(A, 'BEGIN'), (B, RR), (A, ADD(-50)), (B, ADD(-30)), (A, 'COMMIT'), (B, 'ROLLBACK')])
    for n, l in (('read twice', 'BEGIN'), ('read twice, repeatable read', RR)): two(w, n, [A, B], [(A, l), (A, BAL()), (B, ADD(-50)), (A, BAL()), (A, 'COMMIT')])
    two(w, 'nowait, skip', [A, B], [(A, 'BEGIN'), (A, ADD(-50)), (B, BAL() + ' FOR UPDATE NOWAIT'), (B, 'SELECT user_id FROM credits ORDER BY user_id FOR UPDATE SKIP LOCKED'), (A, 'COMMIT')])
    fresh(w); a, b = w.connect(application_name='request 1'), w.connect(application_name='request 2'); a.execute('BEGIN'); a.execute(ADD(-50)); t = threading.Thread(target=lambda: b.execute(ADD(-30))); t.start()
    while not w.one('SELECT pg_blocking_pids(%s)', [b.info.backend_pid]): time.sleep(.01)
    sql = open(HERE + '/who_waits.sql').read(); out['who waits'] = {'psql': w.psql(sql), 'pids': [a.info.backend_pid, b.info.backend_pid]}
    out['locks in the server'] = [[str(v) for v in r] for r in w.rows("SELECT a.application_name, l.locktype, l.relation::regclass::text, l.mode, l.granted FROM pg_locks l JOIN pg_stat_activity a USING (pid) WHERE a.application_name LIKE 'request%%' ORDER BY 1, 2, 3, 4")]
    a.execute('COMMIT'); t.join(); a.close(); b.close(); print(out['who waits']['psql'])

def more_locks(w):
    """Section 3: FOR UPDATE against an UPDATE (who may insert a chat), WHERE checked again after the wait, ALTER TABLE behind an idle reader; section 4: two UPDATEs in id order."""
    CHAT = "INSERT INTO chats VALUES (6, 2, 1, 'New chat', '2026-03-04 12:00:00')"
    for n, l in (('chat against UPDATE of the user', "UPDATE users SET city = 'Rome' WHERE id = 2"), ('chat against FOR UPDATE of the user', 'SELECT id FROM users WHERE id = 2 FOR UPDATE')): two(w, n, [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, l), (B, CHAT), (A, 'ROLLBACK'), (B, 'ROLLBACK')])
    two(w, 'WHERE again', [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, ADD(-50)), (B, ADD(-60) + ' AND balance >= 60'), (A, 'COMMIT'), (B, 'COMMIT'), (A, BAL())])
    two(w, 'ALTER TABLE behind an idle reader', [A, B], [(A, 'BEGIN'), (A, 'SELECT COUNT(*) FROM models'), (B, 'ALTER TABLE models ADD COLUMN note TEXT'), (A, 'COMMIT'), (B, 'ALTER TABLE models DROP COLUMN note')])
    two(w, 'two UPDATEs in id order', [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, ADD(-20, 2)), (B, ADD(35, 2)), (A, ADD(20, 3)), (A, 'COMMIT'), (B, ADD(-35, 3)), (B, 'COMMIT')])

PAY = lambda n, frm, to: (ADD(-n, frm), ADD(n, to)); LOCK = 'SELECT user_id FROM credits WHERE user_id IN (2, 3) ORDER BY user_id FOR UPDATE'
def deadlock(w):
    k1, k2 = PAY(20, 2, 3); l1, l2 = PAY(35, 3, 2)
    two(w, 'deadlock', [B, A], [(A, 'BEGIN'), (B, 'BEGIN'), (A, k1), (B, l1), (A, k2), (B, l2), (A, 'ROLLBACK'), (B, 'COMMIT'), (A, 'BEGIN'), (A, k1), (A, k2), (A, 'COMMIT')])
    two(w, 'same order', [A, B], [(A, 'BEGIN'), (B, 'BEGIN'), (A, LOCK), (B, LOCK), (A, k1), (A, k2), (A, 'COMMIT'), (B, l1), (B, l2), (B, 'COMMIT')])
    res = []
    for gap in (.1, .1, .1, 1.5, 1.5, 1.5):          # the default deadlock_timeout; request 2 closes the circle `gap` seconds after request 1 began to wait
        fresh(w); a, b = w.connect(), w.connect(); r = {}; a.execute('BEGIN'); b.execute('BEGIN'); a.execute(k1); b.execute(l1)
        def go(c, q, n):
            t = time.time()
            try: c.execute(q); r[n] = [c.execute('SELECT 1').statusmessage and 'done', round(time.time() - t, 2)]
            except psycopg.Error as e: r[n] = [e.sqlstate, round(time.time() - t, 2)]; r['message'] = e.diag.message_primary; r['detail'] = e.diag.message_detail; r['hint'] = e.diag.message_hint; c.execute('ROLLBACK')
        t1 = threading.Thread(target=go, args=(a, k2, 'request 1')); t1.start(); time.sleep(gap); go(b, l2, 'request 2'); t1.join(); a.close(); b.close(); res.append({'gap': gap, **r})
    out['deadlock by the clock'] = {'deadlock_timeout': w.one('SHOW deadlock_timeout'), 'runs': res}; print(json.dumps(res, indent=1))
    assert w.psql(open(HERE + '/transfer.sql').read()).count('UPDATE 1') == 2

HOLD = {'nobody': [], 'READ COMMITTED, one SELECT, then idle': ['BEGIN', 'SELECT * FROM models'], 'REPEATABLE READ, one SELECT, then idle': [RR, 'SELECT * FROM models'],
        'READ COMMITTED, one UPDATE of another table, then idle': ['BEGIN', "UPDATE users SET city = 'Rome' WHERE id = 4"], 'READ COMMITTED, one long SELECT, still running': ['BEGIN', 'SELECT pg_sleep(100)'],
        'READ COMMITTED, one SELECT ... FOR UPDATE of another table, then idle': ['BEGIN', 'SELECT * FROM users WHERE id = 4 FOR UPDATE'], 'READ COMMITTED, one SELECT ... FOR SHARE of another table, then idle': ['BEGIN', 'SELECT * FROM users WHERE id = 4 FOR SHARE'],
        'READ COMMITTED, open cursor': ['BEGIN', 'DECLARE c CURSOR FOR SELECT * FROM models'], 'REPEATABLE READ, only BEGIN': [RR]}
def holders(w, n=5000):
    res = {}; b = w.connect()
    for name, setup in HOLD.items():
        got = []
        for _ in range(3):
            fresh(w); h = w.connect(); t = None
            for s in setup:
                if 'pg_sleep' in s:
                    def run():
                        try: h.execute(s)
                        except psycopg.Error: pass
                    t = threading.Thread(target=run); t.start(); time.sleep(.2)
                else: h.execute(s)
            loop(b, n); st = on(w, h.info.backend_pid); v = vac(w); reads = w.count(BAL())['pages']
            if t: h.cancel(); t.join()
            h.close(); a = vac(w); got.append({'pages': v['pages'], 'removed': v['removed'], 'not yet removable': v['not yet removable'], 'pages read for one row': reads, 'has a number': bool(st['its number']), 'has a snapshot': bool(st['its snapshot begins at']), 'state': st['state'], 'then removed': a['removed'], 'then pages': a['pages']})
        same = all(g == got[0] for g in got); res[name] = {**got[0], 'three times the same': same}; print(name, res[name], '' if same else got)
    out['holders'] = {'updates': n, 'cases': res}; b.close()

ENTRIES = lambda w: w.one("SELECT COUNT(*) FROM bt_page_items('credits_pkey', 1) WHERE data = '02 00 00 00 00 00 00 00'")
def select_clears(w):
    """A plain SELECT clears a nearly full page: versions on the page before and after it, once the old reader has gone."""
    got = []
    for _ in range(3):
        fresh(w); h = w.connect(); h.execute(RR); h.execute(BAL()); b = w.connect(); loop(b, 222); b.close(); h.close(); time.sleep(.2); n = lambda: sum(l['kind'] == 'version' for l in page(w)['lines'])
        x = n(); one = w.one(BAL()); got.append([x, n(), one])
    out['a SELECT clears the page'] = got; print(got)

def new_entry(w):
    """Section 5c: the entries for user 2 in the index before and after the version that no longer fits on page 0; then one update of an indexed column, on the same page."""
    got = []; ent = lambda ix: [str(x[0]) for x in w.rows(f"SELECT htid::text FROM bt_page_items('{ix}', 1) ORDER BY htid")]; mine = lambda: [str(x[0]) for x in w.rows("SELECT htid::text FROM bt_page_items('credits_pkey', 1) WHERE data = '02 00 00 00 00 00 00 00' ORDER BY htid")]
    for _ in range(3):
        fresh(w); h = w.connect(); h.execute(RR); h.execute(BAL()); b = w.connect(); n = 0; before = mine()
        while w.size('credits')['pages'] == 1: before = mine(); loop(b, 1); n += 1
        last = [l for l in page(w)['lines'] if l.get('user') == 2 and l['next'].startswith('(1,')]; one = {'updates until page 1': n, 'versions on page 0': sum(l['kind'] == 'version' for l in page(w)['lines']), 'entries before': before, 'entries after': mine(), 'the last version on page 0 names': [l['next'] for l in last], 'on page 1': len(page(w, 1)['lines'])}
        loop(b, 20); one['entries after 20 more'] = mine(); b.close(); h.close(); w.run('DROP TABLE IF EXISTS tu'); w.run('CREATE TABLE tu (user_id INTEGER PRIMARY KEY, tokens INTEGER)'); w.run('CREATE INDEX tu_tokens ON tu (tokens)'); w.run('INSERT INTO tu VALUES (2, 90)')
        x = [ent('tu_pkey'), ent('tu_tokens')]; w.run('UPDATE tu SET tokens = 95 WHERE user_id = 2'); one['an indexed column changed: entries of the key, of tokens'] = [x, [ent('tu_pkey'), ent('tu_tokens')]]; w.run('DROP TABLE tu'); got.append(one)
    out['a new entry'] = got; [print(x) for x in got]

def open_one(w):
    """Section 2: the snapshot taken after 801 had committed, while 802 is open (numbers less the first one, 801 = 1). Section 3: lock_timeout."""
    fresh(w); a, b = w.connect(), w.connect(); a.execute('BEGIN'); a.execute(ADD(-50)); one = int(a.execute('SELECT pg_current_xact_id()::text').fetchone()[0]); a.execute('COMMIT'); a.execute('BEGIN'); a.execute(ADD(-30)); two_ = int(a.execute('SELECT pg_current_xact_id()::text').fetchone()[0])
    s = [int(x) - one + 801 for x in b.execute('SELECT pg_current_snapshot()::text').fetchone()[0].split(':')[:2]]; sees = b.execute(BAL()).fetchone()[0]; b.execute("SET lock_timeout = '2s'"); t = time.time()
    try: b.execute(ADD(-10)); code = None
    except psycopg.Error as e: code = e.sqlstate
    out['open one'] = {'open': two_ - one + 801, 'snapshot xmin, xmax': s, 'sees': sees, 'lock_timeout 2s': [code, round(time.time() - t, 1)]}; a.close(); b.close(); print(out['open one'])

def not_in_order(w):
    """Sections 2 and 6: 900 (here N) is still open, 901 has committed. The raw snapshot, less N and plus 900; a new reader sees what 901 wrote; VACUUM keeps what 901 ended. Also: the type xid cannot be sorted."""
    b = w.connect(); got = []
    for _ in range(3):
        fresh(w); h = w.connect(); h.execute('BEGIN'); h.execute("UPDATE users SET city = 'Rome' WHERE id = 4"); N = int(h.execute('SELECT pg_current_xact_id()::text').fetchone()[0]); b.execute(ADD(1)); r = w.connect(); raw = r.execute('SELECT pg_current_snapshot()::text').fetchone()[0]
        got.append({'raw': re.sub(r'\d+', lambda m: str(int(m.group()) - N + 900), raw), 'a new reader sees': r.execute(BAL()).fetchone()[0], 'VACUUM: removed, not removable': [(v := vac(w))['removed'], v['not yet removable']]}); h.close(); r.close()
    try: b.execute('SELECT backend_xmin FROM pg_stat_activity ORDER BY backend_xmin'); e = None
    except psycopg.Error as x: e = x.diag.message_primary
    b.close(); assert got[0] == got[1] == got[2]; out['not in order'] = {**got[0], 'ORDER BY backend_xmin': e}; print(out['not in order'])

def border(w):
    """Section 6's number line. 900 in the text is N here, the next free number: versions ended by N - 50, N + 1 and N + 2; once a REPEATABLE READ snapshot taken at N, once an open writer whose number is N. What VACUUM leaves, read from the page."""
    b = w.connect(); xid = lambda c: int(c.execute('SELECT pg_current_xact_id()::text').fetchone()[0]); out['border'] = {}
    for case in ('snapshot', 'open writer'):
        got = []
        for _ in range(3):
            fresh(w); h = w.connect(); b.execute('BEGIN'); b.execute(ADD(1, 1)); first = xid(b); b.execute('COMMIT'); N = first + 50
            for _ in range(49): xid(b)
            if case == 'snapshot': h.execute(RR); h.execute('SELECT * FROM models'); snap = h.execute('SELECT pg_current_snapshot()::text').fetchone()[0]; xid(b)
            else: h.execute('BEGIN'); h.execute("UPDATE users SET city = 'Rome' WHERE id = 4"); assert xid(h) == N; snap = b.execute('SELECT pg_current_snapshot()::text').fetchone()[0]
            for u in (2, 3): b.execute(ADD(1, u))
            ends = lambda: sorted(l['ended by'] - N for l in page(w)['lines'] if l.get('ended by')); x = ends(); st = on(w, h.info.backend_pid); v = vac(w); got.append({'ended by, less N': x, 'stay': ends(), 'removed': v['removed'], 'snapshot, less N': [int(k) - N for k in snap.split(':')[:2]], 'number, snapshot': [bool(st['its number']), bool(st['its snapshot begins at'])]}); h.close()
        assert got[0] == got[1] == got[2]; out['border'][case] = got[0]; print(case, got[0])
    b.close()

def stops(w):
    """Does a lookup stop at the first version that it can see? 20,000 updates behind an old snapshot; the old reader's version is on the first page, a new reader's on the last."""
    fresh(w); h = w.connect(); h.execute(RR); h.execute(BAL()); b = w.connect(); loop(b, 20000); res = {}
    for who, c in (('old reader', h), ('new reader', b)):
        for plan, off in (('bitmap', 'enable_indexscan'), ('index scan', 'enable_bitmapscan')):
            for lim in ('', ' LIMIT 1'):
                c.execute(f'SET enable_seqscan = off'); c.execute(f'SET {off} = off'); q = 'EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ' + BAL() + lim; c.execute(q); p = c.execute(q).fetchone()[0][0]['Plan']; res[f'{who}, {plan}{lim}'] = [p['Shared Hit Blocks'] + p['Shared Read Blocks'], json.dumps(p).count('"Index Scan"')]; c.execute(f'RESET {off}')
    h.close(); b.close(); out['stops'] = res; print(res)

def other_db(w):
    """A7: an open writer in another database. It is not counted itself, but a snapshot taken here afterwards carries its number."""
    got = []; w.run('CREATE DATABASE other')
    for _ in range(3):
        fresh(w); o = psycopg.connect(w.dsn('other'), autocommit=True); o.execute('BEGIN'); o.execute('SELECT pg_current_xact_id()'); b = w.connect(); loop(b, 200); r = vac(w); loop(b, 1000 - 200); fresh(w); loop(b, 100); h = w.connect(application_name='report'); h.execute(RR); h.execute(BAL()); v = vac(w); lst = w.psql(open(HERE + '/oldest.sql').read()); h.close(); time.sleep(.2); z = vac(w)
        got.append({'writer alone: not removable': r['not yet removable'], 'with a later snapshot here: removed, not removable': [v['removed'], v['not yet removable']], 'oldest.sql': lst, 'snapshot gone, writer still open: removed': z['removed']}); o.close(); b.close()
    w.run('DROP DATABASE other'); out['other database'] = got; print(json.dumps(got, indent=1))

def growth(w, n=20000, step=1000, every=2000):
    """Pages of credits against updates done, VACUUM after every 2,000. Held: one REPEATABLE READ transaction that read `models` once; it ends after n updates; then n more."""
    res = {}; b = w.connect()
    for name in ('nobody', 'held'):
        fresh(w); h = w.connect(); pts = [[0, w.size('credits')['pages']]]; vs = []
        if name == 'held': h.execute(RR); h.execute('SELECT * FROM models')
        for k in range(step, 2 * n + 1, step):
            loop(b, step)
            if k % every == 0: v = vac(w); vs.append([k, v['removed'], v['not yet removable']])
            pts.append([k, w.size('credits')['pages']])
            if k == n:
                r = {'pages read for one row': w.count(BAL())['pages'], 'plan': w.explain(BAL()), 'index entries for user 2': ENTRIES(w), 'counted': [w.count(BAL()).get(x) for x in ('table pages', 'index pages', 'pages')], 'bytes': w.size('credits')['bytes'], 'log line': [l for l in v['text'].split('\n') if l.startswith('tuples')][0]}
                if name == 'held': r['old reader sees'] = h.execute(BAL()).fetchone()[0]
                h.close(); time.sleep(.2); v = vac(w); r['VACUUM after the end'] = {x: v[x] for x in ('removed', 'not yet removable', 'pages')}; r['then pages read for one row'] = w.count(BAL())['pages']; r['then index entries for user 2'] = ENTRIES(w); r['then counted'] = [w.count(BAL()).get(x) for x in ('table pages', 'index pages', 'pages')]; res[name] = r
        res[name]['points'] = pts; res[name]['vacuums'] = vs; res[name]['balance'] = w.one(BAL()); print(name, {k: v for k, v in res[name].items()})
        if name == 'held':
            w.psql('VACUUM FULL credits'); res['after VACUUM FULL'] = w.size('credits')['pages']
    fresh(w); loop(b, n); res['nobody, and no VACUUM at all'] = w.size('credits')['pages']; b.close(); out['growth'] = {'updates': n, 'every': every, **res}; print(res['after VACUUM FULL'], res['nobody, and no VACUUM at all'])

def usage(w, n=10000):
    """In a real system: tokens used per user, counted in one row, or one row per message, or written every 100 messages."""
    b = w.connect(); b.execute('SET synchronous_commit = off'); res = {}
    T = 'CREATE TABLE token_usage (user_id INTEGER PRIMARY KEY REFERENCES users(id), tokens BIGINT NOT NULL)'; U = lambda k: f'UPDATE token_usage SET tokens = tokens + {k} WHERE user_id = 2'
    def st(t): w.run('SELECT pg_stat_force_next_flush()'); return dict(zip(['updates', 'without index work', 'live', 'dead'], w.rows('SELECT n_tup_upd, n_tup_hot_upd, n_live_tup, n_dead_tup FROM pg_stat_user_tables WHERE relname = %s', [t])[0]))
    for name, held, index, k in (('a counter row', 0, 0, 1), ('a counter row, an evaluation run holds a snapshot', 1, 0, 1), ('counter written every 100 messages, snapshot held', 1, 0, 100), ('a counter row with an index on tokens', 0, 1, 1), ('a counter row with an index on tokens, snapshot held', 1, 1, 1)):
        w.run('DROP TABLE IF EXISTS token_usage'); w.run(T); w.run('INSERT INTO token_usage VALUES (1, 0), (2, 0), (3, 0), (4, 0)')
        if index: w.run('CREATE INDEX token_usage_tokens ON token_usage (tokens)')
        w.run('VACUUM token_usage'); wide = w.rows("SELECT MAX(lp_len) FROM heap_page_items(get_raw_page('token_usage', 0))")[0][0]; h = w.connect()
        if held: h.execute(RR); h.execute('SELECT * FROM models')
        for _ in range(n // k): b.execute(U(16 * k))
        b.execute('SELECT pg_stat_force_next_flush()'); b.execute('SELECT 1'); s = st('token_usage')
        ptr = w.rows("SELECT COUNT(*) FILTER (WHERE lp_flags = 3), MAX(n) FROM (SELECT lp_flags, COUNT(*) OVER (PARTITION BY p) AS n FROM generate_series(0, pg_relation_size('token_usage') / 8192 - 1) p, heap_page_items(get_raw_page('token_usage', p::int))) x")[0]; tree = index and w.btree('token_usage_tokens')['pages per level, root first']; fill = index and [int(x) for x in w.rows("SELECT MIN(live_items + dead_items), MAX(live_items + dead_items), SUM(live_items + dead_items) FROM bt_multi_page_stats('token_usage_tokens', 1, %s) WHERE type = 'l'", [w.size('token_usage_tokens')['pages'] - 1])[0]]; RD1 = 'EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) SELECT tokens FROM token_usage WHERE user_id = 2'; before = [sum(w.rows(RD1)[0][0][0]['Plan'][x] for x in ('Shared Hit Blocks', 'Shared Read Blocks')) for _ in range(2)]; pk = w.rows("SELECT SUM(live_items + dead_items) FROM bt_multi_page_stats('token_usage_pkey', 1, -1) WHERE type = 'l'")[0][0]; v = vac(w, 'token_usage')
        q = 'SELECT tokens FROM token_usage WHERE user_id = 2'; res[name] = {'pages read before VACUUM, twice': before, 'primary key entries before VACUUM': int(pk), 'bytes of a version': wide, 'plan': w.explain(q), 'dead line pointers before VACUUM': ptr[0], 'line pointers on the fullest page': ptr[1], 'pages': w.size('token_usage')['pages'], 'primary key pages': w.size('token_usage_pkey')['pages'], **({'index pages': w.size('token_usage_tokens')['pages'], 'index pages by level': tree, 'entries per index page': fill} if index else {}), 'dead, VACUUM finds': v['removed'] + v['not yet removable'], 'versions kept': v['not yet removable'], 'pages read for one row': w.count('SELECT tokens FROM token_usage WHERE user_id = 2')['pages'], **s, 'tokens': w.one('SELECT tokens FROM token_usage WHERE user_id = 2')}; h.close(); print(name, res[name])
    w.run('DROP TABLE IF EXISTS token_log'); w.run('CREATE TABLE token_log (id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), tokens INTEGER NOT NULL)'); h = w.connect(); h.execute(RR); h.execute('SELECT * FROM models')
    for _ in range(n): b.execute('INSERT INTO token_log (user_id, tokens) VALUES (2, 16)')
    v = vac(w, 'token_log'); res['one row per message, snapshot held'] = {'pages': w.size('token_log')['pages'], 'versions kept': v['not yet removable'], 'tokens': w.one('SELECT SUM(tokens) FROM token_log WHERE user_id = 2').__int__()}; print(res['one row per message, snapshot held']); h.close(); b.close()
    out['usage'] = {'messages': n, **res}

def cleaning():
    """Section 5: half of the messages deleted, then as many added again, with and without a VACUUM between (template pg_small, 100,000 messages)."""
    res = {}
    for name in ('with VACUUM', 'without VACUUM'):
        with World('pg_small', PORT, FOLDER) as w:
            try:
                r = {'start': w.size('messages')['pages'], 'rows': w.one('SELECT COUNT(*) FROM messages')}
                w.run('ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey'); w.run('CREATE TABLE spare AS SELECT * FROM messages WHERE id <= 50000')
                r['deleted'] = int(w.run('DELETE FROM messages WHERE id <= 50000').split()[1]); r['after DELETE'] = w.size('messages')['pages']
                if name == 'with VACUUM': v = vac(w, 'messages'); r['VACUUM removed'] = v['removed']; r['after VACUUM'] = v['pages']
                r['added'] = int(w.run('INSERT INTO messages SELECT * FROM spare').split()[2]); r['after INSERT'] = w.size('messages')['pages']; res[name] = r; print(name, r)
                if name == 'with VACUUM': w.run('DELETE FROM messages WHERE id > 50000'); v = vac(w, 'messages'); r['the end of the file emptied'] = v['pages']
            finally: w.remove()
    out['cleaning'] = res

def cutoff():
    """Section 5: how many pages at the end must be empty before VACUUM cuts them off (template pg_small, messages, 1,581 pages)."""
    res = {}
    for k in (5, 50, 97, 98, 200):
        with World('pg_small', PORT, FOLDER) as w:
            try: n = w.size('messages')['pages']; w.run('ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey'); w.run(f"DELETE FROM messages WHERE ctid >= '({n - k},0)'"); v = vac(w, 'messages'); res[k] = [n, v['removed'], v['pages']]; print(k, res[k])
            finally: w.remove()
    out['cutoff'] = res

def autovacuum():
    """The threshold: 1,000 rows, 50 + 0.2 x 1,000 = 250. autovacuum_naptime = 1s here (default 1 minute)."""
    with World('empty', PORT, FOLDER, more={'autovacuum': 'on', 'autovacuum_naptime': '1s'}) as w:
        try:
            res = {k: w.one('SHOW ' + k) for k in ('autovacuum_vacuum_threshold', 'autovacuum_vacuum_scale_factor', 'autovacuum_vacuum_max_threshold', 'autovacuum_vacuum_insert_threshold', 'autovacuum_vacuum_insert_scale_factor')}; res['default naptime'] = w.one("SELECT boot_val || unit FROM pg_settings WHERE name = 'autovacuum_naptime'"); res['default autovacuum'] = w.one("SELECT boot_val FROM pg_settings WHERE name = 'autovacuum'")
            got = []
            for _ in range(3):
                w.run('DROP TABLE IF EXISTS t'); w.run('CREATE TABLE t (id INTEGER PRIMARY KEY, n INTEGER) WITH (autovacuum_vacuum_insert_threshold = -1, autovacuum_analyze_threshold = 1000000)'); w.run('INSERT INTO t SELECT g, 0 FROM generate_series(1, 1000) g'); w.run('VACUUM ANALYZE t'); cnt = lambda: w.one("SELECT autovacuum_count FROM pg_stat_user_tables WHERE relname = 't'")
                w.run('UPDATE t SET n = n + 1 WHERE id <= 250'); w.run('SELECT pg_stat_force_next_flush()'); time.sleep(4); one = cnt(); w.run('UPDATE t SET n = n + 1 WHERE id = 900'); w.run('SELECT pg_stat_force_next_flush()'); time.sleep(4); got.append([one, cnt()])
            # one evaluation run holds a snapshot: autovacuum comes again and again and can remove nothing
            w.run('DROP TABLE t'); fresh(w); h = w.connect(application_name='eval_run'); h.execute(RR); h.execute('SELECT * FROM models'); b = w.connect(application_name='app'); loop(b, 5000); b.execute('SELECT pg_stat_force_next_flush()'); b.execute('SELECT 1')
            look = lambda: w.rows("SELECT autovacuum_count, n_dead_tup FROM pg_stat_user_tables WHERE relname = 'credits'")[0]; time.sleep(5); one = look(); i = w.connect(application_name='notebook'); i.execute('BEGIN'); i.execute('SELECT * FROM models'); k = w.connect(application_name='checkout'); k.execute('BEGIN'); k.execute("UPDATE users SET city = 'Rome' WHERE id = 4")
            res['held'] = {'pages': w.size('credits')['pages'], 'oldest.sql': w.psql(open(HERE + '/oldest.sql').read()), 'dead.sql': w.psql(open(HERE + '/dead.sql').read())}; k.execute('ROLLBACK'); k.close(); time.sleep(3); res['held']['autovacuum count, dead: now and 3 s later'] = [one, look()]
            w.run('SELECT pg_terminate_backend(%d)' % h.info.backend_pid); time.sleep(4); res['held']['after the end'] = [look(), w.size('credits')['pages']]; [c.close() for c in (b, i)]
            res['autovacuum runs after 250 and after 251 changed rows'] = got; out['autovacuum'] = res; print(json.dumps(res, indent=1)); print(res['held']['oldest.sql'], res['held']['dead.sql'])
        finally: w.remove()

def quiet():
    """Section 5: 5,000 HOT updates of one row leave almost nothing waiting, so autovacuum does not come; and a smaller share, 50 + 0.01 x 1,000 = 60. Three times each."""
    with World('empty', PORT, FOLDER, more={'autovacuum': 'on', 'autovacuum_naptime': '1s'}) as w:
        try:
            hot, share = [], []; w.run(open(HERE + '/smaller_share.sql').read()); opt = w.one("SELECT reloptions::text FROM pg_class WHERE relname = 'messages'")
            cnt = lambda: w.one("SELECT autovacuum_count FROM pg_stat_user_tables WHERE relname = 't'"); flush = lambda c: (c.execute('SELECT pg_stat_force_next_flush()'), c.execute('SELECT 1'))
            for _ in range(3):
                w.run('DROP TABLE IF EXISTS t'); w.run('CREATE TABLE t (id INTEGER PRIMARY KEY, n INTEGER) WITH (autovacuum_vacuum_insert_threshold = -1, autovacuum_analyze_threshold = 1000000)'); w.run('INSERT INTO t SELECT g, 0 FROM generate_series(1, 1000) g'); w.run('VACUUM ANALYZE t'); b = w.connect()
                loop(b, 5000, 'UPDATE t SET n = n + 1 WHERE id = 7'); flush(b); time.sleep(3); hot.append([cnt(), w.one("SELECT n_dead_tup FROM pg_stat_user_tables WHERE relname = 't'")])
                w.run('VACUUM t'); w.run(open(HERE + '/smaller_share.sql').read().replace('messages', 't')); got = []
                for lo, hi in ((101, 160), (900, 900)): b.execute(f'UPDATE t SET n = n + 1 WHERE id BETWEEN {lo} AND {hi}'); flush(b); time.sleep(3); got.append(cnt())
                share.append(got); b.close()
            out['quiet'] = {'5,000 changes of one row: autovacuum came, dead waiting': hot, 'a share of 0.01: autovacuum runs after 60 and after 61': share, 'messages after smaller_share.sql': opt}; print(out['quiet'])
        finally: w.remove()

SMALL = [versions, exercise, locks, more_locks, deadlock, holders, select_clears, new_entry, open_one, not_in_order, border, stops, other_db, growth, usage]; OWN = [cleaning, cutoff, autovacuum, quiet]; want = sys.argv[1:]
def save(): json.dump(out, open(HERE + '/l10.json', 'w'), indent=1); open(HERE + '/l10.json', 'a').write('\n')
if any(not want or f.__name__ in want for f in SMALL):
    with World('empty', PORT, FOLDER) as w:
        try:
            out['server'] = w.one('SHOW server_version'); w.run('CREATE EXTENSION pageinspect')
            for f in SMALL:
                if not want or f.__name__ in want: t = time.time(); f(w); print(f'---- {f.__name__}: {time.time() - t:.1f} s'); save()
        finally: w.remove()
for f in OWN:
    if not want or f.__name__ in want: f(); save()
