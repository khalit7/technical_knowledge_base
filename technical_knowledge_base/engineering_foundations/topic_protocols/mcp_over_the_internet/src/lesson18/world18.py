"""The world of lesson 18: laptop, login server, calendar, one or more copies of the tool server, and assistant.test on the computer 'customer'. Everything else is ../../../src/world/netw.py."""
import base64, datetime as dt, hashlib, os, secrets, shlex, sys
from urllib.parse import parse_qsl, urlencode, urlsplit
sys.path.insert(0, '/world')
from netw import *
import pki
from cryptography.hazmat.primitives.asymmetric import ec
H = os.path.dirname(os.path.realpath(__file__)); ST = RUN + '/state'; TOOLS, CAL, LOGIN = 'https://tools.test/mcp', 'https://calendar.test', 'https://login.test'
class World18(World):
    def __init__(s, **tools): s.first = tools; super().__init__('login', 'calendar', 'customer', 'tools'); s.dns('assistant.test', '203.0.113.60', 300)
    def mine(s, c, file, port, name, *a): s.procs[name] = p = s.spawn(c, [PY, f'{H}/{file}', *a], log=f'{RUN}/log/{name}.log'); s.wait(c, port, None, p, name)
    def start_login(s, *mode): s.mine('login', 'login18.py', 443, 'login', *mode)
    def start_tools(s): s.tools(**s.first)
    def tools(s, name='tools', **o):
        for k in [k for k in s.procs if k == name or (name == 'tools' and (k.startswith('tools') or k == 'front of tools' or k == 'serve'))]: s.stop(k)
        s.mine('tools', 'tools18.py', o.get('port', 443), name, json.dumps(o))
    def start_customer(s):
        rk, k, now = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1()), dt.datetime.now(dt.timezone.utc).replace(microsecond=0)      # the world's authority has thrown its key away: a second one signs assistant.test
        open(RUN + '/pki/assistant.test.key', 'wb').write(pki.key_pem(k)); open(RUN + '/pki/assistant.test.pem', 'wb').write(pki.pem(pki.sign('assistant.test', k, 'World Root 2', rk, now - pki.DAY, now + 35 * pki.DAY, names=['assistant.test'])))
        open(pki.BUNDLE, 'ab').write(pki.pem(pki.sign('World Root 2', rk, 'World Root 2', rk, now - pki.DAY, now + 400 * pki.DAY, ca=True))); s.mine('customer', 'described.py', 443, 'assistant')
    def copies(s, n, **o):
        """n copies of the tool server behind nginx, which sends each request to the next one"""
        for k in [k for k in s.procs if k.startswith('tools') or k in ('front of tools', 'serve')]: s.stop(k)
        for i in range(n): s.tools(f'tools{i + 1}', port=8001 + i, tls=False, **o)
        s.front([8001 + i for i in range(n)])
    def own_server(s, code):
        """serve.py of the page (or a changed copy) on 127.0.0.1:8000, nginx with the certificate in front of it"""
        for k in [k for k in s.procs if k.startswith('tools') or k in ('front of tools', 'serve')]: s.stop(k)
        open(ST + '/serve.py', 'w').write(code); open(ST + '/verifier.py', 'w').write(open(H + '/verifier.py').read()); s.procs['serve'] = p = s.spawn('tools', [PY, ST + '/serve.py'], log=RUN + '/log/serve.log'); s.wait('tools', 8000, None, p, 'serve'); s.front([8000])
    def front(s, ports):
        open(ST + '/copies.conf', 'w').write(f'''worker_processes 1; pid {ST}/copies.pid; error_log {RUN}/log/copies_error.log; events {{ }}
http {{ log_format mcp '$http_mcp_method|$http_mcp_name|$status|$upstream_addr|$request_method'; access_log {RUN}/log/copies.log mcp;
  upstream copies {{ {' '.join(f'server 127.0.0.1:{p};' for p in ports)} }}
  server {{ listen 443 ssl; server_name tools.test; ssl_certificate {RUN}/pki/tools.test.pem; ssl_certificate_key {RUN}/pki/tools.test.key;
    location / {{ proxy_pass http://copies; proxy_http_version 1.1; proxy_set_header Host $host; proxy_set_header Connection ''; proxy_buffering off; }} }} }}''')
        open(RUN + '/log/copies.log', 'w').close(); s.procs['front of tools'] = p = s.spawn('tools', ['nginx', '-c', ST + '/copies.conf', '-g', 'daemon off;'], log=RUN + '/log/front.log'); s.wait('tools', 443, None, p, 'front')
    def taps(s, name='tools'): return [json.loads(l[4:]) for l in s.log(name).splitlines() if l.startswith('TAP ')]
    def said(s, name='tools'): return [l for l in s.log(name).splitlines() if not l.startswith('TAP ')]
unpack = lambda part: json.loads(base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)))
params = lambda u: dict(parse_qsl(urlsplit(u).query))
def ask(w, cmd, who='laptop', **env):
    """runs one curl; the page prints cmd, long values stand in variables of the shell"""
    o = w.run(who, 'cd /tmp; ' + ''.join(f'{k}={shlex.quote(v)}; ' for k, v in env.items()) + re.sub(r'\bcurl ', 'curl --http1.1 ', cmd)); return dict(cmd=cmd, out=o.out.replace('\r', ''), err=o.err, code=o.code)
def allow(w, url): r = ask(w, f"curl -si '{url}' -d name=ana -d password=demo-password -d choice=allow"); return next(l.split(' ', 1)[1] for l in r['out'].split('\n') if l.lower().startswith('location:'))
def token(w, resource=TOOLS, scope='tools.use', client='laptop-agent', back='http://127.0.0.1:9999/callback', secret=None):
    """an access token by the six steps of lesson 16; Ana types and allows"""
    v = secrets.token_urlsafe(32); q = dict(response_type='code', client_id=client, redirect_uri=back, scope=scope, resource=resource, state='s', code_challenge=base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('='), code_challenge_method='S256')
    c = params(allow(w, LOGIN + '/authorize?' + urlencode(q)))['code']; f = dict(grant_type='authorization_code', client_id=client, redirect_uri=back, code=c, code_verifier=v, resource=resource)
    return json.loads(ask(w, f"curl -s {LOGIN}/token " + (f'-u {client}:{secret} ' if secret else '') + f"-d '{urlencode(f)}'")['out'])['access_token']
def body(method, id=1, caps=None, **p): return json.dumps({'jsonrpc': '2.0', 'id': id, 'method': method, 'params': {**p, '_meta': {'io.modelcontextprotocol/protocolVersion': '2026-07-28', 'io.modelcontextprotocol/clientCapabilities': caps or {}}}}, separators=(',', ':'))
def post(w, method, url=TOOLS, head='', name=None, show=None, raw=None, who='laptop', **o):
    """one MCP message by hand with curl; the message stands in a file"""
    env = {k: o.pop(k) for k in ('TOKEN',) if k in o}; b = raw or body(method, **({'name': name} if name else {}), **o); open('/tmp/ask.json', 'w').write(b); n = name
    h = f" -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2026-07-28' -H 'Mcp-Method: {method}'" + (f" -H 'Mcp-Name: {n}'" if n else '') + (' -H "Authorization: Bearer $TOKEN"' if env else '') + (' ' + head if head else '')
    return dict(ask(w, f'curl -si {url} --json @ask.json{h}', who, **env), sent=b)
