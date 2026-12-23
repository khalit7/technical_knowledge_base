"""Every runnable example on the Reading tab: one source for the page (gen_js.py) and for the offline runs (pg/run_examples.py).
Each example: sql (SQLite, run live in the page and offline in Python's sqlite3 and the page's own sql.js),
pg (the PostgreSQL text when it differs; run offline on PostgreSQL 16 and the result stored), only='pg' when SQLite cannot run it.
Data: the root page's chat dataset plus messages.parent_id (see pg/pgc.py PARENT_SQL)."""

EX = {}
def ex(id, sql, pg=None, only=None, note='', cmp=None):
    EX[id] = dict(id=id, sql=sql.strip(), pg=(pg.strip() if pg else None), only=only, note=note, cmp=cmp)

# ---------- 1. logical order ----------
ex('q_alias', """SELECT id, tokens * 2 AS doubled
FROM messages
WHERE doubled > 1780
ORDER BY id;""")
ex('q_where_having', """-- WHERE filters rows before grouping; HAVING filters groups after
SELECT user_id, COUNT(*) AS chats
FROM chats
WHERE model <> 'mini'
GROUP BY user_id
HAVING COUNT(*) >= 4
ORDER BY chats DESC, user_id;""")

# ---------- 2. joins ----------
ex('j_left_trap', """-- Same LEFT JOIN, the model filter in two places
SELECT COUNT(DISTINCT u.id) AS users_left
FROM users u LEFT JOIN chats c ON c.user_id = u.id
WHERE c.model = 'reasoning';

SELECT COUNT(DISTINCT u.id) AS users_left
FROM users u LEFT JOIN chats c ON c.user_id = u.id AND c.model = 'reasoning';""")
ex('j_full', """WITH markets(code, name) AS (
  VALUES ('US', 'United States'), ('GB', 'United Kingdom'), ('DE', 'Germany'),
         ('IN', 'India'), ('ES', 'Spain'), ('MX', 'Mexico')
)
SELECT k.code, k.name, u.country, COUNT(u.id) AS users
FROM markets k
FULL OUTER JOIN users u ON u.country = k.code
GROUP BY k.code, k.name, u.country
ORDER BY COALESCE(k.code, u.country, 'zz');""")
ex('j_cross', """-- every plan x every model, even the empty combinations
SELECT p.plan, m.model, COUNT(c.id) AS chats
FROM (SELECT DISTINCT plan FROM users) p
CROSS JOIN (SELECT DISTINCT model FROM chats) m
LEFT JOIN users u ON u.plan = p.plan
LEFT JOIN chats c ON c.user_id = u.id AND c.model = m.model
GROUP BY p.plan, m.model
ORDER BY p.plan, m.model;""")
ex('j_self', """-- each reply next to the prompt it answers: messages joined to messages
SELECT a.id AS reply_id, q.content AS prompt, a.content AS reply, a.tokens
FROM messages a
JOIN messages q ON q.id = a.parent_id
WHERE a.role = 'assistant' AND a.chat_id = 11
ORDER BY a.id;""")
ex('j_semi', """-- users with at least one 'reasoning' chat
SELECT COUNT(*) AS rows_from_join
FROM users u JOIN chats c ON c.user_id = u.id
WHERE c.model = 'reasoning';

SELECT COUNT(*) AS users_from_exists
FROM users u
WHERE EXISTS (SELECT 1 FROM chats c WHERE c.user_id = u.id AND c.model = 'reasoning');""")
ex('j_anti', """-- users with no chats, three ways
SELECT COUNT(*) AS not_exists FROM users u
WHERE NOT EXISTS (SELECT 1 FROM chats c WHERE c.user_id = u.id);

SELECT COUNT(*) AS left_join_is_null FROM users u
LEFT JOIN chats c ON c.user_id = u.id
WHERE c.id IS NULL;

SELECT COUNT(*) AS not_in FROM users
WHERE id NOT IN (SELECT user_id FROM chats);""")
ex('j_notin_null', """-- users in a country where no team-plan user lives
SELECT COUNT(*) AS not_in FROM users
WHERE country NOT IN (SELECT country FROM users WHERE plan = 'team');

SELECT COUNT(*) AS not_exists FROM users u
WHERE NOT EXISTS (SELECT 1 FROM users t
                  WHERE t.plan = 'team' AND t.country = u.country);""")
ex('j_fanout', """-- wrong: chats are counted once per message
SELECT u.id, COUNT(c.id) AS chats, SUM(m.tokens) AS tokens
FROM users u
JOIN chats c ON c.user_id = u.id
JOIN messages m ON m.chat_id = c.id
WHERE u.id IN (1, 2, 3)
GROUP BY u.id ORDER BY u.id;

-- right: aggregate each child table on its own, then join
WITH c AS (SELECT user_id, COUNT(*) AS chats FROM chats GROUP BY user_id),
     t AS (SELECT c.user_id, SUM(m.tokens) AS tokens
           FROM messages m JOIN chats c ON c.id = m.chat_id GROUP BY c.user_id)
SELECT u.id, c.chats, t.tokens
FROM users u JOIN c ON c.user_id = u.id JOIN t ON t.user_id = u.id
WHERE u.id IN (1, 2, 3)
ORDER BY u.id;""")

# ---------- 3. aggregation ----------
ex('a_filter', """SELECT c.model,
       COUNT(*)                                           AS messages,
       COUNT(*)       FILTER (WHERE m.role = 'assistant') AS replies,
       SUM(m.tokens)  FILTER (WHERE m.role = 'assistant') AS reply_tokens,
       COUNT(DISTINCT c.user_id)                          AS users
FROM messages m
JOIN chats c ON c.id = m.chat_id
GROUP BY c.model
ORDER BY c.model;""")
ex('a_rollup', None or """SELECT u.plan, c.model, COUNT(*) AS chats
FROM chats c JOIN users u ON u.id = c.user_id
GROUP BY ROLLUP (u.plan, c.model)
ORDER BY u.plan NULLS LAST, c.model NULLS LAST;""", only='pg')
