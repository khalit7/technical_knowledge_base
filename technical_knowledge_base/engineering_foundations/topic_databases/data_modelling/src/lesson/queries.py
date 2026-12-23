"""Every query of the lesson (Reading tab), run on PostgreSQL 18.7. python queries.py <an empty folder for the server> -> pg.json
q: {id: {sql, setup, pg: what World.record() returned}}: each script starts from fresh small tables; `setup` (a table the page has shown before) runs first.
locks: two recorded runs with several sessions (who waits for whom), each played three times with the same record. fill: the new column filled in batches on the
100,000 messages of pg_small. Port 55403, one server after the other; both are removed at the end."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(HERE, '../../../src/world'); sys.path.insert(0, WORLD)
from dbw import World
from sessions import play
from by_hand import WIDE_SQL
SMALL = open(WORLD + '/small.sql').read(); WIDE = WIDE_SQL
SPENT = """SELECT users.user_name,
       SUM(messages.tokens * models.credits_per_token) AS spent
FROM messages JOIN chats  ON chats.id = messages.chat_id
              JOIN models ON models.id = chats.model_id
              JOIN users  ON users.id = chats.user_id
GROUP BY users.id, users.user_name
ORDER BY users.id;"""
RAISE = "UPDATE models SET credits_per_token = 6 WHERE id = 2;\n"
FILL = """UPDATE messages
SET token_price = models.credits_per_token
FROM chats JOIN models ON models.id = chats.model_id
WHERE chats.id = messages.chat_id"""
GUESTS = """CREATE TABLE chat_guests (
  chat_id    INTEGER NOT NULL REFERENCES chats(id),
  user_id    INTEGER NOT NULL REFERENCES users(id),
  permission TEXT NOT NULL,
  PRIMARY KEY (chat_id, user_id)
);
INSERT INTO chat_guests (chat_id, user_id, permission) VALUES
  (1, 3, 'read'), (1, 4, 'write'), (4, 1, 'read');
"""
BY_EMAIL = """CREATE TABLE people (
  email     TEXT PRIMARY KEY,
  user_name TEXT NOT NULL
);
CREATE TABLE people_chats (
  id         INTEGER PRIMARY KEY,
  user_email TEXT NOT NULL REFERENCES people(email),
  title      TEXT NOT NULL
);
INSERT INTO people SELECT email, user_name FROM users;
INSERT INTO people_chats
  SELECT chats.id, users.email, chats.title
  FROM chats JOIN users ON users.id = chats.user_id;
"""
CALLS = """CREATE TABLE model_calls (
  message_id INTEGER PRIMARY KEY REFERENCES messages(id),
  details    JSONB NOT NULL
);
INSERT INTO model_calls (message_id, details) VALUES
  (2, '{"finish_reason": "stop",   "temperature": 0.2}'),
  (4, '{"finish_reson":  "length", "temperature": 0.9}');
"""
DOCS = """CREATE TABLE documents (
  id    INTEGER PRIMARY KEY,
  title TEXT NOT NULL
);
CREATE TABLE document_versions (
  document_id INTEGER NOT NULL REFERENCES documents(id),
  version_no  INTEGER NOT NULL,
  body        TEXT NOT NULL,
  PRIMARY KEY (document_id, version_no)
);
CREATE TABLE document_owners (
  document_id INTEGER NOT NULL REFERENCES documents(id),
  user_id     INTEGER NOT NULL REFERENCES users(id),
  PRIMARY KEY (document_id, user_id)
);
"""
DOC_ROWS = """INSERT INTO documents (id, title) VALUES (1, 'Our recipes');
INSERT INTO document_versions (document_id, version_no, body) VALUES
  (1, 1, 'Rice'), (1, 2, 'Rice, soup'),
  (1, 3, 'Rice, soup, bread'), (1, 4, 'Rice, soup, bread, cake');
INSERT INTO document_owners (document_id, user_id) VALUES (1, 1), (1, 3), (1, 4);
"""
RATINGS = """CREATE TABLE ratings (
  message_id INTEGER NOT NULL REFERENCES messages(id),
  user_id    INTEGER NOT NULL REFERENCES users(id),
  rating     INTEGER NOT NULL CHECK (rating IN (-1, 1)),
  PRIMARY KEY (message_id, user_id)
);
INSERT INTO ratings (message_id, user_id, rating) VALUES
  (2, 1, -1), (4, 1, 1), (2, 3, -1), (8, 2, 1);
"""
CHANGE = "INSERT INTO ratings (message_id, user_id, rating) VALUES (2, 1, 1)\nON CONFLICT (message_id, user_id)\nDO UPDATE SET rating = excluded.rating;\n"
PER_MODEL = """SELECT models.model_name, COUNT(*) AS rated,
       COUNT(CASE WHEN ratings.rating = 1 THEN 1 END) AS good
FROM ratings JOIN messages ON messages.id = ratings.message_id
             JOIN chats    ON chats.id = messages.chat_id
             JOIN models   ON models.id = chats.model_id
GROUP BY models.id, models.model_name
ORDER BY models.id;"""
TYPO = "INSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (9, 5, 'asistant', 'Hello', 3, '2026-03-03 11:00:00');\n"
UNIQUE = 'ALTER TABLE users ADD UNIQUE (email);\n'

NV = 'ALTER TABLE messages ADD CONSTRAINT messages_token_price_not_null NOT NULL token_price NOT VALID'; VAL = 'ALTER TABLE messages VALIDATE CONSTRAINT messages_token_price_not_null'
Q = {
 # 1 the wide table
 'wide': WIDE.strip() + "\nSELECT message_id, user_name, city, title, model_name\nFROM everything ORDER BY message_id;",
 'one_table': (WIDE, "SELECT body, user_name, model_name\nFROM everything\nWHERE title = 'Cooking rice'\nORDER BY message_id;"),
 'move': (WIDE, "UPDATE everything SET city = 'Hamburg'\nWHERE user_name = 'Emma' AND message_id <= 4;\nSELECT city, COUNT(*) AS row_count\nFROM everything\nWHERE user_name = 'Emma'\nGROUP BY city\nORDER BY city;"),
 'oskar': (WIDE, "SELECT * FROM everything WHERE user_name = 'Oskar';"),
 'oskar_in': (WIDE, "INSERT INTO everything (user_name, city, country)\nVALUES ('Oskar', 'Berlin', 'Germany');\nSELECT message_id, body, title, user_name, city\nFROM everything WHERE user_name = 'Oskar';\nSELECT COUNT(*) AS message_count FROM everything;"),
 'lucia': (WIDE, "DELETE FROM everything WHERE message_id = 5;\nSELECT * FROM everything WHERE user_name = 'Lucia';"),
 # 2 normalisation
 'split_users': (WIDE, "CREATE TABLE split_users AS\n  SELECT DISTINCT user_name, city, country FROM everything;\nSELECT * FROM split_users ORDER BY user_name;"),
 'split_models': (WIDE, "SELECT DISTINCT model_name, credits_per_token FROM everything ORDER BY model_name;"),
 'split_chats': (WIDE, "SELECT DISTINCT title, user_name, model_name FROM everything ORDER BY title;"),
 'rejoin': (WIDE, """CREATE TABLE u AS SELECT DISTINCT user_name, city, country FROM everything;
CREATE TABLE c AS SELECT DISTINCT title, user_name, model_name FROM everything;
CREATE TABLE d AS SELECT DISTINCT model_name, credits_per_token FROM everything;
CREATE TABLE m AS SELECT message_id, sender, body, tokens, title FROM everything;
SELECT COUNT(*) AS joined FROM m JOIN c ON c.title = m.title JOIN u ON u.user_name = c.user_name JOIN d ON d.model_name = c.model_name;
SELECT COUNT(*) AS lost FROM (SELECT * FROM everything EXCEPT SELECT m.message_id, m.sender, m.body, m.tokens, m.title, u.user_name, u.city, u.country, d.model_name, d.credits_per_token
  FROM m JOIN c ON c.title = m.title JOIN u ON u.user_name = c.user_name JOIN d ON d.model_name = c.model_name) AS missing;"""),
 'move_ok': "UPDATE users SET city = 'Hamburg' WHERE id = 1;\nSELECT messages.id, users.user_name, users.city\nFROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN users ON users.id = chats.user_id\nWHERE users.id = 1\nORDER BY messages.id;",
 'lucia_ok': "DELETE FROM messages WHERE id = 5;\nSELECT user_name, city FROM users WHERE id = 3;",
 'split_two': (WIDE + "UPDATE everything SET city = 'Hamburg' WHERE user_name = 'Emma' AND message_id <= 4;\n", "SELECT DISTINCT user_name, city, country FROM everything ORDER BY user_name, city;"),
 'two_emmas': (WIDE + "INSERT INTO everything VALUES (9, 'user', 'Ciao', 2, 'Pasta', 'Emma', 'Rome', 'Italy', 'mini', 2);\n", """CREATE TABLE u AS SELECT DISTINCT user_name, city, country FROM everything;
SELECT COUNT(*) AS joined FROM (SELECT message_id, user_name FROM everything) AS m JOIN u ON u.user_name = m.user_name;"""),
 # 3 a fact that stands twice
 'country': "SELECT city, country, COUNT(*) AS user_count\nFROM users\nGROUP BY city, country\nORDER BY city;",
 'spent': SPENT,
 'spent_raised': RAISE + SPENT,
 'spent_kept': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\n" + FILL + ";\n" + RAISE, "SELECT chats.user_id, SUM(messages.tokens * messages.token_price) AS spent\nFROM messages JOIN chats ON chats.id = messages.chat_id\nGROUP BY chats.user_id ORDER BY chats.user_id;"),
 'counter_check': "ALTER TABLE chats ADD COLUMN message_count INTEGER NOT NULL DEFAULT 0;\nUPDATE chats SET message_count = (SELECT COUNT(*) FROM messages\n                                  WHERE messages.chat_id = chats.id);\nDELETE FROM messages WHERE id = 6;\nSELECT chats.id, chats.message_count,\n       COUNT(messages.id) AS real_count\nFROM chats LEFT JOIN messages ON messages.chat_id = chats.id\nGROUP BY chats.id, chats.message_count\nHAVING chats.message_count <> COUNT(messages.id);",
 # 4 relationships
 'guests': GUESTS + "SELECT chats.title, users.user_name, chat_guests.permission\nFROM chat_guests JOIN chats ON chats.id = chat_guests.chat_id\n                 JOIN users ON users.id = chat_guests.user_id\nORDER BY chats.id, users.id;",
 'guest_twice': (GUESTS, "INSERT INTO chat_guests (chat_id, user_id, permission)\nVALUES (1, 3, 'write');"),
 # 5 keys
 'email_key': (BY_EMAIL, "UPDATE people SET email = 'emma.hamburg@example.com'\nWHERE email = 'emma@example.com';"),
 'email_ok': "UPDATE users SET email = 'emma.hamburg@example.com' WHERE id = 1;",
 'identity': "CREATE TABLE labels (\n  id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n  label_name TEXT NOT NULL UNIQUE\n);\nINSERT INTO labels (label_name) VALUES ('kitchen'), ('work')\nRETURNING id, label_name;",
 'gap': ("CREATE TABLE labels (\n  id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n  label_name TEXT NOT NULL UNIQUE\n);\nINSERT INTO labels (label_name) VALUES ('kitchen'), ('work');\n", "INSERT INTO labels (label_name) VALUES ('work');\nINSERT INTO labels (label_name) VALUES ('travel')\nRETURNING id, label_name;"),
 'identity_own': ("CREATE TABLE labels (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, label_name TEXT NOT NULL UNIQUE);\n", "INSERT INTO labels VALUES (7, 'home');"),
 'int_max': "SELECT 2147483647 + 1;",
 # 6 constraints
 'typo_in': "INSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (9, 5, 'asistant', 'Hello', 3, '2026-03-03 11:00:00');\nSELECT COUNT(*) AS reply_count\nFROM messages WHERE sender = 'assistant';",
 'c_check': 'UPDATE credits SET balance = balance - 100 WHERE user_id = 2;',
 'c_notnull': "INSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (9, 5, 'user', NULL, 3, '2026-03-03 11:00:00');",
 'c_unique': (UNIQUE, "INSERT INTO users\n  (id, user_name, email, tier, city, country, joined_on)\nVALUES (5, 'Emma', 'emma@example.com', 'free', 'Rome', 'Italy', '2026-03-04');"),
 'c_fk': "INSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (9, 99, 'user', 'Hello', 3, '2026-03-03 11:00:00');",
 'c_sender': (TYPO, "ALTER TABLE messages ADD CONSTRAINT messages_sender_check\n  CHECK (sender IN ('user', 'assistant'));\nUPDATE messages SET sender = 'assistant' WHERE sender = 'asistant';\nALTER TABLE messages ADD CONSTRAINT messages_sender_check\n  CHECK (sender IN ('user', 'assistant'));\nINSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (10, 5, 'asistant', 'Hello again', 4, '2026-03-03 11:05:00');"),
 'c_null': "ALTER TABLE messages ADD CONSTRAINT messages_tokens_check\n  CHECK (tokens >= 0);\nSELECT id, tokens FROM messages WHERE tokens IS NULL;",
 'del_user': 'DELETE FROM users WHERE id = 1;',
 'cascade': "ALTER TABLE messages\n  DROP CONSTRAINT messages_chat_id_fkey,\n  ADD CONSTRAINT messages_chat_id_fkey\n    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE;\nDELETE FROM chats WHERE id = 4;\nSELECT COUNT(*) AS messages_left FROM messages;",
 'cascade_guest': (GUESTS + "ALTER TABLE messages DROP CONSTRAINT messages_chat_id_fkey, ADD CONSTRAINT messages_chat_id_fkey FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE;\n", 'DELETE FROM chats WHERE id = 4;'),
 'cascade_user': ("ALTER TABLE messages DROP CONSTRAINT messages_chat_id_fkey, ADD CONSTRAINT messages_chat_id_fkey FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE;\n", 'DELETE FROM users WHERE id = 3;'),
 'invalid': "CREATE UNIQUE INDEX CONCURRENTLY messages_sender_key ON messages (sender);\nSELECT indexrelid::regclass::text AS index_name, indisvalid::text AS valid FROM pg_index WHERE indexrelid::regclass::text = 'messages_sender_key';",
 'set_null': "ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey, ADD CONSTRAINT messages_reply_to_fkey FOREIGN KEY (reply_to) REFERENCES messages(id) ON DELETE SET NULL;\nDELETE FROM messages WHERE id = 1;\nSELECT id, reply_to FROM messages WHERE chat_id = 1 ORDER BY id;",
 'account': (GUESTS, "BEGIN;\nDELETE FROM chat_guests WHERE user_id = 1 OR chat_id IN (SELECT id FROM chats WHERE user_id = 1);\nDELETE FROM messages WHERE chat_id IN (SELECT id FROM chats WHERE user_id = 1);\nDELETE FROM chats WHERE user_id = 1;\nDELETE FROM credits WHERE user_id = 1;\nDELETE FROM users WHERE id = 1;\nCOMMIT;"),
 'restrict': ("ALTER TABLE messages DROP CONSTRAINT messages_chat_id_fkey, ADD CONSTRAINT messages_chat_id_fkey FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE RESTRICT;\n", 'DELETE FROM chats WHERE id = 4;'),
 'no_action': 'DELETE FROM chats WHERE id = 4;',
 # 7 types
 'zones': "SELECT id,\n  sent_at AT TIME ZONE 'UTC' AS in_utc,\n  sent_at AT TIME ZONE 'Pacific/Honolulu' AS in_honolulu\nFROM messages\nWHERE id = 5;",
 'json': CALLS + "SELECT message_id FROM model_calls\nWHERE details ->> 'finish_reason' = 'length';",
 'json_keys': (CALLS, "SELECT message_id, details ->> 'finish_reason' AS finish_reason FROM model_calls ORDER BY message_id;"),
 'tz_input': "SET TimeZone = 'America/New_York';\nSELECT '2026-03-03 11:00:00'::timestamptz AT TIME ZONE 'UTC' AS in_utc;\nSET TimeZone = 'UTC';",
 'json_check': (CALLS.replace("{\"finish_reson\":  \"length\"", "{\"finish_reason\": \"length\""), "ALTER TABLE model_calls ADD CONSTRAINT has_reason CHECK (details ? 'finish_reason');\nINSERT INTO model_calls VALUES (6, '{\"finish_reson\": \"stop\"}');"),
 # 8, 9 changing a table
 'gap_found': "ALTER TABLE messages ADD COLUMN token_price INTEGER;\nALTER TABLE messages ADD CONSTRAINT messages_token_price_not_null NOT NULL token_price NOT VALID;\nALTER TABLE messages VALIDATE CONSTRAINT messages_token_price_not_null;",
 # step 4 on three rows: a new message, an old one left alone, an old one whose text changes; the other rows have a price
 'row_new': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\nUPDATE messages SET token_price = 5;\n", "BEGIN;\nINSERT INTO messages (id, chat_id, sender, body, tokens, sent_at) VALUES (9, 5, 'user', 'Hello', 3, '2026-03-03 11:00:00+00');\nROLLBACK;\n" + NV + ";\nINSERT INTO messages (id, chat_id, sender, body, tokens, sent_at) VALUES (9, 5, 'user', 'Hello', 3, '2026-03-03 11:00:00+00');\n" + VAL + ";"),
 'row_left': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\nUPDATE messages SET token_price = 5 WHERE id <> 1;\n", NV + ";\nSELECT id, token_price FROM messages WHERE id = 1;\n" + VAL + ";"),
 'row_changed': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\nUPDATE messages SET token_price = 5 WHERE id <> 1;\n", "UPDATE messages SET body = 'Hi' WHERE id = 1;\n" + NV + ";\nUPDATE messages SET body = 'Hi again' WHERE id = 1;\n" + VAL + ";"),
 'bill_gap': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\n" + FILL + " AND messages.id <> 2;\n", "SELECT SUM(messages.tokens * messages.token_price) AS spent FROM messages JOIN chats ON chats.id = messages.chat_id WHERE chats.user_id = 1;"),
 'edit_unfilled': ("ALTER TABLE messages ADD COLUMN token_price INTEGER;\nALTER TABLE messages ADD CONSTRAINT messages_token_price_not_null NOT NULL token_price NOT VALID;\n", "UPDATE messages SET body = 'Hi again' WHERE id = 1;"),
 'null_filled': "ALTER TABLE chats ADD COLUMN name TEXT;\nINSERT INTO chats (id, user_id, model_id, title, name, started_at) VALUES (6, 1, 1, 'A', 'A', '2026-03-04 09:00:00');\nUPDATE chats SET title = 'B' WHERE id = 6;\nUPDATE chats SET name = title WHERE name IS NULL;\nSELECT title, name FROM chats WHERE id = 6;\nUPDATE chats SET name = title WHERE name IS DISTINCT FROM title;\nSELECT title, name FROM chats WHERE id = 6;",
 'title_left_out': "ALTER TABLE chats ADD COLUMN name TEXT;\nINSERT INTO chats (id, user_id, model_id, name, started_at) VALUES (6, 1, 1, 'A', '2026-03-04 09:00:00');",
 'title_dropped': "ALTER TABLE chats ADD COLUMN name TEXT;\nALTER TABLE chats DROP COLUMN title;\nINSERT INTO chats (id, user_id, model_id, title, name, started_at) VALUES (6, 1, 1, 'A', 'A', '2026-03-04 09:00:00');",
 'add': "ALTER TABLE messages ADD COLUMN token_price INTEGER;\nSELECT id, tokens, token_price FROM messages WHERE id <= 2 ORDER BY id;",
 'add_nn': "ALTER TABLE messages ADD COLUMN language TEXT NOT NULL;",
 'add_nn_default': "ALTER TABLE messages ADD COLUMN language TEXT NOT NULL DEFAULT 'unknown';",
 'bad_type': "INSERT INTO messages\n  (id, chat_id, sender, body, tokens, sent_at)\nVALUES (9, 5, 'user', 'Hello', 'many', '2026-03-03 11:00:00');",
 'bad_column': "SELECT finish_reson FROM messages;",
 'float': "SELECT 0.1::float8 + 0.2::float8 AS total;",
 'rename': ("ALTER TABLE chats RENAME COLUMN title TO chat_name;\n", "SELECT title FROM chats;"),
 # Advanced, A8: a link that can point to two kinds of things
 'poly': "CREATE TABLE attachments (id INTEGER PRIMARY KEY, message_id INTEGER REFERENCES messages(id), chat_id INTEGER REFERENCES chats(id), file_name TEXT NOT NULL, CHECK (num_nonnulls(message_id, chat_id) = 1));\nINSERT INTO attachments VALUES (1, 8, NULL, 'receipt.pdf');\nINSERT INTO attachments VALUES (2, 8, 4, 'receipt.pdf');",
 'poly_orphan': "CREATE TABLE attachments (id INTEGER PRIMARY KEY, owner_type TEXT NOT NULL, owner_id INTEGER NOT NULL, file_name TEXT NOT NULL);\nINSERT INTO attachments VALUES (1, 'message', 99, 'receipt.pdf');",
 # exercise and the part's problem
 'docs': DOCS + DOC_ROWS + "SELECT version_no, body FROM document_versions\nWHERE document_id = 1\nORDER BY version_no DESC LIMIT 1;",
 'docs_new': (DOCS + DOC_ROWS, "INSERT INTO document_versions VALUES (1, 5, 'Rice, soup, bread, cake, tea');"),
 'docs_wide': (DOCS + DOC_ROWS, "SELECT COUNT(*) AS row_count FROM documents JOIN document_versions ON document_versions.document_id = documents.id JOIN document_owners ON document_owners.document_id = documents.id;"),
 'ratings': RATINGS + CHANGE + PER_MODEL,
 'rating_stranger': (RATINGS, "INSERT INTO ratings VALUES (5, 4, 1);"),
 'ratings_before': (RATINGS, PER_MODEL),
 'ratings_twice': (RATINGS, CHANGE + CHANGE + PER_MODEL),
}
PGONLY = ['identity', 'gap', 'cascade', 'zones', 'c_sender', 'c_null']   # the page's SQLite cannot run these
READ = 'SELECT body FROM messages WHERE id = 1'; ADD = 'ALTER TABLE messages ADD COLUMN token_price INTEGER'
LOOK = "SELECT application_name, mode, granted FROM pg_locks JOIN pg_stat_activity USING (pid) WHERE relation = 'messages'::regclass AND application_name <> 'look' ORDER BY granted DESC, application_name, mode"
WRITE = 'UPDATE messages SET tokens = 16 WHERE id = 8'
# section 8's table of locks: each of four statements holds its lock in an open transaction, each of the four asks (another row, so that only the table's lock counts); CREATE INDEX and VACUUM ask too
KINDS = {'read': READ, 'change': 'UPDATE messages SET tokens = 16 WHERE id = {row}', 'alter': 'ALTER TABLE messages ADD COLUMN extra_{row} INTEGER', 'validate': 'ALTER TABLE messages VALIDATE CONSTRAINT messages_token_price_not_null', 'create index': 'CREATE INDEX held_{row} ON messages (sender)'}
def lock_table(w):
    out = {'holds': {}, 'must wait': {}}
    for h, hold in KINDS.items():
        out['must wait'][h] = []
        for a, ask in list(KINDS.items()) + [('same row', KINDS['change'].replace('{row}', '1')), ('index', 'CREATE INDEX try_{row} ON messages (sender)'), ('vacuum', 'VACUUM messages')]:
            with w.connect() as x, w.connect() as y:
                x.execute('BEGIN'); x.execute(hold.format(row=1)); y.execute("SET lock_timeout = '300ms'")
                if a == 'read': out['holds'][h] = x.execute("SELECT mode FROM pg_locks WHERE relation = 'messages'::regclass AND pid = pg_backend_pid() AND mode <> 'AccessShareLock' UNION SELECT 'AccessShareLock' WHERE %s", (h == 'read',)).fetchall()
                try: a == 'vacuum' or y.execute('BEGIN'); y.execute(ask.format(row=2))
                except Exception as e: assert e.sqlstate == '55P03', e; out['must wait'][h].append(a)
                y.execute('ROLLBACK'); x.execute('ROLLBACK')
    return out
RUNS = {
 'rule_together': [('migration', 'BEGIN'), ('migration', NV), ('migration', VAL), ('app', READ), ('writer', WRITE), ('migration', 'COMMIT')],
 'rule_apart': [('migration', NV), ('migration', 'BEGIN'), ('migration', VAL), ('app', READ), ('writer', WRITE), ('migration', 'COMMIT')],
 'queue': [('report', 'BEGIN'), ('report', 'SELECT COUNT(*) FROM messages'), ('app', READ), ('migration', ADD), ('app', READ), ('look', LOOK), ('report', 'COMMIT')],
 'timeout': [('report', 'BEGIN'), ('report', 'SELECT COUNT(*) FROM messages'), ('migration', "SET lock_timeout = '500ms'"), ('migration', ADD), ('app', READ), ('look', 'SELECT pg_sleep(1.5)'), ('look', LOOK), ('report', 'COMMIT'), ('migration', ADD)],
 'big_fill': [('fill', 'BEGIN'), ('fill', 'UPDATE messages SET token_price = 5'), ('app', 'UPDATE messages SET tokens = 16 WHERE id = 8'), ('fill', 'COMMIT')],
 'small_fill': [('fill', 'BEGIN'), ('fill', 'UPDATE messages SET token_price = 5 WHERE id <= 4'), ('app', 'UPDATE messages SET tokens = 16 WHERE id = 8'), ('fill', 'COMMIT')]}

if __name__ == '__main__':
    out = {'q': {}, 'pgonly': PGONLY}
    w = World('blank', 55403, sys.argv[1])
    try:
        out['version'] = w.one('SHOW server_version')
        def fresh(setup=''): w.run('DROP SCHEMA public CASCADE; CREATE SCHEMA public'); w.run(SMALL + setup)
        for k, sql in Q.items():
            setup, sql = sql if isinstance(sql, tuple) else ('', sql); fresh(setup); out['q'][k] = {'sql': sql, 'pg': w.record(sql)}
            if setup: out['q'][k]['setup'] = setup
        out['locks'] = {}; fresh('ALTER TABLE messages ADD COLUMN token_price INTEGER; UPDATE messages SET token_price = 5; ' + NV); out['lock table'] = lock_table(w)
        for k, steps in RUNS.items():
            seen = []
            for _ in range(3): fresh('ALTER TABLE messages ADD COLUMN token_price INTEGER;' if 'fill' in k else 'ALTER TABLE messages ADD COLUMN token_price INTEGER; UPDATE messages SET token_price = 5;' if 'rule' in k else ''); seen.append(play(w, list(dict.fromkeys(s for s, _ in steps)), steps))
            assert seen[0] == seen[1] == seen[2], k; out['locks'][k] = seen[0]
        # a new version of the app writes the price before the old rows are filled, or after
    finally: w.remove()
    w = World('pg_small', 55403, sys.argv[1])
    try:
        lo, hi, n = w.rows('SELECT MIN(id), MAX(id), COUNT(*) FROM messages')[0]; left = lambda: w.one('SELECT COUNT(*) FROM messages WHERE token_price IS NULL')
        new = lambda i, price: w.run(f"INSERT INTO messages (id, chat_id, sender, body, tokens, sent_at{', token_price' if price else ''}) VALUES ({i}, 1, 'user', 'Hello', 3, now(){', 5' if price else ''})")
        F = {'ids': [lo, hi], 'rows': n, 'size before': w.size('messages')}; w.run(ADD); F['size after ADD COLUMN'] = w.size('messages'); F['empty after ADD COLUMN'] = left(); new(hi + 1, True); F['empty after a new message'] = left(); F['batches'] = []
        for a in range(1, hi + 1, 10000): F['batches'].append([a, a + 9999, w.run(f'{FILL}\n  AND messages.id BETWEEN {a} AND {a + 9999}\n  AND messages.token_price IS NULL'), left()])
        F['check'] = [w.run('ALTER TABLE messages ADD CONSTRAINT messages_token_price_not_null\n  NOT NULL token_price NOT VALID'), w.run('ALTER TABLE messages VALIDATE CONSTRAINT messages_token_price_not_null')]
        try: new(hi + 2, False); F['refused'] = None
        except Exception as e: F['refused'] = e.diag.message_primary
        # the wrong order: the old rows first, then the new version of the app; one old copy of the app writes in between
        w.run('ALTER TABLE messages DROP COLUMN token_price'); w.run(ADD); w.run(FILL); F['wrong order, empty after the fill'] = left(); new(hi + 2, False); F['wrong order, empty after one more message'] = left(); new(hi + 3, True); F['wrong order, in the end'] = left()
        out['fill'] = F
    finally: w.remove()
    json.dump(out, open(HERE + '/pg.json', 'w'), indent=1, ensure_ascii=False, default=str); print(out['version'], len(Q), 'queries')
