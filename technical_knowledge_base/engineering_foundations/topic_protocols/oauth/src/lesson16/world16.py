"""The world with the login server, the calendar and the chat service of this lesson, and prize.test: with World16() as w. Everything else is ../../../src/world/netw.py."""
import base64, os, sys
sys.path.insert(0, '/world')
from netw import *
import pki
H = os.path.dirname(os.path.realpath(__file__)); ST = RUN + '/state'
class World16(World):
    def __init__(s, **k):
        os.makedirs(ST, exist_ok=True); s.reset(); s.login(); s.app()
        super().__init__('front', 'app', 'login', 'calendar', 'painter', **k); s.dns('prize.test', '203.0.113.32', 300)
    def reset(s): json.dump({'ana': 'demo-login-word', 'ben': 'demo-login-word-2'}, open(ST + '/people.json', 'w'))
    def login(s, **o): json.dump(dict(dict(pkce=True, code_life=60, life=300), **o), open(ST + '/login16.json', 'w'))
    def app(s, **o): json.dump(dict(dict(state=True, pkce=True, idtoken=True), **o), open(ST + '/app16.json', 'w'))
    def mine(s, c, file, port, name):
        s.procs[name] = p = s.spawn(c, [PY, f'{H}/{file}'], log=f'{RUN}/log/{name}.log'); s.wait(c, port, None, p, name)
    def start_login(s): s.mine('login', 'login16.py', 443, 'login')
    def start_calendar(s): s.mine('calendar', 'calendar16.py', 443, 'calendar')
    def start_app(s): s.mine('app', 'service16.py', 8000, 'app')
    def start_painter(s):
        import datetime as dt; from cryptography.hazmat.primitives.asymmetric import ec
        rk, k, now = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1()), dt.datetime.now(dt.timezone.utc).replace(microsecond=0)      # the world's authority has thrown its key away: a second one signs prize.test
        open(RUN + '/pki/prize.test.key', 'wb').write(pki.key_pem(k)); open(RUN + '/pki/prize.test.pem', 'wb').write(pki.pem(pki.sign('prize.test', k, 'World Root 2', rk, now - pki.DAY, now + 35 * pki.DAY, names=['prize.test'])))
        open(pki.BUNDLE, 'ab').write(pki.pem(pki.sign('World Root 2', rk, 'World Root 2', rk, now - pki.DAY, now + 400 * pki.DAY, ca=True))); s.mine('painter', 'crook16.py', 443, 'prize')
unpack = lambda part: json.loads(base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)))
