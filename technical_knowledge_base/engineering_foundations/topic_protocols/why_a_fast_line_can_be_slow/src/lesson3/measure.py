"""Every run of lesson 3. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import re, statistics
from netw import *

RUNS = {}
def run(f): RUNS[f.__name__] = f; return f
def fresh(w):
    """Linux remembers earlier connections to the same address (how large the window was when a packet got lost); every run here starts without that memory"""
    for c in ('laptop', 'front', 'app'):
        if c in w.pid: w._in(c, 'ip tcp_metrics flush')
def go(w, *a, who='laptop'):
    fresh(w); o = w.run(who, [PY, '/mine/' + a[0], *map(str, a[1:])], timeout=200); assert not o.code, o; print('  ', ' '.join(map(str, a)), '|', str(o).replace('\n', ' / '), flush=True); return str(o)
sec = lambda s: float(re.search(r'([\d.]+) s$', s)[1])
med = lambda L: statistics.median(L)
def serve(w, c='front', f='send.py', port=7000): w.spawn(c, [PY, '/mine/' + f], log='/run/world/log/' + f + c); w.wait(c, port)
def groups(rows):
    """data packets of the server, grouped by the trip in which they arrive: [ms of the first, packets, bytes]"""
    out, last = [], None
    for r in rows:
        if r['frm'] == 'front' and r['data']:
            if last is None or r['t'] - last > 30: out.append([r['t'], 0, 0])
            out[-1][1] += 1; out[-1][2] += r['data']; last = r['t']
    return out
def fields(s):
    """what ss -ti says about the largest connection"""
    best = max((l for l in s.split('\n') if 'bytes_sent' in l), key=lambda l: int(re.search(r'bytes_sent:(\d+)', l)[1]))
    g = lambda k: (re.search(rf'\b{k}:(\S+)', best) or [0, ''])[1]
    return dict({k: g(k) for k in ('rtt', 'cwnd', 'retrans', 'bytes_retrans', 'bytes_sent', 'segs_out', 'rwnd_limited', 'busy', 'snd_wnd', 'data_segs_out')}, line=best.strip())


@run
def puzzle():
    """5 MB at 50 Mbit/s, five times with 60,000 bytes of room and five times with Linux's own"""
    out = dict(small=[], linux=[])
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='50mbit')
        for i in range(5):
            for name, a in (('small', [60000]), ('linux', [])): out[name].append(go(w, 'get.py', 5_000_000, *a))
        for name, a in (('small', [60000]), ('linux', [])):
            cap = w.capture('laptop'); go(w, 'get.py', 5_000_000, *a); rows = cap.stop(); G = groups(rows)
            out[name + ' capture'] = dict(room=max(r['room'] for r in rows if r['frm'] == 'laptop' and r['flags'] == ['ACK']), packets=sum(g[1] for g in G), groups=len(G), trips=trips(rows), first=G[:9], sent_again=sum(1 for r in rows if r.get('again')), asked=next(r['t'] for r in rows if r['frm'] == 'laptop' and r['data']))
            print(name, out[name + ' capture'])
    return out


@run
def two_speeds():
    """four sizes on the same line, five times each: when the first bytes are there and when all are"""
    out = {}
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='50mbit')
        for n in (1_000, 100_000, 5_000_000, 50_000_000): out[n] = [go(w, 'get.py', n) for _ in range(5)]
    return out


@run
def small_start():
    """100,000 bytes packet by packet; then twice over the same connection, at once and after a pause"""
    out = {}
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='50mbit'); fresh(w); cap = w.capture('laptop'); print(go(w, 'get.py', 100_000)); rows = cap.stop(); t = next(r['t'] for r in rows if r['frm'] == 'laptop' and r['data'])
        out['groups'] = [[round(g[0] - t, 1), g[1], g[2]] for g in groups(rows)]; out['sent'] = [[round(r['t'] - t, 1), r['data']] for r in rows if r['frm'] == 'front' and r['data']]; print(out['groups'])
        for p in (0, 3):
            out[f'pause {p}'] = [go(w, 'again.py', 100_000, p) for _ in range(5)]
        fresh(w); cap = w.capture('laptop'); go(w, 'again.py', 100_000, 0); out['groups twice'] = groups(cap.stop()); print(out['groups twice'])
        fresh(w); cap = w.capture('laptop'); go(w, 'again.py', 100_000, 3); out['groups after 3 s'] = groups(cap.stop()); print(out['groups after 3 s'])
    return out


GET = '''import json,socket,sys,time
s=socket.create_connection(("203.0.113.10",7001)); port=s.getsockname()[1]; s.sendall(sys.argv[1].encode()+b"\\n"); got=0; L=[]; last=time.time()
while b:=s.recv(1<<20):
    got+=len(b)
    if time.time()-last>=.25: last=time.time(); L.append((round(last,3),got))
L.append((round(time.time(),3),got)); s.shutdown(socket.SHUT_RDWR); print(json.dumps(dict(port=port,got=L)))'''


@run
def shared():
    """one download fills the line and its queue; after 8 s a second one begins. What each sender's window was, every 20 ms"""
    with World('front') as w:
        serve(w, f='watch.py', port=7001); w.delay(ONE_WAY, rate='50mbit', limit=300); fresh(w)
        a = w.spawn('laptop', [PY, '-c', GET, '135000000']); time.sleep(8); b = w.spawn('laptop', [PY, '-c', GET, '60000000'])
        R = [json.loads(p.communicate()[0]) for p in (a, b)]; time.sleep(.5)
        N = {}
        for l in open('/run/world/log/watch.pyfront'):
            d = json.loads(l); N[d['port']] = d['notes']
    L = list(N.values()); t0 = min(n[0][0] for n in L); out = {}
    for name, r, n in zip(('first', 'second'), R, sorted(L, key=lambda n: n[0][0])):
        out[name] = dict(notes=[[round(x[0] - t0, 2), *x[1:4]] for x in n], got=[[round(t - t0, 2), g] for t, g in r['got']]); print(name, out[name]['notes'][::25], out[name]['got'][::8])
    return out


@run
def sizes():
    """the window and the length of the trip: 5 MB, three times each. The offered window is held at one size (SO_RCVBUFFORCE and TCP_WINDOW_CLAMP), so that the rule can be checked"""
    out = []
    code = '''import socket,sys,time
n,box=int(sys.argv[1]),int(sys.argv[2]); s=socket.socket(); s.setsockopt(1,33,box*2); s.setsockopt(6,10,box); s.connect(("203.0.113.10",7000)); s.setsockopt(6,10,box)
t=time.perf_counter(); s.sendall(b"%d\\n"%n); g=0
while g<n: g+=len(s.recv(1<<20))
print(round(time.perf_counter()-t,3))'''
    with World('front') as w:
        serve(w)
        for one_way, box, rate in ((5, 65535, 50), (40, 65535, 50), (100, 65535, 50), (40, 65535, 1000), (40, 131072, 50)):
            w.delay(one_way, rate=f'{rate}mbit'); L = []
            for _ in range(3):
                fresh(w); o = w.run('laptop', [PY, '-c', code, '5000000', str(box)]); assert not o.code, o; L.append(float(o.out))
            fresh(w); cap = w.capture('laptop'); w.run('laptop', [PY, '-c', code, '5000000', str(box)]); rows = cap.stop()
            out.append(dict(trip=2 * one_way, line=rate, box=box, seconds=L, room=max(r['room'] for r in rows if r['frm'] == 'laptop' and r['flags'] == ['ACK']))); print(out[-1], flush=True)
    return out


@run
def small_pieces():
    """a question in two writes, inside the service (no delay) and over the long line"""
    out = {}
    with World('front', 'app') as w:
        serve(w, 'app', 'answer_200.py', 7002); serve(w, 'front', 'answer_200.py', 7002)
        for name, who, to in (('inside', 'front', '10.0.0.11'), ('long', 'laptop', '203.0.113.10')):
            for opt in ([], ['nodelay']):
                cap = w.capture(who, dev='inside' if who == 'front' else None, filt='tcp port 7002'); k = name + (' nodelay' if opt else ''); out[k] = go(w, 'two_writes.py', to, *opt, who=who); rows = cap.stop()
                out[k + ' rows'] = [[r['t'], r['frm'], r['to'], r['data'], '+'.join(r['flags'])] for r in rows][:12]
        for r in out['inside rows']: print(r)
    return out


@run
def word_pieces():
    """five word pieces, written 50 ms apart, over the long line: when each arrives, and when it leaves the server (the server's clock starts 40 ms after the laptop's question)"""
    out = {}; code = '''import json,socket,sys,time
s=socket.create_connection(("203.0.113.10",7003)); a=sys.argv[1]
for _ in a[:-1]: s.sendall(b"q"); s.recv(100)
t=time.perf_counter(); s.sendall(a[-1].encode()); L=[]
while b:=s.recv(100):
    L.append((round((time.perf_counter()-t)*1000,1),b.decode()))
    if b.endswith(b"."): break
print(json.dumps(L))'''
    with World('front') as w:
        serve(w, 'front', 'pieces.py', 7003)
        for name, a in (('held', '-'), ('nodelay', 'n'), ('held, then closed', 'c'), ('after three questions', 'qqq-')):
            L = []
            for _ in range(5): fresh(w); o = w.run('laptop', [PY, '-c', code, a]); assert not o.code, o; L.append(json.loads(o.out))
            fresh(w); cap = w.capture('front', filt='tcp port 7003'); w.run('laptop', [PY, '-c', code, a]); time.sleep(.3); rows = cap.stop(); q = [r['t'] for r in rows if r['frm'] != 'front' and r['data']][len(a) - 1]          # the home router gives the laptop's packets its own address
            out[name] = dict(arrives=L, server=[[round(r['t'] - q + 40, 1), r['frm'], r['data']] for r in rows if r['t'] >= q]); print(name, *L, out[name]['server'], sep='\n  ')
    return out


@run
def used_again():
    """50,000 bytes twice over one connection, at once and after 3 s; then 100,000 bytes from a server with little and with much memory for sending"""
    out = {}
    with World('front') as w:
        serve(w); serve(w, f='send_more.py', port=7005); w.delay(ONE_WAY, rate='50mbit')
        for name, a in (('50000 at once', (50_000, 0)), ('50000 after 3 s', (50_000, 3)), ('100000 at once', (100_000, 0)), ('100000 more memory', (100_000, 0, 7005))):
            L = [go(w, 'again.py', *a) for _ in range(5)]; fresh(w); cap = w.capture('laptop'); go(w, 'again.py', *a); out[name] = dict(times=L, groups=[g[1] for g in groups(cap.stop())]); print(name, out[name]['groups'])
    return out


@run
def loss_twelve():
    """20 MB with 1 packet in 1,000 lost: twelve times over one connection, twelve times over eight"""
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='50mbit', loss=.1); return {k: [go(w, *a) for _ in range(12)] for k, a in (('one', ('get.py', 20_000_000)), ('eight', ('many.py', 20_000_000, 8)))}


@run
def loss_long():
    """Advanced: eight connections for two minutes on a wide line with 1 packet in 1,000 lost: bytes per second of each between second 40 and second 120"""
    code = '''import json,socket,threading,time
R=[]; t0=time.time()
def f():
    s=socket.create_connection(("203.0.113.10",7006)); s.sendall(b"go"); g=0; a=None
    while True:
        g+=len(s.recv(1<<18)); t=time.time()-t0
        if a is None and t>40: a=(t,g)
        if t>120: R.append((g-a[1])/(t-a[0])); s.close(); return
T=[threading.Thread(target=f) for _ in range(8)]
[x.start() for x in T]; [x.join() for x in T]; print(json.dumps(R))'''
    with World('front') as w:
        serve(w, f='send_long.py', port=7006); w.delay(ONE_WAY, rate='400mbit', loss=.1); fresh(w); o = w.run('laptop', [PY, '-c', code], timeout=300); assert not o.code, o; print(o); return json.loads(o.out)


@run
def fast_memory():
    """Advanced: 400 MB at 1 Gbit/s over one connection, with Linux's own memory for sending and with 32 MB"""
    out = {}
    with World('front') as w:
        serve(w); serve(w, f='send_more.py', port=7005); w.delay(ONE_WAY, rate='1gbit', limit=60000)
        for name, port in (('own', 7000), ('32 MB', 7005)):
            L = [go(w, 'many.py', 400_000_000, 1, 0, port) for _ in range(3)]; fresh(w); p = w.spawn('laptop', [PY, '/mine/many.py', '400000000', '1', '0', str(port)]); time.sleep(6); out[name] = dict(times=L, ss=w.run('front', f'ss -tin sport = :{port}').out); p.wait(); print(name, out[name])
    return out


@run
def big_file():
    """20 MB at 50 Mbit/s in six ways, three times each"""
    out = {}
    with World('front') as w:
        serve(w)
        for name, set_, a in (('small room, one', dict(ms=40), ['get.py', 20_000_000, 60000]), ("linux, one", dict(ms=40), ['get.py', 20_000_000]), ('small room, eight', dict(ms=40), ['many.py', 20_000_000, 8, 60000]),
                              ('small room, near', dict(ms=5), ['get.py', 20_000_000, 60000]), ('loss, one', dict(ms=40, loss=.1), ['get.py', 20_000_000]), ('loss, eight', dict(ms=40, loss=.1), ['many.py', 20_000_000, 8])):
            print(name); w.delay(rate='50mbit', **set_); out[name] = [go(w, *a) for _ in range(5 if 'loss' in name else 3)]
    return out


@run
def fast_line():
    """200 MB on a line of 1 Gbit/s: one connection and eight, three times each; how much room the laptop offered in the end"""
    out = {}
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='1gbit')
        for n in (1, 8): out[n] = [go(w, 'many.py', 200_000_000, n) for _ in range(3)]
        fresh(w); p = w.spawn('laptop', [PY, '/mine/get.py', '200000000']); time.sleep(4); out['ss'] = w.run('front', 'ss -tin sport = :7000').out; p.wait(); print(out['ss'])
    return out


@run
def fast_longer():
    """the same line of 1 Gbit/s, one connection, 200 and 400 MB: how fast it is once the window has grown"""
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='1gbit'); return {n: [go(w, 'get.py', n) for _ in range(3)] for n in (200_000_000, 400_000_000)}


@run
def routine():
    """four slow downloads with four causes: the numbers that tell them apart"""
    out = {}
    with World('front') as w:
        serve(w)
        for name, set_, n, room in (('trip', dict(ms=40), 10_000, []), ('window', dict(ms=40), 10_000_000, [60000]), ('loss', dict(ms=40, loss=1), 10_000_000, []), ('line', dict(ms=40), 10_000_000, [])):
            print(name); w.delay(rate='50mbit', **set_); d = out[name] = dict(one=[go(w, 'get.py', n, *room) for _ in range(3)], four=[go(w, 'many.py', n, 4, *room) for _ in range(3)], ping=w.run('laptop', 'ping -c 3 203.0.113.10').out)
            if n > 10_000:
                fresh(w); p = w.spawn('laptop', [PY, '/mine/get.py', str(n), *map(str, room)]); time.sleep(6 if room else 1.4); d['ss'] = fields(w.run('front', 'ss -tin sport = :7000').out); p.wait(); print(d['ss'])
    return out


@run
def rooms():
    """Advanced: what Linux makes of the number in SO_RCVBUF, once each"""
    out = []
    with World('front') as w:
        serve(w); w.delay(ONE_WAY, rate='50mbit')
        for room in (16384, 32768, 60000, 131072, 212992, 400000, 0):
            fresh(w); cap = w.capture('laptop'); o = go(w, 'get.py', 5_000_000, *([room] if room else [])); rows = cap.stop(); L = [r['room'] for r in rows if r['frm'] == 'laptop' and r['flags'] == ['ACK']]
            out.append(dict(asked=room, first=L[0], most=max(L), seconds=sec(o))); print(out[-1])
        out.append(dict(settings=w.run('laptop', 'sysctl net.ipv4.tcp_rmem net.ipv4.tcp_wmem net.core.rmem_max net.ipv4.tcp_congestion_control net.ipv4.tcp_slow_start_after_idle').out)); print(out[-1])
    return out


@run
def who_sets_it():
    """Advanced: is TCP_NODELAY on in the sockets that Python hands out?"""
    code = '''import asyncio, socket, sys
on = lambda t: bool(t.get_extra_info("socket").getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY))
async def main():
    seen = {}
    async def one(name, **k):
        done = asyncio.Event()
        async def served(r, w): seen[name] = on(w.transport); w.close(); done.set()
        srv = await asyncio.start_server(served, **k); port = srv.sockets[0].getsockname()[1]
        r, w = await asyncio.open_connection("127.0.0.1", port); seen["asyncio client"] = on(w.transport); await done.wait(); w.close(); srv.close()
    await one("asyncio server, given host and port", host="127.0.0.1", port=0)
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(); await one("asyncio server, given a socket made with socket.socket()", sock=s)
    srv = socket.create_server(("127.0.0.1", 0)); c = socket.create_connection(srv.getsockname()); a, _ = srv.accept()
    seen["plain socket, client"] = bool(c.getsockopt(6, 1)); seen["plain socket, server"] = bool(a.getsockopt(6, 1))
    import json; print(json.dumps(seen))
asyncio.run(main())'''
    with World() as w: o = w.run('laptop', [PY, '-c', code]); print(o); return json.loads(o.out)


@run
def four_parts():
    """four.sh: 10 MB with curl, whole and in four parts, from nginx with Linux's own memory for sending (8080) and from one that gives each connection at most 800,000 bytes per second (8081)"""
    out = {}
    with World('front') as w:
        w._in('front', 'mkdir -p /run/files; head -c 10000000 /dev/urandom > /run/files/weights.bin'); open('/run/files.conf', 'w').write('pid /run/files.pid; events {} http { access_log off; server { listen 8080; root /run/files; } server { listen 8081; limit_rate 800000; root /run/files; } }')
        w.spawn('front', ['nginx', '-c', '/run/files.conf', '-g', 'daemon off;'], log='/run/world/log/files'); w.wait('front', 8080); w.delay(ONE_WAY, rate='50mbit')
        for name, port in (('good', 8080), ('limited', 8081)):
            out[name] = []
            for _ in range(5): fresh(w); o = w.run('laptop', ['sh', '/mine/four.sh', f'http://203.0.113.10:{port}/weights.bin']); assert not o.code, o; out[name].append(str(o)); print(name, o, sep='\n')
    return out


@run
def with_curl():
    """the same 5 MB with curl: its own numbers"""
    with World('front') as w:
        w._in('front', 'mkdir -p /run/files; head -c 5000000 /dev/urandom > /run/files/weights.bin'); w.spawn('front', 'cd /run/files && exec /opt/venv/bin/python -m http.server 8080', log='/run/world/log/files'); w.wait('front', 8080); w.delay(ONE_WAY, rate='50mbit')
        L = []
        for _ in range(5): fresh(w); L.append(w.run('laptop', "curl -s -o /dev/null -w 'first byte after %{time_starttransfer} s, %{speed_download} bytes per second' http://203.0.113.10:8080/weights.bin").out); print(L[-1])
    return L


if __name__ == '__main__':
    for name in sys.argv[1:] or RUNS:
        print('==', name, flush=True); r = RUNS[name]()
        if r is not None: json.dump(r, open(f'/out/{name}.json', 'w'), indent=1)
