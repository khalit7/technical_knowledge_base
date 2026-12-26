"""Every run that lesson 18 quotes. sh lesson18/run.sh [names]: writes out/<name>.json and prints it."""
import statistics
import jwt
from world18 import *
def capture_client(w, t):
    cap = w.capture('laptop', filt='tcp or udp'); o = w.run('laptop', [PY, H + '/with_token.py', t]); rows = cap.stop(); return o, rows
def puzzle(w):
    """a token for the calendar, shown to the calendar and to the tool server; the tool server's token at the calendar"""
    w.tools(audience=True, scope='tools.use'); c, t = token(w, CAL, 'calendar.read'), token(w); h = '-H "Authorization: Bearer $TOKEN"'
    r = dict(content=unpack(c.split('.')[1]), at_calendar=ask(w, f'curl -si {CAL}/events {h}', TOKEN=c), at_tools=post(w, 'tools/list', TOKEN=c)); time.sleep(.2); r['said'] = w.said()
    return dict(r, own=post(w, 'tools/list', TOKEN=t), own_content=unpack(t.split('.')[1]), tools_at_calendar=ask(w, f'curl -si {CAL}/events {h}', TOKEN=t))
def remote(w):
    """the SDK's client with a token: every packet, five times; what the server received"""
    def go():
        w.resolver('flush_zone .'); w.run('laptop', 'dig +short tools.test'); o, rows = capture_client(w, t); assert o.out.strip() == 'blue', str(o); t0 = next(x['t'] for x in rows if x['frm'] == 'laptop'); return rows, [x for x in rows if x['data'] > 0][-1]['t'] - t0
    R, cold = [], []
    for i in range(5):                                         # a tool server that has just been started: at the first access token it fetches the login server's public key (which stands beside it: 0.03 ms away)
        w.tools(audience=True, scope='tools.use'); t = token(w); cold.append(go()[1])
    for i in range(5): n = len(w.taps()); rows, last = go(); R.append(dict(count(rows), last=last, rows=[{k: r[k] for k in ('t', 'frm', 'to', 'proto', 'bytes', 'data', 'what')} for r in rows]))
    time.sleep(.2); return dict(runs=R, last=statistics.median(x['last'] for x in R), cold=cold, trips=[x['trips'] for x in R], messages=w.taps()[n:])
def headers(w):
    """one call by hand; then the header names one tool and the body another; then a header is missing"""
    w.tools(login=False); a = dict(arguments={'city': 'Cairo'}); two = body('tools/call', name='take_photo', caps={'elicitation': {}}, **a)
    return dict(good=post(w, 'tools/call', name='look_at_sky', raw=body('tools/call', name='look_at_sky', **a)), other=post(w, 'tools/call', name='look_at_sky', raw=two), missing=post(w, 'tools/call', name='', raw=two), version=post(w, 'tools/list', head="-H 'MCP-Protocol-Version: 1900-01-01'"))
OLD = '''
import asyncio, json, sys
from mcp import Client
async def one(mode):
    try:
        async with Client('https://tools.test/mcp', mode=mode, read_timeout_seconds=5) as c: return (await c.call_tool('look_at_sky', {'city': 'Cairo'})).content[0].text
    except BaseException as e:
        while isinstance(e, BaseExceptionGroup) and len(e.exceptions) == 1: e = e.exceptions[0]
        return f'{type(e).__name__}: {e}'
async def main(): print(json.dumps([await one(sys.argv[1]) for _ in range(int(sys.argv[2]))]))
asyncio.run(main())
'''
def copies(w):
    """one and five copies behind nginx, both generations, twenty calls each"""
    R = {}
    for mode, n in (('legacy', 1), ('legacy', 5), ('2026-07-28', 1), ('2026-07-28', 5)):
        w.copies(n, login=False); o = w.run('laptop', [PY, '-c', OLD, mode, '1'], timeout=120); time.sleep(.2); log = open(RUN + '/log/copies.log').read().splitlines(); first = [t for i in range(n) for t in w.taps(f'tools{i + 1}')]
        o = w.run('laptop', [PY, '-c', OLD, mode, '20'], timeout=200); a = json.loads(o.out); R[f'{mode} {n}'] = dict(ok=sum(x == 'blue' for x in a), of=len(a), errors=sorted({x for x in a if x != 'blue'}), first=log, taps=first if n == 5 and mode == 'legacy' else None)
        if (mode, n) == ('2026-07-28', 5): R['log'] = open(RUN + '/log/copies.log').read().splitlines()[-10:]
    return R
def pointers(w):
    """no token; the two descriptions"""
    w.tools(audience=True, scope='tools.use')
    return dict(no=post(w, 'tools/list'), tools=ask(w, 'curl -s https://tools.test/.well-known/oauth-protected-resource/mcp'), login=ask(w, 'curl -s https://login.test/.well-known/oauth-authorization-server'), about=ask(w, 'curl -s https://assistant.test/client.json'))
BROWSER = r'''#!/opt/venv/bin/python
# plays the browser and Ana: opens the address, reads the page, types name and password, presses Allow, goes back to the program
import re, subprocess, sys, json
seen = []
def go(url, *more):
    o = subprocess.run(['curl', '-si', '--http1.1', *more, url], capture_output=True, text=True).stdout.replace('\r', ''); seen.append([url, o]); return next((l.split(' ', 1)[1] for l in o.split('\n') if l.lower().startswith('location:')), None)
wish = go(sys.argv[1]); go(wish); back = go(wish, '-d', 'name=ana', '-d', 'password=demo-password', '-d', 'choice=allow'); go(back); json.dump(seen, open('/tmp/browser.json', 'w'))
'''
def first(w):
    """the SDK's client with BrowserAuth: from no token to the first answer; every request at both servers"""
    w.stop('login'); w.start_login(); w.tools(audience=True, scope='tools.use'); open('/tmp/browser', 'w').write(BROWSER); os.chmod('/tmp/browser', 0o755)
    cap = w.capture('laptop', filt='tcp or udp'); t0 = time.time(); o = w.run('laptop', f'BROWSER=/tmp/browser {PY} {H}/assistant.py'); rows = cap.stop(); time.sleep(.3); seen = json.load(open('/tmp/browser.json')) if os.path.exists('/tmp/browser.json') else print(o) or w.taps() and sys.exit(1)
    return dict(out=o.out, err=o.err, tools=w.taps(), login=[l for l in w.log('login').splitlines() if l.split(' ')[0] in ('GET', 'POST', 'FORM', 'READ')], browser=[[u, x[:900]] for u, x in seen], wish=params(seen[1][0]), ms=round((time.time() - t0) * 1000), count=count(rows))
def careless(w):
    """a token for Party at the tool server, whose tool next_event uses the tool server's own token for Ana's calendar"""
    own = token(w, CAL, 'calendar.read', 'sky-tools', 'https://tools.test/callback', 'demo-sky-tools-secret-not-real'); json.dump({'ana': own}, open(ST + '/own_tokens.json', 'w'))
    p = token(w, 'https://party.test', 'guests.read', 'party-app', 'https://party.test/callback', 'demo-party-secret-not-real'); R = dict(party=unpack(p.split('.')[1]), own=unpack(own.split('.')[1])); call = lambda t: post(w, 'tools/call', name='next_event', arguments={}, TOKEN=t)
    for k, o in dict(default={}, scope={'scope': 'tools.use'}, checked={'audience': True}).items(): w.tools(**o); R[k] = call(p); time.sleep(.2); R[k + ' said'] = w.said()
    R['ana'] = call(token(w)); R['calendar directly'] = ask(w, f'curl -si {CAL}/events -H "Authorization: Bearer $TOKEN"', TOKEN=p)
    w.tools(audience=True, pass_on=True); R['pass on'] = call(token(w)); return R
def back(w):
    """a tool that asks back: first answer, the retry, the state changed, shown by another person's program, used twice, and with a second copy"""
    key = 'a-demo-key-of-32-characters-or-more'; w.tools(login=False, key=key); caps = {'elicitation': {'form': {}}}; a = dict(name='take_photo', arguments={'city': 'Cairo'}, caps=caps); yes = {'sure': {'action': 'accept', 'content': {'yes': True}}}
    one = post(w, 'tools/call', **a); s = json.loads(one['out'].split('\n\n', 1)[1])['result']['requestState']; bad = s[:40] + ('A' if s[40] != 'A' else 'B') + s[41:]; go = lambda st, id=2, **o: post(w, 'tools/call', id=id, **{**a, **o}, inputResponses=yes, requestState=st)
    R = dict(first=one, state=s, second=go(s), again=go(s, 3), changed=go(bad), other=go(s, arguments={'city': 'Berlin'}), no=post(w, 'tools/call', id=2, **a, inputResponses={'sure': {'action': 'decline'}}, requestState=s), cannot=post(w, 'tools/call', **{**a, 'caps': {}}))
    for k, o in dict(own_keys={}, shared_key={'key': key}).items():
        w.copies(2, login=False, **o); one = post(w, 'tools/call', **a); R[k] = go(json.loads(one['out'].split('\n\n', 1)[1])['result']['requestState'])
    return R
def origin(w):
    """a tool server on the laptop itself, at 127.0.0.1, with the SDK's settings; asked by a program, by a foreign page, under a foreign name; then with the check switched off"""
    R = {}
    for k, sec in dict(on='', off=', transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False)').items():
        code = f"from mcp.server import MCPServer\nfrom mcp.server.transport_security import TransportSecuritySettings\nmcp = MCPServer('sky-tools', version='1.0.0')\n@mcp.tool()\ndef look_at_sky(city: str) -> str:\n    'Look at the sky above a city and say its colour.'\n    return 'blue'\nmcp.run('streamable-http', host='127.0.0.1', port=8000{sec})"
        w.procs['here'] = p = w.spawn('laptop', [PY, '-c', code], log=RUN + '/log/here.log'); w.wait('laptop', 8000, None, p, 'here'); u = 'http://127.0.0.1:8000/mcp'; a = dict(name='look_at_sky', arguments={'city': 'Cairo'})
        R[k] = dict(program=post(w, 'tools/call', u, **a), page=post(w, 'tools/call', u, head="-H 'Origin: https://news.test'", **a), name=post(w, 'tools/call', u, head="-H 'Host: news.test:8000'", **a)); R[k]['listens'] = w.run('laptop', 'ss -Hltn').out; w.stop('here')
    return R
def laptop(w): o = w.run('laptop', f'cd /tmp; {PY} -W ignore {H}/audience.py'); v = w.run('laptop', f'cd /tmp; {PY} {H}/audience.py'); return dict(out=o.out, err=o.err, warns=subprocess.run([PY, H + '/audience.py'], capture_output=True, text=True).stderr)
def edited(w):
    """assistant.py without the line client_metadata_url, as the page tells a reader: at a login server that lets apps register on the spot, and at one that knows neither way"""
    code = open(H + '/assistant.py').read(); line = '    client_metadata_url="https://assistant.test/client.json",\n'; assert code.count(line) == 1; open('/tmp/edited.py', 'w').write(code.replace(line, '')); open('/tmp/browser', 'w').write(BROWSER); os.chmod('/tmp/browser', 0o755); w.tools(audience=True, scope='tools.use'); R = {}
    for m in ('spot', 'none'): w.stop('login'); w.start_login(m); w.tools(audience=True, scope='tools.use'); o = w.run('laptop', f'BROWSER=/tmp/browser {PY} /tmp/edited.py'); R[m] = dict(out=o.out, err=o.err[-900:], log=[l for l in w.log('login').splitlines() if 'REGISTER' in l][-1:])
    w.stop('login'); w.start_login(); return R
def serve(w):
    """serve.py of the page behind nginx; then without the list of names; then open to all addresses without settings"""
    code = open(H + '/serve.py').read(); a = dict(name='look_at_sky', arguments={'city': 'Cairo'}); part = ',\n        transport_security=names)'; assert code.count(part) == 1; w.own_server(code); t = token(w); c = token(w, CAL, 'calendar.read')
    page = "-H 'Origin: https://news.test'"; other = "-H 'Host: news.test'"; R = dict(good=post(w, 'tools/call', TOKEN=t, **a), calendar=post(w, 'tools/call', TOKEN=c, **a), none=post(w, 'tools/call', **a), page=post(w, 'tools/call', TOKEN=t, head=page, **a), client=dict(out=w.run('laptop', [PY, H + '/with_token.py', t]).out), direct=ask(w, 'curl -s -m 3 http://tools.test:8000/mcp')['code'])
    key = open(ST + '/login.key').read(); base = unpack(t.split('.')[1]); cut = lambda *k: {x: v for x, v in base.items() if x not in k}; R['odd'] = {}
    for k, c2 in {'no scope': cut('scope'), 'no client_id': cut('client_id'), 'list with me': {**base, 'aud': [CAL, TOOLS]}, 'list without me': {**base, 'aud': [CAL]}, 'empty list': {**base, 'aud': []}, 'no aud': cut('aud')}.items(): R['odd'][k] = post(w, 'tools/call', TOKEN=jwt.encode(c2, key, 'ES256', {'typ': 'at+jwt', 'kid': 'login-1'}), **a)
    R['kinds'] = {str(k): post(w, 'tools/call', TOKEN=jwt.encode(base, key, 'ES256', {'typ': k, 'kid': 'login-1'}), **a) for k in ('at+jwt', 'application/at+JWT', 'AT+JWT', 'JWT', 'logout+jwt', None)}
    w.own_server(code.replace(part, ')')); R['no list'] = post(w, 'tools/call', TOKEN=t, **a); R['no list, no token'] = post(w, 'tools/call', **a); R['no list, description'] = ask(w, 'curl -si https://tools.test/.well-known/oauth-protected-resource/mcp'); w.own_server(code.replace(part, ')').replace('127.0.0.1', '0.0.0.0')); R['open page'] = post(w, 'tools/call', TOKEN=t, head=page, **a); R['open name'] = post(w, 'tools/call', 'http://tools.test:8000/mcp', TOKEN=t, head=other, **a); return R
def last(w):
    """a verifier that forgets the audience; other spellings of the address; the browser's question beforehand (OPTIONS) with that page's site allowed; a tool that takes each state only once"""
    code = open(H + '/serve.py').read(); a = dict(name='look_at_sky', arguments={'city': 'Cairo'}); w.own_server(code); t = token(w); key = open(ST + '/login.key').read(); base = unpack(t.split('.')[1]); R = dict(aud={})
    for u in ('https://tools.test/mcp', 'https://tools.test/mcp/', 'https://tools.test', 'https://tools.test/other'): R['aud'][u] = post(w, 'tools/call', TOKEN=jwt.encode({**base, 'aud': u}, key, 'ES256', {'typ': 'at+jwt', 'kid': 'login-1'}), **a)
    imp = next(l for l in code.splitlines() if l.startswith('from verifier')); forget = code.replace(imp, 'from verifier import Verifier as V\nclass Verifier(V):\n    async def verify_token(s, t):\n        a = await super().verify_token(t); return a and a.model_copy(update={"resource": None})'); w.own_server(forget); R['forgotten'] = post(w, 'tools/call', TOKEN=t, **a)
    sw = next(l for l in code.splitlines() if 'validate_token_resource' in l) + '\n'; w.own_server(forget.replace(sw, '')); R['forgotten, no switch'] = post(w, 'tools/call', TOKEN=t, **a)
    ask_first = "curl -si -X OPTIONS https://tools.test/mcp -H 'Origin: https://news.test' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type,authorization'"; let = code.replace('allowed_hosts=["tools.test"]', 'allowed_hosts=["tools.test"], allowed_origins=["https://news.test"]'); assert let != code
    w.own_server(let); R['page let in'] = post(w, 'tools/call', TOKEN=t, head="-H 'Origin: https://news.test'", **a); R['options, login'] = ask(w, ask_first)
    i, j = let.index(', token_verifier'), let.index('required_scopes=["tools.use"]))'); w.own_server(let[:i] + ')' + let[j + len('required_scopes=["tools.use"]))'):]); R['options, no login'] = ask(w, ask_first)
    once = """import secrets
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult
mcp = MCPServer("sky-tools"); used = set()
@mcp.tool()
def take_photo(city: str, ctx: Context) -> str | InputRequiredResult:
    if not ctx.input_responses: return InputRequiredResult(input_requests={"sure": ElicitRequest(params=ElicitRequestFormParams(message="Take it?", requested_schema={"type": "object", "properties": {"yes": {"type": "boolean"}}}))}, request_state=secrets.token_hex(8))
    if ctx.request_state in used: return "already done"
    used.add(ctx.request_state); return "photo taken"
mcp.run("streamable-http", host="127.0.0.1", port=8000, transport_security=TransportSecuritySettings(allowed_hosts=["tools.test"]))
"""
    imports = [l for l in open(H + '/tools18.py').read().splitlines() if 'import' in l and 'ElicitRequest' in l]; once = once.replace('from mcp_types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult', imports[0] if imports else ''); w.own_server(once)
    p = dict(name='take_photo', arguments={'city': 'Cairo'}, caps={'elicitation': {'form': {}}}); yes = {'sure': {'action': 'accept', 'content': {'yes': True}}}; state = lambda: json.loads(post(w, 'tools/call', **p)['out'].split('\n\n', 1)[1])['result']['requestState']; one, two = state(), state(); go = lambda st, n: post(w, 'tools/call', id=n, **p, inputResponses=yes, requestState=st)
    R['once'] = [go(one, 2), go(one, 3), go(two, 4)]; return R
RUNS = dict(puzzle=puzzle, remote=remote, headers=headers, copies=copies, pointers=pointers, careless=careless, back=back, origin=origin, laptop=laptop, serve=serve, last=last, first=first, edited=edited)      # the last two restart the login server, which then has a new key
if __name__ == '__main__':
    with World18(audience=True, scope='tools.use') as w:
        for n in sys.argv[1:] or RUNS: r = RUNS[n](w); json.dump(r, open(f'/out/{n}.json', 'w'), indent=1); print('=====', n); print(json.dumps(r, indent=1)[:6000])
