"""The Exercises lab: graded exercises on the chat data (the root page's dataset plus messages.parent_id), run in the
page's SQLite. The page grades a reader's query by running it and the reference solution on fresh copies of the data and
comparing the last result set: same number of columns, same rows (in order when 'ordered' is set, as a multiset otherwise),
numbers equal to 6 decimal places. Column names are not compared.
check.py runs every solution in Python's sqlite3 and stores the expected results (fallback and audit)."""

X = []
def x(id, level, topic, title, prompt, hint, sol, ordered=False):
    X.append(dict(id=id, level=level, topic=topic, title=title, prompt=prompt, hint=hint, sol=sol.strip(), ordered=ordered))

# level 1: warm-up
x('pro_de', 1, 'SELECT, WHERE', 'Pro users in Germany',
  "List the id and name of every user on the 'pro' plan whose country is 'DE', by id.",
  "Two conditions joined with AND.",
  "SELECT id, name FROM users WHERE plan = 'pro' AND country = 'DE' ORDER BY id;", True)
x('no_country', 1, 'NULL', 'Users with no country',
  "How many users have no country recorded? Return one number.",
  "country = NULL is never true; use IS NULL.",
  "SELECT COUNT(*) FROM users WHERE country IS NULL;")
x('longest', 1, 'ORDER BY, LIMIT', 'The five longest replies',
  "Return the id and tokens of the five assistant messages with the most tokens, longest first; break ties by the smaller id.",
  "ORDER BY tokens DESC, id, then LIMIT 5.",
  "SELECT id, tokens FROM messages WHERE role = 'assistant' ORDER BY tokens DESC, id LIMIT 5;", True)
x('per_model', 1, 'GROUP BY', 'Chats per model',
  "For each model, how many chats use it? Return model and count.",
  "GROUP BY model with COUNT(*).",
  "SELECT model, COUNT(*) FROM chats GROUP BY model;")
x('owners', 1, 'JOIN', 'Who owns chats 1 to 5',
  "For chats 1 to 5, return the chat id, its title (NULL if untitled) and the owner's name, by chat id.",
  "Join chats to users on chats.user_id = users.id.",
  "SELECT c.id, c.title, u.name FROM chats c JOIN users u ON u.id = c.user_id WHERE c.id BETWEEN 1 AND 5 ORDER BY c.id;", True)
# level 2: core
x('chats_incl_zero', 2, 'LEFT JOIN', 'Chats per user, zeros included',
  "Return every user's id and number of chats, including users with none (0), by user id.",
  "A LEFT JOIN keeps users with no chats; COUNT(c.id) counts only matched rows, while COUNT(*) would count the NULL row as 1.",
  "SELECT u.id, COUNT(c.id) FROM users u LEFT JOIN chats c ON c.user_id = u.id GROUP BY u.id ORDER BY u.id;", True)
x('never_chatted', 2, 'Anti join', 'Users who never opened a chat',
  "Return the id and name of every user who has no chats.",
  "NOT EXISTS (SELECT 1 FROM chats c WHERE c.user_id = u.id).",
  "SELECT id, name FROM users u WHERE NOT EXISTS (SELECT 1 FROM chats c WHERE c.user_id = u.id);")
x('heavy_users', 2, 'HAVING', 'Users with at least six chats',
  "Return user_id and number of chats for users with six or more chats.",
  "Filter groups with HAVING COUNT(*) >= 6; WHERE cannot see the count.",
  "SELECT user_id, COUNT(*) FROM chats GROUP BY user_id HAVING COUNT(*) >= 6;")
x('empty_chats', 2, 'Anti join', 'Chats with no messages',
  "Return the id of every chat that has no messages.",
  "LEFT JOIN messages and keep rows where the message id IS NULL, or use NOT EXISTS.",
  "SELECT c.id FROM chats c WHERE NOT EXISTS (SELECT 1 FROM messages m WHERE m.chat_id = c.id);")
x('plan_nulls', 2, 'Conditional aggregation', 'Missing countries by plan',
  "For each plan, return the plan, its number of users, and how many of them have no country.",
  "COUNT(*) FILTER (WHERE country IS NULL), or SUM(CASE WHEN country IS NULL THEN 1 ELSE 0 END), or COUNT(*) - COUNT(country).",
  "SELECT plan, COUNT(*), COUNT(*) FILTER (WHERE country IS NULL) FROM users GROUP BY plan;")
x('fanout', 2, 'Join fan-out', 'Chats and tokens, counted right',
  "For users 1 to 5, return user id, number of chats, and total tokens across all their messages. Careful: joining chats and messages in one go repeats each chat once per message.",
  "Aggregate chats and messages separately (two CTEs or subqueries), then join, or use COUNT(DISTINCT c.id).",
  """SELECT u.id, (SELECT COUNT(*) FROM chats c WHERE c.user_id = u.id),
       (SELECT SUM(m.tokens) FROM messages m JOIN chats c ON c.id = m.chat_id WHERE c.user_id = u.id)
FROM users u WHERE u.id BETWEEN 1 AND 5;""")
x('march_active', 2, 'COUNT DISTINCT', 'Active in March',
  "How many distinct users sent at least one message in March 2026? (created_at is text like '2026-03-15 10:00:00'.)",
  "Join messages to chats for the user; COUNT(DISTINCT c.user_id); filter created_at >= '2026-03-01' AND < '2026-04-01'.",
  "SELECT COUNT(DISTINCT c.user_id) FROM messages m JOIN chats c ON c.id = m.chat_id WHERE m.created_at >= '2026-03-01' AND m.created_at < '2026-04-01';")
x('impossible', 4, 'Data quality', 'Find the impossible rows',
  "Data checks are queries that should return nothing. Count the chats created before their owner signed up, plus the messages created before their chat was created. Return the two counts as one row.",
  "Two scalar subqueries in one SELECT, each joining the child to its parent and comparing created_at.",
  """SELECT (SELECT COUNT(*) FROM chats c JOIN users u ON u.id = c.user_id WHERE c.created_at < u.created_at),
       (SELECT COUNT(*) FROM messages m JOIN chats c ON c.id = m.chat_id WHERE m.created_at < c.created_at);""")
