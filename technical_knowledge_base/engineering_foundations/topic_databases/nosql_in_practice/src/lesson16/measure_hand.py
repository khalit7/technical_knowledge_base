"""The two small programs of the page (chat_doc.py on MongoDB, list.redis on Redis) with their output, and the table pages of the long chat (for the drawings). Half a minute."""
from common16 import *
import shutil, signal, subprocess; sys.path.insert(0, WORLD)
from dbw import World
D = W + '/run/hand'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); R = {}; free(55426); free(55446)
p = subprocess.Popen([W + '/env/bin/mongod', '--port', '55426', '--bind_ip', '127.0.0.1', '--dbpath', D, '--wiredTigerCacheSizeGB', '1', '--logpath', D + '/log', '--unixSocketPrefix', D], stdout=subprocess.DEVNULL)
B = os.path.expanduser('~/kb_data/db/env/bin/'); q = subprocess.Popen([B + 'redis-server', '--port', '55446', '--bind', '127.0.0.1', '--dir', D, '--save', '', '--logfile', D + '/rlog'], stdout=subprocess.DEVNULL)
try:
    wait(55426); wait(55446); code = open(H + '/chat_doc.py').read().replace('27017', '55426')
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True); assert not r.returncode, r.stderr; R['chat_doc'] = r.stdout
    r2 = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True); R['chat_doc, second run'] = r2.stderr.strip().split('\n')[-1][:200]
    out = []
    for l in open(H + '/list.redis'): x = subprocess.run([B + 'redis-cli', '--no-raw', '-p', '55446'], input=l, capture_output=True, text=True); out.append([l.strip(), x.stdout.rstrip('\n')])
    R['list.redis'] = out
finally: p.send_signal(signal.SIGTERM); q.send_signal(signal.SIGTERM); p.wait(60); q.wait(60); shutil.rmtree(D, ignore_errors=True)
w = World('pg_big', 55416, '~/kb_data/db/lessons/l16')
try: R['pages of the chat'] = w.pages_of(f'SELECT ctid FROM messages WHERE chat_id = {CHAT}'); R['pages of the latest 50'] = w.pages_of(f'SELECT ctid FROM messages WHERE chat_id = {CHAT} ORDER BY sent_at DESC, id DESC LIMIT 50')
finally: w.remove()
save('hand', R)
