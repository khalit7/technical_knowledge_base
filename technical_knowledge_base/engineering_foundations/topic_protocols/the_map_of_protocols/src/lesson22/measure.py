"""Lesson 22: five broken trips, six checks on each, and the healthy trip. Every output on the page comes from here (out/<name>.json).
usage inside the world: python measure.py [healthy name connection key request permission times]"""
import json, os, re, sys, time
sys.path.insert(0, '/world')
from netw import *
import jwt
H = os.path.dirname(os.path.realpath(__file__)); import app
SKY, WHY = 'What colour is the sky?', 'Why is the sky blue?'
# the 90 words of lesson 10, one each second
TEXT = "Sunlight looks white, but it is a mixture of all colours. On its way it passes through the air and meets very small particles, the molecules. They send the light on in all directions, and do this much more with blue light than with red. So the blue part of the sunlight reaches your eye from every side of the sky, and the red part comes straight from the sun. In the evening the way through the air is longer, and little blue is left, so the sun looks red."
WORDS = [(' ' if i else '') + x for i, x in enumerate(TEXT.split())]


class World22(World):
    def start_app(s): s.procs['app'] = p = s.spawn('app', [PY, H + '/service.py'], log=f'{RUN}/log/app.log'); s.wait('app', 8000, None, p, 'app')


def token(age=0, life=600):
    """a signed access token for Ana, as /v1/token of the service makes it, issued `age` seconds ago"""
    t = int(time.time()) - age; return jwt.encode({'iss': 'chat.test', 'aud': 'chat.test', 'sub': 'ana', 'iat': t, 'exp': t + life}, app.TOKEN_SECRET, 'HS256')


def save(name, d): json.dump(d, open(f'/out/{name}.json', 'w'), indent=1, ensure_ascii=False); print('kept', name, flush=True)


def one(w, c, command, timeout=120):
    o = w.run(c, command, timeout); print(f'{c}$ {command[:150]}\n{short_tokens(str(o))[:1500]}\n[exit code {o.code}, {o.ms / 1000:.2f} s]\n', flush=True)
    return dict(where=c, cmd=command, out=short_tokens(o.out), err=short_tokens(o.err), code=o.code, s=round(o.ms / 1000, 3))


def program(w, question, which='ask'): return one(w, 'laptop', f'cd /tmp && {PY} {H}/{which}.py "{question}"')


def checks(w, question, skip=()):
    q = json.dumps({'question': question}, separators=(',', ':')); d = {}
    d['whole'] = one(w, 'laptop', f"curl -sS -v --connect-timeout 5 -m 90 -w 'took %{{time_total}} s\\n' https://chat.test/v1/messages -H \"Authorization: Bearer $(cat /tmp/token.txt)\" --json '{q}'")
    d['name'] = one(w, 'laptop', 'dig +short chat.test'); d['source'] = one(w, 'laptop', 'dig +short @192.0.2.30 chat.test')
    d['ttl'] = one(w, 'laptop', 'dig +noall +answer chat.test')
    d['connection'] = one(w, 'laptop', 'nc -vz -w 3 chat.test 443'); d['ping'] = one(w, 'laptop', 'ping -c 1 -W 2 chat.test')
    d['key'] = one(w, 'laptop', 'timeout 5 openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1')
    d['request'] = one(w, 'laptop', 'curl -sS --connect-timeout 5 -m 10 https://chat.test/health')
    d['permission'] = one(w, 'laptop', 'curl -sS -i --connect-timeout 5 -m 10 https://chat.test/v1/me -H "Authorization: Bearer $(cat /tmp/token.txt)"')
    d['loud'] = program(w, question, 'ask_loud'); return d


def begin(w, age=0):
    if os.path.exists(f'{RUN}/state/dns.json'): os.remove(f'{RUN}/state/dns.json'); w.resolver('flush_zone .')          # another run of this container may have moved the service
    open('/tmp/token.txt', 'w').write(token(age)); w.run('laptop', 'dig chat.test; dig chat.test AAAA')


def healthy():
    with World22('front', 'app') as w: begin(w); d = dict(program=program(w, SKY), **checks(w, SKY)); save('healthy', d)


def name():
    """the service has moved; the resolver still hands out the old address until its 60 s are over; no program listens at the old place any more"""
    with World22('front', 'app') as w:
        begin(w); t = time.monotonic(); time.sleep(5)
        w.dns('chat.test', '203.0.113.77', 60); w.refuse('203.0.113.10'); time.sleep(5)
        d = dict(program=program(w, SKY), **checks(w, SKY)); d['checked by s'] = round(time.monotonic() - t, 1)
        d['new place'] = one(w, 'laptop', 'curl -sS -m 10 --resolve chat.test:443:203.0.113.77 https://chat.test/health')
        time.sleep(max(0, 62 - (time.monotonic() - t))); d['after'] = program(w, SKY); d['after name'] = one(w, 'laptop', 'dig +short chat.test'); save('name', d)


def connection():
    """a firewall on the way throws away what goes to port 443"""
    with World22('front', 'app') as w:
        begin(w); w.silent(); d = dict(program=program(w, SKY), **checks(w, SKY)); d['listens'] = one(w, 'front', "ss -ltn 'sport = :443'"); w.mend(); d['after'] = program(w, SKY); save('connection', d)


def key():
    """the service has a new certificate and forgets to send the one in the middle"""
    with World22('front', 'app') as w:
        begin(w); w.start_front(cert='incomplete'); d = dict(program=program(w, SKY), **checks(w, SKY)); L = '/etc/ssl/certs/ca-certificates.crt'
        d['on the list'] = one(w, 'laptop', f'openssl storeutl -noout -text -certs {L} | grep "Subject:.*World"')
        import glob, shutil; shutil.copy(next(f for f in glob.glob(f'{RUN}/**/issuing.pem', recursive=True)), '/tmp/middle.pem')
        d['leaf'] = one(w, 'laptop', 'cd /tmp && openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | openssl x509 -out leaf.pem')
        d['alone'] = one(w, 'laptop', f'cd /tmp && openssl verify -CAfile {L} leaf.pem'); d['with the middle'] = one(w, 'laptop', f'cd /tmp && openssl verify -CAfile {L} -untrusted middle.pem leaf.pem')
        w.start_front(cert='unknown'); d['unknown: alone'] = one(w, 'laptop', 'timeout 5 openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1')
        w.start_front(cert='wrong_name'); d['wrong name'] = one(w, 'laptop', 'timeout 5 openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1'); w.start_front(); d['after'] = program(w, SKY); save('key', d)


def request():
    """a long answer, sent at the end; the front proxy waits 60 s"""
    with World22('front', 'app') as w:
        begin(w); w.model(first_ms=1000, gap_ms=1000, pieces=WORDS); d = dict(program=program(w, WHY), **checks(w, WHY)); d['proxy log'] = w.run('front', f'tail -1 {RUN}/log/nginx_error.log').out.split(': *')[-1]
        q = json.dumps({'question': WHY, 'stream': True}, separators=(',', ':'))
        d['after'] = one(w, 'laptop', f"curl -sSN -m 120 -w 'took %{{time_total}} s\\n' https://chat.test/v1/messages -H \"Authorization: Bearer $(cat /tmp/token.txt)\" --json '{q}'"); d['streamed program'] = program(w, WHY, 'ask_stream'); save('request', d)


def permission():
    """Ana's access token was issued 11 minutes ago, for 10"""
    with World22('front', 'app') as w:
        begin(w, 660); d = dict(program=program(w, SKY), **checks(w, SKY)); d['token'] = one(w, 'laptop', f"cd /tmp && {PY} -c \"import base64; print(base64.urlsafe_b64decode(open('token.txt').read().split('.')[1] + '==').decode())\""); d['now'] = one(w, 'laptop', 'date +%s')
        open('/tmp/token.txt', 'w').write(token()); d['after'] = program(w, SKY); save('permission', d)


def times():
    """where the time of one request goes: a new connection, then an open one; and with a service that needs 2 s. Five runs each"""
    f = "-o /dev/null -w 'name %{time_namelookup}  connection %{time_connect}  key %{time_appconnect}  first byte %{time_starttransfer}\\n'"; u = 'https://chat.test/v1/me'; d = {}
    with World22('front', 'app') as w:
        begin(w); d['two'] = [one(w, 'laptop', f'curl -s {f} {u} -o /dev/null {u}') for _ in range(5)]
        w.app_state(slow_ms=2000); d['slow'] = [one(w, 'laptop', f"curl -s {f} https://chat.test/v1/messages -H \"Authorization: Bearer $(cat /tmp/token.txt)\" --json '{{\"question\":\"{SKY}\"}}'") for _ in range(5)]
        save('times', d)


def final():
    """the finished program with both cures on a good day and on all five; one more look on Monday; the depth at which openssl stops on Thursday"""
    d, L, S = {}, '/etc/ssl/certs/ca-certificates.crt', 'openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null'
    with World22('front', 'app', 'login') as w:
        w.start_login(); begin(w); d['healthy'] = program(w, SKY, 'ask_final')
        open('/tmp/token.txt', 'w').write(token(660)); d['permission'] = program(w, SKY, 'ask_final'); open('/tmp/token.txt', 'w').write(token())
        w.silent(); d['connection'] = program(w, SKY, 'ask_final'); d['other site'] = one(w, 'laptop', 'nc -vz -w 3 login.test 443'); d['this site'] = one(w, 'laptop', 'nc -vz -w 3 chat.test 443'); w.mend()
        w.start_front(cert='incomplete'); d['key'] = program(w, SKY, 'ask_final')
        import glob, shutil; shutil.copy(glob.glob(f'{RUN}/**/issuing.pem', recursive=True)[0], '/tmp/middle.pem')
        d['service.pem'] = one(w, 'laptop', f'cd /tmp && {S} | openssl x509 -out service.pem'); d['verify'] = one(w, 'laptop', f'cd /tmp && openssl verify -CAfile {L} -untrusted middle.pem service.pem')
        d['address in it'] = one(w, 'laptop', 'cd /tmp && openssl x509 -in service.pem -noout -ext authorityInfoAccess')
        w.start_front(cert='unknown'); w.run('laptop', f"cd /tmp && {S.replace('s_client', 's_client -showcerts')} | awk '/BEGIN/{{n++}} /BEGIN/,/END/{{print > (\"u\" n \".pem\")}}'")
        d['unknown, right middle'] = one(w, 'laptop', f'cd /tmp && openssl verify -CAfile {L} -untrusted u2.pem u1.pem'); d['unknown, wrong middle'] = one(w, 'laptop', f'cd /tmp && openssl verify -CAfile {L} -untrusted middle.pem u1.pem'); w.start_front()
        t = time.monotonic(); w.dns('chat.test', '203.0.113.77', 60); w.refuse('203.0.113.10'); d['name'] = program(w, SKY, 'ask_final'); time.sleep(max(0, 62 - (time.monotonic() - t))); w.mend()
        w.model(first_ms=1000, gap_ms=1000, pieces=WORDS); d['request'] = program(w, WHY, 'ask_final')
    save('final', d)


def broken():
    """the finished program when the front proxy is stopped in the middle of an answer"""
    import threading
    with World22('front', 'app') as w:
        begin(w); w.model(first_ms=200, gap_ms=500, pieces=WORDS); threading.Timer(4, lambda: w.start_front()).start(); save('broken', dict(program=program(w, WHY, 'ask_final')))


if __name__ == '__main__':
    for x in sys.argv[1:] or ['healthy', 'name', 'connection', 'key', 'request', 'permission', 'times']: globals()[x]()
