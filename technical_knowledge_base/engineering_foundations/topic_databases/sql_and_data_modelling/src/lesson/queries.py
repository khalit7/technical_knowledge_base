"""Every query of the lesson (Reading tab), run on PostgreSQL 18.7 on the course's small tables. python queries.py -> pg.json
{id: {sql, pg: what World.record() returned, for the page's result tables and the live box}} plus from_python's output and the checks behind the Advanced tab's corrections.
Run: python queries.py <an empty folder for the server> (needs psycopg). Each script starts from fresh small tables, as in the world's record.py. Port 55401; the server is removed at the end."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(HERE, '../../../src/world'); sys.path.insert(0, WORLD)
from dbw import World
SMALL = open(WORLD + '/small.sql').read()
JOIN3 = "FROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN users ON users.id = chats.user_id"

Q = {
 # 1 SELECT and WHERE
 'w10': "SELECT id, tokens\nFROM messages\nWHERE tokens > 10;",
 'and': "SELECT id, body\nFROM messages\nWHERE tokens > 10 AND sender = 'user';",
 'dq': 'SELECT id FROM messages WHERE sender = "user";',
 'prec': "SELECT id FROM messages WHERE chat_id = 1 OR chat_id = 3 AND tokens > 10 ORDER BY id;",
 'prec_br': "SELECT id FROM messages WHERE (chat_id = 1 OR chat_id = 3) AND tokens > 10 ORDER BY id;",
 # 2 ORDER BY and LIMIT
 'before': "SELECT id, tokens FROM messages;",
 'after': "UPDATE messages SET tokens = 6 WHERE id = 1;\nSELECT id, tokens FROM messages;",
 'latest': "SELECT id, sent_at\nFROM messages\nORDER BY sent_at DESC\nLIMIT 3;",
 # 3 NULL
 'ties': "SELECT id, tokens FROM messages WHERE tokens > 10 ORDER BY tokens DESC, id LIMIT 1;",
 'le10': "SELECT id, tokens FROM messages WHERE tokens <= 10;",
 'or_all': "SELECT id FROM messages WHERE tokens > 10 OR tokens <= 10;",
 'null_null': "SELECT NULL = NULL AS equal, 5 + NULL AS five_plus;",
 'times2': "SELECT id, tokens * 2 AS doubled FROM messages WHERE id >= 7 ORDER BY id;",
 'eq18': "SELECT id FROM messages WHERE tokens = 18;",
 'ne18': "SELECT id FROM messages WHERE tokens <> 18;",
 'eqnull': "SELECT id FROM messages WHERE tokens = NULL;",
 'isnull': "SELECT id FROM messages WHERE tokens IS NULL;",
 'notnull': "SELECT id FROM messages WHERE tokens IS NOT NULL;",
 'fixed18': "SELECT id, tokens\nFROM messages\nWHERE tokens <> 18 OR tokens IS NULL;",
 'distinct18': "SELECT id, tokens FROM messages WHERE tokens IS DISTINCT FROM 18;",
 'notin': "SELECT id FROM messages\nWHERE id NOT IN (SELECT reply_to FROM messages);",
 'notexists': "SELECT id FROM messages AS m\nWHERE NOT EXISTS (SELECT 1 FROM messages AS r WHERE r.reply_to = m.id)\nORDER BY id;",
 'nullsort': "SELECT id, tokens FROM messages ORDER BY tokens DESC, id LIMIT 3;",
 # 4 Join
 'join': "SELECT users.user_name, chats.title\nFROM users JOIN chats ON chats.user_id = users.id\nORDER BY chats.id;",
 'join3': "SELECT messages.id, users.user_name, messages.tokens\n" + JOIN3 + "\nWHERE messages.tokens > 10\nORDER BY messages.id;",
 'nulls_last': "SELECT id, tokens FROM messages ORDER BY tokens DESC NULLS LAST, id LIMIT 3;",
 'not18': "SELECT id FROM messages WHERE NOT (tokens = 18);",
 'check4': "SELECT id FROM messages WHERE chat_id = 1 AND sender = 'user';",
 'users_credits': "SELECT COUNT(*) FROM users JOIN credits ON credits.user_id = users.id;",
 'cross': "SELECT users.user_name, chats.title\nFROM users CROSS JOIN chats;",
 'fk': "INSERT INTO chats VALUES (6, 9, 1, 'Nobody''s chat', '2026-03-04 08:00:00');",
 # 5 Left join
 'left': "SELECT users.user_name, chats.title\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nORDER BY users.id, chats.id;",
 'left_on': "SELECT users.user_name, chats.title\nFROM users LEFT JOIN chats\n     ON chats.user_id = users.id AND chats.model_id = 1\nORDER BY users.id, chats.id;",
 'left_where': "SELECT users.user_name, chats.title\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nWHERE chats.model_id = 1\nORDER BY users.id, chats.id;",
 'nochat': "SELECT users.user_name\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nWHERE chats.id IS NULL;",
 'nochat_ne': "SELECT user_name\nFROM users\nWHERE NOT EXISTS (SELECT 1 FROM chats WHERE chats.user_id = users.id);",
 'karim_models': "SELECT models.model_name, chats.title\nFROM models LEFT JOIN chats\n     ON chats.model_id = models.id AND chats.user_id = 2\nORDER BY models.id;",
 'karim_where': "SELECT models.model_name, chats.title\nFROM models LEFT JOIN chats ON chats.model_id = models.id\nWHERE chats.user_id = 2\nORDER BY models.id;",
 # 6 Aggregates
 'sum_calc': "SELECT SUM(tokens * 2) AS spent FROM messages;",
 'agg': "SELECT COUNT(*) AS row_count, COUNT(tokens) AS known,\n       SUM(tokens) AS total, AVG(tokens) AS average\nFROM messages;",
 'avg0': "SELECT AVG(COALESCE(tokens, 0)) AS average FROM messages;",
 'sum_none': "SELECT COUNT(*), SUM(tokens) FROM messages WHERE chat_id = 5;",
 # 7 GROUP BY and HAVING
 'group': "SELECT chat_id, COUNT(*) AS message_count, SUM(tokens) AS total\nFROM messages\nGROUP BY chat_id\nORDER BY chat_id;",
 'having': "SELECT chat_id, SUM(tokens) AS total\nFROM messages\nGROUP BY chat_id\nHAVING SUM(tokens) > 10\nORDER BY chat_id;",
 'where_first': "SELECT chat_id, SUM(tokens) AS total\nFROM messages\nWHERE tokens > 10\nGROUP BY chat_id\nORDER BY chat_id;",
 'ungrouped': "SELECT chat_id, body, SUM(tokens) AS total\nFROM messages\nGROUP BY chat_id;",
 'by_key': "SELECT users.id, users.user_name, COUNT(chats.id) AS chat_count\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nGROUP BY users.id ORDER BY users.id;",
 'zero_count': "SELECT users.user_name, COUNT(chats.id) AS chat_count\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nGROUP BY users.id, users.user_name\nORDER BY users.id;",
 'chat5_zero': "SELECT chats.id, COUNT(messages.id) AS message_count\nFROM chats LEFT JOIN messages ON messages.chat_id = chats.id\nGROUP BY chats.id\nORDER BY chats.id;",
 'count_left': "SELECT users.user_name, COUNT(*) AS result_rows, COUNT(chats.id) AS chat_count\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nGROUP BY users.id, users.user_name\nORDER BY users.id;",
 # 8 Fan-out
 'right': "SELECT SUM(balance) AS credits_left FROM credits;",
 'wrong': "SELECT SUM(credits.balance) AS credits_left, COUNT(chats.id) AS chat_count\nFROM credits JOIN chats ON chats.user_id = credits.user_id;",
 'rows': "SELECT credits.user_id, credits.balance, chats.id AS chat_id\nFROM credits JOIN chats ON chats.user_id = credits.user_id\nORDER BY chats.id;",
 'notice': "SELECT COUNT(*) AS result_rows, COUNT(DISTINCT credits.user_id) AS user_count\nFROM credits JOIN chats ON chats.user_id = credits.user_id;",
 'per_user': "SELECT user_id, COUNT(*) AS chat_count\nFROM chats\nGROUP BY user_id\nORDER BY user_id;",
 'repair': "SELECT SUM(credits.balance) AS credits_left, SUM(per_user.chat_count) AS chat_count\nFROM credits LEFT JOIN (\n    SELECT user_id, COUNT(*) AS chat_count\n    FROM chats\n    GROUP BY user_id\n) AS per_user ON per_user.user_id = credits.user_id;",
 'repair_rows': "SELECT credits.user_id, credits.balance, per_user.chat_count\nFROM credits LEFT JOIN (\n    SELECT user_id, COUNT(*) AS chat_count\n    FROM chats\n    GROUP BY user_id\n) AS per_user ON per_user.user_id = credits.user_id\nORDER BY credits.user_id;",
 'sum_distinct': "SELECT SUM(DISTINCT credits.balance) AS credits_left\nFROM credits LEFT JOIN chats ON chats.user_id = credits.user_id;",
 'distinct_equal': "UPDATE credits SET balance = 500 WHERE user_id = 3;   -- Lucia now has as much as Emma\nSELECT SUM(balance) AS right_total FROM credits;\nSELECT SUM(DISTINCT credits.balance) AS credits_left\nFROM credits LEFT JOIN chats ON chats.user_id = credits.user_id;",
 'both_wrong': "SELECT credits.user_id, SUM(credits.balance) AS balance, SUM(messages.tokens) AS token_sum\nFROM credits JOIN chats ON chats.user_id = credits.user_id\n             JOIN messages ON messages.chat_id = chats.id\nGROUP BY credits.user_id\nORDER BY credits.user_id;",
 'both': "SELECT credits.user_id, credits.balance, per_user.token_sum\nFROM credits LEFT JOIN (\n    SELECT chats.user_id, SUM(messages.tokens) AS token_sum\n    FROM chats JOIN messages ON messages.chat_id = chats.id\n    GROUP BY chats.user_id\n) AS per_user ON per_user.user_id = credits.user_id\nORDER BY credits.user_id;",
 'wrong_left': "SELECT SUM(credits.balance) AS credits_left, COUNT(chats.id) AS chat_count\nFROM credits LEFT JOIN chats ON chats.user_id = credits.user_id;",
 'exists': "SELECT SUM(balance) AS credits FROM credits\nWHERE EXISTS (SELECT 1 FROM chats WHERE chats.user_id = credits.user_id);",
 # 9 The order of evaluation
 'whole': "SELECT users.user_name, SUM(messages.tokens) AS total\n" + JOIN3 + "\nWHERE messages.sender = 'user'\nGROUP BY users.id, users.user_name\nHAVING SUM(messages.tokens) > 12\nORDER BY total\nLIMIT 1;",
 'whole_nohaving': "SELECT users.user_name, SUM(messages.tokens) AS total\n" + JOIN3 + "\nWHERE messages.sender = 'user'\nGROUP BY users.id, users.user_name\nORDER BY total\nLIMIT 1;",
 'whole_from': "SELECT messages.id, users.user_name, messages.sender, messages.tokens\n" + JOIN3 + "\nORDER BY messages.id;",
 'whole_group': "SELECT users.user_name, SUM(messages.tokens) AS total\n" + JOIN3 + "\nWHERE messages.sender = 'user'\nGROUP BY users.id, users.user_name\nORDER BY users.id;",
 'alias': "SELECT id, tokens * 2 AS cost\nFROM messages\nWHERE cost > 25;",
 'alias_fixed': "SELECT id, tokens * 2 AS cost\nFROM messages\nWHERE tokens * 2 > 25;",
 'order_expr': "SELECT id, tokens * 2 AS cost FROM messages ORDER BY cost / 2;",
 'having_name': "SELECT chat_id, SUM(tokens) AS total FROM messages GROUP BY chat_id HAVING total > 10;",
 'group_name': "SELECT sender AS who, COUNT(*) AS row_count FROM messages GROUP BY who ORDER BY who;",
 'agg_where': "SELECT users.user_name, SUM(messages.tokens) AS total\n" + JOIN3 + "\nWHERE messages.sender = 'user' AND SUM(messages.tokens) > 12\nGROUP BY users.id, users.user_name;",
 # the exercise
 'x_tokens': "SELECT users.user_name, SUM(messages.tokens) AS total\n" + JOIN3 + "\nGROUP BY users.id, users.user_name\nORDER BY total DESC;",
 'x_empty': "SELECT chats.id, chats.title\nFROM chats LEFT JOIN messages ON messages.chat_id = chats.id\nWHERE messages.id IS NULL;",
 'x_spend': "SELECT users.user_name,\n       SUM(messages.tokens * models.credits_per_token) AS spent\nFROM messages JOIN chats  ON chats.id = messages.chat_id\n              JOIN models ON models.id = chats.model_id\n              JOIN users  ON users.id = chats.user_id\nGROUP BY users.id, users.user_name\nORDER BY spent DESC;",
}

# corrections of the Advanced tab (inv_a.md C1, C2): each shown once on 18.7; the page quotes the finding
ADV = {
 'subquery without alias': "SELECT * FROM (SELECT 1 AS a);",
 'NOT ENFORCED foreign key': "CREATE TABLE t (c INTEGER REFERENCES chats(id) NOT ENFORCED); INSERT INTO t VALUES (99); SELECT * FROM t;",
 'CHECK passes on NULL': "CREATE TABLE t (a INTEGER CHECK (a > 0)); INSERT INTO t VALUES (NULL); SELECT COUNT(*) FROM t;",
 'DO NOTHING returns no row': "INSERT INTO credits VALUES (1, 5) ON CONFLICT DO NOTHING RETURNING balance;",
 'unique index is enough': "CREATE TABLE t (a INTEGER, b INTEGER); CREATE UNIQUE INDEX t_a ON t (a); INSERT INTO t VALUES (1, 1); INSERT INTO t VALUES (1, 2) ON CONFLICT (a) DO UPDATE SET b = excluded.b; SELECT * FROM t;",
 'cycle with UNION stops': "WITH RECURSIVE r(n) AS (SELECT 1 UNION SELECT 3 - n FROM r) SELECT n FROM r;",
 'generated is virtual': "CREATE TABLE t (a INTEGER, b INTEGER GENERATED ALWAYS AS (a * 2)); SELECT attgenerated::text FROM pg_attribute WHERE attrelid = 't'::regclass AND attname = 'b';",
 'NOT NULL NOT VALID': "CREATE TABLE t (a INTEGER); INSERT INTO t VALUES (NULL); ALTER TABLE t ADD CONSTRAINT t_a NOT NULL a NOT VALID; INSERT INTO t VALUES (NULL);",
 'set default leaves old rows': "CREATE TABLE t (a INTEGER); INSERT INTO t VALUES (1); ALTER TABLE t ADD COLUMN c TIMESTAMPTZ; INSERT INTO t VALUES (2); ALTER TABLE t ALTER COLUMN c SET DEFAULT clock_timestamp(); INSERT INTO t VALUES (3); SELECT a, c IS NULL FROM t ORDER BY a;",
}

if __name__ == '__main__':
    out = {}
    w = World('blank', 55401, sys.argv[1])
    try:
        out['version'] = w.one('SHOW server_version')
        def fresh(): w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public'); w.run(SMALL)
        for part, D in (('q', Q), ('adv', ADV)):
            out[part] = {}
            for k, sql in D.items(): fresh(); out[part][k] = {'sql': sql, 'pg': w.record(sql)}
        fresh(); r = subprocess.run([sys.executable, HERE + '/from_python.py', w.dsn()], capture_output=True, text=True, check=True); out['from_python'] = r.stdout
    finally: w.remove()
    json.dump(out, open(HERE + '/pg.json', 'w'), indent=1, ensure_ascii=False); print(out['version'], len(Q), 'queries')
