"""Runs the printed chat_list_ticket.py: put into cache_aside.py in place of its chat_list (part 'ticket program' of l12.json): the ordinary four calls, then the puzzle's order of steps with a slow database answer."""
import os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../../../src/world']
from dbw import World
from redis_own import Redis
import store
a, b = open(H + '/cache_aside.py').read(), open(H + '/chat_list_ticket.py').read()
prog = re.sub(r'def chat_list.*?(?=def rename)', lambda m: b + '\n', a, flags=re.S)
slow = prog[:prog.index('print(')] + '''
real = db
class Slow:                                  # the reader is slow: the rename happens between its SELECT and its SET
    def execute(self, *x):
        rows = real.execute(*x).fetchall()
        globals()['db'] = real; rename(1, 1, 'Rice again')
        class R: fetchall = staticmethod(lambda: rows)
        return R
db = Slow()
print(*chat_list(1)); print('Redis holds', cache.get('chats:1')); print(*chat_list(1)); print(*chat_list(1))
'''
with World('empty', 55412, '~/kb_data/db/lessons/l12/small') as w, Redis(55612, '~/kb_data/db/lessons/l12/redis') as r:
    out = {}
    for n, p in (('ordinary', prog), ('puzzle', slow)):
        r.client().flushall(); w.run("UPDATE chats SET title = 'Cooking rice' WHERE id = 1"); x = subprocess.run([sys.executable, '-c', p, w.dsn(), '55612'], capture_output=True, text=True); assert not x.returncode, x.stderr; out[n] = x.stdout; print(n); print(x.stdout)
    w.remove()
store.put({'ticket program': out})
