"""Every number of lesson 4, from PostgreSQL 18.7 on a private copy of the world's big tables. About six minutes.
  ~/kb_data/db/env/bin/python -B measure.py [part ...]     parts: read tree rows no two cost insert delete settings first root keys ring (default: all); writes l4.json beside this file
Page counts are visits (hit + read) and repeat exactly; times are medians of 5, warm, on a shared computer: rough.
The server is this lesson's own (port 55404, ~/kb_data/db/lessons/l4) and its copy is deleted at the end."""
import json, os, random, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
from dbw import World
OUT = HERE + '/l4.json'; out = json.load(open(OUT)) if os.path.exists(OUT) else {}
parts = sys.argv[1:] or ['read', 'tree', 'rows', 'no', 'two', 'cost', 'insert', 'delete', 'settings', 'first', 'root', 'keys', 'ring']
CHAT, FIRST, USER = 500025, 4937573, 778
OPT = 'ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF'
BODY = ('How do I repair a bookshelf in one hour? ' * 7)[:250]     # longer than the gaps that VACUUM offers in old pages, so new rows go to the end of the table
Q = f'SELECT * FROM messages WHERE chat_id = {CHAT}'
short = lambda c: {k: c[k] for k in ('rows', 'pages', 'nodes', 'bitmap index pages', 'heap fetches')}


def ms(w, sql):
    return round(statistics.median(float(w.rows('EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF) ' + sql)[-1][0].split()[2]) for _ in range(5)), 3)


def plan(w, sql):
    """The plan as psql prints it, without the planning lines (catalog pages) at the end."""
    t = '\n'.join(r[0] for r in w.rows(f'EXPLAIN ({OPT}) {sql}')); return t.split('\nPlanning')[0]


def page(w, table, n):
    """Header and line pointers of one table page."""
    lower, upper, size = w.rows(f"SELECT lower, upper, pagesize FROM page_header(get_raw_page('{table}', {n}))")[0]
    items = w.rows(f"SELECT lp, lp_off, lp_len FROM heap_page_items(get_raw_page('{table}', {n})) ORDER BY lp")
    return {'page': n, 'rows': len(items), 'header': 24, 'pointers bytes': 4 * len(items), 'lower': lower, 'upper': upper, 'free bytes': upper - lower, 'rows bytes': size - upper, 'items': items}


def items(w, index, block):
    """Entries of one B-tree page: key as a number (integer keys are stored low byte first), the page or row it points to, and its list of rows."""
    r = w.rows(f"SELECT itemoffset, ctid::text, itemlen, data, tids::text[] FROM bt_page_items('{index}', {block}) ORDER BY 1")
    return [(o, c, l, int.from_bytes(bytes.fromhex(d.replace(' ', ''))[:4], 'little') if d else None, t) for o, c, l, d, t in r]


def walk(w, index, key):
    """Root to leaf by hand: on an inner page take the last entry whose key is not above the one we look for."""
    root, level = w.rows(f"SELECT root, level FROM bt_metap('{index}')")[0]; block, path = root, []
    while True:
        kind, live, nxt, lvl, free = w.rows(f"SELECT type::text, live_items, btpo_next, btpo_level, free_size FROM bt_page_stats('{index}', {block})")[0]; I = items(w, index, block)
        body = I[1:] if nxt else I                                                                # a page with a right neighbour begins with its upper limit, not with an entry
        if lvl == 0:
            hit = [e for e in body if e[3] == key]; path.append({'page': block, 'level': lvl, 'entries': len(body), 'first keys': [e[3] for e in body[:3]], 'last key': body[-1][3], 'found': hit}); return {'levels': level + 1, 'path': path}
        k = max(i for i, e in enumerate(body) if e[3] is None or e[3] <= key); below = int(body[k][1].strip('()').split(',')[0])
        path.append({'page': block, 'level': lvl, 'entries': len(body), 'chosen': k + 1, 'from': body[k][3], 'to': body[k + 1][3] if k + 1 < len(body) else (I[0][3] if nxt else None), 'around': [(e[3], int(e[1].strip('()').split(',')[0])) for e in body[max(0, k - 2):k + 3]], 'goes to page': below}); block = below


def halving(n, goal, per):
    """Steps of halving 1..n until goal is found, and how many different pages of `per` entries it touches."""
    lo, hi, seen, steps = 1, n, [], 0
    while True:
        mid = (lo + hi) // 2; steps += 1; seen.append(mid)
        if mid == goal: return steps, len({(m - 1) // per for m in seen}), seen
        if mid < goal: lo = mid + 1
        else: hi = mid - 1


with World('pg_big', 55404, '~/kb_data/db/lessons/l4') as w:
    w.run('CREATE EXTENSION IF NOT EXISTS pageinspect'); w.run('CREATE EXTENSION IF NOT EXISTS pg_buffercache'); w.run('CREATE EXTENSION IF NOT EXISTS pgstattuple')
    if 'read' in parts:
        R = {'page of the chat': page(w, 'messages', 78044), 'page 0': {k: v for k, v in page(w, 'messages', 0).items() if k != 'items'}, 'table pages': w.size('messages')['pages']}
        R['its messages'] = w.rows(f'SELECT ctid::text, id, sender, body, tokens FROM messages WHERE chat_id = {CHAT} ORDER BY id')
        R['plan, sequential, first'] = plan(w, Q); R['plan, sequential, second'] = plan(w, Q); R['sequential'] = short(w.count(Q)); R['sequential ms'] = ms(w, Q)
        t0 = time.time(); w.run('CREATE INDEX messages_chat_id ON messages (chat_id)'); R['seconds to build the index'] = round(time.time() - t0, 1); R['plan, index, first'] = plan(w, Q); R['plan, index, second'] = plan(w, Q); R['index'] = short(w.count(Q)); R['index ms'] = ms(w, Q); out['read'] = R; R['price of the plan'] = [x[0] for x in w.rows('EXPLAIN ' + Q)]; R['correlation of chat_id'] = w.one("SELECT correlation FROM pg_stats WHERE tablename = 'messages' AND attname = 'chat_id'")
    else: w.run('CREATE INDEX messages_chat_id ON messages (chat_id)')
    if 'tree' in parts:
        T = {i: dict(w.btree(i), size=w.size(i)) for i in ('messages_pkey', 'messages_chat_id', 'chats_pkey', 'users_pkey')}
        T['walk to the first message'] = walk(w, 'messages_pkey', FIRST); T['walk to the chat'] = walk(w, 'messages_chat_id', CHAT)
        T['one message'] = short(w.count(f'SELECT * FROM messages WHERE id = {FIRST}')); T['plan one message'] = plan(w, f'SELECT * FROM messages WHERE id = {FIRST}')
        n, leaves = 10_000_000, T['messages_pkey']['pages per level, root first'][-1]; per = round(n / leaves); s, p, seen = halving(n, FIRST, per); r = random.Random(4); many = [halving(n, r.randint(1, n), per)[:2] for _ in range(1000)]
        T['halving'] = {'entries per leaf': per, 'steps': s, 'pages': p, 'probes': seen, 'of 1,000 random ids: median steps, median pages, most steps, most pages': [statistics.median(a for a, _ in many), statistics.median(b for _, b in many), max(a for a, _ in many), max(b for _, b in many)]}
        # which rule for the root when an index is built: 344 leaves, more signposts than one page gets at 70% and fewer than fit on it
        w.run('CREATE TABLE small AS SELECT id FROM generate_series(1, 344 * 366) id'); w.run('CREATE INDEX small_id ON small (id)'); T['an index built on 344 leaves of ids'] = w.btree('small_id'); w.run('DROP TABLE small')
        out['tree'] = T
    if 'rows' in parts:
        P = {'pages per chat of 24 messages: pages, chats': w.rows('SELECT p, COUNT(*) FROM (SELECT COUNT(DISTINCT split_part(ctid::text, \',\', 1)) p FROM messages WHERE chat_id IN (SELECT chat_id FROM messages GROUP BY 1 HAVING COUNT(*) = 24) GROUP BY chat_id) q GROUP BY 1 ORDER BY 1')}
        for name, order in (('shuffled', 'hashint4(id)'), ('sorted by chat', 'chat_id, id')):
            w.run(f'CREATE TABLE copy AS SELECT * FROM messages ORDER BY {order}'); w.run('CREATE INDEX copy_chat_id ON copy (chat_id)'); w.run('VACUUM ANALYZE copy')
            c = Q.replace('messages', 'copy'); w.run('SET enable_seqscan = off; SET enable_bitmapscan = off'); P[name] = dict(short(w.count(c)), **{'levels': w.btree('copy_chat_id')['levels'], 'table pages': len(w.pages_of(f'SELECT ctid FROM copy WHERE chat_id = {CHAT}')), 'messages on each table page': [r[0] for r in w.rows(f"SELECT COUNT(*) FROM (SELECT split_part(ctid::text, ',', 1) p FROM copy WHERE chat_id = {CHAT}) q GROUP BY p ORDER BY p")]}); w.run('RESET ALL'); P[name]['chosen by the planner'] = short(w.count(c)); w.run('DROP TABLE copy')
        w.run('CREATE INDEX messages_chat_tokens ON messages (chat_id) INCLUDE (tokens)'); S = f'SELECT SUM(tokens) FROM messages WHERE chat_id = {CHAT}'; P['sum, tokens in the index'] = short(w.count(S)); P['plan, sum'] = plan(w, S); P['index with tokens'] = dict(w.size('messages_chat_tokens'), levels=w.btree('messages_chat_tokens')['levels']); w.run('DROP INDEX messages_chat_tokens'); P['sum, plain index'] = short(w.count(S)); out['rows'] = P
    if 'no' in parts:
        N = {}; w.run('CREATE INDEX messages_tokens ON messages (tokens)'); w.run('CREATE INDEX messages_sent_at ON messages (sent_at)'); w.run('CREATE INDEX users_email ON users (email)'); w.run('CREATE INDEX users_country ON users (country)')
        def both(q):
            a = w.count(q); w.run('SET enable_seqscan = off'); b = w.count(q); w.run('RESET enable_seqscan'); return {'rows': a['rows'], 'chosen': a['nodes'], 'pages': a['pages'], 'pages by the index': b['pages'], 'table pages by the index': b['pages'] - b['bitmap index pages'] if b['bitmap index pages'] else None}
        N['tokens'] = {x: both(f'SELECT * FROM messages WHERE tokens < {x}') for x in (6, 8, 10, 12, 15, 20, 21, 22, 23, 24, 25, 26, 30, 50, 100, 200)}
        N['sent_at'] = {d: both(f"SELECT * FROM messages WHERE sent_at < '{d}'") for d in ('2025-04-01', '2025-06-01', '2025-08-01', '2025-10-01', '2025-11-01', '2025-12-01', '2026-01-01', '2026-02-01')}
        N['country'] = {c: both(f"SELECT * FROM users WHERE country = '{c}'") for c in ('Poland', 'Netherlands', 'Canada', 'United Kingdom', 'India', 'United States')}
        asks = ["email = 'user778@example.com'", "lower(email) = 'user778@example.com'", "email LIKE 'user778@%'", "email LIKE '%778@example.com'"]
        N['email'] = {a: short(w.count('SELECT * FROM users WHERE ' + a)) for a in asks}; w.run('CREATE INDEX users_email_lower ON users (lower(email))'); w.run('ANALYZE users'); N['lower, with an index on lower(email)'] = short(w.count('SELECT * FROM users WHERE ' + asks[1])); N['plan, lower'] = plan(w, 'SELECT * FROM users WHERE ' + asks[1]); N['email tree'] = w.btree('users_email')
        N['one day'] = {a: short(w.count('SELECT * FROM messages WHERE ' + a)) for a in ("sent_at::date = '2026-03-02'", "sent_at >= '2026-03-02' AND sent_at < '2026-03-03'")}
        N['one day, table pages'] = len(w.pages_of("SELECT ctid FROM messages WHERE sent_at >= '2026-03-02' AND sent_at < '2026-03-03'")); N["sent_at < '2025-10-01', table pages"] = len(w.pages_of("SELECT ctid FROM messages WHERE sent_at < '2025-10-01'"))
        w.run('DROP INDEX messages_tokens, messages_sent_at, users_email, users_country, users_email_lower'); out['no'] = N
    if 'two' in parts:
        quiet = w.one('SELECT user_id FROM chats WHERE user_id > 500 GROUP BY 1 HAVING COUNT(*) = 6 ORDER BY 1 LIMIT 1')        # the median user has 6 chats
        ask = {'latest 20 chats of user 778': f'SELECT * FROM chats WHERE user_id = {USER} ORDER BY started_at DESC LIMIT 20', 'latest 20 chats of a user with 6 chats': f'SELECT * FROM chats WHERE user_id = {quiet} ORDER BY started_at DESC LIMIT 20', 'latest 20 chats of everybody': 'SELECT * FROM chats ORDER BY started_at DESC LIMIT 20'}; W = {'the user with 6 chats': quiet}
        for name, cols in (('no index', None), ('user_id', 'user_id'), ('user_id, started_at', 'user_id, started_at'), ('started_at, user_id', 'started_at, user_id')):
            if cols: w.run(f'CREATE INDEX chats_try ON chats ({cols})')
            W[name] = {k: short(w.count(q)) for k, q in ask.items()}; W[name]['plan'] = plan(w, ask['latest 20 chats of user 778'])
            if cols: W[name]['tree'] = w.btree('chats_try'); W[name]['size'] = w.size('chats_try')['pages']
            if name == 'user_id, started_at':
                W['first entries of 778'] = [[str(v) for v in r] for r in w.rows(f'SELECT user_id, started_at, ctid::text, id FROM chats WHERE user_id = {USER} ORDER BY started_at DESC LIMIT 4')]; W['table pages of the 20'] = len(w.pages_of(ask['latest 20 chats of user 778'].replace('*', 'ctid'))); W['table pages of each question'] = {k: len(w.pages_of(q.replace('*', 'ctid'))) for k, q in ask.items()}
            if cols: w.run('DROP INDEX chats_try')
        w.run('CREATE INDEX chats_try ON chats (model_id, started_at)'); H = "SELECT * FROM chats WHERE started_at >= '2025-09-10 12:00' AND started_at < '2025-09-10 13:00'"; W['skip scan: one hour, index on (model_id, started_at)'] = dict(short(w.count(H)), plan=plan(w, H)); w.run('DROP INDEX chats_try'); W['one hour, no index'] = short(w.count(H)); out['two'] = W
    if 'cost' in parts:
        w.run('CREATE TABLE log AS SELECT * FROM messages'); w.run('VACUUM (FREEZE, ANALYZE) log'); C = {}; r = random.Random(4); top = [10_000_000]
        def batch(k):
            """k new messages: ids and times go up, chats and answered messages are anywhere, as when k users write at once."""
            w.run('DROP TABLE IF EXISTS new; CREATE TEMP TABLE new (LIKE messages)'); first = top[0] + 1; top[0] += k
            with w.conn.cursor() as c:
                with c.copy('COPY new FROM STDIN') as f:
                    for i in range(k): f.write_row((first + i, r.randint(1, 1_000_000), r.randint(1, 10_000_000), 'user', BODY, r.randint(5, 400), f'2026-05-06 00:{i // 60:02}:{i % 60:02}+00'))
            w.run('CHECKPOINT'); p = w.rows('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, SUMMARY OFF, FORMAT JSON) INSERT INTO log SELECT * FROM new')[0][0][0]['Plan']; q = w.rows('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, SUMMARY OFF, FORMAT JSON) INSERT INTO log SELECT * FROM new WHERE false')[0][0][0]['Plan']; assert q['WAL Bytes'] == 0
            return {'pages changed': p['Shared Dirtied Blocks'], 'pages visited': p['Shared Hit Blocks'] + p['Shared Read Blocks'], 'log bytes': p['WAL Bytes'], 'log page copies': p['WAL FPI'], 'log bytes in page copies': p.get('WAL FPI Bytes')}
        I = ['id', 'chat_id', 'reply_to', 'sent_at', 'tokens']
        for n in range(6):
            if n: w.run(f'CREATE INDEX log_{I[n - 1]} ON log ({I[n - 1]})'); w.run('VACUUM log')
            C[f'{n} indexes'] = {'indexes': I[:n], 'one message': [batch(1) for _ in range(5)], '1,000 messages': [batch(1000) for _ in range(5)]}
        C['size of each index, pages'] = {i: w.size('log_' + i)['pages'] for i in I}; C['table pages'] = w.size('log')['pages']; w.run('DROP TABLE log')
        out['cost'] = C
    if 'insert' in parts:
        # the product's own next messages: the table up to a start id, then its own next rows, 1,000 (or 1) at a time, in the order in which they arrived. Two starts = two runs.
        V = {}; I = ['id', 'chat_id', 'reply_to', 'sent_at', 'tokens']
        for start in (5_000_000, 8_000_000):
            w.run(f'CREATE TABLE grown AS SELECT * FROM messages WHERE id <= {start} ORDER BY id'); w.run('VACUUM (FREEZE, ANALYZE) grown'); at = [start]; X = V[f'after message {start}'] = {}
            def where(b):
                """After a batch that began after id b: the changed pages of each index by kind, and on which leaves the new entries are (reply_to: by what the message answers)."""
                had = w.one(f"SELECT max(split_part(trim('()' FROM ctid::text), ',', 1)::int) FROM grown WHERE id <= {b}"); O = {'table': {}}
                rows = [(int(t[1:-1].split(',')[0]), n) for t, n in w.rows(f"SELECT ctid::text, pg_column_size(grown.*) FROM grown WHERE id > {b}")]; dirty = [x[0] for x in w.rows("SELECT relblocknumber FROM pg_buffercache WHERE isdirty AND relforknumber = 0 AND relfilenode = pg_relation_filenode('grown')")]
                for name, test in (('pages that held rows before', lambda q: q <= had), ('new pages', lambda q: q > had)): z = [n for q, n in rows if test(q)]; O['table'][name] = {'pages changed': sum(map(test, dirty)), 'pages with new rows': len({q for q, _ in rows if test(q)}), 'new rows': len(z), 'their bytes, smallest, median, largest': [min(z), statistics.median(z), max(z)] if z else None}
                O['table']['the last page before'] = {'new rows': sum(q == had for q, _ in rows)}
                for i in I:
                    blocks = [x[0] for x in w.rows(f"SELECT relblocknumber FROM pg_buffercache WHERE isdirty AND relforknumber = 0 AND relfilenode = pg_relation_filenode('grown_{i}') ORDER BY 1")]; kind = {q: 'front page' if q == 0 else w.one(f"SELECT type::text FROM bt_page_stats('grown_{i}', {q})") for q in blocks}; O[i] = {'pages': {k: list(kind.values()).count(k) for k in set(kind.values())}}
                    at_leaf = {}
                    for q in (q for q in blocks if kind[q] == 'l'):
                        for (t,) in w.rows(f"SELECT unnest(COALESCE(tids, ARRAY[htid]))::text FROM bt_page_items('grown_{i}', {q})"): at_leaf.setdefault(t, q)
                    new = w.rows(f"SELECT ctid::text, CASE WHEN reply_to IS NULL THEN 'opens a chat' WHEN reply_to <= {b} THEN 'answers an older message' ELSE 'answers one of the batch' END, {i} FROM grown WHERE id > {b}"); leaves = {}
                    for t, g, v in new: leaves.setdefault(g if i == 'reply_to' else 'all', set()).add(at_leaf.get(t))
                    O[i]['leaves with new entries'] = {g: len(x - {None}) for g, x in leaves.items()}; O[i]['not found'] = sum(at_leaf.get(t) is None for t, _, _ in new); O[i]['different leaves, all groups'] = len(set().union(*leaves.values()) - {None}); O[i]['new entries per leaf, most'] = max(list(at_leaf.get(t) for t, _, _ in new).count(q) for q in set(at_leaf.get(t) for t, _, _ in new)) if i == 'id' else None
                return O
            def batch(k, checkpoint=True, detail=False):
                a = at[0]; at[0] += k
                if checkpoint: w.run('CHECKPOINT')
                p = w.rows(f'EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, SUMMARY OFF, FORMAT JSON) INSERT INTO grown SELECT * FROM messages WHERE id > {a} AND id <= {a + k}')[0][0][0]['Plan']
                r = {'pages changed': p['Shared Dirtied Blocks'], 'log bytes': p['WAL Bytes'], 'log page copies': p['WAL FPI']}
                if checkpoint: r['by part'] = {n + ('' if f == 0 else f' (fork {f})'): c for n, f, c in w.rows("SELECT c.relname, b.relforknumber, COUNT(*) FROM pg_buffercache b JOIN pg_class c ON b.relfilenode = pg_relation_filenode(c.oid) WHERE b.isdirty AND c.relname LIKE 'grown%' GROUP BY 1, 2 ORDER BY 1, 2")}
                if detail: r['where'] = where(a)
                return r
            for n in range(6):
                if n: w.run(f'CREATE INDEX grown_{I[n - 1]} ON grown ({I[n - 1]})'); w.run('VACUUM grown')
                X[f'{n} indexes'] = {'one message': [batch(1) for _ in range(5)], '1,000 messages': [batch(1000, detail=n == 5) for _ in range(5)]}
            a = at[0] - 5000; X['the last five batches: chats, different tokens, first messages (no reply_to), replies to an older message than the batch, median distance of a reply'] = [w.rows(f'SELECT COUNT(DISTINCT chat_id), COUNT(DISTINCT tokens), COUNT(*) FILTER (WHERE reply_to IS NULL), COUNT(*) FILTER (WHERE reply_to <= {b}), percentile_cont(0.5) WITHIN GROUP (ORDER BY id - reply_to) FROM messages WHERE id > {b} AND id <= {b + 1000}')[0] for b in range(a, a + 5000, 1000)]
            if start == 5_000_000:
                w.run('VACUUM grown'); top = w.one('SELECT MAX(chat_id) FROM grown'); w.run('SELECT setseed(0.4)'); X['the same table, each message in a random existing chat: leaves of the index on chat_id'] = []
                for _ in range(5):
                    a = at[0]; at[0] += 1000; w.run('CHECKPOINT'); w.run(f'INSERT INTO grown SELECT id, 1 + floor(random() * {top})::int, reply_to, sender, body, tokens, sent_at FROM messages WHERE id > {a} AND id <= {a + 1000}'); X['the same table, each message in a random existing chat: leaves of the index on chat_id'].append(w.one("SELECT COUNT(*) FROM pg_buffercache WHERE isdirty AND relfilenode = pg_relation_filenode('grown_chat_id')"))
            X['without a checkpoint before'] = [batch(1000, False) for _ in range(5)]; w.run('DROP TABLE grown')
        for i in I:
            if i not in ('id', 'chat_id'): w.run(f'CREATE INDEX messages_{i} ON messages ({i})')
        V['size of each index on the whole table, pages'] = {i: w.size('messages_pkey' if i == 'id' else 'messages_' + i)['pages'] for i in I}; w.run('DROP INDEX messages_reply_to, messages_sent_at, messages_tokens'); out['insert'] = V
    if 'delete' in parts:
        # a foreign key without an index: delete one empty chat; the counters of the table messages before and after, each step in a session of its own, with a pause so that no other statement's counts arrive late
        def visits(): time.sleep(1); return w.rows("SELECT heap_blks_read + heap_blks_hit, COALESCE(idx_blks_read + idx_blks_hit, 0) FROM pg_statio_user_tables WHERE relname = 'messages'")[0]
        empty = [r[0] for r in w.rows('SELECT id FROM chats WHERE NOT EXISTS (SELECT 1 FROM messages WHERE chat_id = chats.id) ORDER BY id LIMIT 6')]; Y = {}
        for name, some in (('with the index on chat_id', empty[:3]), ('without it', empty[3:])):
            if name == 'without it': w.run('DROP INDEX messages_chat_id')
            Y[name] = []
            for chat in some: w.close(); a = visits(); w.close(); w.run(f'DELETE FROM chats WHERE id = {chat}'); w.close(); b = visits(); w.close(); Y[name].append({'chat': chat, 'pages of the table messages': b[0] - a[0], 'pages of its indexes': b[1] - a[1]})
        w.run('CREATE INDEX messages_chat_id ON messages (chat_id)')
        # the foreign key on reply_to, which has no index: delete the messages of one chat of three
        three = w.one('SELECT chat_id FROM messages WHERE chat_id > 1000 GROUP BY 1 HAVING COUNT(*) = 3 ORDER BY 1 LIMIT 1'); w.close(); a = visits(); w.close(); w.run(f'DELETE FROM messages WHERE chat_id = {three}'); w.close(); b = visits(); w.close(); Y['delete the 3 messages of a chat, no index on reply_to'] = {'chat': three, 'pages of the table messages': b[0] - a[0]}
        # three deletes in one session, and which pages of the index the first one visits (a server just started: every visit still shows in the buffers)
        more = [r[0] for r in w.rows('SELECT id FROM chats WHERE NOT EXISTS (SELECT 1 FROM messages WHERE chat_id = chats.id) ORDER BY id LIMIT 4')]; Y['one session, three deletes: pages of the indexes'] = []; w.close()
        me = w.connect()
        def flush(): me.execute('SELECT pg_stat_force_next_flush()'); me.execute('SELECT 1')
        for chat in more[:3]: flush(); a = visits(); me.execute(f'DELETE FROM chats WHERE id = {chat}'); flush(); w.close(); b = visits(); w.close(); Y['one session, three deletes: pages of the indexes'].append([b[0] - a[0], b[1] - a[1]])
        me.close(); w.stop(); w.start(); w.run(f'DELETE FROM chats WHERE id = {more[3]}'); w.close(); Y['first delete after a start: page of the index on chat_id, visits'] = w.rows("SELECT relblocknumber, usagecount FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('messages_chat_id') ORDER BY 1"); Y['root'] = w.one("SELECT root FROM bt_metap('messages_chat_id')"); out['delete'] = Y
    if 'settings' in parts:
        # where the server switches to the scan, under other settings (plans only, nothing is run)
        w.run('CREATE INDEX messages_tokens ON messages (tokens)'); n = w.one('SELECT COUNT(*) FROM messages'); E = {}; share = lambda x: round(100 * w.one(f'SELECT COUNT(*) FROM messages WHERE tokens < {x}') / n, 1)
        for name, sql in (('default: random_page_cost 4, work_mem 4MB', 'SELECT 1'), ('random_page_cost 2', 'SET random_page_cost = 2'), ('random_page_cost 1.1', 'SET random_page_cost = 1.1'), ('work_mem 64MB', "SET work_mem = '64MB'")):
            w.run('RESET ALL'); w.run(sql); last = max(x for x in range(2, 420) if 'Seq Scan' not in w.rows(f'EXPLAIN SELECT * FROM messages WHERE tokens < {x}')[0][0]); E[name] = {'last tokens < x by the index': last, 'share of the rows': share(last), 'first by the scan, share': share(last + 1)}
        w.run('RESET ALL'); free = 'SET cpu_tuple_cost = 0; SET cpu_operator_cost = 0; SET cpu_index_tuple_cost = 0'; w.run(free); last = max(x for x in range(2, 420) if 'Seq Scan' not in w.rows(f'EXPLAIN SELECT * FROM messages WHERE tokens < {x}')[0][0]); E['testing a row costs nothing'] = {'last tokens < x by the index': last}; E['prices'] = {}
        def price(x, scan):
            w.run('RESET ALL'); w.run('SET enable_seqscan = off' if scan == 'index' else 'SET enable_bitmapscan = off; SET enable_indexscan = off'); t = [r[0] for r in w.rows(f'EXPLAIN SELECT * FROM messages WHERE tokens < {x}')]; q = {'plan': t}
            w.run(free); q['pages only'] = w.rows(f'EXPLAIN SELECT * FROM messages WHERE tokens < {x}')[0][0]; return q
        for x in (6, 10, 21, 22): E['prices'][x] = {k: price(x, k) for k in ('index', 'scan')}
        w.run('RESET ALL'); E['plans'] = {x: plan(w, f'SELECT * FROM messages WHERE tokens < {x}') for x in (6, 10, 21)}
        E['short messages on a page: messages, pages'] = w.rows("SELECT k, COUNT(*) FROM (SELECT split_part(ctid::text, ',', 1) p, COUNT(*) k FROM messages WHERE tokens < 6 GROUP BY 1) q GROUP BY 1 ORDER BY 1"); E['short messages on pages 78,000 to 78,039'] = w.rows("SELECT split_part(trim(leading '(' from ctid::text), ',', 1)::int p, COUNT(*) FROM messages WHERE tokens < 6 AND ctid >= '(78000,0)' AND ctid < '(78040,0)' GROUP BY 1 ORDER BY 1")
        w.run('DROP INDEX messages_tokens'); w.run('SET max_parallel_workers_per_gather = 2; SET enable_indexscan = off; SET enable_bitmapscan = off'); E['the scan with parallel workers'] = plan(w, Q); w.run('RESET ALL')
        E['chat_id = 500025.0'] = dict(short(w.count(Q + '.0')), plan=plan(w, Q + '.0'))
        E['an index on the day'] = w.psql('CREATE INDEX ON messages ((sent_at::date));')
        E['an index on the day in a fixed zone'] = w.psql("CREATE INDEX messages_day ON messages (((sent_at AT TIME ZONE 'UTC')::date));"); w.run('DROP INDEX messages_day')
        next_row = w.rows("SELECT lp_len FROM heap_page_items(get_raw_page('messages', 78045)) WHERE lp = 1")[0][0]; E['page 78045, first row: bytes'] = next_row; out['settings'] = E
    if 'first' in parts:
        # Advanced: why the same lookup is reported as 9 and as 12 pages: the first query of a session also looks things up in the catalog
        w.run('CREATE TABLE million AS SELECT id, 1 + (hashint4(id)::bigint + 2147483648) % 100000 AS chat_id, body FROM messages WHERE id <= 1000000'); w.run('CREATE INDEX million_chat ON million (chat_id)'); w.run('VACUUM ANALYZE million'); chat = w.one('SELECT chat_id FROM million GROUP BY 1 HAVING COUNT(*) = 6 AND COUNT(DISTINCT split_part(ctid::text, \',\', 1)) = 6 ORDER BY 1 LIMIT 1'); O = {'chat': chat, 'levels': w.btree('million_chat')['levels']}
        def three(what='*'):
            F = []
            for _ in range(3): w.close(); F.append([(lambda p: (p['Shared Hit Blocks'] + p['Shared Read Blocks'], p['Node Type']))(w.rows(f'EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) SELECT {what} FROM million WHERE chat_id = {chat}')[0][0][0]['Plan']) for _ in range(3)])
            return F
        O['B-tree, 6 rows on 6 pages: three sessions, three times'] = three(); w.run('DROP INDEX million_chat'); w.run('CREATE INDEX million_hash ON million USING hash (chat_id)'); O['hash index'] = three(); w.run('DROP INDEX million_hash'); w.run('CREATE INDEX million_cover ON million (chat_id) INCLUDE (id)'); w.run('VACUUM million'); O['covering'] = three('id'); w.close(); O["the lesson's index scan on messages, first query of a session"] = [short(w.count(Q))['pages']]; w.close(); O["the lesson's index scan on messages, first query of a session"].append((lambda p: p['Shared Hit Blocks'] + p['Shared Read Blocks'])(w.rows('EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) ' + Q)[0][0][0]['Plan'])); out['first'] = O; w.run('DROP TABLE million')
    if 'root' in parts:
        # does the root stay in the server's memory? A server just started, then 1,000 lookups by random ids
        w.stop(); w.start(); r = random.Random(4); root = w.one("SELECT root FROM bt_metap('messages_pkey')"); w.stop(); w.start(); c = w.connect()
        for _ in range(1000): c.execute(f'SELECT * FROM messages WHERE id = {r.randint(1, 10_000_000)}').fetchall()
        c.close(); time.sleep(1); h, m = w.rows("SELECT heap_blks_hit, heap_blks_read FROM pg_statio_user_tables WHERE relname = 'messages'")[0]; i, j = w.rows("SELECT idx_blks_hit, idx_blks_read FROM pg_statio_user_indexes WHERE indexrelname = 'messages_pkey'")[0]
        O = {'root page': root, 'root in the shared buffers, usage count (5 is the most)': w.rows(f"SELECT usagecount FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('messages_pkey') AND relblocknumber = {root}"), 'index pages found in memory, read': [i, j], 'table pages found in memory, read': [h, m], 'different index pages now in memory': w.one("SELECT COUNT(*) FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('messages_pkey')")}
        # LIKE with a known start when text is sorted by the rules of a language
        w.run('CREATE TABLE people AS SELECT * FROM users'); w.run('ALTER TABLE people ALTER COLUMN email TYPE text COLLATE "en-x-icu"'); w.run('CREATE INDEX people_email ON people (email)'); w.run('VACUUM ANALYZE people'); L = "SELECT * FROM people WHERE email LIKE 'user778@%'"; O['LIKE, sorted by a language'] = short(w.count(L)); w.run('CREATE INDEX people_like ON people (email text_pattern_ops)'); O['LIKE, with text_pattern_ops'] = short(w.count(L)); w.run('DROP TABLE people'); out['root'] = O
    if 'keys' in parts:
        K = {}
        for name, f in (('v4', 'gen_random_uuid()'), ('v7', 'uuidv7()')):
            w.run(f'CREATE TABLE k (id uuid PRIMARY KEY DEFAULT {f}, body text)'); w.run("DO $$ BEGIN FOR i IN 1..1000 LOOP INSERT INTO k (body) SELECT 'a message' FROM generate_series(1, 1000); COMMIT; END LOOP; END $$"); s = w.rows("SELECT leaf_pages, avg_leaf_density FROM pgstatindex('k_pkey')")[0]; t = []
            for _ in range(5): w.run('CHECKPOINT'); t.append(w.rows("EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, FORMAT JSON) INSERT INTO k (body) SELECT 'a message' FROM generate_series(1, 1000)")[0][0][0]['Plan']['Shared Dirtied Blocks'])
            K[name] = {'leaf pages after 1,000,000': s[0], 'leaf fill, percent': s[1], 'pages changed by the next 1,000': t}; w.run('DROP TABLE k')
        out['keys'] = K
    if 'ring' in parts:
        G = {}
        for io in (16, 0, 1):
            w.stop(); w.start({'effective_io_concurrency': io}); w.run(f'SET effective_io_concurrency = {io}'); w.rows('SELECT COUNT(*) FROM messages WHERE tokens < 0'); G[f'effective_io_concurrency = {io}'] = w.one("SELECT COUNT(*) FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('messages') AND relforknumber = 0")
        out['ring'] = G
    out['version'] = w.one('SHOW server_version')
w.remove(); json.dump(out, open(OUT, 'w'), indent=1, default=str); print('written', OUT)
