"""The eight plans of the Plan reading lab on PostgreSQL 18.7 and the course's big tables; run by measure.py (part lab), kept in l5.json."""


def times(w, q): return [float(w.rows('EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF) ' + q)[-1][0].split()[2]) for _ in range(5)]


def run(w, plan):
    o = {}; T = 'ANALYZE, SUMMARY OFF'; X = lambda q, n=2: plan(q, T, n)
    # 1 a rare value under ORDER BY id LIMIT 10
    q = "SELECT id, body FROM messages WHERE tokens = 2000 ORDER BY id LIMIT 10"; o['limit'] = {'sql': q, 'text': X(q), 'true': w.one('SELECT COUNT(*) FROM messages WHERE tokens = 2000')}
    w.run('CREATE INDEX messages_tokens ON messages (tokens)'); o['limit']['index on tokens alone'] = X(q); w.run('DROP INDEX messages_tokens')
    w.run('CREATE INDEX messages_tokens_id ON messages (tokens, id)'); o['limit']['after'] = X(q); w.run('DROP INDEX messages_tokens_id')
    # 2 a prepared statement with one plan for every city
    q = 'SELECT SUM(tokens) FROM users JOIN chats ON chats.user_id = users.id JOIN messages ON messages.chat_id = chats.id WHERE city = $1'; w.run('PREPARE usage(text) AS ' + q)
    w.run('SET plan_cache_mode = force_generic_plan'); o['generic'] = {'sql': 'PREPARE usage(text) AS ' + q + ";\nEXECUTE usage('New York');", 'text': X("EXECUTE usage('New York')", 3)}
    w.run('SET plan_cache_mode = force_custom_plan'); o['generic']['after'] = X("EXECUTE usage('New York')", 3); o['generic']['small city'] = X("EXECUTE usage('Ibadan')", 3); w.run('RESET ALL')
    # 3 correlated columns under a join
    q = "SELECT users.id, COUNT(*) AS chat_count FROM users JOIN chats ON chats.user_id = users.id WHERE city = 'London' AND country = 'United Kingdom' GROUP BY users.id ORDER BY chat_count DESC LIMIT 5"
    w.run('CREATE TABLE lab_users AS SELECT * FROM users'); w.run('ALTER TABLE lab_users ADD PRIMARY KEY (id)'); w.run('ANALYZE lab_users'); q2 = q.replace('users', 'lab_users')
    o['corr'] = {'sql': q2, 'text': X(q2)}; w.run('CREATE STATISTICS lab_place ON city, country FROM lab_users'); w.run('ANALYZE lab_users'); o['corr']['after'] = X(q2); w.run('DROP TABLE lab_users')
    # 4 parallel workers
    w.run('SET max_parallel_workers_per_gather = 2'); q = "SELECT sender, COUNT(*), AVG(tokens) FROM messages WHERE sent_at < '2025-12-01' GROUP BY sender"; o['par'] = {'sql': q, 'text': X(q)}; w.run('RESET ALL')
    # 5 a bitmap that does not fit
    w.run('CREATE INDEX messages_tokens ON messages (tokens)'); q = 'SELECT COUNT(body) FROM messages WHERE tokens < 15'; o['lossy'] = {'sql': q, 'text': X(q)}
    w.run("SET work_mem = '64MB'"); o['lossy']['after'] = X(q); w.run('RESET ALL'); w.run('DROP INDEX messages_tokens')
    # 6 a subquery that runs once for every row
    q = "SELECT users.id, (SELECT MAX(sent_at) FROM chats JOIN messages ON messages.chat_id = chats.id WHERE chats.user_id = users.id) AS last_message FROM users WHERE city = 'Ibadan'"; o['subplan'] = {'sql': q, 'text': X(q)}
    # 7 a sort that spills
    q = 'SELECT * FROM chats ORDER BY title, id'; o['spill'] = {'sql': q, 'text': X(q), 'ms, five runs': times(w, q)}; w.run("SET work_mem = '256MB'"); o['spill'].update({'after': X(q), 'after: ms, five runs': times(w, q)}); w.run('RESET ALL')
    # 8 statistics older than the rows
    w.run('CREATE TABLE stale (id integer, user_id integer, title text)'); w.run("INSERT INTO stale SELECT i, i % 100, 'x' FROM generate_series(1, 1000) i"); w.run('ANALYZE stale'); w.run('CREATE INDEX ON stale (user_id)')
    q = 'SELECT * FROM stale WHERE user_id = 7'; w.run("INSERT INTO stale SELECT i, CASE WHEN i % 10 = 0 THEN i % 100 ELSE 7 END, 'x' FROM generate_series(1001, 1000000) i"); o['stale'] = {'sql': q, 'text': X(q)}
    w.run('ANALYZE stale'); o['stale']['after'] = X(q); w.run('DROP TABLE stale'); return o
