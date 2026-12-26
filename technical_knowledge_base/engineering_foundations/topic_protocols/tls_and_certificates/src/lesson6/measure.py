"""Every run of lesson 6, inside the course's sealed container (run.sh). Each function writes out/<name>.json.
The person on the way sits on the middle router: `listen` only records there, `change` answers there in the server's place and alters bytes. Nothing leaves the container."""
import json, os, re, statistics as st, sys, time
sys.path[:0] = ['/mine', '/lab']
from netw import *
from by_hand import BODY
from tlsparse import HS, Dec, hs_messages, parse_hello, read_keylog, records
SUITE = 'TLS_AES_256_GCM_SHA384'
STREAM = '{"question":"What colour is the sky?","stream":true}'
curl = lambda url, extra='', body=BODY, key='': (f'SSLKEYLOGFILE={key} ' if key else '') + f"curl -sS --http1.1 {extra} {url}/v1/messages --json '{body}'"
def save(name, d): json.dump(d, open(f'/out/{name}.json', 'w'), indent=1); print(f'-- {name}'); print(json.dumps(d, indent=1)[:6000])
def world(**k): w = World('front', 'app', **k); w.run('laptop', 'dig chat.test'); return w          # the resolver knows the name, so no look-up is in the numbers


def cut(rows, port=443):
    """the records of every connection: {laptop's port: {'up': [(ms, kind, 5 bytes in front, content)], 'down': [..]}}; ms is the time of the packet that completed the record"""
    out = {}
    for r in rows:
        if r.get('payload') and not r.get('again'):
            up = r['dport'] == port; out.setdefault(r['sport'] if up else r['dport'], {'up': [], 'down': []})['up' if up else 'down'].append(r)
    for S in out.values():
        for d, L in S.items():
            buf, ends = b'', []
            for r in L: buf += r['payload']; ends.append((len(buf), r['t']))
            i, R = 0, []
            for ct, h, f in records(buf)[0]: i += 5 + len(f); R.append((next(t for e, t in ends if e >= i), ct, h, f))
            S[d] = R
    return out


def opened(S, keys):
    """one connection, each record with what is in it: the open ones as anybody reads them, the closed ones with the client's own keys"""
    res = []
    for d, who in (('up', 'CLIENT'), ('down', 'SERVER')):
        D = [Dec(keys[k], SUITE) for k in (who + '_EARLY_TRAFFIC_SECRET', who + '_HANDSHAKE_TRAFFIC_SECRET', who + '_TRAFFIC_SECRET_0') if k in keys]
        for t, ct, h, f in S[d]:
            x = dict(ms=round(t, 1), dir=d, size=5 + len(f), closed=ct == 23)
            if ct == 22: x['what'] = [HS[m[0]] for m in hs_messages(f)]; x['hello'] = {k: v for k, v in parse_hello(f).items() if k in ('sni', 'alpn', 'key_share', 'cipher_suite', 'pre_shared_key_bytes', 'early_data')}
            elif ct == 20: x['what'] = ['ChangeCipherSpec']
            elif ct == 21: x['what'] = ['alert']
            else:
                x['what'] = ['cannot be opened']
                for q in D:
                    try: ty, pt, pad = q.open(h, f)
                    except Exception: continue
                    x['what'] = [HS.get(m[0], '?') for m in hs_messages(pt)] if ty == 22 else ['alert'] if ty == 21 else ['data']; x['content'] = len(pt); x['padding'] = pad
                    if ty == 23: x['text'] = pt.decode(errors='replace')
                    break
            res.append(x)
    return sorted(res, key=lambda x: x['ms'])
def last(rows):
    """the newest connection, its clock started at its first packet (the tail of the one before may still be on the way)"""
    p, t0 = [((r['sport'] if r['dport'] == 443 else r['dport']), r['t']) for r in rows if r['flags'] == ['SYN']][-1]
    return cut([dict(r, t=r['t'] - t0) for r in rows if p in (r['sport'], r['dport'])])[p]
keylog = lambda f: read_keylog(open(f).read())


def listen():
    """the question without and with TLS, as the middle router sees it: on its card towards the server, because on its card "line" the server's packets are seen only after their 40 ms"""
    out = {}
    with world() as w:
        for name, url in (('open', 'http://chat.test'), ('closed', 'https://chat.test')):
            cap = w.capture('middle', 'service', filt='tcp'); o = w.run('laptop', curl(url, key='/tmp/k')); rows = cap.stop(); assert 'is blue' in o.out
            port = 80 if name == 'open' else 443; up = b''.join(r['payload'] for r in rows if r.get('payload') and r['dport'] == port); down = b''.join(r['payload'] for r in rows if r.get('payload') and r['sport'] == port)
            out[name] = dict(answer=o.out, packets=len(rows), bytes=sum(r['bytes'] for r in rows), rows=[dict(ms=r['t'], frm=r['frm'], bytes=r['bytes'], data=r['data'], what=r['what']) for r in rows], question_readable=b'What colour' in up, answer_readable=b'is blue' in down, name_readable=b'chat.test' in up, up=up.decode(errors='replace') if port == 80 else '', down=down.decode(errors='replace') if port == 80 else '')
            if port == 443:
                S = next(iter(cut(rows).values())); R = opened(S, keylog('/tmp/k')); out['records'] = R
                n = next(i for i, (x, y) in enumerate(zip([r for r in R if r['dir'] == 'up'], S['up'])) if 'text' in x); out['question record'] = S['up'][n][2].hex(' ') + ' | ' + S['up'][n][3].hex(' ')
        out['brief'] = str(w.run('laptop', 'openssl s_client -connect chat.test:443 -brief </dev/null'))
    save('listen', out)


def change():
    """somebody on the middle router answers in the server's place and passes everything on, with one change"""
    out = {}
    with world() as w:
        w._in('middle', "nft add table ip trap; nft 'add chain ip trap in { type nat hook prerouting priority dstnat; }'; nft 'add rule ip trap in ip daddr 203.0.113.10 tcp dport { 80, 443 } redirect to :9999'")
        for name, scheme, how in (('nothing', 'https', 'none'), ('answer without TLS', 'http', 'word'), ('ClientHello', 'https', 'up:0'), ('ServerHello', 'https', 'down:0'), ('Certificate', 'https', 'down:3'), ('server Finished', 'https', 'down:5'), ('client Finished', 'https', 'up:2'), ('question', 'https', 'up:3'), ('answer', 'https', 'down:8')):
            p = w.spawn('middle', [PY, '/mine/on_the_way.py', how, '443' if scheme == 'https' else '80'], log='/tmp/way.log'); w.wait('middle', 9999, None, p); open(f'{RUN}/log/nginx_error.log', 'w').close()
            o = w.run('laptop', curl(scheme + '://chat.test')); q = w.run('laptop', [PY, '-c', ASK, scheme]); time.sleep(.2); p.terminate(); p.wait()
            out[name] = dict(changed=open('/tmp/way.log').read().strip(), curl=str(o), code=o.code, python=str(q).strip().split('\n')[-1], server=[re.sub(r'^\S+ \S+ ', '', l) for l in open(f'{RUN}/log/nginx_error.log').read().split('\n') if l][:1])
    save('change', out)
ASK = '''import httpx, sys
r = httpx.post(sys.argv[1] + "://chat.test/v1/messages", json={"question": "What colour is the sky?"}); print(r.json()["answer"])'''


def fresh():
    """two visits: both sides' public halves, and the first recording tried with the keys of the second"""
    out = {'visits': []}; rec = []
    with world() as w:
        for i in (1, 2):
            cap = w.capture('middle', filt='tcp'); w.run('laptop', curl('https://chat.test', '--curves X25519', key=f'/tmp/f{i}')); rows = cap.stop(); S = next(iter(cut(rows).values())); rec.append(S); H = [S['up'][0][3], S['down'][0][3]]
            out['visits'].append({who: share(h) for who, h in zip(('laptop', 'server'), H)})
    for i, k in ((0, 1), (0, 2), (1, 1), (1, 2)):
        R = [r for r in opened(rec[i], keylog(f'/tmp/f{k}')) if r['closed']]; out[f'recording {i + 1}, keys of visit {k}'] = dict(closed=len(R), opened=sum(r['what'] != ['cannot be opened'] for r in R))
    save('fresh', out)
def share(hello):
    """the 32 bytes of an X25519 key share"""
    i = hello.index(b'\x00\x1d\x00\x20'); return hello[i + 4:i + 36].hex(' ')



def second():
    """a first visit, a second one that remembers, and one that sends its question at once; and that question sent again by somebody who recorded it"""
    out = {'times': {}}; import nginx_conf
    with world() as w:
        f = f'{RUN}/state/nginx.conf'; t = nginx_conf.text(RUN).replace('ssl_session_cache shared:s:1m;', 'ssl_session_cache shared:s:1m;\n    ssl_early_data on;'); open(f, 'w').write(t); w.stop('nginx')
        w.procs['nginx'] = p = w.spawn('front', ['nginx', '-c', f, '-g', 'daemon off;'], log=f'{RUN}/log/nginx.log'); w.wait('front', 443, None, p, 'nginx')
        body = '{"amount": 20}'; req = f'POST /v1/credits HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n{body}'; open('/tmp/req', 'w', newline='').write(req); out['request'] = req
        credits = lambda: json.loads(w.run('laptop', 'curl -s https://chat.test/v1/credits').out)['credits']
        s = 'openssl s_client -connect chat.test:443 -ign_eof -quiet -keylogfile /tmp/s '
        how = {'first visit': '-sess_out /tmp/ticket < /tmp/req', 'remembered': '-sess_in /tmp/ticket < /tmp/req', 'at once': '-sess_in /tmp/ticket -early_data /tmp/req < /dev/null'}
        # the replay
        w.run('laptop', s + how['first visit']); before = credits(); cap = w.capture('middle', filt='tcp port 443'); w.run('laptop', s + how['at once']); rows = cap.stop(); after = credits()
        C = last(rows); flight = b''.join(h + f for t, ct, h, f in C['up'] if t <= C['up'][0][0] + 5); open('/tmp/flight', 'wb').write(flight)
        again = "import socket\ns = socket.create_connection(('203.0.113.10', 443)); s.sendall(open('/tmp/flight', 'rb').read()); s.settimeout(1)\ntry:\n  while s.recv(4096): pass\nexcept TimeoutError: pass"
        L = [before, after]
        for i in range(2): w.run('middle', [PY, '-c', again]); L.append(credits())
        out['replay'] = dict(flight=len(flight), credits=L, amount=20)
        for name, c in how.items():
            ms = []
            for i in range(5):
                if name != 'first visit': w.run('laptop', s + how['first visit'])
                open('/tmp/s', 'w').close(); cap = w.capture('laptop', filt='tcp port 443'); o = w.run('laptop', s + c); rows = cap.stop(); C = last(rows); K = keylog('/tmp/s')
                R = opened(C, K); a = [r for r in R if r['dir'] == 'down' and r.get('text', '').startswith('HTTP/1.1')]; assert a, (o.out, o.err, R); ms.append(a[0]['ms'])
            out['times'][name] = dict(ms=ms, median=st.median(ms), records=[{k: v for k, v in r.items() if k != 'hello'} for r in R], hello=[r['hello'] for r in R if 'hello' in r], up=sum(r['size'] for r in R if r['dir'] == 'up' and not r.get('text')), down=sum(r['size'] for r in R if r['dir'] == 'down' and not r.get('text')))
    save('second', out)


def shared():
    """one open TLS connection used by two processes after a fork: a common way to meet the same error without any attacker"""
    code = """import httpx, os, time
c = httpx.Client(); url = 'https://chat.test/v1/messages'; ask = {'question': 'What colour is the sky?'}
c.post(url, json=ask)
child = os.fork()
if child == 0: time.sleep(1)
try: print('child ' if child == 0 else 'parent', c.post(url, json=ask).status_code, flush=True)
except Exception as e: print('child ' if child == 0 else 'parent', type(e).__name__ + ':', e, flush=True)
if child: os.wait()
"""
    with world() as w: save('shared', dict(code=code, out=str(w.run('laptop', [PY, '-c', code]))))


def sizes():
    """the two hellos with today's double agreement and with the curve alone"""
    out = {}
    with world() as w:
        for name, x in (('both', ''), ('curve alone', '--curves X25519')):
            cap = w.capture('middle', filt='tcp'); w.run('laptop', curl('https://chat.test', x)); rows = cap.stop(); S = next(iter(cut(rows).values())); H = [parse_hello(S[d][0][3]) for d in ('up', 'down')]
            out[name] = dict(client_hello=len(S['up'][0][3]), server_hello=len(S['down'][0][3]), client_extensions=H[0]['extensions'], client_shares=H[0]['key_share'], server_shares=H[1]['key_share'], packets=len(rows), handshake_ms=round(S['up'][-1][0], 1), packets_with_hello=sum(1 for r in rows if r['frm'] == 'router' and r['data'] and r['t'] < 100))
    save('sizes', out)


def visible():
    """a streamed answer over TLS: what the middle router can note, and beside it what was inside"""
    with world() as w:
        cap = w.capture('middle', 'service', filt='tcp'); w.run('laptop', curl('https://chat.test', '-N', STREAM, '/tmp/v')); rows = cap.stop(); R = opened(next(iter(cut(rows).values())), keylog('/tmp/v'))
    save('visible', dict(records=R, addresses=sorted({r['src'] for r in rows}), name=next(r['hello']['sni'] for r in R if 'hello' in r)))


def work():
    """what the two sides and the listener have to do as the numbers grow (Python, one core), and what locking costs"""
    prime = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1)); rows = []
    for bits in (5, 10, 15, 20, 24):
        if bits == 5: p, g = 19, 10
        else:
            p = next(q for q in range(2 ** bits - 1, 0, -2) if q % 8 == 3 and prime(q) and prime(q // 2)); g = 2      # then the powers of 2 reach every number from 1 to p - 1
        ms = []
        for i in range(5):
            t = time.perf_counter(); x, n = 1, 0
            while True:
                x = x * g % p; n += 1
                if x == 1: break
            ms.append((time.perf_counter() - t) * 1000)
        assert n == p - 1; rows.append(dict(bits=p.bit_length(), p=p, g=g, tries=n, at_most=2 * p.bit_length(), ms=[round(m, 4) for m in ms], median=round(st.median(ms), 4)))
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey as K; from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    data = os.urandom(1_000_000); box = AESGCM(os.urandom(32)); n = os.urandom(12)
    def clock(f, k): 
        t = time.perf_counter()
        for i in range(k): f()
        return (time.perf_counter() - t) * 1000 / k
    other = K.generate().public_key(); lock = [clock(lambda: box.encrypt(n, data, None), 20) for i in range(5)]; agree = [clock(lambda: K.generate().exchange(other), 200) for i in range(5)]
    save('work', dict(rows=rows, lock_1MB_ms=round(st.median(lock), 3), agree_ms=round(st.median(agree), 4), program=dict(code=TOY, out=run_here(TOY)), listener=dict(code=TOY + HE, out=run_here(TOY + HE))))
TOY = """p, g = 19, 10                              # known to everybody
laptop, server = 3, 4                      # the two secrets, never sent
from_laptop = pow(g, laptop, p)            # 10 x 10 x 10, remainder of 19
from_server = pow(g, server, p)
print("sent in the open:", from_laptop, from_server)
print("the laptop's result:", pow(from_server, laptop, p))
print("the server's result:", pow(from_laptop, server, p))
"""
HE = """for x in range(1, p):                      # the listener tries every secret
    if pow(g, x, p) == from_laptop: print("tries:", x, " the shared number:", pow(from_server, x, p)); break
"""
def run_here(code):
    import subprocess; return subprocess.run([PY, '-c', code], capture_output=True, text=True, check=True).stdout


ALL = dict(work=work, listen=listen, change=change, fresh=fresh, second=second, shared=shared, sizes=sizes, visible=visible)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
