"""What one answer costs in PostgreSQL 18.7 on the big tables (pg_big), and who asks (part 'cost' of l12.json). Pages: hit + read, second run (dbw.count). Times: median of 21 runs after 3, rough."""
import json, os, statistics, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
from dbw import World
from redis_own import Redis
import store
LIST = 'SELECT id, title FROM chats WHERE user_id = {} ORDER BY started_at DESC LIMIT 20'
USED = 'SELECT c.model_id, SUM(m.tokens) AS tokens_used FROM chats c JOIN messages m ON m.chat_id = c.id WHERE c.user_id = {} GROUP BY c.model_id ORDER BY c.model_id'
def ms(f, n=21):
    t = []
    for _ in range(n + 3): a = time.perf_counter(); f(); t.append((time.perf_counter() - a) * 1000)
    return round(statistics.median(t[3:]), 3)
with World('pg_big', 55412, '~/kb_data/db/lessons/l12/big') as w, Redis(55612, '~/kb_data/db/lessons/l12/redis') as R:
    d = {}
    six = w.one('SELECT MIN(user_id) FROM (SELECT user_id FROM chats WHERE user_id > 1000 GROUP BY user_id HAVING COUNT(*) = 6) s'); d['user with 6 chats'] = six
    look = lambda q: {**{k: v for k, v in w.count(q).items() if k in ('rows', 'pages', 'nodes')}, 'ms': ms(lambda: w.rows(q), 5)}
    d['list, no index'] = look(LIST.format(six))
    w.run('CREATE INDEX chats_user_started ON chats (user_id, started_at)'); w.run('CREATE INDEX messages_chat ON messages (chat_id)')
    d['list, index'] = look(LIST.format(six)); d['list, index, user 778'] = look(LIST.format(778))
    d['tokens used, user with 6 chats'] = look(USED.format(six)); d['tokens used, user 778'] = look(USED.format(778)); d['tokens used, user 778']['answer'] = [[a, int(b)] for a, b in w.rows(USED.format(778))]
    r = R.client(); rows = json.dumps([list(x) for x in w.rows(LIST.format(six))]); r.set('chats', rows); d['redis GET ms'] = ms(lambda: r.get('chats'), 201); d['copy bytes'] = {'value': len(rows), 'redis': r.memory_usage('chats')}
    # who asks: the app asks for the chat list each time a person sends a message
    per = [x[0] for x in w.rows("SELECT COUNT(*) AS n FROM messages m JOIN chats c ON c.id = m.chat_id WHERE m.sender = 'user' GROUP BY c.user_id ORDER BY n DESC")]; n = sum(per)
    d['who asks'] = {'requests': n, 'users': 100000, 'users who ask': len(per), 'top 1,000': sum(per[:1000]), 'top 10,000': sum(per[:10000]), 'share of 1%': round(sum(per[:1000]) / n, 4), 'share of 10%': round(sum(per[:10000]) / n, 4), 'curve': [[k, round(sum(per[:k]) / n, 4)] for k in (0, 100, 500, 1000, 2000, 5000, 10000, 20000, 30000, 50000, 70000, 100000)]}
    # all 100,000 lists in Redis: how much memory
    lists = {}
    for u, i, t in w.rows('SELECT user_id, id, title FROM (SELECT user_id, id, title, started_at, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY started_at DESC) AS place FROM chats) s WHERE place <= 20 ORDER BY user_id, started_at DESC'): lists.setdefault(u, []).append([i, t])
    r.flushall(); base = r.info('memory')['used_memory']; p = r.pipeline(transaction=False)
    for k, (u, v) in enumerate(lists.items()):
        p.set(f'chats:{u}', json.dumps(v), ex=300)
        if k % 5000 == 4999: p.execute()
    p.execute(); d['all lists'] = {'keys': r.dbsize(), 'bytes': r.info('memory')['used_memory'] - base}
    w.remove()
store.put({'cost': d}); print(json.dumps(d, indent=1))
