"""Free trials of the race (part 'race' of l12.json). PostgreSQL 18.7 with 1,000 users and 10,000 chats (pg_small) and Redis on the same computer.
One trial per user who has a chat. Two requests start together, in two threads, each with its own connections; nobody holds them in an order.
  reader: GET; a miss, so SELECT the user's chats; wait; SET what it read
  writer: rename the user's newest chat and tell the cache in the way of the strategy
Waits that we put in (the same for every strategy, seed 12): the reader begins after 0 to 10 ms and waits between SELECT and SET 0 to 10 ms in 90% of the trials and
10 to 100 ms in 10%; the writer begins after 0 to 10 ms and waits 0 to 10 ms between its two steps. 'no waits' means none of them.
After each trial we ask: does the cache hold a list for this user, and is it the list of the database? Names: 'write' is two renames; all others are a load and a rename. The other pair, for the table of three ways and two pairs:
'write, a load', 'delete, two renames', 'before, two renames' (python3 race.py pairs runs only these and keeps the rest; python3 race.py who runs 'write, a load' once more and notes who stored each wrong copy;
python3 race.py when runs 'before' and 'delete' once more and notes when the load read and stored; times are taken in this program, so an event at a border can be counted on its other side). For 'ttl' (its copies live 2 s) we ask for all users again, 2.5 s after the last trial."""
import json, os, random, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
from dbw import World
from redis_own import Redis
import store
LIST = 'SELECT id, title FROM chats WHERE user_id = %s ORDER BY started_at DESC, id DESC LIMIT 20'


def chats(db, u): return json.dumps([list(x) for x in db.execute(LIST, (u,)).fetchall()])


def reader(s, u, d, db, r, seen):
    time.sleep(d['reader']); k = f'chats:{u}'
    if s == 'version': k += ':v' + (r.get(f'version:{u}') or '0')
    copy = r.get(k)
    if copy is not None and not copy.startswith('ticket'): seen['hit'] += 1; return
    if s == 'ticket':
        t = f'ticket {random.random()}'; mine = r.set(k, t, nx=True, ex=10)
    seen['read'] = time.perf_counter(); v = chats(db, u); time.sleep(d['pause'])
    if s == 'ticket':
        if mine and r.execute_command('SET', k, v, 'IFEQ', t, 'EX', 300) is None: seen['refused'] += 1
    else: r.set(k, v, ex=2 if s == 'ttl' else 300)
    seen['store'] = time.perf_counter()


def writer(s, u, chat, title, d, db, r, seen):
    time.sleep(d['writer']); k = f'chats:{u}'; up = lambda: db.execute('UPDATE chats SET title = %s WHERE id = %s', (title, chat))
    if s == 'before':
        with db.transaction(): up(); r.delete(k); seen['del'] = time.perf_counter(); time.sleep(d['gap'])
        seen['commit'] = time.perf_counter()
        return
    up(); seen['commit'] = time.perf_counter()
    if s == 'write': v = chats(db, u); time.sleep(d['gap']); r.set(k, v, ex=300); return
    time.sleep(d['gap'])
    if s == 'version': r.incr(f'version:{u}')
    else: r.delete(k); seen['del'] = time.perf_counter()


class Notes:   # a Redis client that notes who stored last (for 'race.py who')
    def __init__(self, r, who, last): self.r, self.who, self.last = r, who, last
    def __getattr__(self, n): return getattr(self.r, n)
    def set(self, k, v, **o): x = self.r.set(k, v, **o); self.last[k] = self.who; return x


def wrong(users, s, db, r):   # how many of these users have a copy that differs from the database
    n = 0
    for u in users:
        k = f'chats:{u}' + (':v' + (r.get(f'version:{u}') or '0') if s == 'version' else ''); c = r.get(k)
        n += c is not None and not c.startswith('ticket') and c != chats(db, u)
    return n


WAY = [('before', 1), ('delete', 1), ('write', 1), ('ttl', 1), ('version', 1), ('ticket', 1), ('before', 0), ('delete', 0), ('write', 0), ('ticket', 0)]
PAIRS = [('before', 1, 1), ('write', 1, 0), ('delete', 1, 1), ('write', 0, 0), ('delete', 0, 1)]     # way, waits, two renames?
PAIRS = [(*x, x[0] + (', two renames' if x[2] else ', a load') + ('' if x[1] else ', no waits')) for x in PAIRS]
RUN = [('write', 1, 0, 'write, a load, who stored last')] if 'who' in sys.argv else [('before', 1, 0, 'before'), ('delete', 1, 0, 'delete')] if 'when' in sys.argv else PAIRS if 'pairs' in sys.argv else [(s, n, s == 'write', s + ('' if n else ', no waits')) for s, n in WAY] + PAIRS
res = store.get()['race'] if 'pairs' in sys.argv else {}; last, blame, when = {}, [], {'before': [], 'delete': []}
with World('pg_small', 55412, '~/kb_data/db/lessons/l12/race') as w, Redis(55612, '~/kb_data/db/lessons/l12/redis') as R:
    w.run('CREATE INDEX chats_user_started ON chats (user_id, started_at)')
    newest = dict(w.rows('SELECT DISTINCT ON (user_id) user_id, id FROM chats ORDER BY user_id, started_at DESC, id DESC')); users = sorted(newest)
    C = [(w.connect(), R.client()) for _ in range(2)]
    if 'who' in sys.argv: C = [(d, Notes(r, n, last)) for (d, r), n in zip(C, ('rename', 'load'))]
    for s, waits, two, name in RUN:
        R.client().flushall(); g = random.Random(12); now = 0; seen = {'hit': 0, 'refused': 0}; t0 = time.time()
        for u in users:
            d = {'reader': g.uniform(0, .01), 'pause': g.uniform(0, .01) if g.random() < .9 else g.uniform(.01, .1), 'writer': g.uniform(0, .01), 'gap': g.uniform(0, .01), 'writer2': g.uniform(0, .01), 'gap2': g.uniform(0, .01)}
            if not waits: d = dict.fromkeys(d, 0)
            a = threading.Thread(target=writer, args=(s, u, newest[u], f'{s} {waits} A', d, *C[0], seen))
            b = threading.Thread(target=writer, args=(s, u, newest[u], f'{s} {waits} B', {**d, 'writer': d['writer2'], 'gap': d['gap2']}, *C[1], seen)) if two else threading.Thread(target=reader, args=(s, u, d, *C[1], seen))
            for t in random.Random(u).sample([a, b], 2): t.start()
            a.join(); b.join(); n = wrong([u], s, *C[0]); now += n
            if 'when' in sys.argv: when[s].append((n, *[seen[x] for x in ('read', 'store', 'del', 'commit')]))
            if n and 'who' in sys.argv: blame.append(last[f'chats:{u}'])
        x = {'trials': len(users), 'seconds': round(time.time() - t0, 1), 'hit': seen['hit'], 'refused': seen['refused'], 'wrong': now}
        if s == 'ttl': time.sleep(2.5); x['wrong 2.5 s later'] = wrong(users, s, *C[0])
        res[name] = x; print(name, x, flush=True)
    for c in C: c[0].close()
    w.remove()
if 'when' in sys.argv:
    out = {}
    for s, L in when.items():
        L = [(n, c > r, w > x, r > x, (w - r) * 1000) for n, r, w, x, c in L]; W = [x for x in L if x[0]]; med = lambda v: round(sorted(v)[len(v) // 2], 1)
        out[s] = {'wrong': len(W), 'of them: read before COMMIT and stored after the delete': sum(a and b for _, a, b, *_ in W), 'of them: read between the delete and COMMIT': sum(a and c for _, a, _, c, _ in W),
                  'right copies with read before COMMIT and store after the delete': sum(a and b for n, a, b, *_ in L if not n), 'ms from read to store, median, wrong': med([x[4] for x in W]), 'the same, right': med([x[4] for x in L if not x[0]]), 'wrong copies stored within 5 ms': sum(x[4] < 5 for x in W)}
    store.put({'when the load read and stored': out}); print(json.dumps(out, indent=1)); sys.exit()
store.put({'who stored the wrong copies': {n: blame.count(n) for n in ('rename', 'load')}} if 'who' in sys.argv else {'race': res})
