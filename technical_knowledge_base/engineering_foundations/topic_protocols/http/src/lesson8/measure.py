"""The runs of lesson 8. Each function returns what the page quotes; main writes out/<name>.json. Without names: all of them (about two minutes, because two of them wait for the server's patience)."""
import json, sys, threading
from world8 import *
from by_hand import REQUEST, BODY
HEAD = '\r\n'.join(REQUEST) + '\r\n'
esc = lambda s: s.replace('\r', '\\r').replace('\n', '\\n').replace("'", "'\\''").replace('%', '%%')
def keep(rows): return [dict(t=r['t'], frm=r['frm'], to=r['to'], bytes=r['bytes'], data=r['data'], what=r['what'], sport=r.get('sport'), text=(r.get('payload') or b'').decode(errors='replace') if r['proto'] in ('HTTP', 'TCP') else '') for r in rows]
def nc(w, parts, last=1):
    """types parts [(text, seconds to wait before it)..] into one connection to port 80; returns what came back and the packets"""
    w.run('laptop', 'getent hosts chat.test')                                       # the name is known already
    c = '; '.join((f'sleep {s}; ' if s else '') + f"printf '{esc(t)}'" for t, s in parts); cap = w.capture('laptop', filt='tcp port 80')
    o = w.run('laptop', f'({c}; sleep {last}) | nc -q 0 chat.test 80', timeout=200); return dict(out=o.out, rows=keep(cap.stop()))
def curl(w, args, who='laptop'): o = w.run(who, 'curl ' + args); return dict(cmd='curl ' + args, out=o.out, err=o.err, code=o.code)
def py(w, name): o = w.run('laptop', [PY, f'{H}/{name}.py'], timeout=150); assert not o.code, o.err; return o.out

def puzzle(w):
    two = 'GET /v1/chats/1 HTTP/1.1\r\nHost: chat.test\r\n'
    return dict(typed=two, **nc(w, [(two, 0), ('\r\n', 5)]))
def by_hand(w): return dict(typed=HEAD + BODY, **nc(w, [(HEAD + BODY, 0)]))
def ends(w):
    out = {}
    for name, line in (('38', 'Content-Length: 38\r\n'), ('40', 'Content-Length: 40\r\n'), ('30', 'Content-Length: 30\r\n'), ('none', '')):
        out[name] = nc(w, [(HEAD.replace('Content-Length: 38\r\n', line) + BODY, 0)], last=3)
    return out
def patience(w):
    """how long the server waits for an end that does not come: without the empty line, and with a body that is 2 bytes short"""
    code = '''import socket, sys, time
s = socket.create_connection(("chat.test", 80)); s.sendall(sys.stdin.buffer.read()); t = time.time(); b = b""
while True:
    d = s.recv(4096)
    if not d: break
    b += d
print(round(time.time() - t, 1), b.decode())'''
    res = {}
    def one(n, text): res[n] = subprocess.run(w.cmd('laptop', [PY, '-c', code]), input=text.encode(), capture_output=True, env=w.env(), timeout=150).stdout.decode()
    T = [threading.Thread(target=one, args=a) for a in (('no empty line', 'GET /v1/chats/1 HTTP/1.1\r\nHost: chat.test\r\n'), ('body 2 bytes short', HEAD.replace('38', '40') + BODY))]
    [t.start() for t in T]; [t.join() for t in T]; return res
def pieces(w):
    b = '{"question":"What colour is the sky?","stream":true}'
    return nc(w, [(HEAD.replace('38', str(len(b))) + b, 0)])
def methods(w):
    U = 'http://chat.test/v1/chats'; P = lambda p, x='': curl(w, f"-si {x}{U}{p}")
    J = lambda o: "--json '" + json.dumps(o) + "' "
    a = {'title': 'Rainbows', 'pinned': True}; b = {'title': 'Sunsets'}
    return dict(post1=P('', J(a)), post2=P('', J(a)), put1=P('/2', '-X PUT ' + J(b)), put2=P('/2', '-X PUT ' + J(b)), patch=P('/3', '-X PATCH ' + J(b)), delete1=P('/2', '-X DELETE '), delete2=P('/2', '-X DELETE '), list=P(''),
                questions=[curl(w, "-s http://chat.test/v1/messages --json '" + BODY + "'") for _ in range(2)])
def paths(w): return dict(query=py(w, 'query'), pinned=(w.run('app', "curl -s http://127.0.0.1:8000/v1/chats --json '{\"title\": \"Rainbows\", \"pinned\": true}'").out, curl(w, "-s 'http://chat.test/v1/chats?pinned=true'"))[1])
def headers(w):
    return dict(wrong=py(w, 'wrong_type'), refused=curl(w, "-si http://chat.test/v1/chats -d '{\"title\": \"Rainbows\"}'"), taken=curl(w, "-si http://chat.test/v1/chats --json '{\"title\": \"Rainbows\"}'"), ignored=curl(w, "-si http://chat.test/v1/messages -d '" + BODY + "'"), nohost=nc(w, [('GET /health HTTP/1.1\r\n\r\n', 0)]))
def families(w):
    out = dict(c100=curl(w, "-si -H 'Expect: 100-continue' http://chat.test/v1/messages --json '" + BODY + "'"), c200=curl(w, '-si http://chat.test/health'), c301=curl(w, '-si http://chat.test/chats/1'), follow=curl(w, '-siL http://chat.test/chats/1'), c404=curl(w, '-si http://chat.test/v1/chat/1'),
               c401=curl(w, '-si http://chat.test/v1/me'), c405=curl(w, '-si http://chat.test/v1/messages'))
    w.app_state(limit=1); curl(w, "-s http://chat.test/v1/messages --json '" + BODY + "'"); out['c429'] = curl(w, "-si http://chat.test/v1/messages --json '" + BODY + "'"); w.app_state()
    out['python'] = py(w, 'status'); w.stop('app'); out['c502'] = curl(w, '-si http://chat.test/health'); w.start_app(); return out
def keeping(w):
    U = 'http://chat.test/files/notes.txt'; W = "-w '%{http_code} headers %{size_header} body %{size_download}\\n'"
    first = curl(w, f'-s -D - -o /dev/null {U}'); e = re.search(r'ETag: (\S+)', first['out'])[1]
    again = curl(w, f"-si {U} -H 'If-None-Match: {e}'"); cap = w.capture('laptop', filt='tcp port 80'); a = curl(w, f'-s -o /dev/null {W} {U}'); r1 = cap.stop(); cap = w.capture('laptop', filt='tcp port 80'); b = curl(w, f"-s -o /dev/null {W} -H 'If-None-Match: {e}' {U}"); r2 = cap.stop()
    return dict(first=first, again=again, sizes=[a['out'], b['out']], down=[sum(r['data'] for r in q if r['to'] == 'laptop') for q in (r1, r2)], packets=[len(r1), len(r2)], script=py(w, 'keep'))
def two_people(w):
    U = 'http://chat.test/v1/chats/2'; o = {'title': 'Sky', 'pinned': False}; js = json.dumps; new = lambda: (w.reset(), curl(w, f"-s http://chat.test/v1/chats --json '{js(o)}'"))
    get = lambda: curl(w, f'-si {U}'); put = lambda c, e='': curl(w, f"-si -X PUT {U} {e and '-H ' + chr(39) + 'If-Match: ' + e + chr(39) + ' '}--json '{js(c)}'"); et = lambda r: re.search(r'ETag: (\S+)', r['out'])[1]
    ana, ben = {**o, 'title': 'Sky colours'}, {**o, 'pinned': True}
    new(); without = [get(), put(ana), put(ben), get()]
    new(); r = get(); e = et(r); a = put(ana, e); b = put(ben, e); r2 = get(); c = put({**ana, 'pinned': True}, et(r2)); last = get()
    new(); T = threading.Thread(target=lambda: (time.sleep(.9), put(ana, e))); T.start(); script = py(w, 'change'); T.join()
    return dict(without=without, etag=e, with_=[r, a, b, r2, c, last], script=script, demanded=curl(w, "-si -X PUT http://chat.test/v1/chats/1 --json '" + js({'title': 'Sky colours'}) + "'"))
def one_connection(w):
    A, B = 'GET /v1/chats/1 HTTP/1.1\r\nHost: chat.test\r\n\r\n', 'GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n'; Z = B.replace('\r\n\r\n', '\r\nConnection: close\r\n\r\n')
    ask = HEAD + BODY
    return dict(typed=[A, Z], three=nc(w, [(A, 0), (Z, 1)]), queue=nc(w, [(ask + Z, 0)]))
def looking(w):
    return dict(curl=w.run('laptop', ['script', '-qc', "curl -v http://chat.test/v1/messages --json '" + BODY + "'", '/dev/null']).out.replace('\r', ''), python=py(w, 'ask'))
def idle(w):
    """how long an httpx client keeps an unused connection (its default: 5 s), and how the header names cross the line"""
    code = 'import httpx, time\nc = httpx.Client()\nfor pause in (0, 4, 6):\n    time.sleep(pause); t = time.time(); r = c.get("http://chat.test/health", params={"sum": "1+1"}); print(pause, r.extensions["network_stream"].get_extra_info("client_addr")[1], round((time.time() - t) * 1000), r.request.url.query.decode())'
    cap = w.capture('laptop', filt='tcp port 80'); o = w.run('laptop', [PY, '-c', code]); assert not o.code, o.err; return dict(out=o.out, sent=[r['text'] for r in keep(cap.stop()) if r['frm'] == 'laptop' and r['data']])
def slowly(w):
    """the front proxy's patience when something still comes every 20 s: headers (a total of 60 s) and body (60 s of silence)"""
    code = '''import socket, sys, time, threading
def run(name, start, more, res):
    s = socket.create_connection(("chat.test", 80)); s.sendall(start); s.settimeout(1); t = time.time(); n = 0
    while time.time() - t < 130:
        if time.time() - t >= 20 * (n + 1) and n < 5:
            n += 1
            try: s.sendall(more % n if b"%" in more else more)
            except OSError: break
        try: d = s.recv(4096)
        except TimeoutError: continue
        if not d: res[name + " closed by the server"] = True; break
        res[name] = d[:30].decode()
    res[name + " watched until"] = round(time.time() - t, 1)
res = {}
T = [threading.Thread(target=run, args=a + (res,)) for a in (("headers", b"GET /health HTTP/1.1\\r\\nHost: chat.test\\r\\n", b"X-%d: a\\r\\n"), ("body", b"POST /v1/messages HTTP/1.1\\r\\nHost: chat.test\\r\\nContent-Length: 38\\r\\n\\r\\n", b"{"))]
[t.start() for t in T]; [t.join() for t in T]; print(res)'''
    o = w.run('laptop', [PY, '-c', code], timeout=170); assert not o.code, o.err; return dict(out=o.out)
def twenty(w):
    """twenty small requests, one after the other: httpx.get each time, or one client; look-ups, connections and time as counted on the line. The name is already known at the resolver (first look-up done before)."""
    w.run('laptop', 'getent hosts chat.test'); out = {}
    for name, how in (('httpx.get each time', 'httpx.get'), ('one client', 'httpx.Client().get')):
        code = f"import httpx, time\nask = {how}; t = []\nfor _ in range(20):\n    a = time.time(); ask('http://chat.test/health'); t.append(round((time.time() - a) * 1000))\nprint(sum(t), *t)"
        cap = w.capture('laptop', filt='udp port 53 or tcp port 80'); o = w.run('laptop', [PY, '-c', code], timeout=60); assert not o.code, o.err; r = keep(cap.stop())
        out[name] = dict(ms=[int(x) for x in o.out.split()], connections=len({x['sport'] for x in r if x['frm'] == 'laptop' and 'SYN' in str(x['what'])}), dns=[(round(x['t'], 1), x['frm'], x['to'], x['what']) for x in r if x['sport'] == 53 or 'chat.test' in str(x['what'])][:4], questions=sum('chat.test' in str(x['what']) and x['frm'] == 'laptop' for x in r), rows=[(round(x['t'], 1), x['frm'], x['to'], x['what']) for x in r][:14])
    return out
RUNS = [puzzle, by_hand, ends, pieces, methods, paths, headers, families, keeping, two_people, one_connection, looking, patience, idle, slowly, twenty]
if __name__ == '__main__':
    with World8() as w:
        for f in RUNS:
            if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]: continue
            w.reset(); r = f(w); json.dump(r, open(f'/out/{f.__name__}.json', 'w'), indent=1); print('==', f.__name__); print(json.dumps(r, indent=1).replace('\\r\\n', '\n').replace('\\n', '\n')[:int(os.environ.get('LONG', 100000))])
