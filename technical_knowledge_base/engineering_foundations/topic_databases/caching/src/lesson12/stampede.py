"""200 requests want the same missing answer at once (part 'stampede' of l12.json): how many queries reach PostgreSQL 18.7 (pg_big, indexes on chats (user_id, started_at) and messages (chat_id))?
The answer: the tokens that user 778 has used, by model. We count in the program (calls of load) and in the server (pg_stat_statements).
  nothing        each request: GET; a miss, so ask; SET
  single flight  the same through single_flight.py
  4 programs     four processes with 50 requests each, single flight in each
  4 programs, ticket   the same, and before asking the program takes a ticket in Redis (SET NX); who does not get it looks again every 20 ms
Each program has a pool of 20 connections. Also: 1,000 copies stored in one second, how many end in the same second, with a fixed life and with a random part (counted from EXPIRETIME)."""
import asyncio, collections, json, multiprocessing as mp, os, random, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
import psycopg, redis.asyncio as aredis
from dbw import World
from redis_own import Redis
from single_flight import SingleFlight
import store
USED = 'SELECT c.model_id, SUM(m.tokens)::bigint AS tokens_used FROM chats c JOIN messages m ON m.chat_id = c.id WHERE c.user_id = 778 GROUP BY c.model_id ORDER BY c.model_id'
KEY = 'used:778'


async def program(dsn, n, mode, start, out):
    r = aredis.Redis(port=55612, decode_responses=True, max_connections=300); pool = asyncio.Queue(); asked = 0
    for c in await asyncio.gather(*[psycopg.AsyncConnection.connect(dsn, autocommit=True) for _ in range(20)]): pool.put_nowait(c)
    await asyncio.gather(*[r.ping() for _ in range(n)])
    async def ask(key):
        nonlocal asked
        c = await pool.get()
        try: asked += 1; rows = await (await c.execute(USED)).fetchall()
        finally: pool.put_nowait(c)
        return json.dumps(rows)
    async def load(key):
        if mode != 'ticket': v = await ask(key); await r.set(key, v, ex=300); return v
        ticket = f'ticket {os.getpid()} {random.random()}'
        while True:
            if await r.set(key, ticket, nx=True, ex=10):
                v = await ask(key); await r.execute_command('SET', key, v, 'IFEQ', ticket, 'EX', 300); return v
            await asyncio.sleep(.02); v = await r.get(key)
            if v is not None and not v.startswith('ticket'): return v
    flight = SingleFlight()
    async def request():
        v = await r.get(KEY)
        if v is not None and not v.startswith('ticket'): return v
        return await (load(KEY) if mode == 'nothing' else flight.get(KEY, load))
    while time.time() < start: await asyncio.sleep(.001)
    t = time.perf_counter(); v = await asyncio.gather(*[request() for _ in range(n)]); ms = (time.perf_counter() - t) * 1000
    out.put((asked, len(set(v)), round(ms))); await r.aclose()
    while not pool.empty(): await pool.get_nowait().close()


def main(dsn, *a): asyncio.run(program(dsn, *a))


if __name__ == '__main__':
    d = {}
    with World('pg_big', 55412, '~/kb_data/db/lessons/l12/big', more={'shared_preload_libraries': 'pg_stat_statements', 'max_connections': 200}) as w, Redis(55612, '~/kb_data/db/lessons/l12/redis') as R:
        w.run('CREATE INDEX chats_user_started ON chats (user_id, started_at)'); w.run('CREATE INDEX messages_chat ON messages (chat_id)'); w.run('CREATE EXTENSION pg_stat_statements')
        w.rows(USED); d['pages of one query'] = w.count(USED)['pages']; q = mp.Queue()
        for name, progs, mode in [('nothing', 1, 'nothing'), ('single flight', 1, 'one'), ('4 programs', 4, 'one'), ('4 programs, ticket', 4, 'ticket')]:
            runs = []
            for _ in range(5):
                R.client().flushall(); w.run('SELECT pg_stat_statements_reset()'); start = time.time() + 1.5
                P = [mp.Process(target=main, args=(w.dsn(), 200 // progs, mode, start, q)) for _ in range(progs)]
                for p in P: p.start()
                got = [q.get(timeout=100) for _ in P]
                for p in P: p.join()
                s = w.rows("SELECT calls::int, (shared_blks_hit + shared_blks_read)::bigint FROM pg_stat_statements WHERE query LIKE 'SELECT c.model_id%' ")
                runs.append({'queries, counted by the programs': sum(g[0] for g in got), 'queries, counted by the server': s[0][0], 'pages': s[0][1], 'last answer after ms': max(g[2] for g in got)})
            d[name] = runs; print(name, runs, flush=True)
        r = R.client(); g = random.Random(12)
        for name, life in [('fixed', lambda: 300), ('random part', lambda: 300 + g.randint(0, 60))]:
            r.flushall()
            for i in range(1000): r.set(f'k{i}', 'x', ex=life())
            t = [r.expiretime(f'k{i}') for i in range(1000)]; n = collections.Counter(t); d['1,000 copies, ' + name] = {'most in one second': max(n.values()), 'seconds from first to last': max(t) - min(t), 'per second': [n[s] for s in range(min(t), max(t) + 1)]}
        print({k: v for k, v in d.items() if k.startswith('1,000')}); w.remove()
    store.put({'stampede': d})
