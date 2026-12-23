"""How far apart do the latest 50 messages of a chat lie? For every chat with more than 50 messages: the number of table pages that hold its latest 50 (PostgreSQL 18.7, all 10 million)."""
from common16 import *; sys.path.insert(0, WORLD)
from dbw import World
w = World('pg_big', 55416, '~/kb_data/db/lessons/l16')
try:
    w.run("SET work_mem='1GB'"); w.run("""CREATE TEMP TABLE s AS SELECT chat_id, MAX(n) AS n, COUNT(DISTINCT p) FILTER (WHERE r <= 50) AS last_pages, COUNT(DISTINCT p) AS all_pages, MAX(sent_at)-MIN(sent_at) AS span, MAX(sent_at) AS last
FROM (SELECT chat_id, sent_at, (ctid::text::point)[0]::int AS p, ROW_NUMBER() OVER (PARTITION BY chat_id ORDER BY sent_at DESC, id DESC) AS r, COUNT(*) OVER (PARTITION BY chat_id) AS n FROM messages) t WHERE n > 50 GROUP BY chat_id""")
    print(w.rows('SELECT COUNT(*), percentile_disc(ARRAY[0.1,0.25,0.5,0.75,0.9]) WITHIN GROUP (ORDER BY last_pages), AVG(last_pages), MIN(last_pages), MAX(last_pages) FROM s'))
    print(w.rows('SELECT last_pages, COUNT(*) FROM s GROUP BY 1 ORDER BY 1'))
    for r in w.rows('SELECT s.*, user_id FROM s JOIN chats ON chats.id=chat_id ORDER BY n DESC LIMIT 25'): print(*r)
finally: w.remove()
