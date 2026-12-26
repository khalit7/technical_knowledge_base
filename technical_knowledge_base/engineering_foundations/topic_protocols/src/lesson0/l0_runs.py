"""Lesson 0's runs, in the course's world (image proto-world:2), about 25 seconds:
the page's program ask.py five times (the run with the median sum of both waits is the one shown), curl asking twice, the question of 137 bytes with and without encryption as captured, ten questions on ten connections and on one.
usage, from src/world:  NAME=proto-l0-1 MORE="-v <this folder>:/mine:ro" sh run.sh /mine/l0_runs.py > ../lesson0/l0_raw.json   then  python3 ../lesson0/keep.py"""
import json, re, sys
from netw import *
from by_hand import BODY, REQUEST
PLAIN = ('\r\n'.join(REQUEST) + '\r\n' + BODY).encode()
ONCE = r'''
import socket, ssl, sys
s = socket.create_connection(('chat.test', int(sys.argv[1])))
if sys.argv[1] == '443': s = ssl.create_default_context().wrap_socket(s, server_hostname='chat.test')
import time; time.sleep(.3); s.sendall(%r); print(s.recv(9999).decode())
''' % PLAIN
TEN = r'''
import json, sys, time, http.client
B = json.dumps({'question': 'What colour is the sky?', 'stream': True}, separators=(',', ':')); one = sys.argv[1] == 'one'; total = 0; c = None
for i in range(10):
    t = time.perf_counter()
    if c is None or not one: c = http.client.HTTPSConnection('chat.test')
    c.request('POST', '/v1/messages', B, {'Content-Type': 'application/json'}); r = c.getresponse()
    for l in r:
        if l.startswith(b'data: {"text"'): total += (time.perf_counter() - t) * 1000; break
    r.read()
print(round(total))
'''
OUT = {}
with World('front', 'app') as w:
    w.run('laptop', 'dig +short login.test; dig +short chat.test')            # the name server has the address already
    runs = []
    for i in range(5):
        cap = w.capture('laptop'); o = w.run('laptop', [PY, '/mine/ask.py'])
        if o.code: sys.exit(str(o))
        rows = cap.stop(); f = [int(x) for x in re.findall(r'first word after (\d+)', o.out)]
        t0 = rows[0]['t']; again = [r for r in rows if 'seq' in r and r['frm'] == 'laptop' and r['data'] > 150][-1]['t']
        A, B = [r for r in rows if r['t'] < f[0] + 3], [r for r in rows if again <= r['t'] < again + f[1] + 3]
        runs.append(dict(first=f[0], second=f[1], out=o.out, trips=[trips(A), trips(B)], rows=[[r['t'], r['frm'], r['to'], r['proto'], r['bytes'], r['what']] for r in rows]))
    runs.sort(key=lambda r: r['first'] + r['second'])          # the run shown has the median sum of both waits
    OUT['first words, five runs'] = [r['first'] for r in runs]; OUT['second question, five runs'] = [r['second'] for r in runs]
    OUT['trips, five runs'] = [r['trips'] for r in runs]; OUT['ask'] = runs[2]['out']; OUT['packets'] = runs[2]['rows']
    W = "name %{time_namelookup}  connection %{time_connect}  encryption %{time_appconnect}  first byte %{time_starttransfer}\\n"
    C = f"curl -s -o /dev/null -o /dev/null -w '{W}' https://chat.test/health https://chat.test/health"
    OUT['curl'] = [str(w.run('laptop', C)) for i in range(5)]
    for port in ('80', '443'):
        cap = w.capture('laptop', filt=f'tcp port {port}'); o = w.run('laptop', [PY, '-c', ONCE, port]); q = [r for r in cap.stop() if 'seq' in r and r['frm'] == 'laptop' and r['data']][-1]
        OUT['the question on port ' + port] = dict(packet=q['bytes'], data=q['data'], ip_and_tcp=q['header'], first_bytes=q['payload'][:16].hex(' '), hex=q['payload'].hex(), answer=o.out)
    OUT['ten questions, waited for first words, ms'] = {k: sorted(int(w.run('laptop', [PY, '-c', TEN, k]).out) for i in range(3)) for k in ('ten', 'one')}
    B = "json={'question': 'What colour is the sky?'}"; U = "'https://chat.test/v1/messages', " + B
    for k, code in (('httpx.post, three times', f'import httpx\nfor i in range(3): httpx.post({U})'), ('one httpx.Client, three times', f'import httpx\nc = httpx.Client()\nfor i in range(3): c.post({U})')):
        cap = w.capture('laptop', filt='tcp'); o = w.run('laptop', [PY, '-c', code]); OUT[k] = dict(connections=sum(r['flags'] == ['SYN'] for r in cap.stop()), error=o.err[-300:])
    for k, code in (('one httpx.Client, three calls at the same time', f'import httpx, threading\nc = httpx.Client()\nT = [threading.Thread(target=c.post, args=(' + repr('https://chat.test/v1/messages') + f',), kwargs=dict({B})) for i in range(3)]\nfor t in T: t.start()\nfor t in T: t.join()'),
                    ('one httpx.Client, twice with 4 s between', f'import httpx, time\nc = httpx.Client(); c.post({U}); time.sleep(4); c.post({U})'), ('one httpx.Client, twice with 6 s between', f'import httpx, time\nc = httpx.Client(); c.post({U}); time.sleep(6); c.post({U})')):
        cap = w.capture('laptop', filt='tcp'); o = w.run('laptop', [PY, '-c', code]); OUT[k] = dict(connections=sum(r['flags'] == ['SYN'] for r in cap.stop()), error=o.err[-300:])
    P = '''
import socket, ssl, time
s = ssl.create_default_context().wrap_socket(socket.create_connection(('chat.test', 443)), server_hostname='chat.test'); time.sleep(.3); t = time.perf_counter(); s.sendall(%r); s.recv(9999); print(round((time.perf_counter() - t) * 1000))
''' % PLAIN
    OUT['the whole answer at once: from question to answer on an open connection, ms'] = sorted(int(w.run('laptop', [PY, '-c', P]).out) for i in range(3))
print(json.dumps(OUT, indent=1))
