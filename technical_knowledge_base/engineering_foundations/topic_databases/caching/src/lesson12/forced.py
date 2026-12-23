"""The forced runs of lesson 12: two requests, PostgreSQL 18.7 (the small tables) and Redis, the steps sent one after the other in a fixed order.
After every step we ask both servers what they hold. Writes the parts 'forced', 'programs', 'commands' and 'balance' of l12.json."""
import json, os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
from dbw import World
from redis_own import Redis
import store
LIST = 'SELECT id, title FROM chats WHERE user_id = 1 ORDER BY started_at DESC'; KEY = 'chats:1'
UPD = "UPDATE chats SET title = '%s' WHERE id = 1"


def new_chat(w, r):
    """The beginning of Emma's story: Redis holds her list with one chat; on her laptop she starts the chat 'A poem', and that change deletes the copy."""
    w.run('DELETE FROM messages WHERE chat_id = 2'); w.run('DELETE FROM chats WHERE id = 2')
    r.set(KEY, '[[1, "Cooking rice"]]'); a = {'copy before': r.get(KEY)}
    a['INSERT'] = w.run("INSERT INTO chats VALUES (2, 1, 3, 'A poem', '2026-03-02 09:05:00')"); a['DEL'] = r.delete(KEY); a['copy after'] = r.get(KEY)
    w.run("INSERT INTO messages VALUES (3, 2, NULL, 'user', 'Write a poem about rain.', 5, '2026-03-02 09:05:00')"); return a


def play(w, r, steps, start=None, begin=None):
    """steps: (request, server, action, value). Each request has its own connection to both servers and remembers what it read."""
    w.run("UPDATE chats SET title = 'Cooking rice' WHERE id = 1"); r.client().flushall()
    if start: r.client().set(KEY, start)
    if begin is not None: begin.update(new_chat(w, r.client()))
    db, rd, held = {k: w.connect() for k in (1, 2)}, {k: r.client() for k in (1, 2)}, {}; out = []; look = r.client()
    for who, act, v in steps:
        c, q = db[who], rd[who]
        if act == 'GET': a = q.get(KEY); held[who] = a or held.get(who); shown = a
        elif act == 'SELECT': rows = c.execute(LIST).fetchall(); held[who] = json.dumps([list(x) for x in rows]); shown = held[who]
        elif act == 'SET': shown = q.set(KEY, held[who], **(v or {}))
        elif act == 'DEL': shown = q.delete(KEY)
        elif act == 'UPDATE': shown = c.execute(UPD % v).statusmessage
        elif act in ('BEGIN', 'COMMIT'): shown = c.execute(act).statusmessage
        elif act == 'TICKET': shown = q.set(KEY, 'ticket ' + v, nx=True, ex=10)
        elif act == 'SET IFEQ': shown = q.execute_command('SET', KEY, held[who], 'IFEQ', 'ticket ' + v, 'EX', 300)
        elif act == 'WAIT': time.sleep(v); shown = v
        out.append({'request': who, 'action': act, 'value': v, 'answer': shown, 'cache': look.get(KEY), 'ttl': look.ttl(KEY), 'database': w.one('SELECT title FROM chats WHERE id = 1')})
    for c in db.values(): c.close()
    return out


RUNS = {
    'before': [(1, 'BEGIN', None), (1, 'UPDATE', 'Brown rice'), (1, 'DEL', None), (2, 'GET', None), (2, 'SELECT', None), (2, 'SET', None), (1, 'COMMIT', None)],
    'write': [(1, 'UPDATE', 'Brown rice'), (1, 'SELECT', None), (2, 'UPDATE', 'Rice, but brown'), (2, 'SELECT', None), (2, 'SET', None), (1, 'SET', None)],
    'stale': [(1, 'GET', None), (1, 'SELECT', None), (2, 'UPDATE', 'Brown rice'), (2, 'DEL', None), (1, 'SET', None), (2, 'WAIT', 60), (2, 'GET', None)],
    'ttl': [(1, 'GET', None), (1, 'SELECT', None), (2, 'UPDATE', 'Brown rice'), (2, 'DEL', None), (1, 'SET', {'ex': 5}), (2, 'GET', None), (2, 'WAIT', 5.1), (2, 'GET', None)],
    'ticket': [(1, 'GET', None), (1, 'TICKET', 'A'), (1, 'SELECT', None), (2, 'UPDATE', 'Brown rice'), (2, 'DEL', None), (1, 'SET IFEQ', 'A'), (2, 'GET', None), (2, 'TICKET', 'B'), (2, 'SELECT', None), (2, 'SET IFEQ', 'B')],
}
OLD = '[[2, "A poem"], [1, "Cooking rice"]]'
with World('empty', 55412, '~/kb_data/db/lessons/l12/small') as w, Redis(55612, '~/kb_data/db/lessons/l12/redis') as r:
    res = {'versions': {'postgres': w.one('SHOW server_version'), 'redis': r.version()}}
    first = {}; res['forced'] = {k: play(w, r, s, OLD if k == 'before' else None, first.setdefault(k, {}) if k in ('stale', 'ttl', 'ticket') else None) for k, s in RUNS.items()}; res['just before'] = first
    w.run("UPDATE chats SET title = 'Cooking rice' WHERE id = 1"); r.client().flushall()
    run = lambda f: subprocess.run([sys.executable, H + '/' + f, w.dsn(), '55612'], capture_output=True, text=True)
    p = run('cache_aside.py'); assert not p.returncode, p.stderr
    res['programs'] = {'cache_aside': p.stdout}
    c = r.client(); c.flushall(); cmd = []
    cli = lambda *a: cmd.append([list(a), subprocess.run([os.path.dirname(sys.executable) + '/redis-cli', '-p', '55612', '--no-raw', *a], capture_output=True, text=True).stdout.rstrip('\n')])
    cli('GET', KEY); cli('SET', KEY, OLD); cli('GET', KEY); cli('DEL', KEY); cli('GET', KEY); cli('SET', KEY, OLD); cli('TTL', KEY); cli('SET', KEY, OLD, 'EX', '300'); cli('TTL', KEY); cli('DEL', KEY)
    cli('SET', KEY, OLD, 'IFEQ', 'ticket A', 'EX', '300'); res['commands'] = cmd
    # the bytes of one copy, as Redis counts them
    c.set(KEY, OLD); res['bytes of one copy'] = {'value': len(OLD), 'redis': c.memory_usage(KEY)}
    # a payment decided from a cache: Karim has 90; request 1 spends 50; the cache still says 90; request 2 costs 60
    c.set('balance:2', 90); a = {'start': w.one('SELECT balance FROM credits WHERE user_id = 2')}
    w.run('UPDATE credits SET balance = balance - 50 WHERE user_id = 2'); a['after request 1'] = w.one('SELECT balance FROM credits WHERE user_id = 2'); a['cache'] = int(c.get('balance:2'))
    w.run(f"UPDATE credits SET balance = {a['cache'] - 30} WHERE user_id = 2"); a['after request 2 wrote cache - 30'] = w.one('SELECT balance FROM credits WHERE user_id = 2')
    w.run('UPDATE credits SET balance = 40 WHERE user_id = 2')
    a['60 with the check in the UPDATE'] = w.run('UPDATE credits SET balance = balance - 60 WHERE user_id = 2 AND balance >= 60'); a['30 with the check in the UPDATE'] = w.run('UPDATE credits SET balance = balance - 30 WHERE user_id = 2 AND balance >= 30'); a['end'] = w.one('SELECT balance FROM credits WHERE user_id = 2')
    res['balance'] = a; w.remove()
store.put(res)
for k, v in res['forced'].items():
    print(k)
    for s in v: print('  ', s)
print(json.dumps({k: v for k, v in res.items() if k != 'forced'}, indent=1))
