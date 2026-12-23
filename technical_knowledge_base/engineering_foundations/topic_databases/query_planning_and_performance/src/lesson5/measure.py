"""Every number of lesson 5 (The query planner) and the plans of its lab, from PostgreSQL 18.7 on a private copy of the world's big tables. About three minutes.
  ~/kb_data/db/env/bin/python -B measure.py [part ...]     parts: plan stats joins curve export evals kinds lab before after right like (default: all, in this order); writes l5.json beside this file
Always starts from a fresh copy, so that every "before" uses the statistics stored in the template (they repeat exactly); `after` and `right` come last, because they change them (`right` needs `after`). `before` and `after` also time their plan with cold caches.
Pages are visits (hit + read) and repeat exactly; times are medians on a shared computer: rough. The server is this lesson's own (port 55405, ~/kb_data/db/lessons/l5); its copy is deleted at the end."""
import glob, json, os, re, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
from dbw import World
OUT = HERE + '/l5.json'; out = json.load(open(OUT)) if os.path.exists(OUT) else {}
parts = sys.argv[1:] or ['plan', 'stats', 'joins', 'curve', 'export', 'evals', 'kinds', 'lab', 'before', 'after', 'right', 'like']
BIG = json.load(open(HERE + '/../../../src/world/runs/big.json'))['lesson 5']
FROM = "FROM users\nJOIN chats ON chats.user_id = users.id\nJOIN messages ON messages.chat_id = chats.id\nWHERE city = 'New York' AND country = 'United States'"
NY = 'SELECT SUM(tokens)\n' + FROM     # the puzzle of the first draft, kept for the aside: with every estimate right the planner returns to the nested loop
WHERE = "city IN ('New York', 'Los Angeles') AND country = 'United States'"
PUZ = "SELECT SUM(tokens)\nFROM users\nJOIN chats ON chats.user_id = users.id\nJOIN messages ON messages.chat_id = chats.id\nWHERE city IN ('New York', 'Los Angeles')\n  AND country = 'United States'\n  AND sender = 'assistant'"
ONE = 'SELECT SUM(tokens) FROM messages WHERE chat_id = 500025'
CASES = ["city = 'Berlin'", "country = 'Germany'", "city = 'Berlin' AND country = 'Germany'", "city = 'New York' AND country = 'United States'", "city = 'Paris' AND country = 'Germany'", WHERE]
w = None


def only(*join):
    """Leave one join method on; every other statement starts from RESET ALL."""
    w.run('RESET ALL')
    for j in ('nestloop', 'hashjoin', 'mergejoin'):
        if join and j not in join: w.run(f'SET enable_{j} = off')


def plan(sql, options='ANALYZE, TIMING OFF, SUMMARY OFF', n=2):
    """The plan as psql prints it (the n-th run), without the planning lines about catalog pages."""
    for _ in range(n): r = w.rows(f'EXPLAIN ({options}) {sql}')
    t = '\n'.join(x[0] for x in r); return t.split('\nPlanning:')[0]


def price(sql):
    """Total cost of the plan without running it; refuses a plan that uses a method that was switched off."""
    t = '\n'.join(x[0] for x in w.rows('EXPLAIN ' + sql)); assert 'Disabled' not in t, t
    return {'cost': float(re.search(r'\.\.([\d.]+) rows', t).group(1)), 'plan': t}


def ms(sql, n=5): return round(statistics.median(float(w.rows('EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF) ' + sql)[-1][0].split()[2]) for _ in range(n)), 1)
def short(c): return {k: c[k] for k in ('rows', 'estimate', 'cost', 'pages', 'nodes', 'spilled pages')}
def pairs(): return {c: {'estimate': (x := w.count('SELECT * FROM users WHERE ' + c))['estimate'], 'true': x['rows']} for c in CASES}
def share(col, val): return w.one("SELECT f FROM pg_stats, unnest(most_common_vals::text::text[], most_common_freqs) u(v, f) WHERE tablename = 'users' AND attname = %s AND v = %s", [col, val])


def do_plan():
    o = out['plan'] = {'24 messages': plan(ONE), 'as printed by EXPLAIN': '\n'.join(x[0] for x in w.rows('EXPLAIN ' + ONE))}
    o['users'] = price('SELECT * FROM users'); o['users in Berlin'] = price("SELECT * FROM users WHERE city = 'Berlin'")
    o['size'] = w.rows("SELECT relname, relpages, reltuples::bigint FROM pg_class WHERE relname IN ('users', 'chats', 'messages') ORDER BY 1")
    o['size of the index'] = w.one("SELECT relpages FROM pg_class WHERE relname = 'messages_chat_id'"); w.run('SET enable_indexscan = off'); o['24 messages, bitmap scan'] = plan(ONE); w.run('SET enable_bitmapscan = off'); o['24 messages, sequential scan'] = plan(ONE); w.run('RESET ALL')


def do_stats():
    o = out['stats'] = {'pairs': pairs(), 'share of Berlin': share('city', 'Berlin'), 'share of Germany': share('country', 'Germany'), 'share of New York': share('city', 'New York'), 'share of the United States': share('country', 'United States')}
    o['distinct values'] = {f'{a}.{b}': c for a, b, c in w.rows("SELECT tablename, attname, n_distinct FROM pg_stats WHERE tablename IN ('users', 'chats', 'messages')")}
    o['distinct chats in messages, true'] = w.one('SELECT COUNT(DISTINCT chat_id) FROM messages'); o['distinct users in chats, true'] = w.one('SELECT COUNT(DISTINCT user_id) FROM chats')
    o['cities: value, share'] = w.rows("SELECT v, f FROM pg_stats, unnest(most_common_vals::text::text[], most_common_freqs) u(v, f) WHERE tablename = 'users' AND attname = 'city' LIMIT 8")
    o['cities, true'] = w.rows('SELECT city, COUNT(*) FROM users GROUP BY 1 ORDER BY 2 DESC LIMIT 8')
    o['started_at bounds 0 to 14'] = [str(x[0]) for x in w.rows("SELECT unnest(histogram_bounds::text::timestamptz[]) FROM pg_stats WHERE tablename = 'chats' AND attname = 'started_at' LIMIT 15")]
    o['bounds'] = w.one("SELECT array_length(histogram_bounds::text::text[], 1) FROM pg_stats WHERE tablename = 'chats' AND attname = 'started_at'")
    o['chats before 9 April 2025'] = short(w.count("SELECT * FROM chats WHERE started_at < '2025-04-09'"))
    o['target'] = w.one('SHOW default_statistics_target')


def do_joins():
    o = out['joins'] = {'users with id <= k': {}}
    for k in (1, 10, 100, 1000, 10000):
        q = f'SELECT user_name, title FROM users JOIN chats ON chats.user_id = users.id WHERE users.id <= {k}'; r = {}
        only(); r['chosen'] = short(w.count(q))
        for name, j in (('nested loop', 'nestloop'), ('hash join', 'hashjoin')): only(j); assert 'Disabled' not in plan(q, 'COSTS OFF', 1); r[name] = short(w.count(q))
        o['users with id <= k'][k] = r
    q = 'SELECT chats.id, title, COUNT(*)\nFROM chats JOIN messages ON messages.chat_id = chats.id\nGROUP BY chats.id'; only(); m = o['messages per chat'] = {'sql': q, 'chosen': short(w.count(q)), 'plan': plan(q)}
    only('hashjoin'); m['hash join'] = short(w.count(q)); m['hash join, plan'] = plan(q); only()


def lookup(q):
    """The price of one visit of messages through its index inside a nested loop, for as many chats as the statistics in force expect. The planner prices a repeated visit by the
    number of repeats, so it is read from a plan with nested loops only: (price of the loop - price of its outer side) / outer rows."""
    only('nestloop'); t = price(q)['plan']; only(); n = [list(map(float, x)) for x in re.findall(r'\.\.([\d.]+) rows=(\d+)', t)]; return (n[1][0] - n[2][0]) / n[2][1]


def prices(o, q=PUZ):
    """Both plans under the same statistics. The one that the planner does not choose: the hash join by switching nested loops off; the nested loop by hand from its parts, since no switch
    keeps the first join a hash join and the second a loop. `before` checks this sum against the price that EXPLAIN prints there."""
    only('hashjoin'); h = o['hash join'] = price(q); only(); n = [list(map(float, x)) for x in re.findall(r'\.\.([\d.]+) rows=(\d+)', h['plan'])]
    chats = list(map(float, re.findall(r'Hash Join.*?\.\.([\d.]+) rows=(\d+)', h['plan'])[1])); rows = n[1][1]; per = lookup(q)
    o['nested loop, from its parts'] = {'price of the chats': chats[0], 'chats': chats[1], 'price of one visit': round(per, 4), 'rows': rows, 'cost': round(chats[0] + chats[1] * per + rows * .0025 + .01, 2)}


def do_before():
    o = out['before'] = {'sql': PUZ, 'plan': plan(PUZ), 'count': short(w.count(PUZ)), 'ms, warm': ms(PUZ)}; prices(o)
    assert abs(o['nested loop, from its parts']['cost'] - o['count']['cost']) < 1, (o['nested loop, from its parts'], o['count'])


def do_after():
    o = out['after'] = {}
    w.run('ANALYZE users'); o['control: ANALYZE alone'] = {'pairs': pairs(), 'count': short(w.count(PUZ))}
    w.run('CREATE STATISTICS users_place (dependencies) ON city, country FROM users'); w.run('ANALYZE users'); o['our own sample'] = {'pairs': pairs(), 'count': short(w.count(PUZ))}
    o['dependencies'] = w.one("SELECT dependencies::text FROM pg_stats_ext WHERE statistics_name = 'users_place'")
    # the world's recorded sample (it has no Los Angeles: that share, 12,203, is from a sample that this script drew): put the recorded shares back, so that the prices below belong to the plan that numbers.json records
    want = {('city', 'Los Angeles'): 12203, ('city', 'Berlin'): 3547, ('city', 'New York'): 24247, ('city', 'Paris'): 3077, ('country', 'Germany'): 5877}
    for col in ('city', 'country'):
        v = w.rows(f"SELECT v, f FROM pg_stats, unnest(most_common_vals::text::text[], most_common_freqs) u(v, f) WHERE tablename = 'users' AND attname = '{col}'")
        v = sorted(((a, round(want[(col, a)] * .3) / 30000 if (col, a) in want else b) for a, b in v), key=lambda x: -x[1])
        w.rows("SELECT pg_restore_attribute_stats('schemaname', 'public', 'relname', 'users', 'attname', %s::text, 'inherited', false, 'most_common_vals', %s::text, 'most_common_freqs', %s::real[])", [col, '{' + ','.join(f'"{a}"' for a, _ in v) + '}', [b for _, b in v]])
    o['pairs'] = pairs(); assert all(o['pairs'][c]['estimate'] == BIG['estimates with extended statistics'][c]['estimate'] for c in CASES[:-1]), o['pairs']
    like = "city LIKE 'New Yor%' AND country = 'United States'"; o['LIKE'] = {k: w.count('SELECT * FROM users WHERE ' + like)[k] for k in ('estimate', 'rows')}
    o.update({'plan': plan(PUZ), 'count': short(w.count(PUZ)), 'ms, warm': ms(PUZ)}); prices(o); o['export'] = {'plan': plan(EXPORT, 'ANALYZE, SUMMARY OFF', 3), 'count': short(w.count(EXPORT))}; assert o['count']['pages'] == 167375, o['count']


def do_right():
    """The control: every estimate of the puzzle right. The real numbers of different values go in by hand, on top of the statistics on (city, country)."""
    w.run('ALTER TABLE messages ALTER chat_id SET (n_distinct = %d)' % out['stats']['distinct chats in messages, true']); w.run('ALTER TABLE chats ALTER user_id SET (n_distinct = %d)' % out['stats']['distinct users in chats, true']); w.run('ANALYZE messages'); w.run('ANALYZE chats')
    o = out['right'] = {'plan': plan(PUZ), 'count': short(w.count(PUZ))}; prices(o); assert o['count']['pages'] == 167375, o
    o['New York alone'] = {'plan': plan(NY), 'count': short(w.count(NY))}; prices(o['New York alone'], NY)


def cold(name):
    """One plan of the puzzle, five times: with the server's memory empty and the files dropped from the operating system's cache (posix_fadvise), then once more, warm."""
    r = out.setdefault('cold', {})[name] = []
    for _ in range(5):
        w.run('CHECKPOINT'); w.stop(); os.sync()
        for f in glob.glob(w.data + '/base/*/*'): fd = os.open(f, os.O_RDONLY); os.fsync(fd); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
        w.start(); one = {}
        for state in ('cold', 'warm'):
            x = '\n'.join(a[0] for a in w.rows('EXPLAIN (ANALYZE, TIMING OFF) ' + PUZ)); assert ('Nested Loop' in x) == (name == 'nested loop')
            one[state] = {'ms': float(re.search(r'Execution Time: ([\d.]+)', x).group(1)), 'buffers': re.search(r'Buffers: (.*)', x).group(1)}
        r.append(one)


EXPORT = "SELECT user_name, sent_at, body\nFROM users\nJOIN chats ON chats.user_id = users.id\nJOIN messages ON messages.chat_id = chats.id\nWHERE city = 'Berlin' AND country = 'Germany'\nORDER BY sent_at"


def do_curve():
    """The price of the hash join against the number of chats expected: the puzzle's query with users.id <= k in place of the cities, statistics of the template. `part` is the price without finding
    the chats: reading the messages, the dict, the spill. Also the price of a merge join for the puzzle, and why pages per user fall in the table of section 6."""
    o = out['curve'] = {'points': []}; only('hashjoin')
    for k in (100, 1000, 2500, 5000, 7500, 10000, 12500, 14387, 15000, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 17000, 18000, 20000, 25000, 30000, 36450, 40000):
        t = price(f"SELECT SUM(tokens) FROM users JOIN chats ON chats.user_id = users.id JOIN messages ON messages.chat_id = chats.id WHERE users.id <= {k} AND sender = 'assistant'")
        h = re.findall(r'Hash Join.*?\.\.([\d.]+) rows=(\d+)', t['plan']); o['points'].append([int(h[1][1]), round(t['cost'] - float(h[1][0]), 2)])
    only('mergejoin', 'hashjoin'); w.run('SET enable_hashjoin = off'); o['merge join only'] = [x[0] for x in w.rows('EXPLAIN ' + PUZ)]; only()
    o['most chats among the first 1,000 users'] = w.rows('SELECT user_id, COUNT(*) FROM chats WHERE user_id <= 1000 GROUP BY 1 ORDER BY 2 DESC LIMIT 3')
    o['crossing in section 6'] = []    # [users expected, price of the loop, price of the hash join]
    for k in (100, 200, 300, 330, 350, 400, 500):
        q = f'SELECT user_name, title FROM users JOIN chats ON chats.user_id = users.id WHERE users.id <= {k}'; r = [w.count(f'SELECT * FROM users WHERE id <= {k}')['estimate']]
        for j in ('nestloop', 'hashjoin'): only(j); r.append(price(q)['cost'])
        only(); o['crossing in section 6'].append(r)
    o['correlation of messages.chat_id'] = w.one("SELECT correlation FROM pg_stats WHERE tablename = 'messages' AND attname = 'chat_id'")
    q = 'SELECT chats.id, title, COUNT(*)\nFROM chats JOIN messages ON messages.chat_id = chats.id\nGROUP BY chats.id'; o['messages per chat, ms'] = {'merge join': ms(q)}; only('hashjoin'); o['messages per chat, ms']['hash join'] = ms(q); only()
    o['per user'] = {}
    for k in (1000, 10000):
        only('nestloop'); t = plan(f'SELECT user_name, title FROM users JOIN chats ON chats.user_id = users.id WHERE users.id <= {k}'); only()
        o['per user'][k] = {'chats': w.one(f'SELECT COUNT(*) FROM chats WHERE user_id <= {k}'), 'plan': t}


def do_like():
    """Dependencies do not help LIKE: the estimate beside the shares of the same sample. And where the export's prices cross (users.id <= k in place of the city): the last number of chats with a nested loop."""
    w.run('CREATE STATISTICS IF NOT EXISTS users_place (dependencies) ON city, country FROM users'); w.run('ANALYZE users'); q = "SELECT * FROM users WHERE city LIKE 'New Yor%' AND country = 'United States'"
    o = out['like'] = {'estimate': w.count(q)['estimate'], 'rows': w.count(q)['rows'], 'share of New York': share('city', 'New York'), 'share of the United States': share('country', 'United States'), 'export: chats, top join': []}
    for k in range(17000, 26001, 500):
        t = price(EXPORT.replace("city = 'Berlin' AND country = 'Germany'", f'users.id <= {k}'))['plan']; j = re.findall(r'(Nested Loop|Hash Join|Merge Join).*?rows=(\d+)', t); o['export: chats, top join'].append([int(j[1][1]), j[0][0]])


def do_export():
    q = EXPORT
    out['export'] = {'sql': q, 'plan': plan(q, 'ANALYZE, SUMMARY OFF', 3), 'count': short(w.count(q))}


def do_evals():
    o = out['evals'] = {}; w.run('CREATE TABLE eval_results (run_id integer NOT NULL, chat_id integer NOT NULL, judge text NOT NULL, score integer NOT NULL)')
    w.run("INSERT INTO eval_results SELECT 1 + g / 150000, 1 + (g::bigint * 7919 % 1000000)::int, 'mini', 1 + g * 31 % 5 FROM generate_series(0, 749999) g")
    q = 'SELECT COUNT(*)\nFROM eval_results\nJOIN chats ON chats.id = eval_results.chat_id\nWHERE run_id = 3 AND model_id = 2'; o['sql'] = q
    for name in ('no statistics', 'after ANALYZE'):
        o[name] = {'plan': plan(q), 'count': short(w.count(q)), 'one run of the table': w.count('SELECT * FROM eval_results WHERE run_id = 3')['estimate'], 'all': w.count('SELECT * FROM eval_results')['estimate'], 'ms, warm': ms(q)}
        w.run('ANALYZE eval_results')
    d = 'DELETE FROM eval_results WHERE run_id = 3'; c = w.connect(); c.execute('BEGIN'); o['delete'] = '\n'.join(r[0] for r in c.execute('EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF) ' + d).fetchall())
    o['inside: rows left'] = c.execute('SELECT COUNT(*) FROM eval_results').fetchone()[0]; c.execute('ROLLBACK'); o['after ROLLBACK'] = c.execute('SELECT COUNT(*) FROM eval_results').fetchone()[0]; c.close()


def do_kinds():
    """The three estimates again on a copy of users, with a statistics object of the kind mcv, which lists pairs of values."""
    w.run('CREATE TABLE users_copy AS SELECT * FROM users'); w.run('ANALYZE users_copy'); o = out['kinds'] = {}; t = lambda: {c: w.count('SELECT * FROM users_copy WHERE ' + c)['estimate'] for c in CASES[2:]}
    o['no object'] = t(); w.run('CREATE STATISTICS copy_place (mcv) ON city, country FROM users_copy'); w.run('ANALYZE users_copy'); o['mcv'] = t(); w.run('DROP TABLE users_copy')
    # does autovacuum fill a statistics object by itself? A new table, autovacuum on and looking every second, and nobody runs ANALYZE
    w.run('CREATE TABLE users_copy AS SELECT * FROM users'); w.run('CREATE STATISTICS copy_place (dependencies) ON city, country FROM users_copy'); q = "SELECT COUNT(*) FROM pg_stats_ext WHERE statistics_name = 'copy_place' AND dependencies IS NOT NULL"; o['autovacuum, before'] = w.one(q)
    w.run('ALTER SYSTEM SET autovacuum_naptime = 1'); w.run('ALTER SYSTEM SET autovacuum = on'); w.rows('SELECT pg_reload_conf()'); t0 = time.time()
    while time.time() - t0 < 60 and not w.one(q): time.sleep(1)
    o['autovacuum, after'] = w.one(q); o['autoanalyze_count'] = w.one("SELECT autoanalyze_count FROM pg_stat_user_tables WHERE relname = 'users_copy'")
    w.run('ALTER SYSTEM RESET ALL'); w.rows('SELECT pg_reload_conf()'); w.run('DROP TABLE users_copy')


def do_lab():
    import lab; out['lab'] = lab.run(w, plan)


order = [p for p in ('plan', 'stats', 'joins', 'curve', 'export', 'evals', 'kinds', 'lab', 'before', 'after', 'right', 'like') if p in parts]
w = World('pg_big', 55405, '~/kb_data/db/lessons/l5')
try:
    w.run('CREATE INDEX messages_chat_id ON messages (chat_id)'); w.run('CREATE INDEX chats_user_id ON chats (user_id)')
    for p in order:
        t = time.time(); globals()['do_' + p](); p in ('before', 'after') and cold({'before': 'nested loop', 'after': 'hash join'}[p]); json.dump(out, open(OUT, 'w'), indent=1, default=str); print(p, round(time.time() - t, 1), 's', flush=True)
finally: w.remove()
