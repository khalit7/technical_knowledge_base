"""Every run of lesson 9. usage (through run.sh): measure.py [names]. Writes /out/<name>.json and prints a short form."""
import json, re, statistics, subprocess, sys, time
from netw import *
OUT = {}
med = statistics.median
def run(name):
    def deco(f): OUT[name] = f; return f
    return deco
def ask(w, kind, job, conns=1, lose=None, keep=False, rest=.3):
    """one run of asker.py; lose=n: the n-th packet of 100 bytes or more on the way down, counted from the moment when the requests leave, gets lost"""
    w.run('laptop', 'ip tcp_metrics flush all'); p = w.spawn('laptop', [PY, '/mine/asker.py', kind, job, str(conns)], stdin=subprocess.PIPE)
    l = p.stdout.readline(); assert l == 'ready\n', l + p.stderr.read(); time.sleep(rest)
    if lose: w.drop_nth(lose, 'down', proto='udp' if kind == 'h3' else 'tcp')
    cap = w.capture('laptop'); o, e = p.communicate('go\n', timeout=60); assert not p.returncode, e
    rows = cap.stop(); lost = w.dropped() if lose else 0; w.mend(); r = json.loads(o); r['lost'] = lost
    r['down'] = [[x['t'], x['bytes'], bool(x.get('again')), x.get('sport'), x['dport']] for x in rows if x['frm'] == 'front' and x['bytes'] >= 100]
    r['packets'], r['bytes'], r['conns'] = len(rows), sum(x['bytes'] for x in rows), len({x['dport'] for x in rows if x['frm'] == 'front'})
    if keep: r['rows'] = [[x['t'], x['frm'], x['bytes'], x['what']] for x in rows]
    return r

@run('puzzle')
def _(w):
    """twenty questions at once; the whole answer needs 100 ms at the model. Five runs each: nothing lost; the first packet with an answer lost; the packet with the tenth answer lost.
    Over HTTP/2 and HTTP/3 one other packet of 100 bytes or more comes down before the answers (new room, confirmations), so the count starts one later there."""
    w.model(first_ms=60, gap_ms=10); ask(w, 'h2', 'twenty'); out = {}
    for lose in (None, 1, 10):
        for name, kind, conns in (('h1 six', 'h1', 6), ('h1 twenty', 'h1', 20), ('h2', 'h2', 1), ('h3', 'h3', 1)):
            R = [ask(w, kind, 'twenty', conns, lose and lose + (kind != 'h1'), keep=i == 0) for i in range(5)]; out[f'{name}, {lose or "none"}'] = R
            for r in R: print(f'{name:<10} lost {lose}: {r["lost"]}', 'late', sum(x > 225 for x in r['done']), [round(x) for x in r['done']])
    return out

@run('sizes')
def _(w):
    """the live box: other numbers of questions; nothing lost, the first answer's packet lost, the middle one's. Three runs each"""
    w.model(first_ms=60, gap_ms=10); ask(w, 'h2', 'twenty'); out = {}
    for n in (4, 8, 12, 20, 40):
        for name, kind, conns in (('h1', 'h1', 6), ('h2', 'h2', 1), ('h3', 'h3', 1)):
            for lose in (0, 1, n // 2):
                R = [ask(w, kind, str(n), min(n, conns), lose and lose + (kind != 'h1')) for _ in range(3)]; out[f'{name}|{n}|{"none" if not lose else "first" if lose == 1 else "middle"}'] = [[r['lost'], sorted(round(x) for x in r['done'])] for r in R]
                print(name, n, lose, *[(r['lost'], sorted(round(x) for x in r['done'])) for r in R[:1 if n > 12 else 3]])
    return out

@run('sky_health')
def _(w):
    """lesson 8's queue again: the question (400 ms at the model) and right behind it GET /health, on one connection"""
    out = {}
    for kind in ('h1', 'h2', 'h3'): out[kind] = [ask(w, kind, 'sky_health') for _ in range(5)]; print(kind, [r['done'] for r in out[kind]])
    return out

@run('three')
def _(w):
    r = {k: ask(w, k, 'three', keep=True) for k in ('h2', 'h3')}
    for f in r['h2']['log']: print(f)
    return r

@run('crossed')
def _(w):
    """the same request, written in the three forms, as the libraries hand it over to be encrypted"""
    import h2.config, h2.connection; from aioquic.h3.connection import H3Connection, encode_frame, FrameType; import pylsqpack
    H = [(':method', 'POST'), (':scheme', 'https'), (':authority', 'chat.test'), (':path', '/v1/messages'), ('content-type', 'application/json'), ('content-length', '38')]; B = b'{"question":"What colour is the sky?"}'
    out = {'body': len(B)}; out['h1'] = len(b'POST /v1/messages HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: 38\r\n\r\n' + B)
    c = h2.connection.H2Connection(h2.config.H2Configuration(header_encoding='utf-8')); c.initiate_connection(); c.data_to_send(); out['h2'] = []
    for i in (1, 3): c.send_headers(i, H); a = c.data_to_send(); c.send_data(i, B, end_stream=True); b = c.data_to_send(); out['h2'].append([a.hex(' '), b.hex(' ')])
    e = pylsqpack.Encoder(); q = [(k.encode(), v.encode()) for k, v in H]; out['h3'] = []; e.apply_settings(4096, 16)
    for i in (0, 4): ctl, fs = e.encode(i, q); out['h3'].append([ctl.hex(' '), encode_frame(FrameType.HEADERS, fs).hex(' '), encode_frame(FrameType.DATA, B).hex(' ')])
    out['headers.py'] = w.run('laptop', [PY, '/mine/headers.py']).out; print(json.dumps(out, indent=1)); return out

@run('credit')
def _(w):
    o = {k: json.loads(w.run('laptop', [PY, '/mine/credit.py', k]).out) for k in ('plenty', 'usual')}; print(o); return o

@run('unread')
def _(w):
    """an answer that is opened and not read, httpx's rooms; then one that is closed unread; then one with a client of its own, closed"""
    import nginx_conf; old = nginx_conf.text; nginx_conf.text = lambda *a, **k: old(*a, **k).replace('    location / {', '    location /big/ { root /tmp; }\n    location / {', 1)
    w._in('front', 'mkdir -p /tmp/big; head -c 30000000 /dev/zero > /tmp/big/big; head -c 1000000 /dev/zero > /tmp/big/small; chmod -R a+rX /tmp/big'); w.start_front()
    out = [json.loads(w.run('laptop', [PY, '/mine/unread.py', *k]).out) for k in (('small', 'open'), ('big', 'open'), ('big', 'closed'), ('big', 'own'))]; print(out); return out

@run('own_client')
def _(w):
    """needs the two libraries: MORE='-v <folder with them>:/sdk:ro' (uv pip install --python-version 3.13 --target <folder> openai==3.76.1 anthropic==2.25.0 'httpx2[http2]')"""
    o = w.run('laptop', 'PYTHONPATH=/sdk python /mine/own_client_real.py'); print(o); return o.out.splitlines()

@run('last_lost')
def _(w):
    """twenty questions, the packet with the LAST answer lost: over HTTP/2 only the tiny packet with its end follows, over HTTP/3 and HTTP/1.1 nothing.
    HTTP/3 rests for 3 s first: soon after its opening nginx sends a large packet of its own, which would reveal the loss by chance"""
    w.model(first_ms=60, gap_ms=10); ask(w, 'h2', 'twenty'); out = {}
    for kind, conns, lose, rest in (('h1', 20, 20, .3), ('h2', 1, 21, .3), ('h3', 1, 21, 3)):
        out[kind] = [ask(w, kind, 'twenty', conns, lose, keep=True, rest=rest) for i in range(5)]
        for r in out[kind]: print(kind, r['lost'], sorted(round(x) for x in r['done'])[-3:], 'late packets from the server', [x[::2] for x in r['rows'] if x[1] == 'front' and x[0] > min(r['done']) + 8][:6])
    return out

@run('why_slower')
def _(w):
    """twenty at once with httpx over a new HTTP/2 connection: does the library's wait for the settings explain the rest? And over an open one: is it the pause that brings the careful start back?"""
    def wide(): w._in('laptop', 'ip route replace default via 192.168.1.1 initcwnd 100 congctl cubic'); w._in('front', 'ip route replace default via 203.0.113.1 initcwnd 100 congctl cubic')
    def burst(cmd, bursts):
        w.run('laptop', 'ip tcp_metrics flush all'); p = w.spawn('laptop', [PY, *cmd], stdin=subprocess.PIPE); T = []
        for _ in range(bursts):
            assert p.stdout.readline() == 'ready\n'; time.sleep(.2); cap = w.capture('laptop'); p.stdin.write('go\n'); p.stdin.flush(); T.append(json.loads(p.stdout.readline())[-1]); rows = cap.stop()
        p.communicate(); return T, [round(x['t']) for x in rows if x['frm'] == 'laptop' and x['data'] and x['proto'] != 'DNS'][:40]
    out = {}
    for pause in ('0', '1'): out[f'open, {pause} s pause'] = [burst(['/mine/pause.py', pause], 1) for _ in range(5)]
    w.model(first_ms=60, gap_ms=10); out['open, 0 s pause, model 100 ms'] = [burst(['/mine/pause.py', '0'], 1) for _ in range(5)]; w.model()
    for name in ('10 packets', '100 packets'):
        if name[:3] == '100': wide()
        for how in ('kept', 'changed'): out[f'new, {name}, {how}'] = [burst(['/mine/first_alone.py', how], 1) for _ in range(5)]
    for k, R in out.items(): print(k, [r[0] for r in R], R[0][1])
    return out

@run('open')
def _(w):
    """the first answer over a new connection, five times each; the resolver has the name"""
    out = {}
    for v in ('--http1.1', '--http2', '--http3-only'):
        R = []
        for i in range(5):
            time.sleep(.6); cap = w.capture('laptop'); o = w.run('laptop', f"curl -s {v} -o /dev/null -w '%{{http_version}} %{{time_namelookup}} %{{time_starttransfer}}' https://chat.test/health"); rows = cap.stop()
            R.append({'said': o.out, 'rows': [[x['t'], x['frm'], x['proto'], x['bytes'], x['what']] for x in rows]})
        out[v] = R; t = [[float(x) * 1000 for x in r['said'].split()[1:]] for r in R]; print(v, 'first byte', [round(b, 1) for a, b in t], 'after the name', [round(b - a, 1) for a, b in t], 'median', round(med(b for a, b in t), 1))
    return out

@run('agree')
def _(w):
    """how the two sides agree on the version"""
    out = {}
    def say(k, c): o = w.show('laptop', c); out[k] = [c.replace('cd /tmp; ', ''), str(o)]
    say('offers', "curl -sv https://chat.test/health 2>&1 | grep 'ALPN\\|HTTP/2 200\\|alt-svc'")
    say('one only', "curl -sv --http1.1 https://chat.test/health 2>&1 | grep 'ALPN\\|HTTP/1.1 200'")
    say('hint 1', "cd /tmp; curl -s --alt-svc hints.txt -o /dev/null -w 'version %{http_version}\\n' https://chat.test/health"); say('hint 2', 'cd /tmp; ' + out['hint 1'][0]); say('file', 'cat /tmp/hints.txt')
    w.run('laptop', 'rm -f /tmp/hints.txt'); w.start_front(http2=False); say('old server', out['offers'][0].replace('HTTP/2 200', 'HTTP/1.1 200')); w.start_front()
    o = w.run('laptop', [PY, '/mine/which.py']); print(o); out['which'] = str(o)
    w._rule('udp dport 443 counter drop'); t = "curl -s %s -m 5 -o /dev/null -w 'version %%{http_version} after %%{time_starttransfer} s' https://chat.test/health"
    out['udp blocked'] = {v: [w.run('laptop', t % v).out for _ in range(5)] for v in ('--http3', '--http3-only', '--http2')}; w.mend(); out['udp open'] = {v: [w.run('laptop', t % v).out for _ in range(5)] for v in ('--http3', '--http2')}; print(json.dumps([out['udp blocked'], out['udp open']], indent=1)); return out

@run('calls')
def _(w):
    """twenty questions at once with httpx: over new connections and again over open ones; normal model. Last: both ends may send 100 packets at the start, to test the cause of the extra trips"""
    out = {}
    for name in ('1', '2', '2 wide'):
        v = name[0]
        if 'wide' in name:
            w._in('laptop', 'ip route replace default via 192.168.1.1 initcwnd 100 congctl cubic'); w._in('front', 'ip route replace default via 203.0.113.1 initcwnd 100 congctl cubic')
        R = []
        for _ in range(5):
            w.run('laptop', 'ip tcp_metrics flush all'); p = w.spawn('laptop', [PY, '/mine/twenty_calls.py', v, 'again'], stdin=subprocess.PIPE); one = []
            for _ in range(2):
                assert p.stdout.readline() == 'ready\n'; time.sleep(.2); cap = w.capture('laptop'); p.stdin.write('go\n'); p.stdin.flush(); said = json.loads(p.stdout.readline()); rows = cap.stop()
                one.append({'said': said, 'up': [round(x['t']) for x in rows if x['frm'] == 'laptop' and x['data'] and x['proto'] != 'DNS'], 'down': [round(x['t']) for x in rows if x['frm'] == 'front' and x['data']], 'packets': len(rows), 'bytes': sum(x['bytes'] for x in rows), 'connections': len({x['dport'] for x in rows if x['frm'] == 'front'}), 'opened': sum(x['what'] == 'SYN' for x in rows), 'lookups': sum(x['what'].startswith('question') for x in rows)})
            p.communicate(); R.append(one)
        out[name] = R
        for r in R: print('HTTP/' + name, [{k: v for k, v in x.items() if k not in ('up', 'down')} for x in r])
    return out

@run('streamed')
def _(w):
    """the same twenty questions with httpx, streamed: new connections, then open ones"""
    out = {}
    for v in '12':
        out[v] = []
        for _ in range(5): w.run('laptop', 'ip tcp_metrics flush all'); out[v].append(json.loads(w.run('laptop', [PY, '/mine/streamed.py', v]).out))
        print('HTTP/' + v, out[v])
    return out

def in_first_trip(log, sizes, n):
    """which frames were complete in the first n packets with content: every write is one TLS record (22 bytes more), every packet has 52 bytes of labels"""
    room, got = sum(sizes[:n]) - 52 * n, []
    for _, way, size, frames in log:
        if way == 'sent':
            room -= size + 22
            if room < 0: break
            got += frames
    return {'headers': sum(k == 1 for k, *_ in got), 'bodies': sum(k == 0 and size > 0 for k, _, size, _ in got), 'complete questions': sum(k in (0, 1) and marks & 1 for k, _, _, marks in got)}

@run('frames')
def _(w):
    """the burst of twenty over HTTP/2, frame by frame, five times: what fits into the first trip, and when the answers are complete"""
    out = []
    for _ in range(5):
        w.run('laptop', 'ip tcp_metrics flush all'); p = w.spawn('laptop', [PY, '/mine/frames.py'], stdin=subprocess.PIPE); one = []
        for _ in range(2):
            assert p.stdout.readline() == 'ready\n'; time.sleep(.2); cap = w.capture('laptop'); p.stdin.write('go\n'); p.stdin.flush(); ms, log = json.loads(p.stdout.readline()); rows = cap.stop()
            one.append({'ms': ms, 'up': [[round(x['t']), x['bytes']] for x in rows if x['frm'] == 'laptop' and x['data'] and x['proto'] != 'DNS'], 'answers complete': [round(t) for t, way, _, F in log if way == 'got' for k, _, _, marks in F if k in (0, 1) and marks & 1], 'log': log})
        p.communicate(); again = one[1]; again['first trip'] = in_first_trip(again['log'], [b for _, b in again['up']], sum(t < 40 for t, _ in again['up'])); out.append(one)
        print(again['ms'], 'up', again['up'], again['first trip'], 'answers', again['answers complete'])
    return out

@run('curl_wait')
def _(w):
    """UDP blocked: how long does curl --http3 wait for QUIC before it also opens a TCP connection? As it is, and with twice its usual patience (200 ms)"""
    w._rule('udp dport 443 counter drop'); out = {}
    for more in ('', '--happy-eyeballs-timeout-ms 400'):
        out[more] = []
        for _ in range(5):
            cap = w.capture('laptop'); o = w.run('laptop', f"curl -s --http3 {more} -m 5 -o /dev/null -w '%{{http_version}} %{{time_starttransfer}}' https://chat.test/health").out; rows = cap.stop()
            quic = min(x['t'] for x in rows if x['dport'] == 443 and x['proto'] not in ('TCP', 'DNS')); tcp = min(x['t'] for x in rows if x['what'] == 'SYN'); out[more].append([o, round(quic, 1), round(tcp, 1)])
        print(more, out[more])
    return out

@run('one_answer')
def _(w):
    """one streamed answer: first word and end, over a new connection, with curl"""
    out = {}
    for v in ('--http1.1', '--http2', '--http3-only'):
        R = []
        for _ in range(5):
            cap = w.capture('laptop'); o = w.run('laptop', f"""curl -sN {v} -o /dev/null -w '%{{http_version}} %{{time_namelookup}} %{{time_total}}' https://chat.test/v1/messages --json '{{"question":"What colour is the sky?","stream":true}}'"""); rows = cap.stop(); R.append([o.out, [[x['t'], x['bytes']] for x in rows if x['frm'] == 'front']])
        out[v] = R; print(v, [r[0] for r in R], R[0][1])
    return out

@run('move')
def _(w):
    """the home gets another address in the middle of a connection; the front proxy with one worker process (with several, nginx needs quic_bpf to find the connection again)"""
    import nginx_conf; old = nginx_conf.text; nginx_conf.text = lambda *a, **k: old(*a, **k).replace('worker_processes 2', 'worker_processes 1'); w.start_front(); out = {}
    for v in ('h1', 'h3'):
        cap = w.capture('front', dev='service'); p = w.spawn('laptop', [PY, '/mine/move.py', v]); time.sleep(1.6)
        # the middle router already knows the hardware address of the home's new address: otherwise its question for it (lesson 1) would add its own trip on the long line
        mac = [l.split('link/ether ')[1].split()[0] for l in str(w._in('router', 'ip -o link show dev line')).splitlines() if 'link/ether' in l][0]; w._in('middle', f'ip neigh replace 198.51.100.9 lladdr {mac} dev line nud permanent')
        w._in('router', 'ip addr add 198.51.100.9/24 dev line; ip addr del 198.51.100.7/24 dev line; ip route replace default via 198.51.100.1; conntrack -F 2>/dev/null')
        o, e = p.communicate(timeout=30); rows = cap.stop(); out[v] = {'said': o.splitlines(), 'err': e[-300:], 'rows': [[x['t'], x['src'], x['dst'], x['proto'], x['bytes'], x['what']] for x in rows]}
        print(v, o, e[-300:]); [print('  ', r) for r in out[v]['rows'][-24:]]
        w._in('router', 'ip addr add 198.51.100.7/24 dev line; ip addr del 198.51.100.9/24 dev line; ip route replace default via 198.51.100.1; conntrack -F 2>/dev/null')
    return out

if __name__ == '__main__':
    for n in sys.argv[1:] or list(OUT):
        print('=====', n)
        with World('front', 'app') as w:
            w.run('laptop', 'dig chat.test'); r = OUT[n](w)
        json.dump(r, open(f'/out/{n}.json', 'w'), separators=(',', ':'))
