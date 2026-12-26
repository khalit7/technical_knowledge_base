"""The login server, https://login.test: OAuth with PKCE (S256 only). It knows the person's password, asks for consent, and issues short access tokens
(JWT, signed with ES256), each for one service (aud) and with a few rights (scope). Everything it knows is in memory and fake."""
import base64, hashlib, hmac, json, secrets, sys, time
from urllib.parse import parse_qsl, urlencode
import jwt
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat
from small_server import Small, run
ISSUER = 'https://login.test'
KEY = ec.generate_private_key(ec.SECP256R1()); PUBLIC = dict(json.loads(jwt.algorithms.ECAlgorithm.to_jwk(KEY.public_key())), kid='login-1', use='sig', alg='ES256')
open('/run/world/state/login.key', 'wb').write(KEY.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))      # so that a failure script can make an expired token
PEOPLE = {'ana': 'demo-password'}
CLIENTS = {'chat-app': {'name': 'Chat', 'secret': 'demo-client-secret-not-real', 'back': ['https://chat.test/callback']},
           'laptop-agent': {'name': 'An agent on your laptop', 'secret': None, 'back': ['http://127.0.0.1:9999/callback']}}      # no secret: anybody could read it there
SERVICES = {'https://calendar.test': ['calendar.read', 'calendar.write'], 'https://tools.test/mcp': ['tools.use']}
codes, refresh = {}, {}
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()


def access_token(g, seconds=300):
    t = int(time.time()); return jwt.encode({'iss': ISSUER, 'sub': g['person'], 'aud': g['resource'], 'client_id': g['client'], 'scope': g['scope'], 'iat': t, 'exp': t + seconds, 'jti': secrets.token_hex(6)}, KEY, 'ES256', {'typ': 'at+jwt', 'kid': 'login-1'})


class Login(Small):
    def do_GET(s):
        path, _, query = s.path.partition('?'); q = dict(parse_qsl(query))
        if path == '/.well-known/oauth-authorization-server':
            return s.reply(200, {'issuer': ISSUER, 'authorization_endpoint': ISSUER + '/authorize', 'token_endpoint': ISSUER + '/token', 'jwks_uri': ISSUER + '/keys', 'response_types_supported': ['code'], 'grant_types_supported': ['authorization_code', 'refresh_token'],
                                 'code_challenge_methods_supported': ['S256'], 'token_endpoint_auth_methods_supported': ['client_secret_basic', 'none'], 'authorization_response_iss_parameter_supported': True, 'scopes_supported': sum(SERVICES.values(), [])})
        if path == '/keys': return s.reply(200, {'keys': [PUBLIC]})
        if path == '/authorize':
            bad = s.check(q)
            if bad: return s.reply(400, 'This link is broken: ' + bad + '\n', 'text/plain')
            return s.reply(200, f'{CLIENTS[q["client_id"]]["name"]} asks for: {q["scope"]} at {q["resource"]}\nYour name, your password, Allow or Refuse?\n', 'text/plain')
        s.reply(404, {'error': 'not_found'})

    def check(s, q):
        c = CLIENTS.get(q.get('client_id'))
        if not c: return 'unknown client_id'
        if q.get('redirect_uri') not in c['back']: return 'redirect_uri is not one that this app registered'
        if q.get('response_type') != 'code' or q.get('code_challenge_method') != 'S256' or not q.get('code_challenge'): return 'PKCE with S256 is required'
        if q.get('resource') not in SERVICES: return 'unknown resource'
        if not set(q.get('scope', '').split()) <= set(SERVICES[q['resource']]): return 'unknown scope'

    def do_POST(s):
        path, _, query = s.path.partition('?'); f = s.form()
        if path == '/authorize':                                      # the person has filled in the page: the browser sends name, password and the choice here, never to the app
            q = dict(parse_qsl(query))
            if s.check(q): return s.reply(400, 'broken\n', 'text/plain')
            if PEOPLE.get(f.get('name')) != f.get('password'): return s.reply(401, 'name or password is wrong\n', 'text/plain')
            back = {'state': q.get('state', ''), 'iss': ISSUER}
            if f.get('choice') == 'allow':
                code = 'code-' + secrets.token_urlsafe(12); back['code'] = code
                codes[code] = {'person': f['name'], 'client': q['client_id'], 'back': q['redirect_uri'], 'challenge': q['code_challenge'], 'scope': q['scope'], 'resource': q['resource'], 'until': time.time() + 60}
            else: back['error'] = 'access_denied'
            return s.reply(302, b'', 'text/plain', Location=q['redirect_uri'] + '?' + urlencode(back))
        if path == '/token':
            no = lambda e, why, status=400: s.reply(status, {'error': e, 'error_description': why}, Cache_Control='no-store')
            name, secret = f.get('client_id'), None
            if s.headers.get('Authorization', '').startswith('Basic '): name, _, secret = base64.b64decode(s.headers['Authorization'][6:]).decode().partition(':')
            c = CLIENTS.get(name)
            if not c or (c['secret'] and not hmac.compare_digest(c['secret'], secret or '')): return no('invalid_client', 'the app did not prove who it is', 401)
            if f.get('grant_type') == 'authorization_code':
                g = codes.pop(f.get('code'), None)                    # a code works once
                if not g or g['until'] < time.time() or g['client'] != name or g['back'] != f.get('redirect_uri'): return no('invalid_grant', 'this code is unknown, used or too old')
                if b64(hashlib.sha256(f.get('code_verifier', '').encode()).digest()) != g['challenge']: return no('invalid_grant', 'code_verifier does not fit the code_challenge')
            elif f.get('grant_type') == 'refresh_token':
                g = refresh.pop(f.get('refresh_token'), None)         # it is exchanged for a new one each time
                if not g or g['client'] != name: return no('invalid_grant', 'this refresh token is unknown or used')
            else: return no('unsupported_grant_type', 'authorization_code or refresh_token')
            if f.get('resource', g['resource']) != g['resource']: return no('invalid_target', 'the person allowed ' + g['resource'])
            r = 'refresh-' + secrets.token_urlsafe(12); refresh[r] = g
            return s.reply(200, {'access_token': access_token(g), 'token_type': 'Bearer', 'expires_in': 300, 'scope': g['scope'], 'refresh_token': r}, Cache_Control='no-store')
        s.reply(404, {'error': 'not_found'})


if __name__ == '__main__': run('login.test', Login)
