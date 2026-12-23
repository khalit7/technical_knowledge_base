"""Works the world out again by other routes. python check_world.py   (half a minute; one small server on port 55450)
1. files: numbers.json, small.sql, small.json, small_data.js, chats.json, demo.html are what the scripts write now.
2. by hand: every answer in plain Python (no SQL), in Python's SQLite, in DuckDB and in a live PostgreSQL 18.7. The page's SQLite: check_draw.mjs.
3. the templates: stopped cleanly, same columns as the small tables, primary keys only. 4. the big tables: DuckDB on the Parquet files against the counts PostgreSQL gave; the small ones made again.
5. the design: confusable numbers differ; names are no keywords. 6. the runs say what the README says. 7. no home paths, no em-dashes, no big files."""
import datetime, glob, json, os, re, sqlite3, subprocess, sys
from collections import Counter, defaultdict
import duckdb
import by_hand as H, build_numbers as N, gen_big as G
from dbw import TEMPLATES, World, plain, split, tool
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); bad = n = 0


def true(name, ok, *say):
    global bad, n
    n += 1
    if not ok: bad += 1; print('FAILS', name, *say)


# ---- 1. files
FILES = ['small.sql', 'small.json', 'small_data.js', 'chats_file/chats.json', 'numbers.json', 'demo.html']; old = {f: open(f).read() for f in FILES}
for s in ('by_hand.py', 'build_numbers.py', 'build_demo.py'): subprocess.run([sys.executable, s], check=True, capture_output=True)
for f in FILES: true(f + ' is up to date', old[f] == open(f).read())
# ---- 2. by hand, in plain Python
R = {t: [dict(zip(H.COLUMNS[t], r)) for r in rows] for t, rows in H.ROWS.items()}; U, C, D, M, B = (R[t] for t in ('users', 'chats', 'models', 'messages', 'credits'))
chat, user, model, bal = {c['id']: c for c in C}, {u['id']: u for u in U}, {m['id']: m for m in D}, {b['user_id']: b['balance'] for b in B}; owner = lambda m: chat[m['chat_id']]['user_id']; tok = [m['tokens'] for m in M if m['tokens'] is not None]
known = [m for m in M if m['tokens'] is not None]; ofchat = lambda c, rows=M: [m for m in rows if m['chat_id'] == c]; ids = lambda rows: [[m['id']] for m in rows]; A = {}
A['filter.more_than_10'] = [[m['id'], m['tokens']] for m in known if m['tokens'] > 10]; A['filter.10_or_less'] = [[m['id'], m['tokens']] for m in known if m['tokens'] <= 10]
A['null.find'] = ids(m for m in M if m['tokens'] is None); A['null.equals_null'] = []; A['null.not_equal'] = ids(m for m in known if m['tokens'] != 18); A['null.not_in_list'] = ids(m for m in known if m['tokens'] not in (18, 14))
parents = [m['reply_to'] for m in M]; A['null.not_in_empty'] = [] if None in parents else ids(m for m in M if m['id'] not in parents); A['null.not_exists'] = ids(m for m in M if m['id'] not in parents)
A['aggregate.all'] = [[len(M), len(tok), sum(tok), sum(tok) / len(tok)]]; A['aggregate.null_as_0'] = [[sum(tok) / len(M)]]
A['join.inner'] = [[user[c['user_id']]['user_name'], c['title']] for c in C]; A['join.left'] = [[u['user_name'], t] for u in U for t in ([c['title'] for c in C if c['user_id'] == u['id']] or [None])]
cn = Counter(c['user_id'] for c in C); A['join.chats_per_user'] = [[u['user_name'], max(1, cn[u['id']]), cn[u['id']]] for u in U]
A['double.right'] = [[sum(bal.values())]]; A['double.wrong'] = [[sum(bal[c['user_id']] for c in C)]]; A['double.per_user'] = [[u['user_name'], bal[u['id']] * cn[u['id']]] for u in U if cn[u['id']]]; A['double.fixed'] = [[sum(bal[u] for u in cn)]]
S = lambda rows: sum(m['tokens'] or 0 for m in rows); has = sorted({m['chat_id'] for m in M}); A['group.per_chat'] = [[c, len(ofchat(c)), S(ofchat(c))] for c in has]; A['group.having'] = [[c, S(ofchat(c))] for c in has if S(ofchat(c)) > 10]
long = [m for m in known if m['tokens'] > 10]; A['group.where_first'] = [[c, S(ofchat(c, long))] for c in sorted({m['chat_id'] for m in long})]
price = lambda m: model[chat[m['chat_id']]['model_id']]; A['cost.per_user'] = [[u['user_name'], sum(m['tokens'] * price(m)['credits_per_token'] for m in known if owner(m) == u['id'])] for u in U if any(owner(m) == u['id'] for m in M)]
A['cost.per_model'] = sorted([[d['model_name'], S(k := [m for m in known if price(m) is d]), S(k) * d['credits_per_token']] for d in D], key=lambda r: -r[2])
one = ofchat(1); A['window.running'] = [[m['id'], m['tokens'], S(one[:i + 1])] for i, m in enumerate(one)]; A['window.running_by_tokens'] = [[m['id'], m['tokens'], S(x for x in one if x['tokens'] <= m['tokens'])] for m in sorted(one, key=lambda m: (m['tokens'], m['id']))]
A['window.previous'] = [[m['id'], c, ofchat(c)[i - 1]['id'] if i else None] for c in has for i, m in enumerate(ofchat(c))]
place = lambda m, rows: (1 + sum(x['tokens'] > m['tokens'] for x in rows), 1 + len({x['tokens'] for x in rows if x['tokens'] > m['tokens']})); A['window.ranks'] = [[m['id'], m['tokens'], i + 1, *place(m, one)] for i, m in enumerate(sorted(one, key=lambda m: (-m['tokens'], m['id'])))]
top = {c: max(m['tokens'] for m in ofchat(c, known)) for c in has}; A['window.top_rank'] = [[c, m['id'], m['tokens']] for c in has for m in ofchat(c) if m['tokens'] == top[c]]; A['window.top_row_number'] = [next(r for r in A['window.top_rank'] if r[0] == c) for c in has]
A['window.top_nulls'] = [[c, *next(([m['id'], None] for m in ofchat(c) if m['tokens'] is None), next(r for r in A['window.top_rank'] if r[0] == c)[1:])] for c in has]
day = defaultdict(int)
for m in known: day[m['sent_at'][:10], owner(m)] += m['tokens']
A['steps.per_day'] = [[user[u]['user_name'], d, v] for (d, u), v in sorted(day.items())]
def below(i, depth=1): return [[i, depth]] + [r for m in M if m['reply_to'] == i for r in below(m['id'], depth + 1)]
A['tree.down'] = sorted(below(1)); up, at = [], 6
while at: up.append([at, len(up) + 1]); at = M[at - 1]['reply_to']
A['tree.up'] = up; karim = day['2026-03-03', 2]; A['write.upsert'] = [[karim + 16]]; A['write.upsert_retried'] = [[karim + 16 + 16]]; due = 16 * model[chat[4]['model_id']]['credits_per_token']; A['write.charge_twice'] = [[bal[2] - 2 * due]]; A['write.charge_once'] = [[1, due]]; A['model.lost_user'] = [['Lucia', 'Madrid']]; A['model.move'] = [[sum(owner(m) == 1 for m in M), 1]]
W = H.WIDE; name = lambda r: r[5]; A['wide.update'] = sorted({(name(r), 'Hamburg' if r[0] <= 4 else r[6]) for r in W if name(r) == 'Emma'}); A['wide.update'] = [list(r) for r in A['wide.update']]; A['wide.insert'] = [[sum(name(r) == 'Oskar' for r in W)]]; A['wide.delete'] = [[sum(name(r) == 'Lucia' and r[0] != 5 for r in W)]]; A['wide.split'] = [[len({r[i] for r in W}) for i in (5, 4, 8)]]; A['wide.repeats'] = [[k, v] for k, v in sorted(Counter(map(name, W)).items())]
ask = [(k, s, a) for k, _, s, a, _ in H.ASK] + [(k, s, a) for k, s, a, _ in H.WIDE_ASK]; true('every question has a second route', set(A) == {k for k, _, _ in ask}); flat = lambda rows: [[plain(v) for v in r] for r in rows]
for k, s, a in ask: true('plain Python ' + k, A[k] == a, A[k], a)
NOFK = H.SMALL_SQL.replace(' REFERENCES messages(id)', '')                         # DuckDB checks a table's reference to itself row by row and refuses the insert
for engine in ('SQLite', 'DuckDB'):
    for k, s, a in ask:
        c = sqlite3.connect(':memory:') if engine == 'SQLite' else duckdb.connect()
        if engine == 'DuckDB': c.execute("SET timezone = 'UTC'")
        for q in split((H.SMALL_SQL if engine == 'SQLite' else NOFK) + (H.WIDE_SQL if k.startswith('wide') else '')) + split(s): r = c.execute(q)
        want = H.ENGINES[k]['SQLite, DuckDB'] if k in H.ENGINES else a; got = flat(r.fetchall()); true(f'{engine} {k}', got == want, got)
rec = json.load(open('runs/recorded.json'))
with World('blank', 55450, '~/kb_data/db/review_work/world/check') as w:
    for k, s, a in ask:
        w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public'); w.run(H.SMALL_SQL + (H.WIDE_SQL if k.startswith('wide') else '')); r = w.record(s); true('PostgreSQL ' + k, r[-1].get('rows') == a, r[-1]); true('recorded ' + k, rec[k] == {'sql': s, 'pg': r})
    w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public'); w.run(H.SMALL_SQL + H.CHARGES); s = open('retry.sql').read(); w.run(s); w.run(s); true('retry.sql twice charges once', w.one('SELECT balance FROM credits WHERE user_id = 2') == 58)
    shape = "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns WHERE table_schema = 'public' AND table_name <> 'charges' ORDER BY table_name, ordinal_position"; small = w.rows(shape)
    words = {x for t, c in H.COLUMNS.items() for x in [t, *c]} | {'charges', 'message_id', 'amount', 'daily_usage', 'used_on'}; true('no name is a PostgreSQL keyword', not w.rows('SELECT word FROM pg_get_keywords() WHERE word = ANY(%s)', [list(words)]))
w.remove()
# ---- 3. templates
for t in ('pg_small', 'pg_big'): true(t + ' was stopped cleanly', re.search(r'cluster state:\s+shut down\n', tool('pg_controldata', f'{TEMPLATES}/{t}').stdout) is not None); true(t + ' is not running', not os.path.exists(f'{TEMPLATES}/{t}/postmaster.pid'))
with World('pg_small', 55450, '~/kb_data/db/review_work/world/check') as w:
    true('same columns as the small tables', w.rows(shape) == small); true('primary keys only', {r[0] for r in w.rows("SELECT indexname FROM pg_indexes WHERE schemaname = 'public'")} == {t + '_pkey' for t in H.COLUMNS}); raw = G.make(*G.SIZES['small'])['messages']
    got = w.rows('SELECT COUNT(*), SUM(chat_id), SUM(COALESCE(reply_to, 0)), SUM(tokens), COUNT(tokens) FROM messages')[0]; k = raw['tokens'] >= 0; true('pg_small is what gen_big.py makes', tuple(map(int, got)) == (len(k), raw['chat_id'].sum(), raw['reply_to'].sum(), raw['tokens'][k].sum(), k.sum()), got)
    true('replies come later, in the same chat', w.one('SELECT COUNT(*) FROM messages m JOIN messages p ON p.id = m.reply_to WHERE p.chat_id <> m.chat_id OR p.id >= m.id') == 0)
w.remove()
# ---- 4. the big tables: DuckDB on Parquet against PostgreSQL's counts
V = json.load(open('runs/big.json')); F = V['shape']; L4, L5, L6 = V['lesson 4'], V['lesson 5'], V['lesson 6']; d = duckdb.connect(); d.execute('SET threads = 5')
for t in H.COLUMNS: d.execute(f"CREATE VIEW {t} AS SELECT * FROM '{TEMPLATES}/parquet/{t}.parquet'"); true('rows of ' + t, d.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] == V['rows'][t])
D1 = lambda s: d.execute(s).fetchone()[0]; same = lambda name, s, v: true('Parquet: ' + name, D1(s) == v, D1(s), v)
same('sum of tokens', 'SELECT SUM(tokens) FROM messages', F['sum of tokens']); same('no count', 'SELECT COUNT(*) FROM messages WHERE tokens IS NULL', F['replies without a token count']); same('empty chats', 'SELECT COUNT(*) FROM chats ANTI JOIN messages ON chat_id = chats.id', F['chats without a message']); same('longest chat', 'SELECT MAX(c) FROM (SELECT COUNT(*) c FROM messages GROUP BY chat_id)', F['longest chat'])
same('heaviest user', 'SELECT mode(user_id) FROM chats', F['heaviest user']); same('its chats', f"SELECT COUNT(*) FROM chats WHERE user_id = {F['heaviest user']}", F['chats of the heaviest user']); same('users without a chat', 'SELECT COUNT(*) FROM users ANTI JOIN chats ON user_id = users.id', F['users without a chat']); same('refund', "SELECT COUNT(*) FROM messages WHERE body ILIKE '%refund%'", F['messages with the word refund'])
same('answered twice', "SELECT COUNT(*) FROM (SELECT reply_to FROM messages WHERE sender = 'assistant' GROUP BY 1 HAVING COUNT(*) > 1)", F['messages answered twice']); same('the chat of lesson 4', f"SELECT COUNT(*) FROM messages WHERE chat_id = {L4['the chat']}", 24)
for c, v in L5['estimates'].items(): same(c, 'SELECT COUNT(*) FROM users WHERE ' + c, v['true'])
true('each city has one country', D1('SELECT MAX(c) FROM (SELECT COUNT(DISTINCT country) c FROM users GROUP BY city)') == 1)
# ---- 5. the design, and 6. what the README says about the runs
v = {k: a for k, _, a in ask}; diff = lambda name, *x: true('different: ' + name, len(set(x)) == len(x), x)
diff('rows of joins and tables', len(U), len(C), len(M), len(v['join.left'])); g0 = lambda k: v[k][0]; diff('sums of balances', *(g0(k)[0] for k in ('double.right', 'double.wrong', 'double.fixed')))
count, counted, total, mean = g0('aggregate.all'); LIMIT = 10; per = [r[2] for r in v['group.per_chat']]; true('every threshold is the same', {int(x) for _, q, _ in ask for x in re.findall(r'(?:tokens|SUM\(tokens\)) (?:>|<=) (\d+)', q)} == {LIMIT})
diff('counts, sum, averages, threshold', count, counted, total, mean, g0('aggregate.null_as_0')[0], LIMIT); diff('tokens per chat', total, *per); diff('credits per user', *(r[1] for r in v['cost.per_user'])); diff('credits and tokens per model', *(x for r in v['cost.per_model'] for x in r[1:]))
true('no message has as many tokens as its id, or as there are counts or rows', all(m['tokens'] not in (m['id'], count, counted, mean, LIMIT) for m in M)); diff('upsert', karim, *(g0(k)[0] for k in ('write.upsert', 'write.upsert_retried'))); L0 = H.LOST; diff('retry', bal[2], bal[2] - due, g0('write.charge_twice')[0])
diff('lost update', *L0.values()); true('lost update adds up', L0['start'] == bal[2] and L0['one after the other'] == L0['start'] - L0['first request'] - L0['second request'] and L0['the second write wins'] == L0['start'] - L0['second request'] and L0['the first write wins'] == L0['start'] - L0['first request'])
z = V['sizes']['messages']['pages']; true('sequential scan reads every page', L4['without an index']['pages'] == z); true('by index: its levels and the table pages', L4['with an index on chat_id']['pages'] == L4['B-tree of messages_chat_id']['levels'] + L4['on how many table pages'] == 12); true('index only', L4['tokens of the chat, tokens in the index']['pages'] == 4 and L4['tokens of the chat, tokens in the index']['heap fetches'] == 0)
P = L5['estimates']; c = {k: P[k]['estimate'] / 1e5 for k in P}; true('the planner multiplies', abs(c["city = 'Berlin'"] * c["country = 'Germany'"] - c["city = 'Berlin' AND country = 'Germany'"]) < 2e-5); true('pages after the better estimate', L5['tokens of New York, before']['pages'] > 9 * L5['tokens of New York, after']['pages']); true('latest 20 chats', L6['the same, index on user_id and started_at']['pages'] < 20 < 5000 < L6['latest 20 chats of the heaviest user, index on user_id']['pages'])
X = json.load(open('runs/sessions.json')); ends = {k: r['balance at the end'] for k, r in X.items()}; true('sessions', ends == {'lost update, READ COMMITTED': 60, 'lost update, REPEATABLE READ': 40, 'one statement each, READ COMMITTED': 10, 'SELECT FOR UPDATE, READ COMMITTED': 10, 'deadlock': 91}, ends); true('errors', [s['code'] for r in X.values() for s in r['steps'] if 'code' in s] == ['40001', '40P01'])
K = json.load(open('runs/crash.json')); true('crash', K['the default']['committed rows lost'] == 0 == K['fsync=off']['committed rows lost'] and K['the default']["in the table's file after the kill"]['rows'] == 0 and all((r['committed rows lost'] > 0) and r['bytes of log not yet written out at the kill'] > 0 and r['the rows kept are the first ones'] for r in K['synchronous_commit=off, three tries'] + [K['synchronous_commit=off, 30,000 commits']]))
g = json.load(open('runs/file_grow.json')); true('the file', [r['messages'] for r in g] == [8, 10_000, 1_000_000] and all(r['bytes read'] == r['file bytes before'] for r in g)); true('the kill', all(r['reading it again'] for r in json.load(open('runs/file_kill.json')))); true('two writers', json.load(open('runs/file_two.json'))['messages at the end'] == 9)
# ---- 7. hygiene
for f in [f for f in glob.glob('**/*', recursive=True) if os.path.isfile(f) and '__pycache__' not in f]: t = open(f).read(); true('clean ' + f, '/ho' + 'me/' not in t and chr(8212) not in t and len(t) < 200_000)
print(('FAIL' if bad else 'OK') + f': {n} checks, {bad} problems'); sys.exit(bool(bad))
