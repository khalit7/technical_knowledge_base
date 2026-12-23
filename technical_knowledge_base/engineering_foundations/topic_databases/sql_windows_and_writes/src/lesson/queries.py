"""Every query of the lesson (Reading tab), run on PostgreSQL 18.7 on the course's small tables. python queries.py <an empty folder for the server> -> pg.json
{q: {id: {sql, setup, pg: what World.record() returned}}} plus the outputs of retry.py and inject.py, and the facts behind sentences (checks).
Each script starts from fresh small tables; `setup` (a table the page has shown before) runs first. Port 55402; the server is removed at the end."""
import json, os, subprocess, sys, time
import psycopg
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(HERE, '../../../src/world'); sys.path.insert(0, WORLD)
from dbw import World
from by_hand import CHARGES, USAGE
SMALL = open(WORLD + '/small.sql').read(); RETRY = open(WORLD + '/retry.sql').read().split('Needs the table charges (by_hand.py, CHARGES).\n')[1]

RANKED = """SELECT chat_id, id, tokens
FROM (
  SELECT chat_id, id, tokens,
         %s AS place
  FROM messages
) AS ranked
WHERE place = 1
ORDER BY chat_id, id;"""
LABELLED = """WITH labelled AS (            -- step 1: one row per message
  SELECT messages.id, users.id AS user_id, users.user_name,
         date(messages.sent_at) AS sent_on, messages.tokens
  FROM messages JOIN chats ON chats.id = messages.chat_id
                JOIN users ON users.id = chats.user_id
)"""
PER_DAY = LABELLED + """,
per_day AS (                  -- step 2: one row per user and day
  SELECT sent_on, user_id, user_name, SUM(tokens) AS total,
         COUNT(*) AS message_count, COUNT(tokens) AS counted
  FROM labelled
  GROUP BY sent_on, user_id, user_name
)"""
PLACED = PER_DAY + """,
placed AS (                   -- step 3: the same rows, with a place
  SELECT sent_on, user_name, total,
         RANK() OVER (PARTITION BY sent_on
                      ORDER BY total DESC NULLS LAST) AS place
  FROM per_day
)"""
FINAL = PLACED + "\nSELECT sent_on, user_name, total\nFROM placed\nWHERE place = 1\nORDER BY sent_on;"
ADD = "INSERT INTO daily_usage VALUES (2, '2026-03-03', %d)\nON CONFLICT (user_id, used_on)\nDO UPDATE SET tokens = daily_usage.tokens + excluded.tokens;\n"
PAY = "UPDATE credits SET balance = balance - 32 WHERE user_id = 2;\n"
CHARGE = "INSERT INTO charges VALUES (8, 2, 32)\nON CONFLICT (message_id) DO NOTHING\nRETURNING amount;\n"
WRONG = """SELECT users.user_name,
       SUM(credits.balance) AS credits_left,
       SUM(messages.tokens) AS tokens_used
FROM users JOIN credits  ON credits.user_id = users.id
           JOIN chats    ON chats.user_id = users.id
           JOIN messages ON messages.chat_id = chats.id
GROUP BY users.id, users.user_name
ORDER BY tokens_used DESC;"""

Q = {
 # 1 window functions
 'group1': "SELECT chat_id, SUM(tokens) AS total\nFROM messages\nWHERE chat_id = 1\nGROUP BY chat_id;",
 'running1': "SELECT id, tokens,\n       SUM(tokens) OVER (ORDER BY id) AS so_far\nFROM messages\nWHERE chat_id = 1\nORDER BY id;",
 'running_all': "SELECT chat_id, id, tokens,\n       SUM(tokens) OVER (PARTITION BY chat_id ORDER BY id) AS so_far\nFROM messages\nORDER BY chat_id, id;",
 'no_partition': "SELECT chat_id, id, tokens, SUM(tokens) OVER (ORDER BY id) AS so_far FROM messages ORDER BY id;",
 'whole': "SELECT id, tokens, SUM(tokens) OVER (PARTITION BY chat_id) AS chat_total FROM messages WHERE chat_id = 1 ORDER BY id;",
 'by_tokens': "SELECT id, tokens,\n       SUM(tokens) OVER (ORDER BY tokens) AS so_far\nFROM messages\nWHERE chat_id = 1\nORDER BY tokens, id;",
 'by_tokens_id': "SELECT id, tokens, SUM(tokens) OVER (ORDER BY tokens, id) AS so_far FROM messages WHERE chat_id = 1 ORDER BY tokens, id;",
 'lag': "SELECT chat_id, id, reply_to,\n       LAG(id) OVER (PARTITION BY chat_id ORDER BY id) AS one_before\nFROM messages\nORDER BY chat_id, id;",
 # 2 ranking
 'ranks': "SELECT id, tokens,\n       RANK()       OVER (ORDER BY tokens DESC)     AS rank_place,\n       ROW_NUMBER() OVER (ORDER BY tokens DESC, id) AS row_place\nFROM messages\nWHERE chat_id = 1\nORDER BY row_place;",
 'dense': "SELECT id, tokens, DENSE_RANK() OVER (ORDER BY tokens DESC) AS dense_place FROM messages WHERE chat_id = 1 ORDER BY dense_place, id;",
 'win_where': "SELECT chat_id, id, tokens\nFROM messages\nWHERE RANK() OVER (PARTITION BY chat_id ORDER BY tokens DESC) = 1;",
 'places': "SELECT chat_id, id, tokens,\n       RANK() OVER (PARTITION BY chat_id\n                    ORDER BY tokens DESC NULLS LAST) AS place\nFROM messages\nORDER BY chat_id, place, id;",
 'top_rank': RANKED % "RANK() OVER (PARTITION BY chat_id\n                      ORDER BY tokens DESC NULLS LAST)",
 'top_row': RANKED % "ROW_NUMBER() OVER (\n           PARTITION BY chat_id\n           ORDER BY tokens DESC NULLS LAST, id)",
 'top_nulls': RANKED % "RANK() OVER (PARTITION BY chat_id\n                      ORDER BY tokens DESC)",
 # 3 WITH
 'step1': LABELLED + "\nSELECT * FROM labelled ORDER BY id;",
 'step2': PER_DAY + "\nSELECT * FROM per_day ORDER BY sent_on, user_id;",
 'step3': FINAL,
 'placed': PLACED + "\nSELECT * FROM placed ORDER BY sent_on, place;",
 # 4 following replies
 'round1': "SELECT id, reply_to FROM messages WHERE id = 6;", 'round2': "SELECT id, reply_to FROM messages WHERE id = 4;", 'round3': "SELECT id, reply_to FROM messages WHERE id = 1;",
 'up': "WITH RECURSIVE thread AS (\n  SELECT id, reply_to, sender, body  -- the start\n  FROM messages\n  WHERE id = 6\n  UNION ALL\n  SELECT m.id, m.reply_to, m.sender, m.body  -- one step up\n  FROM messages AS m JOIN thread ON m.id = thread.reply_to\n)\nSELECT id, reply_to, sender, body\nFROM thread\nORDER BY id;",
 'down': "WITH RECURSIVE replies AS (\n  SELECT id FROM messages WHERE id = 1\n  UNION ALL\n  SELECT m.id\n  FROM messages AS m JOIN replies ON m.reply_to = replies.id\n)\nSELECT id FROM replies ORDER BY id;",
 'union_drop': "SELECT id FROM messages WHERE id = 6\nUNION\nSELECT id FROM messages WHERE id = 6;",
 'union_all': "SELECT id FROM messages WHERE id = 6\nUNION ALL\nSELECT id FROM messages WHERE id = 4;",
 # 5 writes
 'insert': "INSERT INTO chats (id, user_id, model_id, title, started_at)\nVALUES (6, 4, 1, 'First steps', '2026-03-03 11:00:00');",
 'look': "SELECT id, tokens FROM messages WHERE id = 8;",
 'update': "UPDATE messages\nSET tokens = 16\nWHERE id = 8\nRETURNING id, tokens;",
 'delete': "DELETE FROM chats\nWHERE id = 5\nRETURNING id, title;",
 'delete_fk': "DELETE FROM messages WHERE id = 1;",
 'forgot': "UPDATE messages SET tokens = 16;\nSELECT SUM(tokens) AS total FROM messages;",
 'txn': "BEGIN;\nUPDATE messages SET tokens = 16;\nSELECT SUM(tokens) AS total FROM messages;\nROLLBACK;\nSELECT SUM(tokens) AS total FROM messages;",
 'no_begin': "UPDATE messages SET tokens = 16;\nROLLBACK;\nSELECT SUM(tokens) AS total FROM messages;",
 'late': ("UPDATE messages SET tokens = 16 WHERE id = 8;\n" + FINAL),
 'where_null': "UPDATE messages SET tokens = 0 WHERE tokens = NULL;",
 # 6 upsert
 'create_usage': USAGE.strip(),
 'usage_twice': (USAGE, "INSERT INTO daily_usage VALUES (2, '2026-03-03', 12);\nINSERT INTO daily_usage VALUES (2, '2026-03-03', 16);"),
 'usage_update': (USAGE, "UPDATE daily_usage SET tokens = tokens + 12\nWHERE user_id = 2 AND used_on = '2026-03-03';"),
 'upsert': (USAGE, ADD % 12 + "\n" + ADD % 16 + "\nSELECT user_id, used_on, tokens FROM daily_usage;"),
 'upsert3': (USAGE, ADD % 12 + ADD % 16 + ADD % 16 + "SELECT tokens FROM daily_usage;"),
 'upsert_set': (USAGE, ADD % 12 + (ADD % 28).replace('daily_usage.tokens + ', '') * 2 + "SELECT tokens FROM daily_usage;"),
 'max_group': "SELECT chat_id, MAX(tokens) AS longest FROM messages GROUP BY chat_id ORDER BY chat_id;",
 # 7 safe retry
 'pay_twice': PAY + PAY + "SELECT balance FROM credits WHERE user_id = 2;",
 'create_charges': CHARGES.strip(),
 'charge_sql': (CHARGES, "-- first attempt\nBEGIN;\n" + CHARGE + "-- a row came back, so take the credits\n" + PAY + "COMMIT;\n\n-- second attempt\nBEGIN;\n" + CHARGE + "-- no row came back, so no UPDATE\nCOMMIT;\n\nSELECT balance FROM credits WHERE user_id = 2;"),
 'block_twice': (CHARGES, ("BEGIN;\n" + CHARGE + PAY + "COMMIT;\n") * 2 + "SELECT balance FROM credits WHERE user_id = 2;"),
 'uncharged': (CHARGES, "SELECT messages.id, messages.chat_id\nFROM messages\nLEFT JOIN charges ON charges.message_id = messages.id\nWHERE messages.sender = 'assistant'\n  AND messages.sent_at >= '2026-03-03'\n  AND charges.message_id IS NULL;"),
 'one_statement': (CHARGES, RETRY.strip() + "\nSELECT balance FROM credits WHERE user_id = 2;"),
 'one_statement3': (CHARGES, RETRY + RETRY + RETRY + "SELECT balance FROM credits WHERE user_id = 2;"),
 'set_58': "UPDATE credits SET balance = 58 WHERE user_id = 2;\nUPDATE credits SET balance = 58 WHERE user_id = 2;\nSELECT balance FROM credits WHERE user_id = 2;",
 'too_much': (CHARGES, "BEGIN;\nINSERT INTO charges VALUES (8, 2, 200) ON CONFLICT (message_id) DO NOTHING;\nUPDATE credits SET balance = balance - 200 WHERE user_id = 2;\nROLLBACK;\nSELECT COUNT(*) AS charge_count FROM charges;"),
 # 8 injection
 'inj_ok': "SELECT id, title FROM chats\nWHERE user_id = 2 AND title = 'Money back';",
 'inj_bad': "SELECT id, title FROM chats\nWHERE user_id = 2 AND title = '' OR '1'='1';",
 'inj_quote': "SELECT id, title FROM chats WHERE user_id = 2 AND title = 'Karim's trip';",
 # 9 checking
 'wrong': WRONG,
 'n1': "SELECT COUNT(*) AS n FROM users;", 'n2': "SELECT COUNT(*) AS n FROM users JOIN credits ON credits.user_id = users.id;",
 'n3': "SELECT COUNT(*) AS n FROM users JOIN credits ON credits.user_id = users.id JOIN chats ON chats.user_id = users.id;",
 'count_rows': "SELECT COUNT(*) AS result_rows,\n       COUNT(DISTINCT users.id) AS user_count,\n       COUNT(messages.tokens) AS counted\nFROM users JOIN credits  ON credits.user_id = users.id\n           JOIN chats    ON chats.user_id = users.id\n           JOIN messages ON messages.chat_id = chats.id;",
 'known_total': "SELECT SUM(balance) AS total FROM credits;",
 'tokens_per_user': "SELECT chats.user_id, SUM(messages.tokens) AS total,\n       COUNT(*) - COUNT(messages.tokens) AS not_counted\nFROM messages JOIN chats ON chats.id = messages.chat_id\nGROUP BY chats.user_id\nORDER BY chats.user_id;",
 'repaired': "WITH used AS (               -- one row per user with messages\n  SELECT chats.user_id, SUM(messages.tokens) AS total,\n         COUNT(*) - COUNT(messages.tokens) AS not_counted\n  FROM messages JOIN chats ON chats.id = messages.chat_id\n  GROUP BY chats.user_id\n)\nSELECT users.user_name, credits.balance AS credits_left,\n       COALESCE(used.total, 0) AS tokens_used,\n       COALESCE(used.not_counted, 0) AS not_counted\nFROM users JOIN credits   ON credits.user_id = users.id\n           LEFT JOIN used ON used.user_id = users.id\nORDER BY tokens_used DESC, users.id;",

 # the exercise
 'x_latest': "SELECT chat_id, id, sender\nFROM (\n  SELECT chat_id, id, sender,\n         ROW_NUMBER() OVER (PARTITION BY chat_id\n                            ORDER BY sent_at DESC, id DESC) AS place\n  FROM messages\n) AS numbered\nWHERE place = 1\nORDER BY chat_id;",
 'x_share': "WITH per_user AS (\n  SELECT chats.user_id, SUM(messages.tokens) AS total\n  FROM messages JOIN chats ON chats.id = messages.chat_id\n  GROUP BY chats.user_id\n)\nSELECT user_id, total,\n       ROUND(100.0 * total / SUM(total) OVER (), 1) AS percent\nFROM per_user\nORDER BY user_id;",
  # is the point in 100.0 needed? SUM of a SUM is a decimal number in PostgreSQL; two integers are not
 'x_share_int': "SELECT user_id, ROUND(100 * total / SUM(total) OVER (), 1) AS percent FROM (SELECT chats.user_id, SUM(messages.tokens) AS total FROM messages JOIN chats ON chats.id = messages.chat_id GROUP BY chats.user_id) AS per_user ORDER BY user_id;",
 'int_div': "SELECT 51 / 77 AS whole, 51.0 / 77 AS with_point;",
 'x_delete_no': "DELETE FROM chats WHERE id = 4;",
 'x_delete_7': "DELETE FROM messages WHERE id = 7;",
 'x_delete_both': "DELETE FROM messages WHERE id IN (7, 8);",
 'x_delete': "BEGIN;\nDELETE FROM messages WHERE chat_id = 4 RETURNING id;\nDELETE FROM chats WHERE id = 4 RETURNING id, title;\nCOMMIT;",
}
def relay(folder, port, cut):
    """Stands between a program and the server (a Unix socket in `folder`, so no second port). Passes everything on, except that in the first connection the server's
    answer to COMMIT is dropped and both sides are closed; cut() runs in between. So the COMMIT has happened and the program never hears of it."""
    import socket, threading
    os.makedirs(folder); s = socket.socket(socket.AF_UNIX); s.bind(f'{folder}/.s.PGSQL.{port}'); s.listen(); seen = []
    def pump(a, b, watch):
        try:
            while d := a.recv(65536):
                if watch and b'C\0\0\0\x0bCOMMIT\0' in d: cut(); break       # the server's message "command complete: COMMIT"
                b.sendall(d)
        except OSError: pass
        for x in (a, b):
            try: x.shutdown(socket.SHUT_RDWR)
            except OSError: pass
    def serve():
        while True:
            try: c, _ = s.accept()
            except OSError: return
            up = socket.create_connection(('127.0.0.1', port)); seen.append(1)
            for z in ((c, up, False), (up, c, len(seen) == 1)): threading.Thread(target=pump, args=z, daemon=True).start()
    threading.Thread(target=serve, daemon=True).start(); return s
ROLE = """CREATE ROLE report_reader LOGIN;
GRANT SELECT ON users, credits, chats, messages, models
  TO report_reader;
ALTER ROLE report_reader SET statement_timeout = '2s';"""

if __name__ == '__main__':
    out = {'q': {}, 'frag': {'per_day': PER_DAY[len(LABELLED) + 2:] + '\nSELECT * FROM per_day ORDER BY sent_on, user_id;'}}
    w = World('blank', 55402, sys.argv[1])
    try:
        out['version'] = w.one('SHOW server_version')
        def fresh(setup=''):
            w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public; GRANT USAGE ON SCHEMA public TO PUBLIC');   # as in a new database
            w.run(SMALL + setup)
        for k, sql in Q.items():
            setup, sql = sql if isinstance(sql, tuple) else ('', sql); fresh(setup); out['q'][k] = {'sql': sql, 'pg': w.record(sql)}
            if setup: out['q'][k]['setup'] = setup
        def py(name): return subprocess.run([sys.executable, f'{HERE}/{name}', w.dsn()], capture_output=True, text=True, check=True).stdout
        fresh(CHARGES); out['retry'] = py('retry.py'); fresh(); out['inject'] = py('inject.py')
        # the read-only role with a time limit
        fresh(); w.run(ROLE); r = {'setup': ROLE}
        def as_reader(sql, prepare=None, **k):
            with psycopg.connect(w.dsn().replace('user=postgres', 'user=report_reader'), autocommit=True, **k) as c:
                try: a = c.execute(sql, prepare=prepare); return a.fetchall() if a.description else a.statusmessage
                except psycopg.Error as e: return f'{e.sqlstate} {e.diag.message_primary}'
        for k, sql in {'read': 'SELECT COUNT(*) FROM messages;', 'delete': 'DELETE FROM messages;', 'slow': 'SELECT pg_sleep(10);', 'lift': 'SET statement_timeout = 0;', 'ddl': 'DROP TABLE messages;', 'create': 'CREATE TABLE x (a INTEGER);'}.items(): r[k] = {'sql': sql, 'answer': as_reader(sql)}
        out['role'] = r
        # a role may change its own default: the next new connection has no limit. The limits given at the connect hold. (The last ALTER ROLE runs without them, to put 2s back.)
        LIMITS = '-c statement_timeout=2s -c default_transaction_read_only=on'; NONE = 'ALTER ROLE report_reader SET statement_timeout = 0'
        s = {'alter by the role itself': as_reader(NONE), 'new connection: limit': as_reader('SHOW statement_timeout'), 'new connection: pg_sleep(3)': as_reader("SELECT 'finished' FROM pg_sleep(3)")}
        s.update({'connect with options: limit': as_reader('SHOW statement_timeout', options=LIMITS), 'connect with options: pg_sleep(3)': as_reader("SELECT 'finished' FROM pg_sleep(3)", options=LIMITS), 'connect with options: alter': as_reader(NONE, options=LIMITS), 'connect with options: read': as_reader('SELECT COUNT(*) FROM messages', options=LIMITS)})
        # two statements in one text, on a connection with the limits: sent plainly, and as a prepared statement
        TWO = "SET statement_timeout = 0; SELECT pg_sleep(3)"; t0 = time.time(); a = as_reader(TWO, options=LIMITS); s['two statements'] = {'answer': str(a), 'ran to its end': time.time() - t0 > 2.9}
        s['two statements, prepare=True'] = as_reader(TWO, prepare=True, options=LIMITS); s['one statement, prepare=True'] = as_reader('SELECT COUNT(*) FROM messages', prepare=True, options=LIMITS)
        out['own_default'] = s
        # charge() of retry.py: on a connection that is not autocommit and has asked something before; and for a user without a row in credits
        ns = {}; exec(open(HERE + '/retry.py').read().split('\nwith psycopg.connect(')[0], ns); charge = ns['charge']
        fresh(CHARGES); c = psycopg.connect(w.dsn()); c.execute('SELECT 1'); a = charge(c, 8, 2, 32); c.close()
        fresh(CHARGES)
        with psycopg.connect(w.dsn()) as c: c.execute('SELECT 1'); a = charge(c, 8, 2, 32)
        out['with_block'] = {'charge() returned': a, 'balance after the with block': w.one('SELECT balance FROM credits WHERE user_id = 2')}
        # a column name as a parameter: no error, and no sorting by that column
        fresh()
        with w.connect() as c:
            o = {'ORDER BY title': [r[0] for r in c.execute('SELECT title FROM chats ORDER BY title')], 'ORDER BY %s DESC': [r[0] for r in c.execute('SELECT title FROM chats ORDER BY %s DESC', ('title',))], 'ORDER BY title DESC': [r[0] for r in c.execute('SELECT title FROM chats ORDER BY title DESC')]}
            o['ORDER BY %s'] = [r[0] for r in c.execute('SELECT title FROM chats ORDER BY %s', ('title',))]
        out['name_as_parameter'] = o
        fresh(CHARGES); c = psycopg.connect(w.dsn()); c.execute('SELECT 1'); a = charge(c, 8, 2, 32); c.close()
        out['savepoint'] = {'charge() returned': a, 'balance after close': w.one('SELECT balance FROM credits WHERE user_id = 2'), 'charges': w.one('SELECT COUNT(*) FROM charges')}
        fresh(CHARGES); w.run('DELETE FROM credits WHERE user_id = 2')
        with w.connect() as c:
            try: a = charge(c, 8, 2, 32)
            except RuntimeError as e: a = str(e)
        out['nobody_paid'] = {'charge()': a, 'charges': w.one('SELECT COUNT(*) FROM charges')}
        # a lost answer: the server has committed the first attempt, the program never hears of it, connects again and sends the same charge
        fresh(CHARGES); at_cut = []; F = sys.argv[1] + '/relay'
        s = relay(F, 55402, lambda: at_cut.append([w.one('SELECT balance FROM credits WHERE user_id = 2'), w.one('SELECT COUNT(*) FROM charges')]))
        code = open(HERE + '/retry.py').read().split('\nwith psycopg.connect(')[0] + '\n' + open(HERE + '/reconnect.py').read()
        out['reconnect'] = subprocess.run([sys.executable, '-c', code, w.dsn().replace('host=127.0.0.1', f'host={F}')], capture_output=True, text=True, check=True).stdout; s.close()
        # the same program with a wrong database name: it shows the cause and ends with exit code 1
        x = subprocess.run([sys.executable, '-c', code, w.dsn('no_such_db')], capture_output=True, text=True); out['reconnect_wrong_db'] = {'exit code': x.returncode, 'output': x.stdout, 'error': x.stderr}
        out['lost_answer'] = {'at the cut: balance, charges': at_cut, 'afterwards': [w.one('SELECT balance FROM credits WHERE user_id = 2'), w.one('SELECT COUNT(*) FROM charges')]}
        # the first connection is open, silent, inside its transaction: the retry waits until the server ends that session
        fresh(CHARGES); one = "INSERT INTO charges VALUES (8, 2, 32) ON CONFLICT (message_id) DO NOTHING RETURNING amount"; o = {'default': w.one('SHOW idle_in_transaction_session_timeout')}
        silent = psycopg.connect(w.dsn(), options='-c idle_in_transaction_session_timeout=4s'); silent.execute(one)
        with w.connect(options='-c lock_timeout=1s') as c:
            try: o['retry after 1 s'] = c.execute(one).fetchall()
            except psycopg.Error as e: o['retry after 1 s'] = f'{e.sqlstate} {e.diag.message_primary}'
        t0 = time.time()
        with w.connect() as c: o['retry that waits'] = c.execute(one).fetchall()
        o['it waited'] = time.time() - t0 > 1
        try: silent.execute('SELECT 1'); o['first session'] = 'alive'
        except psycopg.Error as e: o['first session'] = f'{e.sqlstate} {e.diag.message_primary}' if e.sqlstate else type(e).__name__
        silent.close(); out['silent'] = o
        # two statements in one call: without parameters, and with one
        fresh(); two = "SELECT id FROM chats WHERE title = ''; UPDATE credits SET balance = 0; --'"
        with w.connect() as c:
            c.execute(two); a = c.execute('SELECT SUM(balance) FROM credits').fetchone()[0]
            try: c.execute("SELECT id FROM chats WHERE id = %s; UPDATE credits SET balance = 0", (1,)); b = 'ran'
            except psycopg.Error as e: b = f'{e.sqlstate} {e.diag.message_primary}'
        out['two_statements'] = {'pasted: credits afterwards': a, 'with a parameter': b}
        # two sessions send the same charge at the same moment: who waits, what does each get
        from sessions import play
        fresh(CHARGES); ins = "INSERT INTO charges VALUES (8, 2, 32) ON CONFLICT (message_id) DO NOTHING RETURNING amount"
        out['race'] = play(w, ['first', 'second'], [('first', 'BEGIN'), ('first', ins), ('second', 'BEGIN'), ('second', ins), ('first', PAY.strip()), ('first', 'COMMIT'), ('second', 'COMMIT')])
        fresh(CHARGES)
        out['race_rollback'] = play(w, ['first', 'second'], [('first', 'BEGIN'), ('first', ins), ('second', 'BEGIN'), ('second', ins), ('first', 'ROLLBACK'), ('second', 'COMMIT')])
        # an open UPDATE: what do the others read?
        fresh(); out['others_read'] = play(w, ['first', 'second'], [('first', 'BEGIN'), ('first', 'UPDATE messages SET tokens = 16'), ('second', 'SELECT SUM(tokens) FROM messages'), ('first', 'ROLLBACK')])
        w.run('DROP OWNED BY report_reader; DROP ROLE report_reader')
    finally: w.remove()
    json.dump(out, open(HERE + '/pg.json', 'w'), indent=1, ensure_ascii=False, default=str); print(out['version'], len(Q), 'queries')
