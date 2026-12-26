"""Every run that the lesson quotes. sh lesson15/run.sh [names]: writes out/<name>.json and prints it."""
import json, statistics
from world15 import *
KEY, BAD, LOGIN = 'demo-key-ana-not-real', 'demo-key-ana-not-reel', "--json '{\"name\": \"ana\", \"password\": \"demo-password\"}'"
S = 'https://chat.test'; ME = f'{S}/v1/me'; BEARER = '-H "Authorization: Bearer $TOKEN"'
def ask(w, cmd, **env):
    """runs one curl on the laptop; the page prints cmd, the token stands in a variable of the shell"""
    o = w.run('laptop', 'cd /tmp; ' + ''.join(f'{k}={v}; ' for k, v in env.items()) + cmd.replace('curl ', 'curl --http1.1 ')); return dict(cmd=cmd, out=o.out.replace('\r', ''), err=o.err, code=o.code)
def login(w, f='jar', **k): return ask(w, f'curl -si -c {f} {S}/login {LOGIN}')
def token(w, seconds=None): return ask(w, f'curl -s -b jar -X POST {S}/v1/token' + (f" -d '{{\"seconds\": {seconds}}}'" if seconds else ''))
value = lambda r: json.loads(r['out'])['token']
def clean(w): w.run('laptop', 'cd /tmp; rm -f jar')

def puzzle(w):
    """Ana logs in, takes a signed token (600 s), logs out a minute later; then both are shown"""
    t0 = time.time(); a = login(w); k = token(w); t = value(k); time.sleep(60 - (time.time() - t0)); at = lambda: round(time.time() - t0, 1)
    b = [ask(w, f'curl -s {ME} -b jar'), ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)]; w.run('laptop', 'cd /tmp; cp jar old-jar'); out_at = at(); o = ask(w, f'curl -si -X POST {S}/logout -b jar'); c = [ask(w, f'curl -s {ME} -b old-jar'), ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)]
    return dict(login=a, token=k, before=b, logout=o, logout_at=out_at, after=c, content=unpack(t.split('.')[1]).decode())
def stranger(w):
    k = f" -H 'x-api-key: {KEY}'"; return {n: ask(w, f'curl -si {S}{p}' + h) for n, p, h in (('401', '/v1/chats/1', ''), ('200', '/v1/chats/1', k), ('403', '/v1/everybodys-bill', k), ('404 bens', '/v1/chats/2', k), ('404 none', '/v1/chats/99', k))}
def key(w):
    r = dict(right=ask(w, f"curl -s {ME} -H 'x-api-key: {KEY}'"), wrong=ask(w, f"curl -s {ME} -H 'x-api-key: {BAD}'"), prints=[dict(cmd=f'printf {k} | sha256sum', out=w.run('laptop', f'printf {k} | sha256sum').out) for k in (KEY, BAD)])
    import app; r['stored'] = app.API_KEYS; return r
def log(w):
    r = [ask(w, f"curl -s '{ME}?key={KEY}'"), ask(w, f"curl -s {ME} -H 'x-api-key: {KEY}'")]; return dict(asked=r, log=[l for l in open(RUN + '/log/nginx_access.log').read().splitlines() if '/v1/me' in l][-2:])
def revoke(w):
    r = [ask(w, f"curl -s {ME} -H 'x-api-key: {KEY}'"), ask(w, f"curl -si -X DELETE {S}/v1/keys -H 'x-api-key: {KEY}'"), ask(w, f"curl -s {ME} -H 'x-api-key: {KEY}'")]; w.stop('app8000'); w.start_app(); return r
def cookie(w):
    r = dict(wrong=ask(w, f"curl -s {S}/login --json '{{\"name\": \"ana\", \"password\": \"demo-passwort\"}}'"), login=login(w), jar=w.run('laptop', 'cat /tmp/jar').out, https=ask(w, f'curl -sv {ME} -b jar'), http=ask(w, 'curl -sv http://chat.test/v1/me -b jar'))
    r['twice'] = [login(w, 'jar2')]; w.run('laptop', 'cd /tmp; rm -f jar2'); return r
def forged(w):
    """a page of another site makes the browser send a form. curl plays the browser: once with the cookie, once without it, as SameSite=Lax demands"""
    login(w); c = f"curl -s {S}/v1/buy -d amount=500 -H 'Origin: https://prize.test'"; return dict(with_cookie=ask(w, c + ' -b jar'), without=ask(w, c), own=ask(w, f'curl -s {S}/v1/buy -d amount=20 -b jar'))
def tamper(w):
    login(w); t = value(token(w, 3)); h, c, s = t.split('.'); b = lambda x: base64.urlsafe_b64encode(x).rstrip(b'=').decode(); ch = f"{h}.{b(unpack(c).replace(b'ana', b'ben'))}.{s}"
    r = dict(token=t, header=unpack(h).decode(), content=unpack(c).decode(), signature_bytes=len(unpack(s)), fresh=ask(w, f'curl -s {ME} {BEARER}', TOKEN=t), changed=ask(w, f'curl -s {ME} {BEARER}', TOKEN=ch)); time.sleep(3.2)
    r['late'] = ask(w, f'curl -s {ME} {BEARER}', TOKEN=t); return r
def script(w):
    """read_token.py with the token of the run before, careless.py, checker.py"""
    t = json.load(open('/out/tamper.json'))['token']; d = RUN + '/state'; open(d + '/read_token.py', 'w').write(open(H + '/read_token.py').read().replace('THE_TOKEN', t)); open(d + '/careless.py', 'w').write(open(H + '/careless.py').read())
    e = f'cd {d} && {PY} '; return {n: w.run('laptop', f'{e}{f} 2>&1').out for n, f in (('read_token', 'read_token.py'), ('careless', 'careless.py'), ('checker', H + '/checker.py'))}
def copies(w):
    """two copies of the service, each with its own memory. The laptop's curl does not matter here, so it runs beside them"""
    w.start_app(8001); u = lambda p: f'http://127.0.0.1:{p}'; a = lambda c: w.run('app', c.replace('curl', 'curl -s')).out.strip(); j = f'{RUN}/state/j'
    a(f'curl -c {j} {u(8000)}/login {LOGIN}'); n = open(j).read().split()[-1]; c = f"-H 'Cookie: login={n}'"; t = json.loads(a(f'curl {c} -X POST {u(8000)}/v1/token'))['token']; b = f"-H 'Authorization: Bearer {t}'"
    r = {f'{x} at copy {i}': a(f'curl {u(p)}/v1/me {h}') for x, h in (('cookie', c), ('token', b)) for i, p in ((1, 8000), (2, 8001))}
    w.stop('app8000'); w.start_app(); r.update({f'{x} after a restart of copy 1': a(f'curl {u(8000)}/v1/me {h}') for x, h in (('cookie', c), ('token', b))}); w.stop('app8001'); return r
def mixture(w):
    """a long login that is looked up, and signed tokens of 3 s made with it"""
    login(w); t0 = time.time(); R = []; note = lambda what, r: R.append(dict(at=round(time.time() - t0, 1), what=what, **r)); k = token(w, 3); note('new token', k); t = value(k); note('ask', ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)); time.sleep(3.2); note('ask, token over', ask(w, f'curl -s {ME} {BEARER}', TOKEN=t))
    k = token(w, 3); note('new token', k); t = value(k); note('ask', ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)); w.run('laptop', 'cd /tmp; cp jar old-jar'); note('log out', ask(w, f'curl -si -X POST {S}/logout -b jar')); note('ask', ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)); time.sleep(3.2); note('ask, token over', ask(w, f'curl -s {ME} {BEARER}', TOKEN=t)); note('new token', ask(w, f'curl -s -b old-jar -X POST {S}/v1/token')); return R
def speed(w):
    """one check of a token and one look into a dict, in microseconds: median of 7 rounds of 500"""
    import hashlib, jwt; from cryptography.hazmat.primitives.asymmetric import ec
    c = {'iss': 'chat.test', 'aud': 'chat.test', 'sub': 'ana', 'exp': int(time.time()) + 900}; k, s = ec.generate_private_key(ec.SECP256R1()), b'x' * 32; e, h = jwt.encode(c, k, 'ES256'), jwt.encode(c, s, 'HS256'); p = k.public_key()
    def us(f):
        R = []
        for _ in range(7):
            t = time.perf_counter(); [f() for _ in range(500)]; R.append((time.perf_counter() - t) / 500 * 1e6)
        return round(statistics.median(R), 1)
    return {'HS256 check': us(lambda: jwt.decode(h, s, algorithms=['HS256'], audience='chat.test')), 'ES256 check': us(lambda: jwt.decode(e, p, algorithms=['ES256'], audience='chat.test')), 'bytes HS256': len(h), 'bytes ES256': len(e)}
def omitted(w):
    """what PyJWT accepts when the caller forgets to ask for a check"""
    import jwt; s = b'x' * 32; now = int(time.time()); g = {'iss': 'https://login.test', 'aud': 'https://chat.test', 'sub': 'ana', 'exp': now + 300}; full = dict(algorithms=['HS256'], issuer=g['iss'], audience=g['aud'], options={'require': ['exp', 'iss', 'aud']})
    def go(claims, **k):
        a = {**full, **k}; a = {x: y for x, y in a.items() if y is not None}
        try: return 'accepted: ' + jwt.decode(jwt.encode(claims, s, 'HS256'), s, **a)['sub']
        except Exception as e: return f'{type(e).__name__}: {e}'
    no = lambda k: {x: y for x, y in g.items() if x != k}
    return {'other issuer, issuer not asked': go(g | {'iss': 'https://evil.test'}, issuer=None), 'no end, not required': go(no('exp'), options=None), 'other service, audience not asked': go(g | {'aud': 'https://calendar.test'}, audience=None), 'no audience in it, not required': go(no('aud'), options=None), 'no method given': go(g, algorithms=None)}
def handed_on(w):
    """a service that believes the header X-User, behind a proxy that does not strip it"""
    w.stop('app8000'); w.start_app(8000, 'trusting'); r = ask(w, f"curl -s {ME} -H 'X-User: ben'"); w.stop('app8000'); w.start_app(); return dict(trusting=r, usual=ask(w, f"curl -s {ME} -H 'X-User: ben'"))
def kinds(w):
    """tokens of another kind (typ) from the same issuer meet check(); a missing entry against a late end; PyJWT and a public half as an HS256 secret"""
    import contextlib, io, jwt
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    with contextlib.redirect_stdout(io.StringIO()): import checker as K
    def go(f):
        try: return 'accepted: ' + f()['sub']
        except Exception as e: return f'{type(e).__name__}: {e}'
    def with_kind(token):
        n = dict(check=K.check, token=token, jwt=jwt); exec(open(H + '/kind.py').read(), n); return n['claims']
    m = lambda c, typ: jwt.encode(c, K.login_key, 'ES256', headers={'typ': typ}); pem = K.login_key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo); s = b'x' * 32
    return {f'kind.py, {y}': go(lambda y=y: with_kind(m(K.good, y))) for y in ('at+jwt', 'JWT', 'logout+jwt')} | {'typ logout+jwt': go(lambda: K.check(m(K.good, 'logout+jwt'))), 'typ JWT with a nonce': go(lambda: K.check(m(K.good | {'nonce': 'n'}, 'JWT'))), 'late and without aud': go(lambda: K.check(m({k: v for k, v in K.good.items() if k != 'aud'} | {'exp': K.now - 60}, 'JWT'))),
            'public half as HS256 secret': go(lambda: jwt.decode(jwt.encode(K.good, s, 'HS256'), pem, algorithms=['HS256', 'ES256'], audience='https://chat.test'))}
def origin(w):
    """the same foreign request, with the cookie, to a service that compares Origin exactly; the header is also left out, null, and right; a key needs no Origin"""
    w.stop('app8000'); w.start_app(8000, 'origin'); login(w); c = f"curl -s {S}/v1/buy -d amount=500"; own = " -H 'Origin: https://chat.test'"
    r = dict(foreign=ask(w, c + " -H 'Origin: https://prize.test' -b jar"), null=ask(w, c + " -H 'Origin: null' -b jar"), missing=ask(w, c + ' -b jar'), own=ask(w, c + own + ' -b jar'), key=ask(w, c + f" -H 'x-api-key: {KEY}'")); w.stop('app8000'); w.start_app(); return r
def decode(w):
    """the header of the token of the run tamper, with one command"""
    c = 'echo ' + json.load(open('/out/tamper.json'))['token'].split('.')[0] + ' | base64 -d'; return dict(cmd=c, out=w.run('laptop', c).out)
def again(w):
    """all keys removed: a fingerprint sent as a key, and the login that still works"""
    import app; fp = next(iter(app.API_KEYS)); login(w); a = ask(w, f"curl -s {ME} -H 'x-api-key: {fp}'"); ask(w, f"curl -si -X DELETE {S}/v1/keys -H 'x-api-key: {KEY}'"); r = dict(fingerprint_as_key=a, cookie_after_keys_removed=ask(w, f'curl -s {ME} -b jar')); w.stop('app8000'); w.start_app(); return r
ALL = [puzzle, stranger, key, log, revoke, cookie, forged, tamper, script, copies, mixture, speed, omitted, handed_on, kinds, origin, decode, again]
if __name__ == '__main__':
    want = sys.argv[1:] or [f.__name__ for f in ALL]
    with World15() as w:
        for f in ALL:
            if f.__name__ in want:
                clean(w); r = f(w); json.dump(r, open(f'/out/{f.__name__}.json', 'w'), indent=1); print('==', f.__name__); print(json.dumps(r, indent=1).replace('\\n', '\n'))
