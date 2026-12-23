"""Every number and plan of lesson 6 (Fixing a slow query), from PostgreSQL 18.7 on a private copy of the world's big tables. About three minutes.
  ~/kb_data/db/env/bin/python -B measure.py [part ...]     parts: cases more round2 polish hour exercise view (default: all, in this order); writes l6.json beside this file
The server is this lesson's own (port 55406, ~/kb_data/db/lessons/l6); its copy is deleted at the end. It is the world's server plus pg_stat_statements.
Every part starts from the indexes in START, as the page says. Pages are visits (hit + read), counted on the second run; times are medians on a shared computer: rough.
The hour: one connection, one statement after the other, the same requests in the same order in every replay (seed 6). Server-side prepared statements are off
(prepare_threshold=None), so every run is planned with its own values and the counts repeat."""
import datetime, json, os, random, re, statistics, sys, time
import psycopg
from psycopg.types.numeric import Int4Dumper
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
from dbw import World
OUT = HERE + '/l6.json'; out = json.load(open(OUT)) if os.path.exists(OUT) else {}
parts = sys.argv[1:] or ['cases', 'more', 'round2', 'polish', 'hour', 'exercise', 'view']
START = ['CREATE INDEX chats_user ON chats (user_id)', 'CREATE INDEX messages_chat_sent ON messages (chat_id, sent_at)', 'CREATE INDEX messages_sent ON messages (sent_at, id)']
w = None

LIST = 'SELECT id, title, started_at FROM chats\nWHERE user_id = %s ORDER BY started_at DESC LIMIT 20'
LAST = 'SELECT body FROM messages\nWHERE chat_id = %s ORDER BY sent_at DESC LIMIT 1'
ONE = '''SELECT id, title, started_at,
       (SELECT body FROM messages
        WHERE messages.chat_id = chats.id
        ORDER BY sent_at DESC LIMIT 1) AS last_message
FROM chats
WHERE user_id = %s ORDER BY started_at DESC LIMIT 20'''
DAY = 'SELECT sender, SUM(tokens) FROM messages\nWHERE sent_at::date = %s GROUP BY sender'
RANGE = "SELECT sender, SUM(tokens) FROM messages\nWHERE sent_at >= %s AND sent_at < %s GROUP BY sender"
OFFSET = 'SELECT id, sent_at, body FROM messages\nORDER BY sent_at DESC, id DESC LIMIT 50 OFFSET %s'
KEYSET = 'SELECT id, sent_at, body FROM messages\nWHERE (sent_at, id) < (%s, %s)\nORDER BY sent_at DESC, id DESC LIMIT 50'
MONTH = "SELECT chat_id, sender, body, tokens FROM messages\nWHERE sent_at >= '2026-02-01' AND sent_at < '2026-03-01'\nORDER BY chat_id, sent_at"
TITLES = "SELECT c.title, m.sender, m.body\nFROM messages m JOIN chats c ON c.id = m.chat_id\nWHERE m.sent_at >= '2026-02-01' AND m.sent_at < '2026-03-01'"
NEW = 'CREATE INDEX CONCURRENTLY chats_user_started ON chats (user_id, started_at)'
KEYS = {'c.title': 'month', 'last_message': 'one', 'FROM chats': 'list', 'WHERE chat_id = $1': 'last', 'SUM(tokens)': 'day', 'OFFSET': 'export', '(sent_at, id) <': 'export'}   # the first match names the statement


def app():
    """The application's connection. Every whole number is sent as INTEGER: by itself psycopg sends a small one as SMALLINT, and the view then lists the same statement twice."""
    c = psycopg.connect(w.dsn(), autocommit=True, prepare_threshold=None); c.adapters.register_dumper(int, Int4Dumper); return c


def fill(q, *a):
    for x in a: q = q.replace('%s', repr(x), 1)
    return q


def plan(sql, options='ANALYZE, TIMING OFF, SUMMARY OFF'):
    for _ in range(2): r = w.rows(f'EXPLAIN ({options}) {sql}')
    return '\n'.join(x[0] for x in r).split('\nPlanning:')[0]


def ms(sql, n=5): return round(statistics.median(float(re.search(r'[\d.]+', w.rows('EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF) ' + sql)[-1][0]).group()) for _ in range(n)), 3)
def case(sql): c = w.count(sql); return {'sql': sql, 'plan': plan(sql), 'pages': c['pages'], 'rows': c['rows'], 'removed': c['removed by filter'], 'temp written': c['spilled pages'], 'ms': ms(sql)}


def indexes(names):
    """Exactly these indexes besides the primary keys."""
    for (i,) in w.rows("SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND indexname NOT LIKE '%_pkey'"): w.run('DROP INDEX ' + i)
    for s in names: w.run(s)


def do_cases():
    indexes(START); o = out['cases'] = {'machine': 'AMD Ryzen 9 9950X', 'sizes before': {i: w.size(i) for i in ('chats_user', 'messages_chat_sent', 'messages_sent')}}
    u = o['ordinary user'] = w.one("SELECT user_id FROM chats GROUP BY 1 HAVING COUNT(*) = 6 AND MAX(started_at) < '2025-12-01' ORDER BY 1 LIMIT 1")
    o['median chats of a user'] = w.one('SELECT percentile_disc(0.5) WITHIN GROUP (ORDER BY n) FROM (SELECT COUNT(*) n FROM chats GROUP BY user_id) x')
    o['users with chats'] = w.one('SELECT COUNT(DISTINCT user_id) FROM chats')
    # 1 to 4: the list of the start screen
    o['list 778, before'] = case(fill(LIST, 778)); o['list ordinary, before'] = case(fill(LIST, u))
    w.run('SET statement_timeout = 50')
    try: w.run(NEW)
    except psycopg.Error as e: o['build stopped'] = str(e).strip()
    w.run('RESET statement_timeout'); o['after the stop'] = w.psql("SELECT indexrelid::regclass, indisvalid FROM pg_index\nWHERE indrelid = 'chats'::regclass;"); w.run('DROP INDEX CONCURRENTLY chats_user_started')
    t = time.perf_counter(); w.run(NEW); o['build s'] = round(time.perf_counter() - t, 2)
    o['list 778, both indexes'] = case(fill(LIST, 778)); w.run('DROP INDEX CONCURRENTLY chats_user')
    o['size new'] = w.size('chats_user_started'); o['list 778, after'] = case(fill(LIST, 778)); o['list ordinary, after'] = case(fill(LIST, u))
    # 5: the last message of each chat
    top = w.rows(fill(LIST, 778)); o['last'] = case(fill(LAST, top[0][0])); o['last, per chat'] = [w.count(fill(LAST, r[0]))['pages'] for r in top]
    o['one 778'] = case(fill(ONE, 778)); o['one ordinary'] = case(fill(ONE, u))
    c = app(); x = c.cursor()
    def loop(user): r = x.execute(LIST, [user]).fetchall(); return [(*q, (x.execute(LAST, [q[0]]).fetchone() or (None,))[0]) for q in r]
    def one(user): return x.execute(ONE, [user]).fetchall()
    def med(f, n=200):
        t = []
        for _ in range(n): s = time.perf_counter(); f(); t.append(time.perf_counter() - s)
        return round(statistics.median(t) * 1000, 3)
    assert loop(778) == one(778) and loop(u) == one(u)
    o['app'] = {'loop 778, ms': med(lambda: loop(778)), 'one 778, ms': med(lambda: one(778)), 'loop ordinary, ms': med(lambda: loop(u)), 'one ordinary, ms': med(lambda: one(u)), 'SELECT 1, ms': med(lambda: x.execute('SELECT 1').fetchone(), 2000)}; c.close()
    # 6: the daily report
    d = o['day'] = {'before': case(fill(DAY, '2026-03-02'))}; w.run('CREATE INDEX messages_sent_only ON messages (sent_at)')
    d['second index, pages'] = w.size('messages_sent_only')['pages']; d['with a second index'] = case(fill(DAY, '2026-03-02')); w.run('DROP INDEX messages_sent_only')
    r = fill(RANGE, '2026-03-02', '2026-03-03'); assert sorted(w.rows(r)) == sorted(w.rows(fill(DAY, '2026-03-02'))); d['after'] = case(r); d['answer'] = sorted(w.rows(r)); d['table pages'] = w.pages_of("SELECT ctid FROM messages WHERE sent_at >= '2026-03-02' AND sent_at < '2026-03-03'")
    # 7: the export, screen by screen
    e = o['export'] = {'screens': {}}; key = ('infinity', 0)
    for s in range(1, 501):
        q, k = fill(OFFSET, 0).replace('OFFSET 0', f'OFFSET {50 * (s - 1)}'), fill(KEYSET, *key); r = w.rows(k)
        if s in (1, 2, 3, 10, 100, 500): assert r == w.rows(q); e['screens'][s] = {'offset': case(q), 'keyset': case(k)}
        key = (str(r[-1][1]), r[-1][0])
        if s in (1, 499): e[f'last row of screen {s}'] = key
    # 8: the monthly export that is sorted
    m = o['month'] = {}
    for mem in (4, 16, 64, 96, 128, 192, 256): w.run(f"SET work_mem = '{mem}MB'"); m[mem] = case(MONTH)
    turns = {4: [], 128: []}
    for _ in range(7):
        for mem in turns: w.run(f"SET work_mem = '{mem}MB'"); turns[mem].append(ms(MONTH, 1))
    w.run('RESET work_mem'); m['ms in turns'] = turns


def refused(sql, conn=None):
    try: (conn or w.conn).execute(sql); return 'no error'
    except psycopg.Error as e: return str(e).strip().split('\n')[0]


def do_more():
    """What the review asked for: the join that spills, the sort at more settings, and the small facts around the other sections."""
    indexes(START); o = out['more'] = {}
    # 8: the export with titles; the smallest memory without a spill, then both in turns
    o['titles'] = t = {}
    for mem in (4, 8, 16, 24, 32, 64, 128): w.run(f"SET work_mem = '{mem}MB'"); t[mem] = case(TITLES)
    turns = {4: [], 32: [], 128: []}
    for _ in range(9):
        for mem in turns: w.run(f"SET work_mem = '{mem}MB'"); turns[mem].append(ms(TITLES, 1))
    t['ms in turns'] = turns; same = []
    for mem in (4, 32): w.run(f"SET work_mem = '{mem}MB'"); same.append(sorted(w.rows(TITLES)))
    w.run('RESET work_mem'); t['same rows'] = same[0] == same[1]; t['chats, pages'] = w.size('chats')['pages']; o['hash_mem_multiplier'] = w.one('SHOW hash_mem_multiplier')
    # the sorted export: written once or twice, and the index that has the order
    o['sort written'] = {}
    for mem in (4, 5, 6, 8, 16, 64): w.run(f"SET work_mem = '{mem}MB'"); o['sort written'][mem] = w.count(MONTH)['spilled pages']
    w.run('RESET work_mem'); o['sort, price'] = w.rows('EXPLAIN ' + MONTH)[0][0]; w.run('SET enable_sort = off'); o['sort, by the index'] = case(MONTH); o['by the index, price'] = w.rows('EXPLAIN ' + MONTH)[0][0]; w.run('RESET enable_sort')
    # 3: build times, what a stopped build leaves, how the 13 pages divide
    o['build s, plain and concurrently'] = b = []
    for c in ('', ' CONCURRENTLY') * 3: s = time.perf_counter(); w.run(NEW.replace(' CONCURRENTLY', c)); b.append(round(time.perf_counter() - s, 2)); w.run('DROP INDEX chats_user_started')
    o['stopped builds'] = {}
    for stop in (50, 250):
        w.run(f'SET statement_timeout = {stop}'); e = refused(NEW); w.run('RESET statement_timeout'); o['stopped builds'][stop] = [e, w.rows("SELECT indisvalid, indisready, pg_relation_size(indexrelid) / 8192 FROM pg_index WHERE indexrelid = to_regclass('chats_user_started')")]; w.run('DROP INDEX IF EXISTS chats_user_started')
    w.run(NEW); p = [int(r[0].strip('()').split(',')[0]) for r in w.rows('SELECT ctid::text FROM chats WHERE user_id = 778 ORDER BY started_at DESC LIMIT 20')]; o['table pages of the 20'] = [len(set(p)), 1 + sum(a != b for a, b in zip(p, p[1:]))]
    # 5: a join brings every message of the 20 chats
    o['join, rows'] = w.one(f'SELECT COUNT(*) FROM ({fill(LIST, 778)}) c JOIN messages m ON m.chat_id = c.id')
    # 6: an index on the day
    o['index on the cast'] = refused('CREATE INDEX messages_day ON messages ((sent_at::date))'); w.run("CREATE INDEX messages_day ON messages (((sent_at AT TIME ZONE 'UTC')::date))"); w.run('ANALYZE messages')
    o['by the day index'] = case("SELECT sender, SUM(tokens) FROM messages\nWHERE (sent_at AT TIME ZONE 'UTC')::date = '2026-03-02' GROUP BY sender"); o['old form with the day index'] = w.count(fill(DAY, '2026-03-02'))['pages']; w.run('DROP INDEX messages_day')
    # 7: everything in one query
    o['25,000 at once'] = case(fill(OFFSET, 0).replace('LIMIT 50 OFFSET 0', 'LIMIT 25000'))
    # what an ordinary role may see and do
    w.run('CREATE ROLE app LOGIN'); w.run('GRANT SELECT ON ALL TABLES IN SCHEMA public TO app'); c = w.connect(); c.execute('SET ROLE app'); o['reset by app'] = refused('SELECT pg_stat_statements_reset()', c)
    o['texts seen by app'] = c.execute('SELECT DISTINCT query FROM pg_stat_statements LIMIT 3').fetchall(); c.close()


def do_round2():
    """Second review: what other large accounts gain, and the export with its rows fetched by a program."""
    indexes(START); o = out['round2'] = {}; o['largest accounts'] = big = w.rows('SELECT user_id, COUNT(*) FROM chats GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 5')
    us = [u for u, _ in big if u != 778][:2]; o['before'] = {u: case(fill(LIST, u)) for u in us}; w.run(NEW); w.run('DROP INDEX CONCURRENTLY chats_user'); o['after'] = {u: case(fill(LIST, u)) for u in us}
    o['timezone'] = w.one('SHOW timezone'); q = hour(); o['calls in the hour'] = {u: sum(x == ('start', u) for x in q) for u in us}
    c = app(); f = {4: [], 32: []}
    for _ in range(7):
        for mem in f: c.execute(f"SET work_mem = '{mem}MB'"); s = time.perf_counter(); n = len(c.execute(TITLES).fetchall()); f[mem].append(round((time.perf_counter() - s) * 1000)); assert n == 766477
    o['fetched, ms at the program'] = f; w.rows('SELECT pg_stat_statements_reset()')
    for _ in range(5): c.execute(TITLES).fetchall()
    o['fetched, server ms, 32 MB'] = w.one("SELECT mean_exec_time FROM pg_stat_statements WHERE query LIKE 'SELECT c.title%'"); c.execute("SET work_mem = '4MB'"); w.rows('SELECT pg_stat_statements_reset()')
    for _ in range(5): c.execute(TITLES).fetchall()
    o['fetched, server ms, 4 MB'] = w.one("SELECT mean_exec_time FROM pg_stat_statements WHERE query LIKE 'SELECT c.title%'"); c.close()
    w.run('SET track_io_timing = on'); o['file time'] = {}
    for mem in (4, 32): w.run(f"SET work_mem = '{mem}MB'"); o['file time'][mem] = [re.findall(r'I/O Timings:.*|Execution Time.*', chr(10).join(r[0] for r in w.rows('EXPLAIN (ANALYZE, TIMING OFF) ' + TITLES))) for _ in range(3)]
    w.run('RESET work_mem'); w.run('RESET track_io_timing')


def do_polish():
    """How the pages of the screens divide (visits to the index and to the table), the memory just below the size of the dict, and the settings that log a sample."""
    indexes(START); o = out['polish'] = {}; k1 = out['cases']['export']['last row of screen 499']
    def part(sql):
        t = [int(r[0].strip('()').split(',')[0]) for r in w.rows('SELECT ctid::text FROM (' + sql.replace('SELECT id, sent_at, body', 'SELECT ctid') + ') x')]; c = w.count(sql)['pages']
        return {'pages': c, 'table visits': 1 + sum(a != b for a, b in zip(t, t[1:])), 'table pages': len(set(t))}
    key1 = [str(x) for x in w.rows(fill(OFFSET, 0))[-1][:2]][::-1]
    o['screen 1, offset'] = part(fill(OFFSET, 0)); o['screen 1, keyset form'] = part(fill(KEYSET, 'infinity', 0)); o['screen 2, keyset'] = part(fill(KEYSET, key1[0], int(key1[1]))); o['screen 500, keyset'] = part(fill(KEYSET, *k1))
    o['first 25,000'] = part(fill(OFFSET, 0).replace('LIMIT 50 OFFSET 0', 'LIMIT 25000')); o['index height'] = w.rows("SELECT relpages FROM pg_class WHERE relname = 'messages_sent'")
    for mem in (28, 29, 30, 31, 32): w.run(f"SET work_mem = '{mem}MB'"); c = w.count(TITLES); o[f'{mem} MB'] = c['spilled pages']
    w.run('RESET work_mem'); o['settings'] = w.rows("SELECT name, setting, unit, context, short_desc FROM pg_settings WHERE name IN ('log_min_duration_sample', 'log_statement_sample_rate', 'log_min_duration_statement')")


def hour():
    """The recorded hour: the same list of requests every time."""
    r = random.Random(6); users = [x[0] for x in w.rows('SELECT DISTINCT user_id FROM chats WHERE user_id <> 778 ORDER BY 1')]
    q = [('start', 778)] * 400 + [('start', u) for u in r.choices(users, k=19600)] + [('day', '2026-03-02')] + [('month', None)]; r.shuffle(q)
    k = r.randrange(len(q)); return q[:k] + [('export', None)] + q[k:]


def replay(q, fixed=()):
    """Runs the hour and returns the view, largest total first, with the statements named. fixed: which repairs the application has."""
    c = app(); x = c.cursor(); w.rows('SELECT pg_stat_statements_reset()'); trips = 0; t0 = time.perf_counter()
    def ask(s, a=None): nonlocal trips; trips += 1; return x.execute(s, a).fetchall()
    for kind, v in q:
        if kind == 'start':
            if 'one' in fixed: ask(ONE, [v])
            else:
                for chat in ask(LIST, [v]): ask(LAST, [chat[0]])
        elif kind == 'day': ask(RANGE, [v, str(int(v[:4])) + v[4:8] + f'{int(v[8:]) + 1:02d}']) if 'range' in fixed else ask(DAY, [v])
        elif kind == 'export':
            key = (datetime.datetime(9999, 1, 1, tzinfo=datetime.timezone.utc), 0)
            for s in range(500): r = ask(KEYSET, key) if 'keyset' in fixed else ask(OFFSET, [50 * s]); key = (r[-1][1], r[-1][0])
        elif 'memory' in fixed:
            with c.transaction(): x.execute("SET LOCAL work_mem = '32MB'"); ask(TITLES)
        else: ask(TITLES)
    wall = time.perf_counter() - t0; c.close(); L = []
    for calls, pages, rows, temp, total, mean, mn, mx, sql in w.rows("SELECT calls, shared_blks_hit + shared_blks_read, rows, temp_blks_written, total_exec_time, mean_exec_time, min_exec_time, max_exec_time, query FROM pg_stat_statements WHERE query LIKE 'SELECT%' AND query NOT LIKE '%pg_stat%' ORDER BY total_exec_time DESC"):
        L.append({'key': next(v for k, v in KEYS.items() if k in sql), 'calls': calls, 'pages': int(pages), 'rows': rows, 'temp written': int(temp), 'total ms': round(total), 'mean ms': round(mean, 3), 'min ms': round(mn, 3), 'max ms': round(mx, 2), 'query': sql})
    return {'statements': L, 'round trips': trips, 'wall s': round(wall, 1), 'pages': sum(s['pages'] for s in L), 'total ms': sum(s['total ms'] for s in L)}


def do_hour():
    indexes(START); q = hour(); o = out['hour'] = {'opens': 20000, 'of them 778': 400}
    o['before'] = [replay(q) for _ in range(3)]
    o['only 778'] = [replay([x for x in q if x == ('start', 778)]) for _ in range(3)]; o['only the others'] = [replay([x for x in q if x[0] == 'start' and x[1] != 778]) for _ in range(3)]
    # the server's messages: the same requests, every statement of 2 ms or more
    w.run("ALTER SYSTEM SET log_min_duration_statement = '2ms'"); w.run('SELECT pg_reload_conf()'); time.sleep(.5); n = len(w.log()); replay([('start', u) for _, u in q[:60] if _ == 'start'] + [('start', 778)] * 3); time.sleep(.3); o['log'] = w.log()[n:]
    w.run('ALTER SYSTEM RESET log_min_duration_statement'); w.run('SELECT pg_reload_conf()')
    w.run(NEW); w.run('DROP INDEX CONCURRENTLY chats_user'); fixed = []; o['1 index'] = [replay(q)]
    o['only 778, index'] = [replay([x for x in q if x == ('start', 778)]) for _ in range(3)]; o['only the others, index'] = [replay([x for x in q if x[0] == 'start' and x[1] != 778]) for _ in range(3)]
    for k, name in (('one', '2 one query'), ('range', '3 range'), ('keyset', '4 keyset'), ('memory', '5 memory')): fixed.append(k); o[name] = [replay(q, fixed)]


def do_exercise():
    indexes(START); import pandas as pd
    o = out['exercise'] = {}; df = pd.DataFrame({'chat_id': [500025, 77, None]}); o['pandas'] = [str(df.chat_id.dtype), repr(df.chat_id[0].item())]
    q = 'SELECT sender, body FROM messages\nWHERE chat_id = %s ORDER BY sent_at'; c = app(); w.rows('SELECT pg_stat_statements_reset()')
    ids = [r[0] for r in w.rows('SELECT id FROM chats WHERE id % 71993 = 25')]; o['n ids'] = len(ids)
    for i in ids: c.execute(q, [float(i)]).fetchall()
    o['line'] = w.rows("SELECT calls, shared_blks_hit + shared_blks_read, round(total_exec_time), query FROM pg_stat_statements WHERE query LIKE 'SELECT sender, body%'"); c.close()
    o['before'] = case(fill(q, 0).replace('chat_id = 0', "chat_id = '500025'::float8")); o['after'] = case(fill(q, 500025))


def do_view():
    """The commands of the page, run as printed."""
    indexes(START); o = out['view'] = {}; replay(hour())
    o['sql'] = '''SELECT calls,
       shared_blks_hit + shared_blks_read AS pages,
       round(total_exec_time) AS total_ms,
       round(mean_exec_time::numeric, 3) AS mean_ms,
       query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 5'''; o['rows'] = w.rows(o['sql'])
    # a message arrives between two screens
    c = w.connect(); c.autocommit = False; a = [r[0] for r in c.execute(OFFSET, [0]).fetchall()]
    c.execute("INSERT INTO messages (id, chat_id, sender, body, tokens, sent_at) VALUES (10000001, 1, 'user', 'new', 1, '2026-06-01')"); b = [r[0] for r in c.execute(OFFSET, [50]).fetchall()]; c.rollback()
    o['shown twice'] = [i for i in a if i in b]; o['last of screen 1'] = a[-1]
    c.execute("SET LOCAL work_mem = '128MB'"); o['inside'] = c.execute('SHOW work_mem').fetchone()[0]; c.commit(); o['after commit'] = c.execute('SHOW work_mem').fetchone()[0]; c.commit(); c.close()
    w.run("ALTER ROLE CURRENT_USER SET statement_timeout = '10s'"); c = w.connect(); o['timeout'] = c.execute('SHOW statement_timeout').fetchone()[0]; c.close()


t0 = time.time(); w = World('pg_big', 55406, '~/kb_data/db/lessons/l6', more={'shared_preload_libraries': 'pg_stat_statements'})
try:
    w.run('CREATE EXTENSION pg_stat_statements')
    for p in parts: globals()['do_' + p](); print(p, round(time.time() - t0), 's', flush=True)
finally: w.remove()
json.dump(out, open(OUT, 'w'), indent=1, default=str)
