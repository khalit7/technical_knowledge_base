"""The live box "Be the login server": ten requests, one thing changed in each, put to the world's own login server (../../../src/world/services/login.py). Writes out/box.json."""
from measure import *
WORD['ana'] = 'demo-password'                                   # her password at the world's own login server
class Plain(World):
    def __init__(s): super().__init__('login')
from urllib.parse import urlencode
import hashlib, secrets
GOOD = {'response_type': 'code', 'client_id': 'chat-app', 'redirect_uri': 'https://chat.test/callback', 'scope': 'calendar.read', 'resource': K, 'state': 'x1', 'code_challenge_method': 'S256'}
def start(w, **o):
    v = secrets.token_urlsafe(32); q = {**GOOD, 'code_challenge': base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('='), **o}; u = L + '/authorize?' + urlencode(q); return v, visit(w, u, 'b.jar'), allow(w, u, 'b.jar')
def token(w, code, v, app='chat-app:demo-client-secret-not-real', client='chat-app'):
    return ask(w, f"curl -si {L}/token " + (f'-u {app} ' if app else '') + f'-d grant_type=authorization_code -d client_id={client} -d redirect_uri=https://chat.test/callback -d code=$CODE -d code_verifier=$V', CODE=code, V=v)
line = lambda r: dict(status=int(r['out'].split()[1]), body=r['out'].split('\n\n', 1)[1].strip()[:160], to=head(r, 'location'))
with Plain() as w:
    R = {}
    for n, o in dict(good={}, address={'redirect_uri': 'https://prize.test/callback'}, slash={'redirect_uri': 'https://chat.test/callback/'}, write={'scope': 'calendar.write'}, scope={'scope': 'calendar.everything'}).items(): v, a, b = start(w, **o); R[n] = dict(page=line(a), allowed=line(b))
    code = lambda: (lambda x: (params(x[2]['to'])['code'], x[0]))(start(w))
    c, v = code(); R['code'] = line(token(w, c, v)); R['again'] = line(token(w, c, v)); c, v = code(); R['verifier'] = line(token(w, c, 'another-verifier')); c, v = code(); R['secret'] = line(token(w, c, v, app='chat-app:a-guess')); c, v = code(); R['other_app'] = line(token(w, c, v, app=None, client='laptop-agent'))
# an unknown right: the world's login server shows a page (400); the standard sends the error back to the app, as this lesson's login16.py does. So E is recorded there
with World16() as w: WORD['ana'] = 'demo-login-word'; v, a, b = start(w, scope='calendar.everything'); R['scope'] = dict(page=line(a), allowed=line(b), by='login16.py')
json.dump(R, open('/out/box.json', 'w'), indent=1); print(json.dumps(R, indent=1))
