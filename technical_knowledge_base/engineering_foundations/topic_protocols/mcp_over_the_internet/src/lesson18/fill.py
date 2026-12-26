"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_l18_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value) and @@H name@@ (ready-made HTML) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, R, HD, C, PT, F, K, B, O, L, X, S, E, Z9 = (D[k] for k in ('puzzle', 'remote', 'headers', 'copies', 'pointers', 'first', 'careless', 'back', 'origin', 'laptop', 'box', 'serve', 'edited', 'last'))
esc = lambda s: html.escape(s, quote=False); body = lambda r: r['out'].split('\n\n', 1)[1].strip() if r['out'].startswith('HTTP/') else r['out'].strip(); js = lambda r: json.loads(body(r)); status = lambda r: r['out'].split()[1]
wrapped = lambda s: s.replace(', error_description', ',\n  error_description').replace(', resource_metadata', ',\n  resource_metadata').replace(', scope=', ',\n  scope=')
def head(r, *names): Z = r['out'].split('\n\n')[0].split('\n'); return '\n'.join([Z[0]] + [wrapped(z) for z in Z if z.split(':')[0].lower() in names]) + '\n\n' + body(r)
short = lambda s: re.sub(r'eyJ[\w-]+\.[\w-]+\.[\w-]+', lambda m: m[0][:12] + '...', s); src = lambda f: open(f'{H}/{f}').read().rstrip(); pretty = lambda d: json.dumps(d, indent=2)
pick = lambda d, *k: {x: d[x] for x in k}; state = lambda s: re.sub(r'v1\.[\w-]{30,}', lambda m: m[0][:14] + '...', s); text = lambda r: js(r)['result']['content'][0]['text']
def res(r):                                                          # an MCP answer without the label of the server and without the second copy of the text
    d = js(r); [d['result'].pop(k, None) for k in ('_meta', 'structuredContent')] if 'result' in d else None; return state(json.dumps(d))
# what the text says about the runs, checked at each build
assert (status(P['at_calendar']), status(P['at_tools']), status(P['own']), status(P['tools_at_calendar'])) == ('200', '401', '200', '401') and P['content']['aud'] == 'https://calendar.test' and P['own_content']['aud'] == 'https://tools.test/mcp' and P['content']['sub'] == P['own_content']['sub'] and P['content']['iss'] == P['own_content']['iss']
assert [m['headers']['mcp-method'] for m in R['messages']] == ['server/discover', 'tools/list', 'tools/call'] and R['trips'] == [7] * 5 and all(r['last'] < r['ms'] - 60 for r in R['runs'])      # the seventh trip only closes the connection
assert [C[k]['ok'] for k in ('legacy 1', 'legacy 5', '2026-07-28 1', '2026-07-28 5')] == [20, 0, 20, 20] and C['legacy 5']['errors'] == ['SessionNotFoundError: Session not found']
assert status(HD['other']) == status(HD['missing']) == '400' and js(HD['other'])['error']['code'] == -32020 and status(PT['no']) == '401' and 'error=' not in PT['no']['out'].split('\n\n')[0]
assert text(K['default']) == 'look at the sky' == text(K['ana']) and status(K['scope']) == '403' and status(K['checked']) == '401' and status(K['calendar directly']) == '401' and js(K['pass on'])['result']['isError'] and K['own']['client_id'] == 'sky-tools'
assert text(B['second']).startswith('photo 1') and text(B['again']).startswith('photo 2') and all(js(B[k])['error']['code'] == -32602 and status(B[k]) == '200' for k in ('changed', 'other', 'own_keys')) and text(B['shared_key']).startswith('photo 1') and js(B['cannot'])['result']['resultType'] == 'input_required'
assert [status(O[a][b]) for a in ('on', 'off') for b in ('program', 'page', 'name')] == ['200', '403', '421', '200', '200', '200'] and [l.split()[-1] for l in L['out'].splitlines() if 'token for' not in l] == ['200', '200', '200', '401'] and 'bearer tokens are not checked against `resource_server_url`' in L['warns'] and 'will default to True in 3.0' in L['warns']
assert F['wish']['resource'] == 'https://tools.test/mcp' and F['out'].split() == ['look_at_sky', 'next_event', 'take_photo', 'blue'] and json.loads(next(l for l in F['login'] if l.startswith('READ')).split(' ', 2)[2]) == js(PT['about'])
assert [status(S[k]) for k in ('good', 'calendar', 'none', 'page', 'no list', 'open page', 'open name')] == ['200', '401', '401', '403', '421', '200', '200'] and S['client']['out'].strip() == 'blue' and S['direct'] == 7 and E['spot']['out'] == F['out'] and 'REGISTER' in E['spot']['log'][0] and 'PreRegistrationRequiredError' in E['none']['err']
assert [status(S['odd'][k]) for k in ('no scope', 'no client_id', 'list with me', 'list without me', 'empty list', 'no aud')] == ['403', '200', '200', '401', '401', '401'], {k: status(v) for k, v in S['odd'].items()}
assert js(B['no'])['result']['resultType'] == 'complete' and 'photo' in text(B['no'])
assert [status(r) for r in S['kinds'].values()] == ['200'] * 3 + ['401'] * 3
assert [status(r) for r in Z9['aud'].values()] == ['200', '401', '401', '401'] and [status(Z9[k]) for k in ('forgotten', 'forgotten, no switch', 'page let in', 'options, login', 'options, no login')] == ['401', '200', '200', '401', '405'] and 'access-control' not in (Z9['options, login']['out'] + Z9['options, no login']['out']).lower() and [text(r) for r in Z9['once']] == ['photo taken', 'already done', 'photo taken']
assert K['party']['sub'] == K['own']['sub'] == 'ana' and K['party']['aud'] == 'https://party.test' and max(abs(c - R['last'] - 51) for c in R['cold']) < 6
m = R['messages'][2]; h = m['headers']; b = json.loads(m['body']); b['params'].pop('_meta')
req = 'POST /mcp HTTP/1.1\nhost: tools.test\n' + '\n'.join(f'{k}: {short(h[k])}' for k in ('accept', 'content-type', 'mcp-protocol-version', 'mcp-method', 'mcp-name', 'authorization')) + '\n\n' + json.dumps(b)
asm = js(PT['login']); aa = [r for r in R['runs'] if r['last'] == R['last']][0]['rows']; dns = [r['t'] for r in aa if r['proto'] == 'DNS' and r['frm'] == 'resolver']
AU = src('audience.py')
sw = '''auth = AuthSettings(
    issuer_url="https://login.test",
    resource_server_url="https://tools.test/mcp",    # my own address
    validate_token_resource=True,        # question 4; off without this
    required_scopes=["tools.use"],       # question 5
)
mcp = MCPServer("sky-tools", auth=auth,
    token_verifier=Verifier())          # questions 1 to 3'''
b2 = json.loads(B['second']['sent']); b2['params'].pop('_meta'); second = state(pretty(b2))
NG = '''location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header Connection "";   # no "Connection: close" to serve.py
    proxy_buffering off;
}'''
OUT = {'cal token': pretty(pick(P['content'], 'iss', 'sub', 'aud', 'scope')), 'puzzle cal cmd': P['at_calendar']['cmd'], 'puzzle cal': head(P['at_calendar']), 'puzzle tools': head(P['at_tools'], 'www-authenticate'), 'request': req, 'no': head(PT['no'], 'www-authenticate'),
       'prm': pretty(pick(js(PT['tools']), 'resource', 'authorization_servers', 'scopes_supported')), 'asm': pretty(pick(asm, 'issuer', 'authorization_endpoint', 'token_endpoint', 'code_challenge_methods_supported')), 'assistant': src('assistant.py'), 'assistant out': F['out'].strip(), 'page': F['browser'][1][1].split('\n\n', 1)[1].strip(),
       'own token': pretty(pick(P['own_content'], 'iss', 'sub', 'aud', 'scope')), 'log line': P['said'][0], 'careless': res(K['default']), 'switch': sw, 'audience out': L['out'].strip(), 'audience': AU, 'pass on': text(K['pass on']), 'about': pretty(js(PT['about'])),
       'ask back': state(pretty({k: v for k, v in js(B['first'])['result'].items() if k != '_meta'})), 'state bad': json.dumps(js(B['other'])['error']), 'twice': 'step 3:  ' + text(B['second']) + '\nstep 5:  ' + text(B['again']), 'mismatch': head(HD['other']), '403': head(X['tools later read right'], 'www-authenticate').split('\n\n')[0], 'ask second': second, 'serve': src('serve.py'), 'verifier': src('verifier.py'), 'nginx': NG}
V = {'last': f"{R['last']:.0f}", 'rest': f"{round(R['last']) - 480}", 'aaaa': f'{dns[1] - dns[0]:.0f}'}
rows = lambda Z: '\n'.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in Z); code = lambda s: f'<code>{esc(s)}</code>'; w = F['wish']; n = lambda k: f"{C[k]['ok']} of {C[k]['of']}"
WISH = {'client_id': 'the assistant\'s own (section 6)', 'redirect_uri': 'the assistant\'s own: back to this laptop (<code>cimd</code>: section 6)', 'scope': 'the tool server\'s description', 'resource': '<b>the tool server\'s description</b>', 'state': 'random, against foreign answers', 'code_challenge': 'the fingerprint of PKCE'}
says = {'initialize': '<code>initialize</code>: we begin', 'notifications/initialized': '"we have begun"', 'tools/call': '<b><code>tools/call</code></b>: look at the sky'}
old = [((says[json.loads(t['body'])['method']] if t['body'] else {'GET': 'GET: is there anything for me?', 'DELETE': 'DELETE: we are done'}[t['request'].split()[0]]), i + 1, f"200, with <code>mcp-session-id</code>" if t['status'] == 200 else f"{t['status']}, Session not found") for i, t in enumerate(C['legacy 5']['taps'])]
ok = lambda r, good, bad: f'{status(r)}, {good}' if status(r) == '200' else f'<b>{status(r)}</b>, {bad}'
order = [('assistant', 'tools.test', 'POST /mcp, <code>server/discover</code>', '401, with the pointer'), ('assistant', 'tools.test', 'GET /.well-known/oauth-protected-resource/mcp', 'who are you, whom do you trust?'), ('assistant', 'login.test', 'GET /.well-known/oauth-authorization-server', 'how does one log in?'), ('browser', 'login.test', 'GET /authorize?...', 'the wish, with <code>resource</code>'), ('login.test', 'assistant.test', 'GET /client.json', 'who is this client?'), ('browser', 'login.test', 'POST /authorize?...', 'Ana types and allows; back comes the code'), ('browser', 'assistant (127.0.0.1)', 'GET /cimd/callback?...', 'brings the code'), ('assistant', 'login.test', 'POST /token', 'code and verifier against the access token'), ('assistant', 'tools.test', 'POST /mcp, <code>server/discover</code>', 'now with the token'), ('tools.test', 'login.test', 'GET /keys', 'the public key, to check the signature'), ('assistant', 'tools.test', 'POST /mcp, <code>tools/list</code>', 'the three tools'), ('assistant', 'tools.test', 'POST /mcp, <code>tools/call</code>', 'blue')]
assert [t['request'] for t in F['tools']] == ['POST /mcp', 'GET /.well-known/oauth-protected-resource/mcp'] + ['POST /mcp'] * 3 and [l.split('?')[0].split(' {')[0] for l in F['login'] if not l.startswith('FORM')] == ['GET /.well-known/oauth-authorization-server', 'GET /authorize', 'READ https://assistant.test/client.json', 'POST /authorize', 'POST /token', 'GET /keys']
HT = {'copies': rows([('the older generation, 2025-11-25', n('legacy 1'), f"<b>{n('legacy 5')}</b>"), ('the present one, 2026-07-28', n('2026-07-28 1'), n('2026-07-28 5'))]).replace('<td>20 of', '<td class="n">20 of').replace('<td><b>0', '<td class="n"><b>0'), 'old log': rows(old), 'wish': rows([(code(k), code(w[k] if len(w[k]) < 44 else w[k][:16] + '...'), t) for k, t in WISH.items()]),
      'both': rows([(code('https://calendar.test'), ok(P['at_calendar'], 'her events', ''), ok(P['at_tools'], '', 'refused')), (code('https://tools.test/mcp'), ok(P['tools_at_calendar'], '', 'refused'), ok(P['own'], 'the list of tools', ''))]),
      'origin': rows([('a program (no <code>Origin</code>)', ok(O['on']['program'], 'blue', ''), ok(O['off']['program'], 'blue', '')), ('a page of <code>news.test</code>', ok(O['on']['page'], '', 'Invalid Origin header'), ok(O['off']['page'], 'blue', ''))]),
      'serve': rows([('a good token for the calendar', ok(S['calendar'], '', 'question 4')), ('<code>transport_security=names</code> left out; a good token', ok(S['no list'], '', body(S['no list']))), ('left out, and <code>host="0.0.0.0"</code>; a good token and <code>Origin: https://news.test</code>', ok(S['open page'], 'blue: nobody looks at it', ''))]),
      'serve more': rows([('a good token for this server', ok(S['good'], 'blue', '')), ('no token', ok(S['none'], '', 'with the pointer')), ('a good token and <code>Origin: https://news.test</code>', ok(S['page'], '', body(S['page']))), ('a token without a scope', ok(S['odd']['no scope'], '', 'question 5')), ('<code>names</code> left out; no token', ok(S['no list, no token'], '', 'with the pointer')), ('<code>names</code> left out; the description under <code>.well-known</code>', ok(S['no list, description'], 'as before', ''))]),
      'host': rows([('from a program', ok(O['on']['program'], 'blue', '')), ('with <code>Origin: https://news.test</code>', ok(O['on']['page'], '', body(O['on']['page']))), ('with <code>Host: news.test:8000</code>', ok(O['on']['name'], '', body(O['on']['name'])))]), 'run': rows(order)}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read(); x = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), x); x = re.sub(r'@@H ([^@]+)@@', lambda m: HT[m[1]], x); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: esc(V[m[1]]), x))
else:
    auth = lambda r: next((l.split(': ', 1)[1] for l in r['out'].split('\n') if l.startswith('www-authenticate')), '')
    box = {k: dict(status=int(status(r)), auth=auth(r), said=(r.get('said') or [''])[0]) for k, r in X.items() if k.count(' ') == 3}; assert len(box) == 16
    open(H + '/../parts/40_js_l18_data.js', 'w').write('// written by src/lesson18/fill.py from the recorded runs; do not edit by hand\nwindow.L18D=' + json.dumps(dict(box=box, event=text(K['default']), state=B['state'][:9], session=C['legacy 5']['taps'][0]['back']['mcp-session-id'][:4]), separators=(',', ':')) + ';\n')
