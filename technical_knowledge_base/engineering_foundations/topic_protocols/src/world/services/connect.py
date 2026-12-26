"""The chat app as OAuth client: GET /connect-calendar sends the browser to the login server; GET /callback gets it back with a code, trades the code for an access token and reads the calendar."""
import base64, hashlib, json, secrets, urllib.error, urllib.request
from urllib.parse import parse_qsl, urlencode
LOGIN, CALENDAR, BACK, waiting = 'https://login.test', 'https://calendar.test', 'https://chat.test/callback', {}
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()


def call(url, data=None, **headers):
    try: r = urllib.request.urlopen(urllib.request.Request(url, urlencode(data).encode() if data else None, headers), timeout=5); return r.status, json.load(r)
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())


def handle(s, path, query):
    q = dict(parse_qsl(query))
    if path == '/connect-calendar':
        verifier, state = secrets.token_urlsafe(32), secrets.token_urlsafe(8); waiting[state] = verifier         # the verifier stays here; only its fingerprint travels
        ask = {'response_type': 'code', 'client_id': 'chat-app', 'redirect_uri': BACK, 'scope': q.get('scope', 'calendar.read'), 'resource': CALENDAR, 'state': state, 'code_challenge': b64(hashlib.sha256(verifier.encode()).digest()), 'code_challenge_method': 'S256'}
        print('verifier', verifier, flush=True); return s.reply(302, b'', Location=LOGIN + '/authorize?' + urlencode(ask), Set_Cookie=f'state={state}; Path=/callback; HttpOnly; Secure; SameSite=Lax')
    verifier = waiting.pop(q.get('state'), None)
    if not verifier or f'state={q["state"]}' not in s.headers.get('Cookie', '') or q.get('iss') != LOGIN: return s.error(400, 'wrong_state', 'this answer does not belong to a question from this browser')
    if 'error' in q: return s.error(403, q['error'], 'you did not allow it')
    basic = 'Basic ' + base64.b64encode(b'chat-app:demo-client-secret-not-real').decode()
    form = {'grant_type': 'authorization_code', 'code': q['code'], 'redirect_uri': BACK, 'code_verifier': verifier, 'resource': CALENDAR}
    status, t = call(LOGIN + '/token', form, Authorization=basic); print('token request', json.dumps(form), flush=True); print('token answer', status, json.dumps(t), flush=True)
    if status != 200: return s.error(502, 'login_failed', t['error'])
    status, events = call(CALENDAR + '/events', Authorization='Bearer ' + t['access_token']); print('calendar answer', status, json.dumps(events), flush=True)
    s.reply(200, {'connected': True, 'may': t['scope'], 'next event': events['events'][0]['what']})
