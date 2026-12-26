"""The world's login server with what lesson 18 adds: apps that describe themselves at an address (a client ID that is an https address), the tool server as an app of its own, and an ordinary app, Party, with a service of its own.
With the word 'spot' it also lets an app register on the spot (RFC 7591); with 'none' it knows neither way."""
import json, re, secrets, sys, urllib.request
import login as L
from small_server import run

class Back(list):
    """a way back to a program on the person's own computer may use any port (RFC 8252); everything else must be the same, letter for letter"""
    def __contains__(self, u): return any(u == a or re.sub(r'^(http://127\.0\.0\.1):\d+', r'\1', u or '') == a for a in self)

class Clients(dict):
    """a client_id that is an https address: read the description that stands there, and take it only if it names itself"""
    def get(s, k, d=None):
        if k in s or not str(k).startswith('https://'): return super().get(k, d)
        c = json.load(urllib.request.urlopen(k, timeout=5)); print('READ', k, json.dumps(c), flush=True)
        if c.get('client_id') != k or not c.get('client_name') or not c.get('redirect_uris'): return d
        s[k] = {'name': c['client_name'], 'secret': None, 'back': Back(c['redirect_uris']), 'described': True}; return s[k]
L.CLIENTS = Clients(L.CLIENTS)
L.CLIENTS['sky-tools'] = dict(name='Sky tools', secret='demo-sky-tools-secret-not-real', back=['https://tools.test/callback'])
L.CLIENTS['party-app'] = dict(name='Party', secret='demo-party-secret-not-real', back=['https://party.test/callback'])
MODE = sys.argv[1] if len(sys.argv) > 1 else ''
L.SERVICES['https://party.test'] = ['guests.read']

class Login(L.Login):
    def reply(s, status, body=b'', kind='application/json', **h):
        if isinstance(body, dict) and 'authorization_endpoint' in body: body = {**body, **({'client_id_metadata_document_supported': True} if not MODE else {'registration_endpoint': 'https://login.test/register'} if MODE == 'spot' else {})}
        super().reply(status, body, kind, **h)
    def do_GET(s): print('GET', s.path, flush=True); super().do_GET()
    def do_POST(s):
        print('POST', s.path, flush=True)
        if s.path == '/register' and MODE == 'spot':
            c = json.loads(s.rfile.read(int(s.headers['Content-Length']))); n = 'app-' + secrets.token_hex(4); print('REGISTER', json.dumps(c), n, flush=True); L.CLIENTS[n] = {'name': c['client_name'], 'secret': None, 'back': Back(c['redirect_uris'])}
            return s.reply(201, {'client_id': n, **c})
        super().do_POST()
    def form(s): f = super().form(); print('FORM', json.dumps(f), flush=True); return f

if __name__ == '__main__': run('login.test', Login)
