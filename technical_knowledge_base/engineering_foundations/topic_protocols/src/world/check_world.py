"""Works out the by-hand facts a second way, then (in the container) compares the counts with captures.  sh run.sh check_world.py   or, for the first half alone, python3 check_world.py"""
import json, os, sys
import by_hand as B
F, bad, n = B.facts(), [], 0


def same(what, a, b, tol=0):
    global n; n += 1; ok = abs(a - b) <= tol if tol else a == b; print('ok  ' if ok else 'BAD ', what, a, '' if ok else f'!= {b}'); bad.append(what) if not ok else None


# ---- on paper, another way
t = 0; clock = []
for what, took in (('question to the resolver', 40), ('its answer', 40), ('SYN', 40), ('SYN+ACK', 40), ('half a key', 40), ('the other half', 40), ('the question', 40), ('the model starts', 200), ('the first piece', 40)): t += took; clock.append(t)
same('first word piece, ms', F['whole trip']['pieces'][0], clock[-1]); same('last word piece', F['whole trip']['pieces'][-1], clock[-1] + 50 + 50 + 50 + 50); same('again, first', F['whole trip']['again'][0], 40 + 200 + 40); same('saved', F['whole trip']['saved'], clock[-1] - 280)
raw = b'POST /v1/messages HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: 38\r\n\r\n{"question":"What colour is the sky?"}'
same('bytes of the question over HTTP', F['request']['http'], len(raw)); same('body', F['request']['body'], len(json.dumps({'question': 'What colour is the sky?'}, separators=(',', ':')))); same('IP packet with TLS', F['request']['envelopes']['with IP (+20)'], len(raw) + 74)
left, w, rounds = 100_000, 10, []
while left > 0:
    k = 0
    while k < w and left > 0: left -= 1448; k += 1
    rounds.append(k); w += k                                    # each confirmed packet lets one more go: the window doubles
same('100,000 bytes, packets per trip', F['file of 100,000 bytes']['packets per trip'], rounds); same('packets', F['file of 100,000 bytes']['packets'], sum(rounds))
same('small window, bytes per second', F['window']['bytes per second with the small window'], int(65536 / .08)); same('window that fills 50 Mbit/s', F['window']['window that fills the line'], int(50e6 / 8 * .08))
mul = lambda g, k: g if k == 1 else mul(g, k - 1) * g % 19; K = F['key agreement']
same('key: sent by the laptop', K['laptop sends'], mul(10, 3)); same('key: sent by the server', K['server sends'], mul(10, 4)); same('key: both', K['both get'], mul(10, 12)); same('key: laptop side', mul(6, 3), mul(12, 4)); same('key: all seven numbers differ', len({19, 10, 3, 4, K['laptop sends'], K['server sends'], K['both get']}), 7)
same('ttl left at 45 s', F['ttl']['asks'][2][2], 60 - 45); free = [0] * 6
for _ in range(20): i = free.index(min(free)); free[i] += 180
same('twenty questions, HTTP/1.1', F['twenty questions']['HTTP/1.1, ms'], max(free)); same('protobuf', F['the question in protobuf']['protobuf bytes'], 1 + 1 + len('What colour is the sky?'))

if os.path.exists('/opt/versions_pip.txt'):                      # ---- in the container: against the wire
    sys.path.insert(0, 'stages'); sys.path.insert(0, '/world/stages')
    from netw import *
    import s02_tcp, s03_window as S3
    from s13_events import READ
    TLS = "import socket, ssl, sys\nq = sys.argv[1].encode().decode('unicode_escape').encode()\nc = ssl.create_default_context(); s = c.wrap_socket(socket.create_connection((socket.gethostbyname('chat.test'), 443)), server_hostname='chat.test'); s.sendall(q); got = b''\nwhile b'}' not in got: got += s.recv(4096)"
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); cap = w.capture('laptop'); w.run('laptop', [PY, '-c', TLS, raw.decode().encode('unicode_escape').decode()]); r = cap.stop()
        body = [x for x in r if x['frm'] == 'laptop' and x['bytes'] == 211]; same('one packet of 211 bytes carries the question', len(body), 1); upto = [x for x in r if x['t'] <= body[0]['t'] + 90]; same('trips until the first byte of the answer can be here', trips(upto), 4) if any(x['to'] == 'laptop' for x in upto) else None
        cap = w.capture('laptop'); o = w.run('laptop', 'ping -c 1 203.0.113.10'); r = cap.stop(); same('ping, ms', r[1]['t'], 80, 3); same('hops left at the laptop', r[1]['hops'], F['hops left']['after the middle router'])
        cap = w.capture('laptop', filt='tcp port 80'); s02_tcp.ask(w); r = cap.stop(); q = next(x for x in r if x['proto'] == 'HTTP'); same('the question over plain TCP: bytes of the packet', q['bytes'], F['request']['http'] + 52)
        w.drop_nth(1, 'up', port=80); cap = w.capture('laptop', filt='tcp port 80'); s02_tcp.ask(w); r = cap.stop(); same('one lost, one sent again', [w.dropped(), sum(1 for x in r if x.get('again'))], [1, 1]); w.mend()
        w.spawn('front', [PY, '-c', S3.SEND]); w.wait('front', 7000); w.run('front', 'ip tcp_metrics flush'); cap = w.capture('laptop'); S3.get(w, 100_000); same('100,000 bytes on the wire, packets per trip', [x[1] for x in S3.rounds(cap.stop())], rounds)
        w.resolver('flush_zone test'); a = w.capture('resolver', filt='udp port 53'); w.run('laptop', 'dig chat.test'); same('servers the resolver asks', [x['to'] for x in a.stop() if x['frm'] == 'resolver' and 'question' in x['what']], ['root server', 'test server', 'chat.test server'])
print('OK' if not bad else 'BAD', f'{n} checks, {len(bad)} wrong'); sys.exit(bool(bad))
