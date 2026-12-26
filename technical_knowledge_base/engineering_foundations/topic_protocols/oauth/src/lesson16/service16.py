"""The chat service of lesson 16: the world's app.py, now with "connect my calendar", "Sign in with login.test" and a check of access tokens.
GET  /connect-calendar, /callback          the way of lesson 16; GET /calendar reads with the kept tokens and fetches a fresh one when needed
GET  /signin, /signin/callback             sign in with login.test: ends with the service's own login cookie
POST /signin-with-token                    for section 9: a token is handed in as proof of who logged in
Switches (state/app16.json): state (False: only asks whether it knows the state, not whether this browser got it), pkce (False: sends no challenge), idtoken (False: takes any token of login.test as a login)"""
import base64, hashlib, json, secrets, urllib.error, urllib.request
from urllib.parse import parse_qsl, urlencode
import jwt
import app, check_token
LOGIN, CALENDAR, ME = 'https://login.test', 'https://calendar.test', 'https://chat.test'
app.PASSWORDS['ben'] = 'demo-password-2'
waiting, kept = {}, {}
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
switch = lambda: json.load(open('/run/world/state/app16.json'))
basic = 'Basic ' + base64.b64encode(b'chat-app:demo-client-secret-not-real').decode()


def call(url, data=None, **headers):
    try: r = urllib.request.urlopen(urllib.request.Request(url, urlencode(data).encode() if data else None, headers), timeout=5); return r.status, json.load(r)
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
def ask_login(**form): st, a = call(LOGIN + '/token', form, Authorization=basic); print('token request', json.dumps(form), flush=True); print('token answer', st, json.dumps(a), flush=True); return st, a


class Copy:
    """keeps a copy of every byte that comes in, for the question "did the app ever see the password?" """
    def __init__(s, f): s.f, s.to = f, open('/run/world/log/received.log', 'ab', buffering=0)
    def _keep(s, x): s.to.write(x); return x
    def read(s, *n): return s._keep(s.f.read(*n))
    def readline(s, *n): return s._keep(s.f.readline(*n))
    def __getattr__(s, name): return getattr(s.f, name)


class Service(app.App):
    def setup(s): super().setup(); s.rfile = Copy(s.rfile)
    def cookie(s, name): return next((c.split('=', 1)[1] for c in s.headers.get('Cookie', '').split('; ') if c.startswith(name + '=')), None)
    def leave(s, back, path, **more):
        """step 1: sends the browser to the login server"""
        verifier, state = secrets.token_urlsafe(32), secrets.token_urlsafe(8); waiting[state] = dict(verifier=verifier, back=ME + back, account=app.sessions.get(s.cookie('login')), nonce=more.get('nonce'))
        ask = {'response_type': 'code', 'client_id': 'chat-app', 'redirect_uri': ME + back, **more, 'state': state}
        if switch()['pkce']: ask.update(code_challenge=b64(hashlib.sha256(verifier.encode()).digest()), code_challenge_method='S256')
        s.reply(302, b'', Location=LOGIN + '/authorize?' + urlencode(ask), Set_Cookie=f'state={state}; Path={back}; Max-Age=600; HttpOnly; Secure; SameSite=Lax')
    def back(s, query):
        """step 4: is this answer mine? Then the code is exchanged"""
        q = dict(parse_qsl(query)); w = waiting.get(q.get('state'))
        if not w or (switch()['state'] and s.cookie('state') != q['state']): return s.error(400, 'wrong_state', 'this answer belongs to a question from another browser')
        del waiting[q['state']]
        if q.get('iss') != LOGIN: return s.error(400, 'wrong_issuer', 'this answer comes from another login server')
        if 'error' in q: return s.error(403, q['error'], q.get('error_description', 'you did not allow it'))
        st, a = ask_login(grant_type='authorization_code', code=q['code'], redirect_uri=w['back'], **({'code_verifier': w['verifier']} if switch()['pkce'] else {}))
        if st != 200: return s.error(502, a['error'], a['error_description'])
        return w, a
    def do_GET(s):
        path, _, query = s.path.partition('?')
        if path == '/connect-calendar': return s.leave('/callback', path, scope='calendar.read', resource=CALENDAR)
        if path == '/signin': return s.leave('/signin/callback', path, scope='openid', nonce=secrets.token_urlsafe(8))
        if path == '/callback':
            r = s.back(query)
            if r: kept[app.sessions.get(s.cookie('login'))] = r[1]; return s.calendar()
            return
        if path == '/signin/callback':
            r = s.back(query)
            if not r: return
            t = check_token.check(r[1]['id_token'], 'chat-app')                                                      # signature, issuer, end, and: made for this app
            if t.get('nonce') != r[0]['nonce']: return s.error(400, 'wrong_nonce', 'this ID token belongs to another login')
            sid = secrets.token_urlsafe(16); app.sessions[sid] = t['sub']; return s.reply(200, {'hello': t['sub']}, Set_Cookie=f'login={sid}; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Lax')
        if path == '/calendar': return s.calendar()
        if path == '/v1/me' and s.headers.get('Authorization', '').startswith('Bearer '):
            try: return s.reply(200, {'name': check_token.check(s.headers['Authorization'][7:], ME)['sub'], 'known by': 'access token'})
            except jwt.PyJWTError as e: return s.reply(401, {'error': f'{type(e).__name__}: {e}'}, WWW_Authenticate='Bearer error="invalid_token"')
        super().do_GET()
    def calendar(s):
        a = kept.get(app.sessions.get(s.cookie('login')))
        if not a: return s.error(404, 'not_connected', 'no calendar is connected')
        st, e = call(CALENDAR + '/events', Authorization='Bearer ' + a['access_token'])
        if st == 401:
            st, n = ask_login(grant_type='refresh_token', refresh_token=a['refresh_token'])
            if st != 200: return s.error(403, 'connect_again', 'login.test says ' + n['error'])
            a.update(n); st, e = call(CALENDAR + '/events', Authorization='Bearer ' + a['access_token'])
        s.reply(200, {'calendar of': e['person'], 'next': e['events'][0]})
    def do_POST(s):
        if s.path != '/signin-with-token': return super().do_POST()
        t = s.rfile.read(int(s.headers['Content-Length'])).decode().partition('=')[2]
        try:
            if switch()['idtoken']: c = check_token.check(t, 'chat-app')
            else: c = jwt.decode(t, check_token._keys.get('login-1') or jwt.PyJWK(call(LOGIN + '/keys')[1]['keys'][0]).key, algorithms=['ES256'], issuer=LOGIN, options={'verify_aud': False})      # the mistake: genuine is enough
            s.reply(200, {'hello': c['sub']})
        except jwt.PyJWTError as e: s.reply(401, {'error': f'{type(e).__name__}: {e}'})


if __name__ == '__main__': app.ThreadingHTTPServer(('0.0.0.0', 8000), Service).serve_forever()
