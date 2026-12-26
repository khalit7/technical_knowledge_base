"""All runs of lesson 13: python measure.py [names]. Each writes out/<name>.json; nothing on the page is typed by hand."""
import json, sys, threading
from world13 import *
from story import *
OUT = '/out'; M = '/mine/'
WHEN = ' | python when.py'
def save(name, d): json.dump(d, open(f'{OUT}/{name}.json', 'w'), indent=1, ensure_ascii=False); print('--', name, flush=True)
def show(w, cmd, c='laptop', timeout=130):
    o = w.run(c, cmd.replace('python ', f'{PY} {M}') if 'python ' in cmd else cmd, timeout); d = dict(cmd=cmd, out=str(o), code=o.code, ms=round(o.ms)); print(f'{c}$ {cmd}\n{d["out"][:700]}\n[{o.code}]', flush=True); return d
def request(path='/v1/messages', body=QUESTION, more=''): return (f'POST {path} HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n{body}' if body else f'GET {path} HTTP/1.1\r\nHost: chat.test\r\n{more}\r\n')
def parts(w, req=None, leave=999, host='chat.test', port=80, c='laptop'): return [json.loads(l) for l in w.run(c, [PY, M + 'read_parts.py', req or request(), str(leave), host, str(port)], 130).out.split('\n') if l]
def words(o): return [int(l.split()[0]) for l in o['out'].split('\n') if re.match(r' *\d+ ms .*"text"', l)]


def puzzle():
    d = {}
    with World13() as w:
        for name, new in (('before', False), ('after', True)):
            w.through(new); L = []
            for _ in range(5): w.fresh(); L.append(show(w, ASK + WHEN))
            d[name] = L; w.fresh(); d[name + ' head'] = show(w, ASK.replace('-sN', '-sNi'))
    save('puzzle', d)

def bytes_():
    with World13() as w:
        d = dict(plain=show(w, ASK), runs=[])
        for _ in range(5): w.fresh(); d['runs'].append(parts(w))
    save('bytes', d)

def split():
    d = {}
    with World13() as w:
        w.model(pieces=PIECES, gap_ms=10)
        for name, new in (('front', False), ('new', True)):
            w.through(new); d[name] = {}
            for prog in ('ask_wrong.py', 'ask_right.py'):
                L = []
                for _ in range(5): w.fresh(); L.append(show(w, 'python ' + prog))
                d[name][prog] = L
            w.fresh(); d[name]['parts'] = [parts(w) for _ in range(3)]
        w.model(); w.through(False); w.fresh(); d['short question'] = show(w, 'python ask_wrong.py'); w.through(True); w.fresh(); d['short question, new'] = show(w, 'python ask_wrong.py')
    d['story'] = STORY; save('split', d)

def ends():
    S = ASK.replace('-sN', '-sSN') + " -w 'status %{http_code}\\n'"; d = {}
    with World13() as w:
        def dying(cmd):
            w.model(gap_ms=400); w.fresh(); threading.Timer(1.0, lambda: w.stop('app')).start(); o = show(w, cmd); w.start_app(); return o
        w.model(stop_after=2); d['model'] = [show(w, S) for _ in range(3)]; d['model sure'] = show(w, 'python ask_sure.py')
        d['app'] = [dying(S) for _ in range(3)]; d['app sure'] = dying('python ask_sure.py')
        w.through(True); d['app, new'] = [dying(S) for _ in range(3)]; d['app, new, sure'] = dying('python ask_sure.py')
        w.model(); w.fresh(); d['well sure'] = show(w, 'python ask_sure.py')
    save('ends', d)

def hold():
    d = {}; F = 'http://chat.test'
    with World13() as w:
        w.through(True); L = d['places'] = {}
        for name, c, url in (('app', 'front', 'http://10.0.0.11:8000'), ('front', 'laptop', 'http://203.0.113.10'), ('new', 'laptop', 'http://203.0.113.15')):
            L[name] = [(w.fresh(), show(w, ASK.replace(F, url) + WHEN, c))[1] for _ in range(5)]
        d['cure off'] = [(w.start_new('proxy_buffering off;'), w.fresh(), show(w, ASK + WHEN))[2] for _ in range(5)]; w.start_new()
        w.app_note(unbuffered=True); w.fresh(); d['header from the app'] = show(w, ASK + WHEN); w.fresh(); d['header from the app, seen'] = show(w, ASK.replace('-sN', '-sNi').replace(F, 'http://203.0.113.10')); d['header from the app, seen by front'] = show(w, ASK.replace('-sN', '-sNi').replace(F, 'http://10.0.0.11:8000'), 'front')
        f = f'{RUN}/state/nginx.conf'; t = open(f).read(); open(f, 'w').write(t.replace('proxy_buffering off;', 'proxy_buffering off;\n      proxy_pass_header X-Accel-Buffering;')); w.run('front', f'nginx -c {f} -s reload'); time.sleep(.5)
        w.fresh(); d['header passed on'] = [(w.fresh(), show(w, ASK + WHEN))[1] for _ in range(5)]
        w.app_note(); w.start_front(); w.through(False)
        # the reader's own program
        for name in ('ask_right.py', 'ask_no_flush.py', 'ask_whole.py'):
            d[name] = [(w.fresh(), [json.loads(l) for l in w.run('laptop', ['env', '-u', 'PYTHONUNBUFFERED', PY, M + 'on_screen.py', PY, M + name]).out.split('\n') if l])[1] for _ in range(5)]; print(name, d[name][0], flush=True)
        # compression
        w.start_front(); d['zip'] = show(w, 'python squeeze.py')
        for more in ('gzip on;\ngzip_proxied any;\ngzip_min_length 0;\ngzip_types text/event-stream;\nproxy_buffering off;',):
            w.start_new(more); w.through(True); w.fresh(); d['nginx gzip'] = show(w, ASK.replace('-sN', '-sN --compressed') + WHEN)
    save('hold', d)

def quiet():
    d = {}
    for name, ping in (('silent', 0), ('signs', 15)):
        with World13() as w:
            w.model(first_ms=90000); w.app_note(ping=ping); w.fresh(); L = parts(w); d[name] = L; print(name, [x[:2] for x in L], flush=True)
            if not ping: w.fresh(); d['curl'] = show(w, ASK.replace('-sN', '-sSN') + " -w 'status %{http_code} after %{time_total} s\\n'"); d['nginx'] = open(f'{RUN}/log/nginx_error.log').read()[-600:]; print(d['nginx'])
    save('quiet', d)

def silent_new():
    """the 90 s of silence once more, through the colleague's proxy: what does curl report? Three runs; and does the model write to its end after the cut?"""
    d = dict(runs=[])
    with World13() as w:
        w.model(first_ms=90000); w.through(True)
        for _ in range(3): w.fresh(); d['runs'].append(show(w, ASK.replace('-sN', '-sSN') + " -w 'status %{http_code} after %{time_total} s\\n'"))
        d['front says'] = open(f'{RUN}/log/nginx_error.log').read(); d['new says'] = open(f'{RUN}/new/error.log').read(); print(d['front says'], '| new:', d['new says'])
        time.sleep(32); d['kept'] = show(w, 'curl -sN http://203.0.113.10/v1/messages/msg_3/events'); d['model'] = w.log('model')
    save('silent_new', d)

def clumps():
    """the long answer at the usual speed, through the colleague's proxy: when does what arrive?"""
    with World13() as w:
        w.model(pieces=PIECES); w.through(True); d = dict(runs=[(w.fresh(), show(w, ASK + WHEN))[1] for _ in range(3)])
        w.through(False); d['front'] = (w.fresh(), show(w, ASK + WHEN))[1]; w.through(True); w.fresh(); d['parts'] = [[r[0], r[1], r[2].count('event: piece'), r[2][:15]] for r in parts(w)]
    for o in d['runs']: L = words(o); print({t: L.count(t) for t in sorted(set(L))})
    print(d['parts']); save('clumps', d)

def signs():
    """signs.py on the laptop itself, asked by curl; and whether nginx compresses events when only gzip is switched on"""
    with World13() as w:
        p = w.spawn('laptop', [PY, M + 'signs.py'], log=f'{RUN}/log/signs.log'); w.wait('laptop', 8000, None, p, 'signs'); d = dict(run=show(w, 'curl -sN http://127.0.0.1:8000/ | python seconds.py')); p.terminate(); p.wait()
        d['gzip'] = {}
        for name, more in (('gzip on only', 'gzip on;\ngzip_proxied any;\ngzip_min_length 0;'), ('with the type', 'gzip on;\ngzip_proxied any;\ngzip_min_length 0;\ngzip_types text/event-stream;')): w.start_new(more); w.through(True); w.fresh(); d['gzip'][name] = 'Content-Encoding: gzip' in show(w, ASK.replace('-sN', "-s -o /dev/null -D - -H 'Accept-Encoding: gzip'"))['out']
    print(d['gzip']); save('signs', d)

def resume():
    d = {}
    with World13() as w:
        w.through(False); cut = parts(w, leave=2); mid = re.search(r'msg_\d+', cut[1][2])[0]; d['cut'] = cut
        d['go on'] = show(w, f"curl -sN http://chat.test/v1/messages/{mid}/events -H 'Last-Event-ID: {mid}/2'"); d['asked the model'] = w.log('model').count('POST /generate')
        d['whole again'] = show(w, f'curl -sN http://chat.test/v1/messages/{mid}/events'); d['model after both'] = w.log('model').count('POST /generate')
        d['new question'] = show(w, ASK); d['model after a new question'] = w.log('model').count('POST /generate')
        d['unknown'] = show(w, "curl -sN http://chat.test/v1/messages/msg_99/events -H 'Last-Event-ID: msg_99/2'"); d['app'] = w.log('app')
    save('resume', d)

def stop():
    d = {}
    def one(name, first, leave_ms, **o):
        L = []
        for _ in range(5):
            with World13() as w:
                w.model(first_ms=first, pieces=[f' word{i}' for i in range(1, 41)]); w.app_note(**o); w.fresh()
                t = w.run('laptop', [PY, M + 'leave.py', request(), str(leave_ms)]).out.split(); asked, left, got = float(t[0]), float(t[1]), int(t[2]); time.sleep((first + 2000 - leave_ms) / 1000 + .8)
                gone = re.search(r'(\d+) the reader is gone, (\d+) pieces', w.log('app')); L.append(dict(asked=asked, left=round(left - asked), read=got, noticed=round(float(gone[1]) - asked), pieces_then=int(gone[2]), model=[l for l in w.log('model').split('\n') if 'hung up' in l]))
        d[name] = L; print(name, L, flush=True)
    one('writing, works on', 200, 800); one('writing, stops', 200, 800, stop=True); one('thinking, stops at the next write', 3000, 500, stop=True); one('thinking, looks', 3000, 500, stop=True, watch=True)
    save('stop', d)

def newer():
    """the same, when the buffering proxy speaks HTTP/1.1 to the server behind it (nginx's default since 1.29.7)"""
    d = {}; S = ASK.replace('-sN', '-sSN') + " -w 'status %{http_code}\\n'"; T = ASK.replace('http://', 'https://')
    with World13() as w:
        w.start_new('proxy_http_version 1.1;'); w.through(True); d['words'] = [(w.fresh(), show(w, ASK + WHEN))[1] for _ in range(5)]
        w.start_new('proxy_http_version 1.1;\ntcp_nodelay on;\nkeepalive_timeout 75;'); w.fresh(); d['nodelay'] = show(w, ASK + WHEN)
        w.start_new('proxy_http_version 1.1;'); w.model(gap_ms=400); w.fresh(); threading.Timer(1.0, lambda: w.stop('app')).start(); d['app dies'] = show(w, S); w.start_app(); w.model()
        w.through(False); w.start_front(buffering=True)
        d['front, plain'] = [(w.fresh(), show(w, ASK + WHEN))[1] for _ in range(5)]; d['front, TLS and HTTP/1.1'] = [(w.fresh(), show(w, T.replace('-sN', '-sN --http1.1') + WHEN))[1] for _ in range(5)]; d['front, HTTP/2'] = [(w.fresh(), show(w, T + WHEN))[1] for _ in range(5)]
    for k, v in d.items(): print(k, [words(o) for o in v] if isinstance(v, list) else words(v))
    save('newer', d)

def closing():
    """case C, looked at from the front proxy: who closes which connection, and what is sent before. Three runs."""
    d = dict(runs=[])
    with World13() as w:
        w.through(True); w.model(gap_ms=400)
        for _ in range(3):
            w.fresh(); caps = {k: w.capture('front', dev, 'tcp port ' + p) for k, dev, p in (('inside', 'inside', '8000'), ('outside', 'service', '80'))}; caps['ana'] = w.capture('laptop', None, 'tcp port 80')
            threading.Timer(1.0, lambda: w.stop('app')).start(); o = show(w, ASK); R = {k: c.stop() for k, c in caps.items()}; w.start_app()
            d['runs'].append(dict(out=o['out'], **{k: [dict(t=r['t'], frm=r['frm'], to=r['to'], flags=r['flags'], text=r['payload'].decode(errors='replace')) for r in L if r['data'] or set(r['flags']) & {'SYN', 'FIN', 'RST'}] for k, L in R.items()}))
        d['front says'] = [l.split(': ', 1)[1].split(', client')[0] for l in open(f'{RUN}/log/nginx_error.log').read().split('\n') if 'upstream' in l]; print(d['front says']); d['new says'] = open(f'{RUN}/new/error.log').read(); print('new:', d['new says'])
        for k in ('inside', 'outside', 'ana'): print('==', k); [print(r['t'], r['frm'], '->', r['to'], '+'.join(r['flags']), repr(r['text'][:230])) for r in d['runs'][0][k]]
    save('closing', d)

def legal():
    """the readers of the page against other legal forms of the same events: a server on the laptop itself plays the bytes, one read per part, and cut after every byte"""
    d = {}; W = ['The', ' sky', ' is', ' blue', '.']; ev = lambda w: f'id: 1\nevent: piece\ndata: {json.dumps(dict(text=w))}\n\n'; usual = ''.join(map(ev, W)); done = 'event: done\ndata: {"pieces": 5}\n\n'
    F = {'as our service sends it': usual + done, 'a comment :ok': ':ok\n\n' + usual + done, 'a colon alone': ':\n\n' + usual.replace('id: 1\n', 'id: 1\n:\n') + done, 'no space after the colon': (usual + done).replace('data: ', 'data:').replace('event: ', 'event:'),
         'CR LF': (usual + done).replace('\n', '\r\n'), 'data on two lines': (usual + done).replace('data: {', 'data: {\ndata: '), 'a name without a colon': 'retry\n\n' + usual + done, 'an unknown kind': 'event: ping\ndata: {}\n\n' + usual + done,
         'an unknown kind, data empty': 'event: ping\ndata:\n\n' + usual + done, 'an unknown kind, data not JSON': 'event: ping\ndata: hello\n\n' + usual + done}
    with World13() as w:
        w.dns('chat.test', '127.0.0.1'); w.fresh()
        for name, text in F.items():
            for how, size in (('one read', len(text)), ('byte by byte', 1)):
                p = w.spawn('laptop', [PY, M + 'play.py', str(size)], stdin=subprocess.PIPE); p.stdin.write(json.dumps(text)); p.stdin.close(); w.wait('laptop', 80, None, p, '')
                for prog in ('ask_right.py', 'ask_sure.py'): d[f'{name}, {how}, {prog}'] = show(w, 'python ' + prog)
                p.terminate(); p.wait()
    want = {'ask_right.py': 'The sky is blue.', 'ask_sure.py': 'The sky is blue.\nfinished: True'}; bad = [k for k, o in d.items() if o['out'].strip() != want[k.split(', ')[-1]] or o['code']]; print('legal forms', len(F), 'runs', len(d), 'wrong', bad)
    d = dict(forms=list(F), runs=len(d), wrong=bad); save('legal', d)

def patience():
    d = {}
    with World13() as w:
        w.model(first_ms=8000); w.through(True); w.app_note(ping=2)          # comments, but the colleague's proxy collects them too
        d['signs, new'] = [(w.fresh(), show(w, 'python ask_sure.py'))[1] for _ in range(3)]
        w.start_new('proxy_buffering off;'); d['signs, new, cured'] = [(w.fresh(), show(w, 'python ask_sure.py'))[1] for _ in range(3)]
        w.start_new(); w.through(False)
        for name, ping in (('silent', 0), ('signs', 2)): w.app_note(ping=ping); w.fresh(); d[name] = show(w, 'python ask_sure.py')
        d['letter'] = show(w, 'python cut_letter.py')
    save('patience', d)

ALL = dict(signs=signs, silent_new=silent_new, clumps=clumps, closing=closing, legal=legal, newer=newer, patience=patience, puzzle=puzzle, bytes=bytes_, split=split, ends=ends, hold=hold, quiet=quiet, resume=resume, stop=stop)
for n in sys.argv[1:] or ALL: ALL[n]()
