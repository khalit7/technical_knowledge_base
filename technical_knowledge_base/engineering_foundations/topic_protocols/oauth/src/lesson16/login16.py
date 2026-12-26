"""The login server of lesson 16, https://login.test. It works like the world's login.py and adds what the lesson needs: ID tokens (scope openid), refresh tokens that
notice a second use, a page where a person removes an app, a program that logs in as itself, and a device that shows a code. Everything is in memory and fake.
Switches (state/login16.json): pkce (False: also accepts an app that sends no challenge, as old servers did), code_life and life (seconds of the one-time code and of the access token)."""
import base64, hashlib, hmac, json, secrets, time
from urllib.parse import parse_qsl, urlencode
import jwt
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat
from small_server import Small, run
ISSUER, STATE = 'https://login.test', '/run/world/state'
KEY = ec.generate_private_key(ec.SECP256R1()); PUBLIC = dict(json.loads(jwt.algorithms.ECAlgorithm.to_jwk(KEY.public_key())), kid='login-1', use='sig', alg='ES256')
open(STATE + '/login.key', 'wb').write(KEY.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
CLIENTS = {'chat-app': dict(name='The chat service', secret='demo-client-secret-not-real', back=['https://chat.test/callback', 'https://chat.test/signin/callback']),
           'party-app': dict(name='Party', secret='demo-party-secret-not-real', back=['https://party.test/callback']),
           'laptop-agent': dict(name='The agent on your laptop', secret=None, back=['http://127.0.0.1:9999/callback']),
           'kitchen-display': dict(name='The display in your kitchen', secret=None, back=[]),
           'nightly-backup': dict(name='Nightly backup', secret='demo-backup-secret-not-real', back=[], own={'https://chat.test': ['chats.backup']})}
SERVICES = {'https://calendar.test': ['calendar.read', 'calendar.write'], 'https://chat.test': ['chats.read']}
codes, families, devices = {}, {}, {}
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
switch = lambda: json.load(open(STATE + '/login16.json'))
people = lambda: json.load(open(STATE + '/people.json'))


def sign(kind, **c): t = int(time.time()); return jwt.encode({'iss': ISSUER, **c, 'iat': t, 'exp': t + switch()['life']}, KEY, 'ES256', {'typ': kind, 'kid': 'login-1'})


def tokens(g, refresh=True, family=None):
    """the answer of /token for one permission g: who, which app, which rights at which service"""
    a = {'access_token': sign('at+jwt', sub=g['person'], aud=g['resource'], client_id=g['client'], scope=g['scope']), 'token_type': 'Bearer', 'expires_in': switch()['life'], 'scope': g['scope']}
    if refresh:
        r = 'refresh-' + secrets.token_urlsafe(12); f = family or secrets.token_hex(4); families.setdefault(f, dict(g=g, alive=True, used=set())); families[f]['now'] = r; a['refresh_token'] = r
    if 'openid' in g['scope'].split() and not family: a['id_token'] = sign('JWT', sub=g['person'], aud=g['client'], **({'nonce': g['nonce']} if g.get('nonce') else {}))
    return a


class Login(Small):
    def do_GET(s):
        path, _, query = s.path.partition('?'); q = dict(parse_qsl(query))
        if path in ('/.well-known/oauth-authorization-server', '/.well-known/openid-configuration'):
            return s.reply(200, {'issuer': ISSUER, 'authorization_endpoint': ISSUER + '/authorize', 'token_endpoint': ISSUER + '/token', 'jwks_uri': ISSUER + '/keys', 'device_authorization_endpoint': ISSUER + '/device_authorization', 'response_types_supported': ['code'],
                                 'grant_types_supported': ['authorization_code', 'refresh_token', 'client_credentials', 'urn:ietf:params:oauth:grant-type:device_code'], 'code_challenge_methods_supported': ['S256'], 'authorization_response_iss_parameter_supported': True})
        if path == '/keys': return s.reply(200, {'keys': [PUBLIC]})
        if path == '/authorize':
            if s.refuse(q): return
            return s.reply(200, f'{CLIENTS[q["client_id"]]["name"]} would like: {q["scope"]}\nat: {q.get("resource", "login.test (who you are)")}\nName, password, Allow or Refuse?\n', 'text/plain')
        s.reply(404, {'error': 'not_found'})

    def refuse(s, q):
        """True if this request ends here. With an unknown return address the browser is not sent anywhere; every other mistake is told to the app, through the browser"""
        c = CLIENTS.get(q.get('client_id')); back = q.get('redirect_uri')
        if not c or back not in c['back']: s.reply(400, 'Error: ' + ('unknown client_id' if not c else f'redirect_uri_mismatch: {back} is not registered for {c["name"]}') + '\n', 'text/plain'); return True
        why = None
        if q.get('response_type') != 'code' or (switch()['pkce'] or q.get('code_challenge')) and (q.get('code_challenge_method') != 'S256' or not q.get('code_challenge')): why = 'invalid_request', 'a code_challenge with S256 is required'
        elif not set(q.get('scope', '').split()) or not set(q['scope'].split()) <= set(SERVICES.get(q.get('resource'), []) + ['openid']): why = 'invalid_scope', 'there is no such right'
        if why: s.reply(302, b'', 'text/plain', Location=back + '?' + urlencode({'state': q.get('state', ''), 'iss': ISSUER, 'error': why[0], 'error_description': why[1]})); return True

    def do_POST(s):
        path, _, query = s.path.partition('?'); f = s.form(); person = f.get('name') if people().get(f.get('name')) == f.get('password') else None
        if path == '/authorize':                                      # the page comes back filled in: name and password arrive here and nowhere else
            q = dict(parse_qsl(query))
            if s.refuse(q): return
            if not person: return s.reply(401, 'name or password is wrong\n', 'text/plain')
            back = {'state': q.get('state', ''), 'iss': ISSUER}
            if f.get('choice') == 'allow':
                code = back['code'] = 'code-' + secrets.token_urlsafe(12)
                codes[code] = dict(person=person, client=q['client_id'], challenge=q.get('code_challenge'), scope=q['scope'], resource=q.get('resource', ISSUER), nonce=q.get('nonce'), back=q['redirect_uri'], until=time.time() + switch()['code_life'], used=None)
            else: back['error'] = 'access_denied'
            return s.reply(302, b'', 'text/plain', Location=q['redirect_uri'] + '?' + urlencode(back))
        if path == '/password':
            if not person: return s.reply(401, {'error': 'name or password is wrong'})
            json.dump({**people(), person: f['new']}, open(STATE + '/people.json', 'w')); return s.reply(200, {'password': 'changed'})
        if path == '/my-apps/remove':                                 # the person takes a permission back
            n = [v for v in families.values() if v['g']['person'] == person and v['g']['client'] == f.get('app') and v['alive']]
            for v in n: v['alive'] = False
            return s.reply(200, {'removed': f.get('app')}) if n else s.reply(404, {'error': 'no such app'})
        if path == '/device':
            d = next((d for d in devices.values() if d['user_code'] == f.get('code')), None)
            if not person or not d: return s.reply(400, {'error': 'wrong name, password or code'})
            if f.get('choice') != 'allow': return s.reply(200, f'{CLIENTS[d["client"]]["name"]} would like: {d["scope"]}\nat: {d["resource"]}\nAllow only if you have just started this yourself.\n', 'text/plain')
            d['person'] = person; return s.reply(200, 'Allowed. Go back to your device.\n', 'text/plain')
        no = lambda e, why, status=400: s.reply(status, {'error': e, 'error_description': why}, Cache_Control='no-store')
        ok = lambda a: s.reply(200, a, Cache_Control='no-store')
        name, secret = f.get('client_id'), None
        if s.headers.get('Authorization', '').startswith('Basic '): name, _, secret = base64.b64decode(s.headers['Authorization'][6:]).decode().partition(':')
        c = CLIENTS.get(name); kind = f.get('grant_type', '')
        if path not in ('/token', '/device_authorization'): return s.reply(404, {'error': 'not_found'})
        if not c or (c['secret'] and not hmac.compare_digest(c['secret'], secret or '')): return no('invalid_client', 'the app did not prove who it is', 401)
        if path == '/device_authorization':
            d = secrets.token_urlsafe(24); u = '-'.join(''.join(secrets.choice('BCDFGHJKLMNPQRSTVWXZ') for _ in range(4)) for _ in 'ab')
            devices[d] = dict(client=name, scope=f['scope'], resource=f['resource'], user_code=u, person=None); return ok({'device_code': d, 'user_code': u, 'verification_uri': ISSUER + '/device', 'expires_in': 600, 'interval': 5})
        if kind == 'authorization_code':
            g = codes.get(f.get('code'))
            if not g or g['client'] != name: return no('invalid_grant', 'this code is unknown')
            if g['until'] < time.time(): return no('invalid_grant', 'this code is too old')
            if f.get('redirect_uri', g['back']) != g['back']: return no('invalid_grant', 'redirect_uri is not the one of the first request')
            if g['challenge'] and b64(hashlib.sha256(f.get('code_verifier', '').encode()).digest()) != g['challenge']: return no('invalid_grant', 'code_verifier does not fit the code_challenge')
            if g['used']: families[g['used']]['alive'] = False; return no('invalid_grant', 'this code was already used')          # everything that came from it ends as well
            a = tokens(g); g['used'] = next(k for k, v in families.items() if v.get('now') == a['refresh_token']); return ok(a)          # the first and only time
        if kind == 'refresh_token':
            r = f.get('refresh_token'); k = next((k for k, v in families.items() if v.get('now') == r or r in v['used']), None); v = families.get(k)
            if not v or v['g']['client'] != name: return no('invalid_grant', 'this refresh token is unknown')
            if r in v['used'] and v['alive']: v['alive'] = False; return no('invalid_grant', 'this refresh token was already used: the permission is ended')
            if not v['alive']: return no('invalid_grant', 'this permission was ended')
            v['used'].add(r); return ok(tokens(v['g'], family=k))
        if kind == 'client_credentials':
            own = c.get('own', {}).get(f.get('resource'), [])
            if not c['secret'] or not f.get('scope') or not set(f['scope'].split()) <= set(own): return no('invalid_scope', 'not registered for this program')
            return ok(tokens(dict(person=name, client=name, scope=f['scope'], resource=f['resource']), refresh=False))
        if kind == 'urn:ietf:params:oauth:grant-type:device_code':
            d = devices.get(f.get('device_code'))
            if not d or d['client'] != name: return no('invalid_grant', 'this device code is unknown')
            if not d['person']: return no('authorization_pending', 'nobody has allowed it yet')
            devices.pop(f['device_code']); return ok(tokens(d))
        no('unsupported_grant_type', kind)


if __name__ == '__main__': run('login.test', Login)
