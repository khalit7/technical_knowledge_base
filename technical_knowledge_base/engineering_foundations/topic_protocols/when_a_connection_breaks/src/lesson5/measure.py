"""Every run of lesson 5. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import statistics, sys
from netw import *
RUNS, MINE = {}, os.path.dirname(os.path.realpath(__file__))
def run(f): RUNS[f.__name__] = f; return f
def row(r): return [round(r['t'], 1), r['frm'], r['to'], r['what'], r['bytes'], r.get('data', 0), (r['sport'] if r['frm'] in ('laptop', 'router') else r['dport']) if 'sport' in r else 0]      # the last: the laptop's port
def rows(L): return [row(r) for r in L]
def mine(w, c, name, *a, port=None):
    p = w.spawn(c, [PY, f'{MINE}/{name}', *map(str, a)], log=f'{RUN}/log/{name}.log')
    if port: w.wait(c, port)
    return p
def show(w, c, cmd, **k):
    if c == 'laptop': w.run(c, 'ip tcp_metrics flush all')      # no memory of earlier timers
    o = w.show(c, cmd, **k); return dict(cmd=cmd if isinstance(cmd, str) else ' '.join(cmd), out=str(o), code=o.code, ms=round(o.ms, 1))
SKY = """--json '{"question":"What colour is the sky?"}'"""
BUY = """--json '{"credits":20}'"""
# asks with httpx and prints the error's name and text and the time; TIMEOUT is an httpx.Timeout
ASK = r'''
import sys, time, httpx
t = time.perf_counter()
try: r = httpx.get(sys.argv[1], timeout=eval(sys.argv[2])); print(r.status_code, r.text[:60])
except Exception as e: print(f'{type(e).__module__}.{type(e).__name__}: {e}')
print(f'after {time.perf_counter() - t:.2f} s')
'''
def httpx(w, url, timeout='5'): o = str(w.run('laptop', [PY, '-c', ASK, url, timeout])); print('httpx', url, timeout, '->', o); return o


@run
def puzzle():
    """four commands, four failures, and each of them once more"""
    out = {}
    with World('front', 'app') as w:
        w.run('laptop', 'curl -s http://chat.test/health'); w.nat_idle(5); mine(w, 'front', 'shop.py', 7000, 'after', '/tmp/notes', port=7000)
        for i in (1, 2):
            cap = w.capture('laptop', filt='tcp'); out[f'refused {i}'] = show(w, 'laptop', 'curl -sS https://chat.test:8443/health'); out[f'refused rows {i}'] = rows(cap.stop())
            cap = w.capture('laptop', filt='tcp'); out[f'reset {i}'] = show(w, 'laptop', f'curl -sS http://chat.test:7000/buy {BUY}'); out[f'reset rows {i}'] = rows(cap.stop()); out[f'notes {i}'] = open('/tmp/notes').read(); print(out[f'notes {i}'])
        cap = w.capture('laptop', filt='tcp port 80'); out['forgotten'] = show(w, 'laptop', [PY, f'{MINE}/ask_twice.py']); L = cap.stop(); out['forgotten rows'] = rows(L); print_rows(L)
        out['forgotten 2'] = show(w, 'laptop', "curl -sS -w '\\n%{time_total} s\\n' http://chat.test/health")
        w.silent()
        for i in (1, 2): cap = w.capture('laptop', filt='tcp'); out[f'silent {i}'] = show(w, 'laptop', 'curl -sS --connect-timeout 13 https://chat.test/health'); out[f'silent rows {i}'] = rows(cap.stop())
    return out


@run
def refused():
    """five times; Python; a program that listens on the computer itself only; a firewall that says no"""
    out = {}
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test')
        out['times'] = [show(w, 'laptop', "curl -sS -o /dev/null -w '%{time_total}' https://203.0.113.10:8443/health") for _ in range(5)]; out['httpx'] = httpx(w, 'https://chat.test:8443/health')
        out['port'] = show(w, 'laptop', 'nc -vz -w 3 chat.test 8443')
        p = w.spawn('front', [PY, '-m', 'http.server', '7001', '--bind', '127.0.0.1'], log='/tmp/x'); w.wait('front', 7001)
        out['ss'] = show(w, 'front', 'ss -ltn'); out['itself'] = show(w, 'front', "curl -sS -o /dev/null -w 'status %{http_code}\\n' http://127.0.0.1:7001/"); out['outside'] = show(w, 'laptop', 'curl -sS http://203.0.113.10:7001/')
        q = w.spawn('front', [PY, '-m', 'http.server', '7002', '--bind', '0.0.0.0'], log='/tmp/y'); w.wait('front', 7002); out['ss all'] = show(w, 'front', 'ss -ltn'); out['outside all'] = show(w, 'laptop', "curl -sS -o /dev/null -w 'status %{http_code}\\n' http://203.0.113.10:7002/")
        w.refuse(); cap = w.capture('laptop', filt='tcp'); out['firewall'] = show(w, 'laptop', 'curl -sS https://chat.test/health'); out['firewall rows'] = rows(cap.stop()); print(out['firewall rows'])
        w.mend(); w._rule('ip daddr 203.0.113.10 tcp dport 443 reject with icmp admin-prohibited'); out['firewall icmp'] = show(w, 'laptop', 'curl -sS https://chat.test/health'); out['firewall icmp httpx'] = httpx(w, 'https://chat.test/health')
    return out


def ask(w):
    """the world's middle router knows every hardware address from the start; here it has to ask for it, as a real one does"""
    w._in('middle', 'ip neigh flush all nud permanent')


@run
def silent():
    """silence for three reasons; the two waits"""
    out = {}
    for k, f in (('firewall', lambda w: w.silent()), ('off', lambda w: w._in('front', 'ip link set service down')), ('nobody', lambda w: None)):
        with World('front', 'app') as w:                          # a fresh network each time: the middle router has never talked to the server
            w.run('laptop', 'dig chat.test'); ask(w); f(w); url = 'https://203.0.113.99/health' if k == 'nobody' else 'https://chat.test/health'
            cap = w.capture('laptop', filt='tcp or icmp'); out[k] = show(w, 'laptop', f'curl -sS --connect-timeout 6 {url}'); L = cap.stop(); out[k + ' rows'] = rows(L); print_rows(L); out[k + ' ping'] = show(w, 'laptop', 'ping -c 2 ' + ('203.0.113.99' if k == 'nobody' else 'chat.test'))
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); w.model(first_ms=8000); mine(w, 'front', 'mute.py', 7003, port=7003)
        cap = w.capture('laptop', filt='tcp'); out['mute httpx'] = httpx(w, 'http://chat.test:7003/', 'httpx.Timeout(5, connect=3)'); L = cap.stop(); out['mute rows'] = rows(L); print_rows(L)
        out['mute curl connect only'] = show(w, 'laptop', 'timeout 12 curl -sS --connect-timeout 3 http://chat.test:7003/'); out['mute curl'] = show(w, 'laptop', 'curl -sS --connect-timeout 3 -m 5 http://chat.test:7003/')
        w.silent(port=7003); out['silent httpx'] = httpx(w, 'http://chat.test:7003/', 'httpx.Timeout(5, connect=3)')
        out['slow model 5'] = show(w, 'laptop', f'curl -sS -m 5 http://chat.test/v1/messages {SKY}'); out['slow model 12'] = show(w, 'laptop', f'curl -sS -m 12 http://chat.test/v1/messages {SKY}')
    return out


@run
def patience():
    """how long Linux waits when nobody sets a limit (more than two minutes)"""
    out = {}
    with World('front') as w:
        w.run('laptop', 'dig chat.test'); w.silent(); cap = w.capture('laptop', filt='tcp')
        p = w.spawn('laptop', [PY, '-c', 'import socket,time\nt=time.perf_counter()\ntry: socket.create_connection(("chat.test",443))\nexcept Exception as e: print(type(e).__name__,e,round(time.perf_counter()-t,1))'])
        time.sleep(.3); out['curl'] = show(w, 'laptop', 'curl -sS https://chat.test/health', timeout=400); out['python'] = p.communicate()[0]; print(out['python']); L = cap.stop(); port = L[0]['sport']; out['rows'] = rows([r for r in L if r['sport'] == port]); print_rows([r for r in L if r['sport'] == port])
    return out


@run
def reset():
    """the credits service breaks off before or after the work: the laptop sees the same; and a server program that is started again under an open connection"""
    out = {}
    for when in ('before', 'after'):
        with World('front') as w:
            w.run('laptop', 'dig chat.test'); mine(w, 'front', 'shop.py', 7000, when, '/tmp/notes', port=7000)
            cap = w.capture('laptop', filt='tcp'); out[when] = show(w, 'laptop', f'curl -sS http://chat.test:7000/buy {BUY}'); L = cap.stop(); out[when + ' rows'] = rows(L); print_rows(L); out[when + ' notes'] = open('/tmp/notes').read(); print('notes:', repr(out[when + ' notes']))
            if when == 'after': out['httpx'] = httpx(w, 'http://chat.test:7000/buy')
    OLD = r'''
import socket, sys
conn = socket.create_connection(("chat.test", 80), timeout=6); q = b"GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n"
conn.sendall(q); print("first answer: ", conn.recv(999)[:15], flush=True); sys.stdin.readline()
try: conn.sendall(q); print("sent"); print("second answer:", conn.recv(999)[:15])
except Exception as e: print(type(e).__name__, e)
try: conn.sendall(q); print("third sent"); print(conn.recv(999)[:15])
except Exception as e: print(type(e).__name__, e)
'''
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); cap = w.capture('laptop', filt='tcp port 80'); p = w.spawn('laptop', [PY, '-c', OLD], stdin=subprocess.PIPE); time.sleep(.6); w.start_front(); time.sleep(.3); out['restart'] = p.communicate('go\n')[0]; print(out['restart']); L = cap.stop(); out['restart rows'] = rows(L); print_rows(L)
    # the computer itself is started again without a goodbye: nobody there remembers the conversation
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); cap = w.capture('laptop', filt='tcp port 80'); p = w.spawn('laptop', [PY, '-c', OLD], stdin=subprocess.PIPE); time.sleep(.6)
        w._in('front', 'nft add table ip x; nft "add chain ip x o { type filter hook output priority 0; }"; nft add rule ip x o tcp sport 80 drop'); w.start_front(); w._in('front', 'ss -K sport = :80 >/dev/null; nft delete table ip x'); time.sleep(.3)
        out['crash'] = p.communicate('go\n')[0]; print(out['crash']); L = cap.stop(); out['crash rows'] = rows(L); print_rows(L)
    return out


@run
def forgotten():
    """what both ends still believe after the router has forgotten; how long a silence is allowed; signs of life"""
    out = {}
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); w.nat_idle(5); p = w.spawn('laptop', [PY, f'{MINE}/ask_twice.py']); time.sleep(1)
        out['table at 1 s'] = show(w, 'router', 'conntrack -L -p tcp --dport 80'); time.sleep(6)
        out['table at 7 s'] = show(w, 'router', 'conntrack -L -p tcp --dport 80'); out['laptop at 7 s'] = show(w, 'laptop', 'ss -tn'); out['front at 7 s'] = show(w, 'front', 'ss -tn'); out['first'] = p.communicate()[0]; print(out['first'])
        Q = r'''
import socket, sys, time
conn = socket.create_connection(("chat.test", 80), timeout=3); q = b"GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n"
conn.sendall(q); conn.recv(999); time.sleep(float(sys.argv[1])); t = time.perf_counter(); conn.sendall(q); s = (time.perf_counter() - t) * 1000
try: a = conn.recv(999)[:15].decode()
except Exception as e: a = f'{type(e).__name__}: {e}'
print(f'{a} | sendall {s:.2f} ms, {time.perf_counter() - t:.2f} s')
'''
        P = {q: w.spawn('laptop', [PY, '-c', Q, str(q)]) for q in (2, 4, 6, 8)}; out['pauses'] = {q: p.communicate()[0].strip() for q, p in P.items()}; print(out['pauses'])
        cap = w.capture('laptop', filt='tcp port 80'); out['alive'] = show(w, 'laptop', [PY, f'{MINE}/ask_twice_alive.py']); L = cap.stop(); out['alive rows'] = rows(L); print_rows(L)
        out['new'] = [show(w, 'laptop', "curl -sS -o /dev/null -w '%{time_total}' http://chat.test/health") for _ in range(5)]
        # a question whose answer takes 8 s without a byte is a silence too
        w.model(first_ms=8000); cap = w.capture('laptop', filt='tcp port 80'); out['slow answer'] = show(w, 'laptop', f'curl -sS --no-keepalive -m 14 http://chat.test/v1/messages {SKY}'); out['slow answer rows'] = rows(cap.stop())
        out['httpx alive'] = show(w, 'laptop', [PY, f'{MINE}/patient.py'], timeout=30)
        out['slow answer alive'] = show(w, 'laptop', f'curl -sS --keepalive-time 2 -m 14 http://chat.test/v1/messages {SKY}')
    return out


@run
def too_big():
    """the long line takes 1,300 bytes only; the router may say so, or its report is lost"""
    out = {}; get = "curl -sS -m 6 -o /dev/null -w 'status %{http_code}, %{size_download} bytes after %{time_total} s\\n' http://chat.test"
    clean = lambda w: [w.run(c, 'ip route flush cache; ip tcp_metrics flush') for c in ('laptop', 'front')]
    for k, tell in (('told', True), ('untold', False)):
        with World('front', 'app') as w:
            w.run('laptop', 'dig chat.test'); w.small_line(1300, tell); clean(w)
            out[k + ' small'] = show(w, 'laptop', get + '/health'); cap = w.capture('front', dev='service', filt='tcp port 80 or icmp'); out[k + ' big'] = show(w, 'laptop', get + '/files/notes.txt'); L = cap.stop(); out[k + ' rows'] = rows(L)[:40]; print_rows(L, limit=22)
            cap = w.capture('laptop', filt='tcp'); clean(w); out[k + ' big laptop'] = show(w, 'laptop', get + '/files/notes.txt'); out[k + ' rows laptop'] = rows(cap.stop())[:30]
            for s in (1272, 1273, 1472): clean(w); out[f'{k} ping {s}'] = show(w, 'laptop', f'ping -c 1 -W 2 -M do -s {s} chat.test')
            clean(w); cap = w.capture('laptop', filt='tcp'); out[k + ' https'] = show(w, 'laptop', 'curl -sS -m 6 https://chat.test/health'); L = cap.stop(); out[k + ' https rows'] = rows(L); print_rows(L, limit=25)
            open('/tmp/long.json', 'w').write(json.dumps({'question': ('What colour is the sky? ' * 200)[:4000]})); clean(w); cap = w.capture('laptop', filt='tcp or icmp'); out[k + ' long question'] = show(w, 'laptop', 'curl -sS -m 6 http://chat.test/v1/messages --json @/tmp/long.json'); L = cap.stop(); out[k + ' long rows'] = rows(L); print_rows(L, limit=25)
            out['mtu_expires'] = str(w.run('laptop', 'sysctl net.ipv4.route.mtu_expires'))
            if not tell:
                w._in('laptop', 'ip link set dev eth0 mtu 1300'); out['cure laptop'] = show(w, 'laptop', get + '/files/notes.txt'); out['cure https'] = show(w, 'laptop', 'curl -sS -m 6 https://chat.test/health'); out['cure long'] = show(w, 'laptop', 'curl -sS -m 6 http://chat.test/v1/messages --json @/tmp/long.json'); w._in('laptop', 'ip link set dev eth0 mtu 1500')
                out['again'] = show(w, 'laptop', get + '/files/notes.txt'); w._in('router', 'nft add table ip clamp; nft "add chain ip clamp f { type filter hook forward priority 0; }"; nft add rule ip clamp f tcp flags syn tcp option maxseg size set 1260'); out['cure router'] = show(w, 'laptop', get + '/files/notes.txt')
    return out


@run
def full():
    """a program with a waiting room of 2 seats that is busy for 2.5 s; five callers, 0.2 s apart or at the same moment"""
    out = {}; CALL = r'''
import socket, sys, time
time.sleep(float(sys.argv[1])); t = time.perf_counter(); a = None
try:
    c = socket.create_connection(("203.0.113.10", 7000), timeout=8); a = round(time.perf_counter() - t, 2); c.sendall(b"hi"); b = c.recv(99); print(a, round(time.perf_counter() - t, 2), b.decode().strip())
except Exception as e: print(a, round(time.perf_counter() - t, 2), type(e).__name__, e)
'''
    for seats, busy, gap in ((2, 2.5, .2), (2, 2.5, .2), (2, 2.5, .2), (2, 60, .2), (4, 2.5, .2), (2, 2.5, 0), (2, 2.5, 0)):
        with World('front') as w:
            mine(w, 'front', 'full.py', 7000, seats, busy, port=7000); cap = w.capture('laptop', filt='tcp'); P = [w.spawn('laptop', [PY, '-c', CALL, str(i * gap)]) for i in range(5)]; time.sleep(1.3)
            a = show(w, 'front', 'ss -ltn sport = :7000'); b = show(w, 'front', 'nstat -az TcpExtListenOverflows'); L = [p.communicate()[0].strip() for p in P]; print(seats, busy, gap, L); r = cap.stop(); out.setdefault(f'{seats} {busy} {gap}', []).append(dict(ss=a['out'], drops=b['out'], callers=L, rows=rows(r)))
            if len(out[f'{seats} {busy} {gap}']) == 1: print_rows(r)
    return out


@run
def killed():
    """a server program is killed (kill -9) in the middle of a question: before it has read it, and after"""
    out = {}; S = 'import socket,sys,time\nd=socket.create_server(("0.0.0.0",7000))\nc,_=d.accept()\nif sys.argv[1]=="read": c.recv(2000)\ntime.sleep(60)'
    for k in ('unread', 'read'):
        with World('front') as w:
            w.run('laptop', 'dig chat.test'); p = w.spawn('front', [PY, '-c', S, k]); w.wait('front', 7000); cap = w.capture('laptop', filt='tcp'); w.spawn('front', f'sleep 1; kill -9 {p.pid}')
            out[k] = show(w, 'laptop', f'curl -sS -m 5 http://chat.test:7000/buy {BUY}'); L = cap.stop(); out[k + ' rows'] = rows(L); print_rows(L)
    return out


@run
def loose():
    """the forgotten connection behind a router that takes up conversations in the middle, as plain Linux does (the world's home router refuses them)"""
    out = {}
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); w.nat_idle(5); out['rules'] = str(w.run('router', 'nft -a list chain ip home through')); print(out['rules'])
        n = [l.rsplit(' ', 1)[1] for l in out['rules'].split('\n') if 'invalid' in l or 'drop' in l]; [w.run('router', f'nft delete rule ip home through handle {h}') for h in n]; out['rules after'] = str(w.run('router', 'nft list chain ip home through')); print(out['rules after'])
        out['nf_conntrack_tcp_loose'] = str(w.run('router', 'sysctl net.netfilter.nf_conntrack_tcp_loose')); cap = w.capture('laptop', filt='tcp port 80'); p = w.spawn('laptop', [PY, f'{MINE}/ask_twice.py']); time.sleep(7)
        out['table at 7 s'] = show(w, 'router', 'conntrack -L -p tcp --dport 80'); out['ask twice'] = p.communicate()[0]; print(out['ask twice']); L = cap.stop(); out['rows'] = rows(L); print_rows(L)
    return out


@run
def off_httpx():
    """what httpx says when the server is off and the last router reports it"""
    out = {}
    with World('front', 'app') as w: w.run('laptop', 'dig chat.test'); ask(w); w._in('front', 'ip link set service down'); out['httpx'] = httpx(w, 'https://chat.test/health', '10')
    return out


@run
def old_key():
    """the encryption's first message with the old kind of key only, on the small line"""
    out = {}
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test'); cap = w.capture('laptop', filt='tcp'); out['good line'] = show(w, 'laptop', 'curl -sS -m 6 --curves X25519 https://chat.test/health'); L = cap.stop(); out['good line rows'] = rows(L); print_rows(L); w.small_line(1300, False)
        cap = w.capture('laptop', filt='tcp'); out['old key'] = show(w, 'laptop', 'curl -sS -m 6 --curves X25519 https://chat.test/health'); L = cap.stop(); out['old key rows'] = rows(L); print_rows(L)
    return out


@run
def routine():
    """the five commands on a healthy network and on six broken ones"""
    out = {}; C = ['dig +short chat.test', 'ping -c 3 chat.test', 'nc -vz -w 3 chat.test 443', 'curl -sS -m 10 https://chat.test/health', 'ping -c 3 -W 2 -M do -s 1472 chat.test']
    def stopped(w): w.stop('nginx')
    def crash(w): w.stop('nginx'); mine(w, 'front', 'shop.py', 443, 'before', '/tmp/notes', port=443)
    def fullroom(w): w.stop('nginx'); mine(w, 'front', 'full.py', 443, 1, 90, port=443); [w.spawn('laptop', 'nc -d chat.test 443') for _ in range(2)]; time.sleep(.5)
    def mute(w): w.stop('nginx'); mine(w, 'front', 'mute.py', 443, port=443)
    for k, f in (('healthy', lambda w: None), ('stopped', stopped), ('firewall', lambda w: w.silent()), ('off', lambda w: (ask(w), w._in('front', 'ip link set service down'))), ('crash', crash), ('full', fullroom), ('mute', mute), ('small line', lambda w: w.small_line(1300, False))):
        with World('front', 'app') as w: w.run('laptop', 'dig chat.test'); f(w); print('=====', k); out[k] = [show(w, 'laptop', c) for c in C]
    return out


@run
def two_addresses():
    """one name with a new-type and an old-type address, the new one silent (both on the laptop's own network card; nothing of the course's internet is used)"""
    out = {}
    with World('front', 'app') as w:
        w._in('laptop', 'ip -6 addr add 2001:db8::20/64 dev eth0 nodad; ip -6 neigh add 2001:db8::10 lladdr 02:00:00:00:00:99 dev eth0 nud permanent')
        h = open('/etc/hosts').read(); open('/etc/hosts', 'a').write('2001:db8::10 both.test\n203.0.113.10 both.test\n')
        PYC = 'import socket,time\nt=time.perf_counter()\nc=socket.create_connection(("both.test",80),timeout=5)\nprint(c.getpeername()[0],round(time.perf_counter()-t,2))'
        out['order'] = show(w, 'laptop', 'getent ahosts both.test'); out['curl'] = [show(w, 'laptop', "curl -sS -o /dev/null -w '%{remote_ip} %{time_connect}' http://both.test/health") for _ in range(5)]; out['python'] = [show(w, 'laptop', [PY, '-c', PYC])['out'] for _ in range(3)]; out['httpx'] = httpx(w, 'http://both.test/health')
        open('/etc/hosts', 'w').write(h)
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or RUNS:
        print('=' * 20, n, '-', RUNS[n].__doc__); json.dump(RUNS[n](), open(f'/out/{n}.json', 'w'), indent=1)
