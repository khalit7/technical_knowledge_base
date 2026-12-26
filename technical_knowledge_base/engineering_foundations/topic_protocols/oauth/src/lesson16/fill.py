"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_l16_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value) and @@H name@@ (ready-made HTML) filled in."""
import html, json, os, re, sys
from urllib.parse import unquote
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, F, R, S, I, ST, A, RE, L, SI, K, AS, FP, N, X, AW = (D[k] for k in ('password', 'flow', 'refuse', 'stolen', 'injected', 'state', 'agent', 'refresh', 'life', 'signin', 'kinds', 'assertion', 'fingerprint', 'nobody', 'box', 'agent_world'))
esc = lambda s: html.escape(s, quote=False); body = lambda r: r['out'].split('\n\n', 1)[1].strip() if r['out'].startswith('HTTP/') else r['out'].strip(); js = lambda r: json.loads(body(r)); status = lambda r: r['out'].split()[1]
cmds = lambda rs: '\n'.join(re.sub(r'  +', ' ', r['cmd']) for r in rs); outs = lambda rs: '\n'.join(body(r) for r in rs)
def head(r, *names): Z = r['out'].split('\n\n')[0].split('\n'); return '\n'.join([Z[0]] + [z for z in Z if z.split(':')[0] in names]) + '\n\n' + body(r)
short = lambda s: re.sub(r'eyJ[\w-]+\.[\w-]+\.[\w-]+', lambda m: m[0][:12] + '...', s); src = lambda f: open(f'{H}/{f}').read().rstrip(); pretty = lambda d: json.dumps(d, indent=2)
form = lambda q: '\n'.join(('  ' if i else '') + f'{k}={v}' + (' &' if i < len(q) - 1 else '') for i, (k, v) in enumerate(q.items())).replace('\n  ', '\n')
# what the text says about the runs, checked at each build
a, c, idt = F['asked'], F['content'], SI['content']
assert c['exp'] - c['iat'] == 300 == F['answer']['expires_in'] and c['aud'] == a['resource'] and FP['out'].strip() == a['code_challenge'] == FP['sent'] and F['header']['typ'] == 'at+jwt'
assert F['browser_got'] == dict(password=False, client_secret=False, code=True, verifier=False, access_token=False, refresh_token=False) and not F['app_got']['password'] and F['app_got']['code']
assert '"deleted": "14:00 doctor"' in P['password'][1]['out'] and 'changed' in P['password'][2]['out'] and 'wrong' in P['password'][3]['out'] and 'wrong' in P['token'][2]['out']
assert js(S['without'][1])['person'] == 'ana' and js(S['with_pkce'])['error'] == js(S['again'])['error'] == 'invalid_grant' and 'access_token' in js(S['agent']) and js(I['without'])['calendar of'] == 'ana' and 'does not fit' in body(I['with'])
assert [status(r) for k in ('careless', 'careful') for r in ST[k]] == ['200', '200', '400', '404'] and 'Ben reads' in A['crook'] and 'the agent brought' not in A['crook_after'] and A['good']['out'].startswith('200') and 'another login server answered' in A['check']['err']
assert [js(RE[k])['error'] for k in ('reuse', 'newest', 'code_then')] == ['invalid_grant'] * 3 and js(RE['second'])['refresh_token'] != RE['first']['refresh_token']
assert AW['out'].startswith('200') and F['request']['redirect_uri'] == F['asked']['redirect_uri'] and K['out'].count('accepted') == 6 and 'error=invalid_scope' in X['scope']['page']['to']
assert idt['aud'] == a['client_id'] and idt['nonce'] == SI['asked']['nonce'] and SI['header']['typ'] == 'JWT' and 'InvalidAudience' in SI['at_calendar']['out'] and status(R['app']) == '403' and N['content']['sub'] == 'nightly-backup' and N['device_content']['sub'] == 'ana' and 'refresh_token' not in N['program']['out']
T = [r['at'] for r in L['rows']]; ok = ['events' in r['out'] for r in L['rows']]; what = [r['what'] for r in L['rows']]; end2 = L['second_made_at'] + 300
assert what == ['first token'] * 3 + ['the app', 'Ana removes the app'] + ['second token'] * 3 + ['the app'] and ok == [True, True, False, False, False, True, True, False, False] and 'calendar of' in L['rows'][3]['out'] and 'connect_again' in L['rows'][8]['out'] and 'invalid_grant' in L['log'] and T[2] > 300 and T[7] > end2 > T[6]
crook = [z for z in A['crook'].splitlines() if z.startswith(('the agent', 'Ben reads'))]
lg = re.sub(r' \d+ upstream.*', '', F['log'])
OUT = {'password': cmds(P['password']), 'password out': outs(P['password']), 'with token': cmds(P['token']).replace(' -si ', ' -s '), 'with token out': outs(P['token']), 'log': lg,
       'page': body(F['steps'][1]), 'back': 'https://chat.test/callback\n' + '\n'.join(f'  {"&" if i else "?"}{k}={v}' for i, (k, v) in enumerate(F['back'].items())), 'exchange': form(F['request']), 'answer': short(pretty(F['answer'])), 'next': body(F['steps'][3]),
       'mismatch': R['address']['status'] + '\n\n' + body(R['address']), 'stolen': cmds(S['without']), 'stolen out': short(outs(S['without'])), 'pair': f"code_challenge = {a['code_challenge']}\ncode_verifier  = {F['request']['code_verifier']}",
       'fingerprint': FP['code'].rstrip(), 'fingerprint out': FP['out'].strip(), 'invalid': body(S['with_pkce']), 'crook': '\n'.join(crook), 'mixup': A['check']['err'].strip(), 'content': pretty(F['content']), 'write': F['write']['cmd'].replace(' -si ', ' -i '), 'write out': head(F['write'], 'WWW-Authenticate'),
       'audience': body(F['chat']), 'refresh': 'grant_type=refresh_token &\nrefresh_token=' + F['answer']['refresh_token'], 'reuse': body(RE['reuse']), 'id': pretty(idt), 'kinds': src('kinds.py'), 'with kind': re.search(r'def with_kind.*?return t', src('kinds.py'), re.S)[0], 'kinds out': K['out'].strip(), 'agent': src('agent.py'), 'agent out': A['good']['out'].strip(), 'assertion': src('assertion.py'), 'assertion out': AS['out'].strip()}
V = {'exp': str(c['exp']), 'iat': str(c['iat']), 'left': f"{end2 - T[4]:.0f}", 'made2': f"{L['second_made_at']:.0f}", 'end2': f'{end2:.0f}', 'user_code': js(N['device'])['user_code']}
rows = lambda Z: '\n'.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in Z); code = lambda s: f'<code>{esc(s)}</code>'
SAYS = {'response_type': 'I want a one-time code', 'client_id': 'who asks: the app', 'redirect_uri': 'where the answer is to go', 'scope': 'what I would like to do: read', 'resource': 'at which service', 'state': 'a random text for section 5', 'code_challenge': 'a fingerprint for section 6', 'code_challenge_method': 'how the fingerprint was made'}
said = lambda r: esc(js(r).get('hello') and 'hello, ' + js(r)['hello'] or js(r)['error']); sh = SI['shown']
life = [('the calendar gets the first access token', 'accepted'), ('the same one', 'accepted'), ('the same one', '<b>refused</b>, 401: it has run out'), ('the app uses its refresh token, then reads', 'accepted, with a second access token'), ('<b>Ana removes the app at the login server</b>', 'done'), ('the calendar gets the second access token', 'accepted'), ('the same one', '<b>accepted</b>'), ('the same one', '<b>refused</b>, 401: it has run out'), ('the app uses its refresh token', '<b>refused</b>: <code>invalid_grant</code>')]
HT = {'asked': rows([(code(k), code(v), SAYS[k]) for k, v in a.items()]),
      'state': rows([('does not compare <code>state</code>', '200, connected', code(body(ST['careless'][1]))), ('compares it', '<b>400</b>, "this answer belongs to a question from another browser"', '"no calendar is connected"')]),
      'life': '\n'.join(f'<tr><td class="n">{t:.0f} s</td><td>{w}</td><td>{r}</td></tr>' for t, (w, r) in zip(T, life)),
      'shown': rows([('Party\'s access token; only the signature and the login server are checked', code(SI['party']['aud']), '<b>' + said(sh['genuine_is_enough']) + '</b>'), ('the same token; the audience is checked too', code(SI['party']['aud']), said(sh['access'])), ('an ID token made for Party', code('party-app'), said(sh['id_of_party'])), ('the ID token made for the chat service', code('chat-app'), said(sh['id_of_chat']))])}
assert js(sh['genuine_is_enough'])['hello'] == 'ana' and 'error' in js(sh['access']) and 'error' in js(sh['id_of_party'])
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read(); x = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), x); x = re.sub(r'@@H ([^@]+)@@', lambda m: HT[m[1]], x); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: esc(V[m[1]]), x))
else:
    q = lambda k, *w: dict(status=X[k]['status'], body=short(X[k]['body'])[:110]) if 'status' in X[k] else dict(own='by' in X[k], status=X[k][w[0]]['status'], body=X[k][w[0]]['body'], err='error=invalid_scope' in (X[k]['page']['to'] or ''), to=(X[k]['allowed']['to'] or '').split('?')[0] or None, code='code=' in (X[k]['allowed']['to'] or ''))
    box = {k: q(k, 'page') for k in X}
    open(H + '/../parts/40_js_l16_data.js', 'w').write('// written by src/lesson16/fill.py from the recorded runs; do not edit by hand\nwindow.L16D=' + json.dumps(dict(box=box, ch=a['code_challenge'][:6], ve=F['request']['code_verifier'][:6], code=F['back']['code'][:10], user=V['user_code'], removed=T[4], end1=300, start2=round(L['second_made_at'], 1), end2=round(end2, 1)), separators=(',', ':')) + ';\n')
