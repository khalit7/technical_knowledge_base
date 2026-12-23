"""Round 1 (part 'extras' of l12.json), all on our own servers:
  away      look.py with a Redis that is stopped, that hangs (our own process held with SIGSTOP), and that is full: what it returns and after how many ms
  flight    single_flight.py with use_flight.py as printed: 200 callers, PostgreSQL and Redis real, how often PostgreSQL was asked
  once      load_once.py: 4 clients that stand for 4 programs, 200 callers, single flight in each; and a first owner that dies with its ticket
  late      a ticket that has ended (its query took longer than its life): the store is refused, the caller has its rows
  together  the query of user 778 alone and 20 at the same time on 20 connections (pg_big): why 200 of them take longer than 200 x 90 / 20 ms"""
import asyncio, json, os, signal, statistics, sys, time, uuid
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import psycopg, redis, redis.asyncio as aredis
from dbw import World
from redis_own import Redis
from single_flight import SingleFlight
import store
P = 55612; F = '~/kb_data/db/lessons/l12/'; d = {}; read = lambda f: open(H + '/' + f).read()
ns = {'redis': redis}; exec(read('look.py').replace('6379', str(P)), ns); look = ns['look']


def timed(key): t = time.perf_counter(); v = look(key); return {'returns': v, 'ms': round((time.perf_counter() - t) * 1000, 1)}
def client(): return aredis.Redis(port=P, decode_responses=True, max_connections=300)


with Redis(P, F + 'redis') as r:
    r.client().set('k', 'copy'); d['away'] = {'running': timed('k')}
    r.p.send_signal(signal.SIGSTOP)
    try: d['away']['hangs'] = timed('k')
    finally: r.p.send_signal(signal.SIGCONT)
d['away']['stopped'] = timed('k')
cache = redis.Redis(port=P, decode_responses=True, socket_timeout=.1, socket_connect_timeout=.1); ns['cache'], keep = cache, ns['cache']; d['away']["stopped, with redis-py's own retries"] = timed('k'); ns['cache'] = keep


async def programs(dsn):
    db = await psycopg.AsyncConnection.connect(dsn, autocommit=True); cache = client(); asked = 0
    QUESTION = 'SELECT c.model_id, SUM(m.tokens)::int FROM chats c JOIN messages m ON m.chat_id = c.id WHERE c.user_id = 1 GROUP BY c.model_id ORDER BY c.model_id'
    class Counted:
        pause = .05
        async def execute(self, q, p=None): nonlocal asked; asked += 1; await db.execute(f'SELECT pg_sleep({self.pause})'); return await db.execute(q, p)
    g = {'db': Counted(), 'cache': cache, 'json': json, 'asyncio': asyncio, 'SingleFlight': SingleFlight}
    exec(read('use_flight.py'), g); rows = await asyncio.gather(*[g['used'](1) for _ in range(200)]); before = asked
    later = await g['used'](1); other = await g['used'](3); direct = [list(x) for x in await (await db.execute(QUESTION.replace('= 1', '= 3'))).fetchall()]
    d['flight'] = {'callers': len(rows), 'asked': before, 'asked after one more call': asked - 1, 'another user, as the database says': other == direct != rows[0], 'the later call is equal': later == rows[0], 'rows': rows[0], 'all equal': all(x == rows[0] for x in rows), 'in Redis': await cache.get('used:1')}
    # the step table of section 8: three requests, one gives up; after each step: what is noted as running, whether Redis holds the answer, queries so far
    await cache.flushall(); asked = 0; steps = []; fl = g['flight']; go = lambda: asyncio.create_task(g['used'](1))
    async def note(): steps.append([list(fl.running), await cache.get('used:1') is not None, asked])
    Counted.pause = .4; T = []
    for _ in range(3): T.append(go()); await asyncio.sleep(.04); await note()
    T[0].cancel(); await asyncio.sleep(.04); await note(); got3 = await asyncio.gather(*T, return_exceptions=True); await note(); await g['used'](1); await note(); Counted.pause = .05
    d['three requests'] = {'steps': steps, 'got': [type(x).__name__ for x in got3]}
    n = {'asyncio': asyncio, 'uuid': uuid}; exec(read('load_once.py'), n); once = n['load_once']; await cache.flushall(); asked = 0; C = [client() for _ in range(4)]; S = [SingleFlight() for _ in range(4)]
    async def ask(key): return json.dumps(await (await Counted().execute(QUESTION)).fetchall())
    got = await asyncio.gather(*[S[i % 4].get('k', lambda k, i=i: once(C[i % 4], k, ask)) for i in range(200)]); d['once'] = {'callers': len(got), 'asked': asked, 'all equal': len(set(got)) == 1}
    await cache.flushall(); await cache.set('k', 'ticket of a dead program', nx=True, ex=10); t = time.time(); asked = 0; await once(C[0], 'k', ask); d['once'].update({'owner died: asked': asked, 'owner died: answer after s': round(time.time() - t, 1)})
    await cache.set('late', 'ticket A', nx=True, ex=1); await asyncio.sleep(1.2); d['late'] = {'store': await cache.set('late', 'rows', ifeq='ticket A', ex=300), 'afterwards': await cache.get('late')}
    for c in C + [cache]: await c.aclose()
    await db.close()


async def together(dsn, sql):
    C = [await psycopg.AsyncConnection.connect(dsn, autocommit=True) for _ in range(20)]
    async def one(c): t = time.perf_counter(); await (await c.execute(sql)).fetchall(); return (time.perf_counter() - t) * 1000
    for c in C: await one(c)
    alone = [await one(C[0]) for _ in range(5)]; many = []
    for _ in range(5): many += await asyncio.gather(*[one(c) for c in C])
    for c in C: await c.close()
    return {'alone ms': round(statistics.median(alone)), '20 at once ms': round(statistics.median(many)), 'cores': os.cpu_count()}

with World('empty', 55412, F + 'small') as w, Redis(P, F + 'redis'): asyncio.run(programs(w.dsn())); w.remove()
with World('pg_big', 55412, F + 'big', more={'max_connections': 60}) as w:
    w.run('CREATE INDEX chats_user_started ON chats (user_id, started_at)'); w.run('CREATE INDEX messages_chat ON messages (chat_id)')
    q = 'SELECT c.model_id, SUM(m.tokens)::bigint FROM chats c JOIN messages m ON m.chat_id = c.id WHERE c.user_id = 778 GROUP BY c.model_id'
    d['together'] = asyncio.run(together(w.dsn(), q)); w.remove()
with Redis(P, F + 'redis', '--maxmemory', '2mb') as r:
    c = r.client()
    try:
        for i in range(100000): c.set(f'k{i}', 'x' * 100)
    except redis.RedisError as e: d['away']['full: SET raises'] = type(e).__name__
store.put({'extras': d}); print(json.dumps(d, indent=1))
