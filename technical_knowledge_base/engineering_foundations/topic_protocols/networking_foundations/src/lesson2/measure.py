"""Every run of lesson 2. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import hashlib, statistics, sys
from netw import *

RUNS = {}
def run(f): RUNS[f.__name__] = f; return f
def row(r): return {k: r[k] for k in ('t', 'frm', 'to', 'src', 'dst', 'sport', 'dport', 'flags', 'seq', 'ack', 'data', 'bytes', 'what') if k in r}
def tcp(cap, **k): return [row(r) for r in cap.stop(**k)]
def show(rows):
    for r in rows: print('  ', f"{r['t']:8.1f} {r['frm']:>7} to {r['to']:<7} {'+'.join(r.get('flags', [])):8} {r.get('seq', '')}+{r['data']} confirms {r.get('ack', '')}")
def fresh(w):
    """Linux remembers the trip time of earlier connections to the same address and waits accordingly; every run here starts without that memory"""
    w.mend(); [w._in(c, 'ip tcp_metrics flush') for c in ('laptop', 'front')]


@run
def puzzle():
    """the same question five times on a good line, five times with the packet that carries it lost once"""
    out = {}
    with World('front', 'app') as w:
        for name in ('good', 'lost'):
            L = out[name] = []
            for i in range(5):
                fresh(w)
                if name == 'lost': w.drop_nth(1, 'up', port=80)
                a, b = w.capture('laptop', filt='tcp port 80'), w.capture('front', filt='tcp port 80'); seen = {}
                t, u = [w.spawn('laptop', ['tcpdump', '-n', '-l', x, '-i', 'eth0', 'tcp port 80']) for x in ('-ttttt', '-S')]; time.sleep(.6)     # the same run as text, and with the real numbers
                p = w.spawn('laptop', [PY, '/mine/ask.py']); time.sleep(.6 if name == 'lost' else .3); seen['ss'] = str(w.run('laptop', 'ss -tn')); seen['ss -tin'] = str(w.run('laptop', 'ss -tin')); o = p.communicate()[0].strip(); time.sleep(.2)
                for k, x in (('tcpdump', t), ('real numbers', u)): os.killpg(x.pid, signal.SIGINT); seen[k] = x.communicate()[0]
                L.append(dict(printed=o, dropped=w.dropped(), laptop=tcp(a), server=tcp(b), **seen))
                print(name, L[-1]['printed'], 'lost:', L[-1]['dropped'], 'packets at the laptop:', len(L[-1]['laptop']))
            show(L[0]['laptop']); print('  at the server'); show(L[0]['server']); print(L[0]['ss -tin'], L[0]['tcpdump'])
    return out


@run
def two_tabs():
    """two connections to the same service, seen from both ends"""
    out = {}
    code = "import socket,time\na=socket.create_connection(('203.0.113.10',443)); b=socket.create_connection(('203.0.113.10',443)); time.sleep(2)"
    with World('front', 'app') as w:
        fresh(w); p = w.spawn('laptop', [PY, '-c', code]); time.sleep(.7)
        out['laptop'] = str(w.show('laptop', 'ss -tn')); out['server'] = str(w.show('front', "ss -tn sport = :443")); out['listening'] = str(w.show('front', 'ss -tln')); p.wait()
        out['ports for the caller'] = str(w.show('laptop', 'cat /proc/sys/net/ipv4/ip_local_port_range'))
    return out


@run
def small_answers():
    """the question lost once, its confirmation lost, the answer lost, the first message lost: what is sent again, and when"""
    out = {}
    with World('front', 'app') as w:
        for name, drop in dict(confirmation=dict(n=2, way='down', at_least=40), answer=dict(n=1, way='down', at_least=100), hello=dict(n=1, way='up', at_least=40), hello_answer=dict(n=1, way='down', at_least=40)).items():
            L = out[name] = []
            for i in range(3):
                fresh(w); w.drop_nth(drop['n'], drop['way'], port=80, at_least=drop['at_least'])
                a, b = w.capture('laptop', filt='tcp port 80'), w.capture('front', filt='tcp port 80'); o = w.run('laptop', [PY, '/mine/ask.py']); time.sleep(.1)
                L.append(dict(printed=str(o), dropped=w.dropped(), laptop=tcp(a), server=tcp(b))); print(name, L[-1]['printed'], w.dropped())
            show(L[0]['laptop']); print('  at the server'); show(L[0]['server'])
        # the question lost again and again: how the waiting time grows
        fresh(w); w._rule('iifname "line" tcp dport 80 meta length >= 100 numgen inc mod 1000000000 < 5 counter drop')
        a = w.capture('laptop', filt='tcp port 80'); o = w.run('laptop', [PY, '/mine/ask.py']); R = tcp(a); out['again and again'] = dict(printed=str(o), sent=[r['t'] for r in R if r['frm'] == 'laptop' and r['data']], ready=R[1]['t']); print(out['again and again'])
    return out


FIVE = r'''
import socket, time
conn = socket.create_connection(('203.0.113.10', 7000)); conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
time.sleep(.3)
for i in range(5): conn.sendall(bytes([65 + i]) * 1000); time.sleep(.001)
time.sleep(.7); conn.close()
'''
TAKE = r'''
import socket, sys, time
s = socket.create_server(('', 7000)); print('ready', flush=True)
for _ in range(int(sys.argv[1])):
    c, a = s.accept(); got = b''; t = None
    while True:
        d = c.recv(65536)
        if not d: break
        t = t or time.perf_counter(); got += d; print(round((time.perf_counter() - t) * 1000), len(d), d.decode()[0], flush=True)
    print('all', len(got), ''.join(sorted(set(got.decode()))), got == b''.join(bytes([65 + i]) * 1000 for i in range(5)), flush=True); c.close()
'''


@run
def five():
    """five packets of 1,000 bytes, a thousandth of a second apart; each of them lost once, and each of their confirmations"""
    out = {}
    cases = ['none'] + [f'data {i}' for i in range(1, 6)] + [f'confirmation {i}' for i in range(1, 6)]
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '-c', TAKE, str(5 * len(cases))]); p.stdout.readline()
        for c in cases:
            L = out[c] = []
            for k in range(5):
                fresh(w)
                if c.startswith('data'): w.drop_nth(int(c[-1]), 'up', port=7000, at_least=500)
                if c.startswith('conf'): w.drop_nth(int(c[-1]) + 1, 'down', port=7000, at_least=40)     # number 1 is the server's part of the opening
                a = w.capture('laptop', filt='tcp port 7000'); w.run('laptop', [PY, '-c', FIVE]); time.sleep(.1); R = tcp(a); reads = []
                while True:
                    l = p.stdout.readline().split()
                    if l[0] == 'all': break
                    reads.append([int(l[0]), int(l[1]), l[2]])
                t0 = next(r['t'] for r in R if r['frm'] == 'laptop' and r['data']); R = [dict(r, t=round(r['t'] - t0, 1)) for r in R if r['t'] >= t0 - .01 and 'FIN' not in r['flags']]
                L.append(dict(dropped=w.dropped(), rows=R, reads=reads, complete=l[3] == 'True', bytes=int(l[1])))
            seen = [([(r['t'], r['seq']) for r in x['rows'] if r['frm'] == 'laptop' and r['data']][5:], x['complete'], x['dropped']) for x in L]
            print(c, seen, 'reads', L[0]['reads']); print('    confirmations', [(r['t'], r['ack']) for r in L[0]['rows'] if r['to'] == 'laptop'])
    return out


@run
def reading():
    """one read is not one answer: read_once.py fails on a longer answer, read_all.py does not"""
    out = {}
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '/mine/answers.py']); p.stdout.readline()
        for name in ('read_once.py', 'read_all.py'):
            for size in ('short', 'long'): fresh(w); out[f'{name} {size}'] = str(w.show('laptop', [PY, '/mine/' + name, size], label=f'python {name} {size}'))
        fresh(w); a = w.capture('laptop', filt='tcp port 7001'); w.run('laptop', [PY, '/mine/read_all.py', 'long']); out['long packets'] = [r['data'] for r in a.stop() if r['to'] == 'laptop' and r['data']]; print(out['long packets'])
        two = "import socket,time\nconn=socket.create_connection(('203.0.113.10',7001)); conn.sendall(b'What colour '); conn.sendall(b'is the sky?'); time.sleep(.5); conn.close()"
        os.killpg(p.pid, signal.SIGTERM); p.wait()
        q = w.spawn('front', [PY, '-u', '-c', "import socket,time\ns=socket.create_server(('',7001)); print('ready')\nfor late in (0,0,0,.3,.3,.3):\n c,a=s.accept(); time.sleep(late); L=[]\n while True:\n  d=c.recv(1024)\n  if not d: break\n  L.append(d.decode())\n print(late,L)"]); q.stdout.readline()
        for _ in range(6): fresh(w); w.run('laptop', [PY, '-c', two])
        out['two sends'] = q.communicate()[0]; print(out['two sends'])
    return out


@run
def closing():
    """what stays behind after closing, and where"""
    out = {}
    with World('front', 'app') as w:
        fresh(w); w.run('laptop', [PY, '/mine/ask.py']); time.sleep(.2); out['laptop'] = str(w.show('laptop', 'ss -tan')); out['timer'] = str(w.show('laptop', 'ss -tano')); out['server'] = str(w.show('front', "ss -tan 'sport = :80'")); t = time.time()
        while 'TIME-WAIT' in str(w.run('laptop', 'ss -tan')) and time.time() - t < 80: time.sleep(.5)
        out['gone after s'] = round(time.time() - t + .2, 1); print(out['gone after s'])
    return out


@run
def udp():
    """five numbered messages over UDP, the third is lost"""
    out = {}
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '/mine/udp_take.py']); time.sleep(.3); w.drop_nth(3, 'up', port=7002, proto='udp', at_least=20)
        a = w.capture('laptop', filt='udp port 7002'); out['send'] = str(w.show('laptop', [PY, '/mine/udp_send.py'])); time.sleep(.2); out['rows'] = tcp(a); out['take'] = p.communicate(timeout=10)[0]; print(out['take']); print(out['rows'], w.dropped())
        q = w.capture('laptop', filt='udp port 53'); w.run('laptop', 'dig chat.test'); q.stop(); q = w.capture('laptop', filt='udp port 53'); w.run('laptop', 'dig chat.test'); out['name'] = tcp(q); print(out['name'])
    return out


@run
def often():
    """one read for the longer answer: five sets of twenty, with room for 1,024 and for 65,536 bytes, and twenty runs of the cure; every output is kept"""
    out = {}
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '/mine/answers.py']); p.stdout.readline()
        for name, sets in (('read_once.py', 5), ('read_big.py', 5), ('read_all.py', 1)):
            out[name] = []
            for _ in range(sets):
                L = []
                for _ in range(20): fresh(w); L.append(str(w.run('laptop', [PY, '/mine/' + name, 'long'])))
                out[name].append(L); print(name, 'complete', sum('3059 letters' in o for o in L), 'broken', sum('JSONDecodeError' in o for o in L), sorted({o.split('received:')[1].split()[0] for o in L}))
    return out


@run
def longer():
    """the first question of a new connection lost, on lines of different length: how long until it is sent again"""
    out = {}
    with World('front', 'app') as w:
        for one in (20, 40, 80, 120):
            w.delay(one); L = out[f'trip {2 * one}'] = []
            for _ in range(5):
                fresh(w); w.drop_nth(1, 'up', port=80); a = w.capture('laptop', filt='tcp port 80'); w.run('laptop', [PY, '/mine/ask.py']); d = [r['t'] for r in tcp(a) if r['frm'] == 'laptop' and r['data']]; L.append(round(d[1] - d[0], 1))
            print(2 * one, L)
    return out


@run
def halves():
    """close() and shutdown(SHUT_WR): which of them still lets the client read an answer that comes later"""
    out = {}
    late = "import socket,time\ns=socket.create_server(('',7100)); print('ready')\nfor _ in range(2):\n c,a=s.accept()\n while c.recv(100): pass\n time.sleep(.2)\n try:\n  for i in range(3): c.sendall(b'x'*1000); time.sleep(.2)\n  print('server: sent all')\n except OSError as e: print('server:',repr(e))\n c.close()"
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '-c', late]); p.stdout.readline()
        for how in ('close()', 'shutdown(socket.SHUT_WR)'):
            fresh(w); a = w.capture('laptop', filt='tcp port 7100')
            o = w.run('laptop', [PY, '-c', f"import socket,time\nconn=socket.create_connection(('203.0.113.10',7100)); conn.sendall(b'question'); conn.{how}\nn=0\ntry:\n while d:=conn.recv(9999): n+=len(d)\n print('client: read',n)\nexcept OSError as e: print('client:',repr(e))\ntime.sleep(1)"])
            out[how] = dict(client=str(o), rows=tcp(a)); print(how, o); show(out[how]['rows'])
        out['server'] = p.communicate()[0]; print(out['server'])
    return out


@run
def unread():
    """close() while bytes that have arrived are still unread: what the laptop sends, and what the server's program gets"""
    with World('front') as w:
        p = w.spawn('front', [PY, '-u', '-c', "import socket,time\ns=socket.create_server(('',7106)); print('ready'); c,a=s.accept(); c.sendall(b'x'*1000); time.sleep(1)\ntry: print('read',c.recv(100))\nexcept OSError as e: print(repr(e))"]); p.stdout.readline(); fresh(w); a = w.capture('laptop', filt='tcp port 7106')
        w.run('laptop', [PY, '-c', "import socket,time\nconn=socket.create_connection(('203.0.113.10',7106)); time.sleep(.4); conn.close(); time.sleep(.3)"]); o = p.communicate()[0]; R = tcp(a); show(R); print(o)
    return dict(server=o, rows=R)


@run
def silence():
    """the line is cut for good after the question was confirmed: does the read that waits ever end?"""
    out = {}
    with World('front') as w:
        fresh(w); p = w.spawn('front', [PY, '-u', '-c', "import socket,time\ns=socket.create_server(('',7101)); print('ready'); c,a=s.accept(); c.recv(100); time.sleep(1); c.sendall(b'answer'); time.sleep(60)"]); p.stdout.readline()
        q = w.spawn('laptop', [PY, '-u', '-c', "import socket\nconn=socket.create_connection(('203.0.113.10',7101)); conn.sendall(b'question'); print(conn.recv(100))"]); time.sleep(.6); w.cut(); time.sleep(40)
        out['still waiting after 40 s'] = q.poll() is None; out['ss -tno'] = str(w.run('laptop', 'ss -tno')); print(out); w.mend(); [os.killpg(x.pid, signal.SIGKILL) for x in (p, q)]
    return out


@run
def same_port():
    """one port of the laptop towards two destinations: it must be free only towards the one it calls"""
    with World('front') as w:
        fresh(w); p = w.spawn('front', [PY, '-u', '-c', "import socket,time\na=socket.create_server(('',7102)); b=socket.create_server(('',7103)); print('ready'); time.sleep(5)"]); p.stdout.readline()
        o = str(w.run('laptop', [PY, '-c', "import socket,struct\nL=[]\nfor port in (7102,7103,7102,7103,7102):\n s=socket.socket(); s.setsockopt(0,51,struct.pack('I',50000|(50001<<16)))\n try: s.connect(('203.0.113.10',port)); print('to',port,'from',s.getsockname()[1])\n except OSError as e: print('to',port,e)\n L.append(s)"])); print(o)
    return {'two ports allowed': o}


@run
def tokens():
    """for Advanced, section 4: its seven small writes on a trip of 100 ms, with the third or the last one lost; when Linux sends it again"""
    out = {}; T = [2.4, 123.8, 175.1, 226.5, 278.0, 329.1, 330.1]
    with World('front') as w:
        w.delay(50); p = w.spawn('front', [PY, '-u', '-c', f"import socket,time\ns=socket.create_server(('',7105)); print('ready')\nwhile True:\n c,a=s.accept(); c.setsockopt(6,1,1); c.recv(1000); t=time.time()\n for x in {T}:\n  time.sleep(max(0,t+x/1000-time.time())); c.sendall(b't'*124)\n time.sleep(1.5); c.close()"]); p.stdout.readline()
        for n in (3, 7):
            L = out[f'packet {n} lost'] = []
            for _ in range(5):
                fresh(w); w.drop_nth(n, 'down', port=7105); a = w.capture('front', 'service', filt='tcp port 7105'); w.run('laptop', [PY, '-c', "import socket\nc=socket.create_connection(('203.0.113.10',7105)); c.sendall(b'q'*277)\nwhile c.recv(9999): pass"])
                R = tcp(a); x = [r['t'] for r in R if r['frm'] == 'front' and r['data'] and r['seq'] == 1 + 124 * (n - 1)]; news = max(r['t'] for r in R if r['frm'] != 'front' and r['t'] < x[1] and r['ack'] == 1 + 124 * (n - 1)); L.append(dict(sent=x, waited=round(x[1] - x[0], 1), dropped=w.dropped(), rows=R)); print(n, x, L[-1]['waited'])
    return out


@run
def older_page():
    """for the Advanced tab: a server that says nothing, a full waiting line of new connections, and Nagle's switch on asyncio's side"""
    out = {}
    many = "import socket,sys,time\nL=[]\nfor i in range(8):\n s=socket.socket(); s.settimeout(1.5); t=time.time()\n try: s.connect(('203.0.113.10',7003)); r='connected'\n except TimeoutError: r='silence'\n L.append(s); print(i+1,r,round((time.time()-t)*1000))"
    aio = "import asyncio,socket\nasync def main():\n async def f(r,w):\n  s=w.get_extra_info('socket'); print(s.proto, s.getsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY)); w.close()\n a=await asyncio.start_server(f,'127.0.0.1',7010)\n l=socket.socket(); l.bind(('127.0.0.1',7011)); l.listen(); b=await asyncio.start_server(f,sock=l)\n for p in (7010,7011): await asyncio.open_connection('127.0.0.1',p); await asyncio.sleep(.2)\n k=socket.socket(); k.setblocking(False); await asyncio.get_running_loop().sock_connect(k,('127.0.0.1',7010)); r,w=await asyncio.open_connection(sock=k); s=w.get_extra_info('socket'); print(s.proto, s.getsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY),flush=True)\nasyncio.run(main())"
    with World('front') as w:
        fresh(w); w.silent(port=7009); a = w.capture('laptop', filt='tcp port 7009'); out['curl'] = str(w.run('laptop', 'curl -s -S --connect-timeout 13 http://203.0.113.10:7009')); out['SYN at s'] = [round(r['t'] / 1000, 2) for r in tcp(a)]; print(out['SYN at s'], out['curl'])
        p = w.spawn('front', [PY, '-u', '-c', "import socket,time\ns=socket.create_server(('',7003),backlog=2); print('ready'); time.sleep(20)"]); p.stdout.readline()
        fresh(w); out['eight clients, room for two'] = str(w.run('laptop', [PY, '-c', many])); print(out['eight clients, room for two'])
        out['asyncio: protocol, TCP_NODELAY'] = str(w.run('front', [PY, '-c', aio])); print(out['asyncio: protocol, TCP_NODELAY']); os.killpg(p.pid, signal.SIGTERM)
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or RUNS:
        print(f'== {n}: {RUNS[n].__doc__}'); o = RUNS[n](); json.dump(o, open(f'/out/{n}.json', 'w'), indent=1); print()
