"""The small tables and every by-hand answer of the course: the one source. `python by_hand.py` writes small.sql, small.json, small_data.js (for the drawings) and chats_file/chats.json.
ASK: (key, lesson, SQL, answer, how). An answer is the list of rows of the script's last statement. The same questions run on PostgreSQL, on the page's
SQLite and on DuckDB, whose tables need small.sql without messages' reference to itself (check_world.py runs all of them, and works the answers out a second time in plain Python); ENGINES names the two that differ."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
COLUMNS = {
    'users': 'id user_name email tier city country joined_on', 'models': 'id model_name credits_per_token', 'chats': 'id user_id model_id title started_at',
    'messages': 'id chat_id reply_to sender body tokens sent_at', 'credits': 'user_id balance'}
COLUMNS = {t: c.split() for t, c in COLUMNS.items()}
ROWS = {
    'users': [[1, 'Emma', 'emma@example.com', 'pro', 'Berlin', 'Germany', '2026-01-12'], [2, 'Karim', 'karim@example.com', 'free', 'Paris', 'France', '2026-01-30'],
              [3, 'Lucia', 'lucia@example.com', 'pro', 'Madrid', 'Spain', '2026-02-14'], [4, 'Oskar', 'oskar@example.com', 'free', 'Berlin', 'Germany', '2026-02-27']],
    'models': [[1, 'mini', 2], [2, 'standard', 5], [3, 'large', 20]],
    'chats': [[1, 1, 2, 'Cooking rice', '2026-03-02 09:00:00'], [2, 1, 3, 'A poem', '2026-03-02 09:05:00'], [3, 3, 1, 'Welsh greetings', '2026-03-03 08:30:00'],
              [4, 2, 1, 'Money back', '2026-03-03 10:20:00'], [5, 2, 2, 'New chat', '2026-03-03 10:30:00']],
    'messages': [[1, 1, None, 'user', 'How do I cook rice?', 6, '2026-03-02 09:00:00'], [2, 1, 1, 'assistant', 'Rinse it, add two cups of water, simmer for 15 minutes.', 18, '2026-03-02 09:01:00'],
                 [3, 2, None, 'user', 'Write a poem about rain.', 5, '2026-03-02 09:05:00'], [4, 1, 1, 'assistant', 'Use twice as much water as rice and keep the lid on.', 18, '2026-03-02 09:07:00'],
                 [5, 3, None, 'user', 'How do I say good morning and good night in Welsh?', 14, '2026-03-03 08:30:00'], [6, 1, 4, 'user', 'And brown rice?', 4, '2026-03-03 10:15:00'],
                 [7, 4, None, 'user', 'Can I get my money back?', 12, '2026-03-03 10:20:00'], [8, 4, 7, 'assistant', 'Yes. A refund takes about five days.', None, '2026-03-03 10:21:00']],
    'credits': [[1, 500], [2, 90], [3, 240], [4, 150]]}
SCHEMA = '''CREATE TABLE users (
  id         INTEGER PRIMARY KEY,
  user_name  TEXT NOT NULL,
  email      TEXT NOT NULL,
  tier       TEXT NOT NULL,                      -- free or pro
  city       TEXT NOT NULL,
  country    TEXT NOT NULL,
  joined_on  DATE NOT NULL
);
CREATE TABLE models (
  id                INTEGER PRIMARY KEY,
  model_name        TEXT NOT NULL,
  credits_per_token INTEGER NOT NULL
);
CREATE TABLE chats (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  model_id   INTEGER NOT NULL REFERENCES models(id),
  title      TEXT NOT NULL,
  started_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE messages (
  id         INTEGER PRIMARY KEY,
  chat_id    INTEGER NOT NULL REFERENCES chats(id),
  reply_to   INTEGER REFERENCES messages(id),    -- NULL: it opens the chat
  sender     TEXT NOT NULL,                      -- user or assistant
  body       TEXT NOT NULL,
  tokens     INTEGER,                            -- NULL: not counted yet
  sent_at    TIMESTAMPTZ NOT NULL
);
CREATE TABLE credits (
  user_id INTEGER PRIMARY KEY REFERENCES users(id),
  balance INTEGER NOT NULL CHECK (balance >= 0)
);
'''
q = lambda v: 'NULL' if v is None else str(v) if isinstance(v, int) else "'" + v.replace("'", "''") + "'"
SMALL_SQL = SCHEMA + '\n' + '\n'.join('INSERT INTO ' + t + ' VALUES\n' + ',\n'.join('  (' + ', '.join(map(q, r)) + ')' for r in rows) + ';' for t, rows in ROWS.items()) + '\n'
CHARGES = '''CREATE TABLE charges (
  message_id INTEGER PRIMARY KEY REFERENCES messages(id),
  user_id    INTEGER NOT NULL REFERENCES users(id),
  amount     INTEGER NOT NULL
);
'''
USAGE = '''CREATE TABLE daily_usage (
  user_id INTEGER,
  used_on DATE,
  tokens  INTEGER NOT NULL,
  PRIMARY KEY (user_id, used_on)
);
'''
ADD = """INSERT INTO daily_usage VALUES (2, '2026-03-03', %d)
  ON CONFLICT (user_id, used_on) DO UPDATE SET tokens = daily_usage.tokens + excluded.tokens;
"""
CHARGE = 'INSERT INTO charges VALUES (8, 2, 32) ON CONFLICT (message_id) DO NOTHING;\n'
PAY = 'UPDATE credits SET balance = balance - 32 WHERE user_id = 2;\n'
RANKS = "RANK() OVER (PARTITION BY chat_id ORDER BY tokens DESC NULLS LAST)"
ASK = [
    # ---- lesson 1
    ('filter.more_than_10', 1, 'SELECT id, tokens FROM messages WHERE tokens > 10 ORDER BY id;', [[2, 18], [4, 18], [5, 14], [7, 12]], 'four messages'),
    ('filter.10_or_less', 1, 'SELECT id, tokens FROM messages WHERE tokens <= 10 ORDER BY id;', [[1, 6], [3, 5], [6, 4]], 'three messages; 4 + 3 = 7, not 8: message 8 is in neither list'),
    ('null.find', 1, 'SELECT id FROM messages WHERE tokens IS NULL;', [[8]], 'the only way to find it; tokens = NULL finds nothing'),
    ('null.equals_null', 1, 'SELECT id FROM messages WHERE tokens = NULL;', [], 'NULL = NULL is not true, it is unknown'),
    ('null.not_equal', 1, 'SELECT id FROM messages WHERE tokens <> 18 ORDER BY id;', [[1], [3], [5], [6], [7]], 'five; two have 18; message 8 is missing from both'),
    ('null.not_in_list', 1, 'SELECT id FROM messages WHERE tokens NOT IN (18, 14) ORDER BY id;', [[1], [3], [6], [7]], 'four, without message 8'),
    ('null.not_in_empty', 1, 'SELECT id FROM messages WHERE id NOT IN (SELECT reply_to FROM messages);', [], '"messages nobody replied to": no rows at all, because the list 1, 1, 4, 7 also holds NULL'),
    ('null.not_exists', 1, 'SELECT id FROM messages m\nWHERE NOT EXISTS (SELECT 1 FROM messages r WHERE r.reply_to = m.id)\nORDER BY id;', [[2], [3], [5], [6], [8]], 'the right answer: five messages'),
    ('aggregate.all', 1, 'SELECT COUNT(*) AS messages, COUNT(tokens) AS counted, SUM(tokens) AS tokens, AVG(tokens) AS average FROM messages;', [[8, 7, 77, 11]], '6+18+5+18+14+4+12 = 77; the average divides by 7, not by 8'),
    ('aggregate.null_as_0', 1, 'SELECT AVG(COALESCE(tokens, 0)) AS average FROM messages;', [[9.625]], '77 / 8'),
    ('join.inner', 1, 'SELECT user_name, title\nFROM users JOIN chats ON chats.user_id = users.id\nORDER BY chats.id;', [['Emma', 'Cooking rice'], ['Emma', 'A poem'], ['Lucia', 'Welsh greetings'], ['Karim', 'Money back'], ['Karim', 'New chat']], 'five rows; Oskar is gone'),
    ('join.left', 1, 'SELECT user_name, title\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nORDER BY users.id, chats.id;', [['Emma', 'Cooking rice'], ['Emma', 'A poem'], ['Karim', 'Money back'], ['Karim', 'New chat'], ['Lucia', 'Welsh greetings'], ['Oskar', None]], 'six rows; Oskar with NULL'),
    ('join.chats_per_user', 1, 'SELECT user_name, COUNT(*) AS result_rows, COUNT(chats.id) AS chats\nFROM users LEFT JOIN chats ON chats.user_id = users.id\nGROUP BY users.id, user_name ORDER BY users.id;', [['Emma', 2, 2], ['Karim', 2, 2], ['Lucia', 1, 1], ['Oskar', 1, 0]], 'COUNT(*) counts the row that the left join kept for Oskar'),
    ('double.right', 1, 'SELECT SUM(balance) FROM credits;', [[980]], '500 + 90 + 240 + 150'),
    ('double.wrong', 1, 'SELECT SUM(balance)\nFROM credits JOIN chats ON chats.user_id = credits.user_id;', [[1420]], '2 x 500 + 2 x 90 + 240: Emma and Karim once per chat, Oskar not at all'),
    ('double.per_user', 1, 'SELECT user_name, SUM(balance) AS balance\nFROM users JOIN credits ON credits.user_id = users.id\n           JOIN chats ON chats.user_id = users.id\nGROUP BY users.id, user_name ORDER BY users.id;', [['Emma', 1000], ['Karim', 180], ['Lucia', 240]], 'the same mistake seen per user'),
    ('double.fixed', 1, 'SELECT SUM(balance) FROM credits\nWHERE EXISTS (SELECT 1 FROM chats WHERE chats.user_id = credits.user_id);', [[830]], 'users with at least one chat, each once: 500 + 90 + 240'),
    ('group.per_chat', 1, 'SELECT chat_id, COUNT(*) AS messages, SUM(tokens) AS tokens\nFROM messages GROUP BY chat_id ORDER BY chat_id;', [[1, 4, 46], [2, 1, 5], [3, 1, 14], [4, 2, 12]], 'four groups; chat 5 has no messages, so no group'),
    ('group.having', 1, 'SELECT chat_id, SUM(tokens) AS tokens\nFROM messages GROUP BY chat_id HAVING SUM(tokens) > 10 ORDER BY chat_id;', [[1, 46], [3, 14], [4, 12]], 'three chats with more than 10 tokens'),
    ('group.where_first', 1, 'SELECT chat_id, SUM(tokens) AS tokens\nFROM messages WHERE tokens > 10 GROUP BY chat_id ORDER BY chat_id;', [[1, 36], [3, 14], [4, 12]], 'WHERE drops messages before the sum: 18 + 18'),
    ('cost.per_user', 1, 'SELECT user_name, SUM(tokens * credits_per_token) AS spent\nFROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN models ON models.id = chats.model_id\n              JOIN users ON users.id = chats.user_id\nGROUP BY users.id, user_name ORDER BY users.id;', [['Emma', 330], ['Karim', 24], ['Lucia', 28]], 'Emma 46 x 5 + 5 x 20, Karim 12 x 2, Lucia 14 x 2; 382 together'),
    ('cost.per_model', 1, 'SELECT model_name, SUM(tokens) AS tokens, SUM(tokens * credits_per_token) AS spent\nFROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN models ON models.id = chats.model_id\nGROUP BY model_name ORDER BY spent DESC;', [['standard', 46, 230], ['large', 5, 100], ['mini', 26, 52]], 'the order by tokens differs from the order by credits'),
    # ---- lesson 2
    ('window.running', 2, 'SELECT id, tokens, SUM(tokens) OVER (PARTITION BY chat_id ORDER BY id) AS so_far\nFROM messages WHERE chat_id = 1 ORDER BY id;', [[1, 6, 6], [2, 18, 24], [4, 18, 42], [6, 4, 46]], 'tokens so far in chat 1'),
    ('window.running_by_tokens', 2, 'SELECT id, tokens, SUM(tokens) OVER (ORDER BY tokens) AS so_far\nFROM messages WHERE chat_id = 1 ORDER BY tokens, id;', [[6, 4, 4], [1, 6, 10], [2, 18, 46], [4, 18, 46]], 'the trap: rows that tie are added together, so both show 46'),
    ('window.previous', 2, 'SELECT id, chat_id, LAG(id) OVER (PARTITION BY chat_id ORDER BY id) AS previous\nFROM messages ORDER BY chat_id, id;', [[1, 1, None], [2, 1, 1], [4, 1, 2], [6, 1, 4], [3, 2, None], [5, 3, None], [7, 4, None], [8, 4, 7]], 'the previous message of the same chat; for 4 it is 2, while 4 replies to 1'),
    ('window.ranks', 2, 'SELECT id, tokens,\n  ROW_NUMBER() OVER (ORDER BY tokens DESC, id) AS row_no,\n  RANK()       OVER (ORDER BY tokens DESC) AS rank_no,\n  DENSE_RANK() OVER (ORDER BY tokens DESC) AS dense_no\nFROM messages WHERE chat_id = 1 ORDER BY row_no;', [[2, 18, 1, 1, 1], [4, 18, 2, 1, 1], [1, 6, 3, 3, 2], [6, 4, 4, 4, 3]], 'messages 2 and 4 tie'),
    ('window.top_rank', 2, f'SELECT chat_id, id, tokens FROM (\n  SELECT *, {RANKS} AS place\n  FROM messages) AS ranked\nWHERE place = 1 ORDER BY chat_id, id;', [[1, 2, 18], [1, 4, 18], [2, 3, 5], [3, 5, 14], [4, 7, 12]], 'RANK keeps both of chat 1: five rows for four chats'),
    ('window.top_row_number', 2, 'SELECT chat_id, id, tokens FROM (\n  SELECT *, ROW_NUMBER() OVER (PARTITION BY chat_id ORDER BY tokens DESC NULLS LAST, id) AS place\n  FROM messages) AS ranked\nWHERE place = 1 ORDER BY chat_id;', [[1, 2, 18], [2, 3, 5], [3, 5, 14], [4, 7, 12]], 'ROW_NUMBER keeps one per chat'),
    ('window.top_nulls', 2, 'SELECT chat_id, id, tokens FROM (\n  SELECT *, ROW_NUMBER() OVER (PARTITION BY chat_id ORDER BY tokens DESC, id) AS place\n  FROM messages) AS ranked\nWHERE place = 1 ORDER BY chat_id;', [[1, 2, 18], [2, 3, 5], [3, 5, 14], [4, 8, None]], 'without NULLS LAST PostgreSQL puts the uncounted reply on top of chat 4'),
    ('steps.per_day', 2, 'SELECT user_name, date(sent_at) AS sent_on, SUM(tokens) AS tokens\nFROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN users ON users.id = chats.user_id\nGROUP BY users.id, user_name, date(sent_at) ORDER BY sent_on, users.id;', [['Emma', '2026-03-02', 47], ['Emma', '2026-03-03', 4], ['Karim', '2026-03-03', 12], ['Lucia', '2026-03-03', 14]], 'tokens per user per day (UTC)'),
    ('tree.down', 2, 'WITH RECURSIVE tree AS (\n  SELECT id, 1 AS depth FROM messages WHERE id = 1\n  UNION ALL\n  SELECT m.id, tree.depth + 1 FROM messages m JOIN tree ON m.reply_to = tree.id)\nSELECT id, depth FROM tree ORDER BY id;', [[1, 1], [2, 2], [4, 2], [6, 3]], 'all replies below message 1; it was answered twice'),
    ('tree.up', 2, 'WITH RECURSIVE thread AS (\n  SELECT id, reply_to, 1 AS step FROM messages WHERE id = 6\n  UNION ALL\n  SELECT m.id, m.reply_to, thread.step + 1 FROM messages m JOIN thread ON m.id = thread.reply_to)\nSELECT id, step FROM thread ORDER BY step;', [[6, 1], [4, 2], [1, 3]], 'what the model must read before it answers message 6: three messages, not the four of the chat'),
    ('write.upsert', 2, USAGE + ADD % 12 + ADD % 16 + 'SELECT tokens FROM daily_usage;', [[28]], 'the reply is counted at last, 16 tokens: 12 + 16'),
    ('write.upsert_retried', 2, USAGE + ADD % 12 + ADD % 16 + ADD % 16 + 'SELECT tokens FROM daily_usage;', [[44]], 'the same upsert sent twice adds twice'),
    ('write.charge_twice', 2, PAY + PAY + 'SELECT balance FROM credits WHERE user_id = 2;', [[26]], '16 tokens x 2 credits = 32; 90 - 32 - 32'),
    ('write.charge_once', 2, CHARGES + CHARGE + CHARGE + 'SELECT COUNT(*) AS charges, SUM(amount) AS amount FROM charges;', [[1, 32]], 'the second insert does nothing; subtract from credits only when the insert added a row (retry.sql)'),
    # ---- lesson 3
    ('model.lost_user', 3, 'DELETE FROM messages WHERE id = 5;\nSELECT user_name, city FROM users WHERE id = 3;', [['Lucia', 'Madrid']], 'with separate tables Lucia outlives her only message'),
    ('model.move', 3, "UPDATE users SET city = 'Hamburg' WHERE id = 1;\nSELECT COUNT(*) AS result_rows, COUNT(DISTINCT city) AS cities\nFROM messages JOIN chats ON chats.id = messages.chat_id JOIN users ON users.id = chats.user_id\nWHERE user_id = 1;", [[5, 1]], 'one row changed, and all five messages show the new city'),
]
ENGINES = {'window.top_nulls': {'SQLite, DuckDB': [[1, 2, 18], [2, 3, 5], [3, 5, 14], [4, 7, 12]], 'why': 'in descending order PostgreSQL puts NULL first, SQLite and DuckDB last; write NULLS LAST'}}
# ---- lesson 3: the one wide table, one row per message
WIDE_COLUMNS = ['message_id', 'sender', 'body', 'tokens', 'title', 'user_name', 'city', 'country', 'model_name', 'credits_per_token']
def wide():
    u, c, m = ({r[0]: dict(zip(COLUMNS[t], r)) for r in ROWS[t]} for t in ('users', 'chats', 'models')); out = []
    for r in ROWS['messages']:
        g = dict(zip(COLUMNS['messages'], r)); k = c[g['chat_id']]; p = u[k['user_id']]; d = m[k['model_id']]
        out.append([g['id'], g['sender'], g['body'], g['tokens'], k['title'], p['user_name'], p['city'], p['country'], d['model_name'], d['credits_per_token']])
    return out
WIDE = wide()
WIDE_SQL = 'CREATE TABLE everything AS\nSELECT messages.id AS message_id, sender, body, tokens, title, user_name, city, country, model_name, credits_per_token\nFROM messages JOIN chats ON chats.id = messages.chat_id\n              JOIN users ON users.id = chats.user_id\n              JOIN models ON models.id = chats.model_id;\n'
WIDE_ASK = [
    ('wide.update', "UPDATE everything SET city = 'Hamburg' WHERE user_name = 'Emma' AND message_id <= 4;\nSELECT DISTINCT user_name, city FROM everything WHERE user_name = 'Emma' ORDER BY city;", [['Emma', 'Berlin'], ['Emma', 'Hamburg']], 'Emma moves; an update that reaches four of her five rows leaves her in two cities'),
    ('wide.insert', "SELECT COUNT(*) FROM everything WHERE user_name = 'Oskar';", [[0]], 'Oskar has written nothing, so there is no row to keep him in; the same for the empty chat 5'),
    ('wide.delete', "DELETE FROM everything WHERE message_id = 5;\nSELECT COUNT(*) FROM everything WHERE user_name = 'Lucia';", [[0]], 'deleting one message deletes everything known about Lucia'),
    ('wide.repeats', "SELECT user_name, COUNT(*) AS times_city_is_written FROM everything GROUP BY user_name ORDER BY user_name;", [['Emma', 5], ['Karim', 2], ['Lucia', 1]], 'how often one fact is stored'),
    ('wide.split', 'SELECT COUNT(DISTINCT user_name) AS users, COUNT(DISTINCT title) AS chats, COUNT(DISTINCT model_name) AS models FROM everything;', [[3, 4, 3]], 'what separate tables can win back from the wide one: Oskar (user 4) and chat 5 were never in it'),
]
LOST = {'start': 90, 'first request': 50, 'second request': 30, 'one after the other': 10, 'the second write wins': 60, 'the first write wins': 40}

if __name__ == '__main__':
    open(os.path.join(HERE, 'small.sql'), 'w').write('-- The small tables. Written by by_hand.py; runs unchanged on PostgreSQL and SQLite.\n' + SMALL_SQL)
    s = '{\n' + ',\n'.join(f' "{t}": {{"columns": {json.dumps(COLUMNS[t])}, "rows": [\n' + ',\n'.join('  ' + json.dumps(r) for r in rows) + ']}' for t, rows in ROWS.items()) + ',\n "wide": {"columns": ' + json.dumps(WIDE_COLUMNS) + ', "rows": [\n' + ',\n'.join('  ' + json.dumps(r) for r in WIDE) + ']}\n}\n'
    json.loads(s); open(os.path.join(HERE, 'small.json'), 'w').write(s)
    js = {'sql': SMALL_SQL, 'tables': {t: {'columns': COLUMNS[t], 'rows': r} for t, r in ROWS.items()} | {'everything': {'columns': WIDE_COLUMNS, 'rows': WIDE}}}
    open(os.path.join(HERE, 'small_data.js'), 'w').write('// written by by_hand.py; do not edit\n(typeof window!=="undefined"?window:globalThis).DBW_SMALL=' + json.dumps(js, separators=(',', ':')) + ';\n')
    FILE = [dict(id=r[0], user_name=r[5], title=r[4], sender=r[1], body=r[2], tokens=r[3]) for r in WIDE]
    json.dump(FILE, open(os.path.join(HERE, 'chats_file/chats.json'), 'w'), indent=1); print(len(ASK) + len(WIDE_ASK), 'questions')
