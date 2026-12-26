"""Every run of lesson 14. sh lesson14/run.sh [names]: live, quiet, origin, jobs, cases, order, post, inside, sound, box. Writes out/<name>.json."""
import base64
from world14 import *
OUT = {}; src = lambda f: open(f'{H}/{f}').read(); keep = lambda name, o: (json.dump(o, open(f'/out/{name}.json', 'w'), indent=1, ensure_ascii=False), print(json.dumps(o, indent=1, ensure_ascii=False)[:6000]))
def frames(rows, frm):
    """the WebSocket frames of one side: [ms when its first byte passed the laptop, bytes in front, content bytes, kind, content]"""
    P, d = [], b''
    for r in rows:
        if r['frm'] == frm and r.get('data') and not r.get('again'): P.append((len(d), r['t'])); d += r['payload']
    i, out = d.index(b'\r\n\r\n') + 4, []
    while i + 2 <= len(d):
        a = i; n, m = d[i + 1] & 127, d[i + 1] >> 7; i += 2
        if n == 126: n = int.from_bytes(d[i:i + 2], 'big'); i += 2
        key = d[i:i + 4] if m else b''; i += len(key); p = d[i:i + n]; raw = p; i += n; p = bytes(c ^ key[k % 4] for k, c in enumerate(p)) if m else p
        out.append(dict(ms=max((t for o, t in P if o <= a), default=0), front=d[a:a + 2 + len(key) + (2 if n > 125 else 0)].hex(' '), n=n, kind={1: 'text', 8: 'close', 9: 'ping', 10: 'pong'}[d[a] & 15], text=p.decode() if d[a] & 15 == 1 else p.hex(' '), crossed=raw[:8].hex(' ')))
    return out
def live(w):
    R = []
    for k in range(5):
        w.fresh(); cap = w.capture('laptop', filt='tcp port 80'); o = w.run('laptop', [PY, H + '/stop.py']); rows = cap.stop()
        head = [r['payload'].decode().split('\r\n\r\n')[0] for r in rows if r['proto'] == 'HTTP'][:2]; key = re.search('Key: (.*)', head[0])[1].strip(); up, down = frames(rows, 'laptop'), frames(rows, 'front'); t0 = up[0]['ms']
        for f in up + down: f['ms'] = round(f['ms'] - t0, 1)
        R.append(dict(print=o.out + o.err, request=head[0], answer=head[1], bytes=[len(h) + 4 for h in head], worked_out=w.run('laptop', [PY, H + '/accept.py', key]).out.strip(), up=up, down=down, syn=round(rows[0]['t'] - t0, 1), http=[round(r['t'] - t0, 1) for r in rows if r['proto'] == 'HTTP']))
    keep('live', dict(runs=R, again=w.run('laptop', [PY, H + '/again.py']).out))
def quiet(w):
    A = {}
    for p in ('nobody', 'service'):                              # who sends signs of life; the service's library does it unless told not to
        w.program('app', 'live.py', 8001, src('live.py').replace(', None])', ', None], ping_interval=None)') if p == 'nobody' else None); assert p != 'nobody' or 'ping_interval=None' in open(f'{RUN}/live/live.py').read(); cap = w.capture('laptop', filt='tcp port 80'); o = w.run('laptop', [PY, H + '/quiet.py', '0'], timeout=120); rows = cap.stop(); f = lambda x: [[round(q['ms'] / 1000, 1), q['kind'], q['front'], q['n']] for q in frames(rows, x)]
        A[p] = dict(print=(o.out + o.err).strip(), up=f('laptop'), down=f('front'), t101=round([r['t'] for r in rows if r['proto'] == 'HTTP'][1] / 1000, 1))
    keep('quiet', A)
def origin(w):
    K = base64.b64encode(b'sixteen bytes ok').decode(); C = lambda o: f"curl -si -m 1 http://chat.test/v1/live -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: {K}'" + (f" -H 'Origin: {o}'" if o else '') + " -H 'Cookie: login=demo-not-real'"
    A = {'command': C('https://other.test')}; line = lambda o: w.run('laptop', C(o)).out.split('\r\n')[0]
    A['with the list'] = {str(o): line(o) for o in ('https://chat.test', 'https://other.test', None)}
    w.program('app', 'live.py', 8001, src('live.py').replace(', origins=["https://chat.test", None]', '')); A['without the list'] = {str(o): line(o) for o in ('https://chat.test', 'https://other.test', None)}; w.program('app', 'live.py', 8001)
    w.front(False); A['proxy without the two lines'] = dict(python=w.run('laptop', [PY, H + '/stop.py']).err.strip().splitlines()[-1], curl=line(None)); w.front(); keep('origin', A)
ASK = """curl -si http://chat.test/v1/jobs --json '{"question": "What colour is the sky?", "webhook": "%s"}'"""
def logs(w, name, until):
    t = time.time()
    while time.time() - t < 75 and until not in w.log('service'): time.sleep(.2)
    time.sleep(until == 'given up' and 4 or 12); R = lambda n: [[float(l[:7]), l[10:].strip()] for l in w.log(n).splitlines() if re.match(r'\s*\d+\.\d s ', l)]; a, b = R('service'), R(name); z = a[0][0]; return dict(service=[[round((t - z) % 3600, 1), s] for t, s in a], receiver=[[round((t - z) % 3600, 1), s] for t, s in b])
def jobs(w):
    A = {}; go = lambda: w.run('laptop', ASK % 'https://customer.test/hook').out
    w.program('customer', 'hook_naive.py', 8000, name='hook'); A['answer'] = go(); A['naive'] = logs(w, 'hook', 'given up'); A['state'] = w.run('laptop', 'curl -s http://chat.test/v1/jobs/job_1').out
    for name, t in (('careful', src('hook.py')), ('careful, first answer late', src('hook.py').replace('        self.send_response', '        if wrong is None and new: time.sleep(6)          # only for this run\n        self.send_response'))):
        w.program('app', 'service.py', 8000); w.program('customer', 'hook.py', 8000, t, name='hook'); os.path.exists(f'{RUN}/hook/news.db') and os.remove(f'{RUN}/hook/news.db'); w.program('customer', 'hook.py', 8000, t, name='hook'); go(); A[name] = logs(w, 'hook', ': 200')
    w.jobs_state(started=True)                                       # two kinds of news, and a mail that fails once
    for name, t in (('kinds', src('hook.py')), ('mail fails once', src('hook.py').replace('def mail(news):\n', 'def mail(news, tries=[]):\n    tries.append(1)\n    if len(tries) == 1: raise OSError("the mail server does not answer")\n'))):
        assert name == 'kinds' or 'does not answer' in t
        w.program('app', 'service.py', 8000); w.program('customer', 'hook.py', 8000, t, name='hook'); os.path.exists(f'{RUN}/hook/news.db') and os.remove(f'{RUN}/hook/news.db'); w.program('customer', 'hook.py', 8000, t, name='hook'); go(); A[name] = logs(w, 'hook', 'evt_1: 200'); A[name]['errors'] = [l for l in w.log('hook').splitlines() if 'not done yet' in l or 'Traceback' in l]
    w.jobs_state(); keep('jobs', A)
def cases(w):
    w.program('customer', 'hook.py', 8000); o = w.run('app', [PY, H + '/cases.py']); print(o.err); L = json.loads(o.out); N = [l.split(': ', 1)[1] for l in w.log('hook').splitlines() if ': ' in l and 'mail' not in l]
    b = b'{"type":"job.finished","job":"job_9","answer":"The sky is green."}'
    prog = f'''import json
from check import signature
raw = {b!r}
again = json.dumps(json.loads(raw)).encode()
for body in (raw, again):
    print(len(body), signature("evt_9", "1798300000", body))'''
    r = w.run('customer', [PY, '-c', 'import sys; sys.path.insert(0, "/mine")\n' + prog]); keep('cases', dict(cases=[[a, s, n] for (a, s), n in zip(L, N)], program=prog, rewritten=r.out + r.err))
def order(w):
    w.jobs_state(seconds=3, started=True); w.run('laptop', ASK % 'https://customer.test/hook'); time.sleep(1.5); w.program('customer', 'hook_state.py', 8000); keep('order', logs(w, 'hook_state', 'evt_1a: 200')); w.jobs_state()
def post(w):
    """one webhook as the customer's program sees it, and one for a laptop at home"""
    w.program('customer', 'show_post.py', 8000); a = w.run('laptop', ASK % 'https://customer.test/hook').out; time.sleep(1.6); A = dict(answer=a, post=w.log('show_post'))
    w.program('customer', 'show_post.py', 8000, src('show_post.py').replace('STATUS = 200', 'STATUS = 500')); w.run('laptop', ASK % 'https://customer.test/hook'); time.sleep(8); A['two tries'] = w.log('show_post'); w.stop('service'); w.start_app()
    w.jobs_state(waits=[]); w.run('laptop', ASK % 'http://198.51.100.7:8000/hook'); time.sleep(6.6); A['home'] = w.log('service'); keep('post', A)
def inside(w):
    A = {}; a = 'http://10.0.0.12:9000/generate'; A['from the laptop'] = str(w.run('laptop', f'curl -sS -m 3 {a}')); A['answer'] = w.run('laptop', ASK % a).out; time.sleep(2.5); A['log of the model'] = w.log('model'); A['log of the service'] = w.log('service')
    w.jobs_state(safe=True); A['checked'] = w.run('laptop', ASK % a).out
    w.program('customer', 'redirect.py', 8000); n = len(w.log('model')); A['redirect, answer'] = w.run('laptop', ASK % 'https://customer.test/hook').out; time.sleep(3); A['redirect, log of the model'] = w.log('model')[n:]; w.jobs_state(); keep('inside', A)
def box(w):
    """1,000 random messages for the live box's rule (check_rule.mjs): number, time, body, secret, mark"""
    import random; from service import signed; r = random.Random(14); R = []
    for k in range(1000):
        s = lambda n: ''.join(r.choice('abcXYZ019 {}:",.\n\u00e4\u20ac\U0001f600') for _ in range(r.randrange(n))); n, b, k, t = 'evt_' + str(r.randrange(10 ** 6)), s(300), 'whsec_' + base64.b64encode(r.randbytes(24 + r.randrange(41))).decode(), r.randrange(10 ** 10); R.append([n, t, b, k, signed(n, b.encode(), k, t or 1)['webhook-signature']]); R[-1][1] = t or 1
    json.dump(R, open('/out/box.json', 'w')); print(len(R))
def sound(w):
    A = {}
    for kind in ('udp', 'tcp'):
        A[kind] = []
        for k in range(5):
            w.run('laptop', 'ip tcp_metrics flush all'); w.mend(); w.drop_nth(26, 'up', port=5004, proto=kind, at_least=150); p = w.spawn('front', [PY, H + '/sound.py', 'listen', kind, '75']); time.sleep(.4); w.run('laptop', [PY, H + '/sound.py', 'speak', kind, '75']); A[kind].append(json.loads(p.communicate(timeout=10)[0])); assert w.dropped() == 1
    w.mend(); keep('sound', A)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('live', 'origin', 'quiet', 'jobs', 'cases', 'order', 'post', 'inside', 'sound', 'box'):
        print('=====', n, flush=True)
        with World14() as w: globals()[n](w)
