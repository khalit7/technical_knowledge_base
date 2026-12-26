"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_l15_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value) and @@H name@@ (ready-made HTML) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, W, K, G, R, C, F, T, S, N, M, U, O, X, Z, Q, Y, G2, DE, AG = (D[k] for k in ('puzzle', 'stranger', 'key', 'log', 'revoke', 'cookie', 'forged', 'tamper', 'script', 'copies', 'mixture', 'speed', 'omitted', 'box', 'handed_on', 'browser', 'kinds', 'origin', 'decode', 'again'))
esc = lambda s: html.escape(s, quote=False); cmds = lambda rs: '\n'.join(r['cmd'] for r in rs); outs = lambda rs: '\n'.join(r['out'].strip() for r in rs)
status = lambda r: re.match(r'HTTP/1.1 (\d+)', r['out'])[1]; body = lambda r: r['out'].split('\n\n', 1)[1]
def head(r, *names): L = r['out'].split('\n'); return '\n'.join([L[0]] + [l for l in L if l.split(':')[0] in names])
cookie = head(C['login'], 'Set-Cookie').split('\n')[1]; both = lambda r: body(r) if 'HTTP/1.1' in r['out'] else r['out']
assert all('"known by"' in r['out'] for r in P['before']) and 'this cookie is not known' in P['after'][0]['out'] and '"known by": "signed token"' in P['after'][1]['out']
c = json.loads(P['content']); assert c['exp'] - c['iat'] == 600 and 60 <= P['logout_at'] < 62
t = json.loads(T['content']); assert t['exp'] - t['iat'] == 3 and T['signature_bytes'] == 32
name = re.search(r'login=([^;]+)', cookie)[1]; other = re.search(r'login=([^;]+)', C['twice'][0]['out'])[1]; assert len(name) == 22 and name != other and name in C['https']['err'] and 'Cookie' not in C['http']['err'] and '401' in C['http']['err']
assert [status(W[k]) for k in ('401', '200', '403', '404 bens', '404 none')] == ['401', '200', '403', '404', '404']
assert [('"for": "ana"' in F[k]['out']) for k in ('with_cookie', 'without', 'own')] == [True, False, True]
assert status(R[1]) == '204' and 'not known' in R[2]['out']; ok = lambda s: 'known by' in s
assert [ok(N[k]) for k in N] == [True, False, True, True, False, True]
assert [('ExpiredSignature' in m['out']) for m in M] == [False, False, True, False, False, False, False, True, False] and 'not_logged_in' in M[-1]['out']
assert '"name": "ben"' in Z['trusting']['out'] and 'nothing sent' in Z['usual']['out']
assert all('foreign_page' in G2[k]['out'] for k in ('foreign', 'null', 'missing')) and all('bought' in G2[k]['out'] for k in ('own', 'key')) and DE['out'] == T['header'] and 'not known' in AG['fingerprint_as_key']['out'] and ok(AG['cookie_after_keys_removed']['out'])
assert Y['kind.py, at+jwt'].startswith('accepted') and all(Y['kind.py, ' + k].endswith('not an access token') for k in ('JWT', 'logout+jwt')) and len(Q['cookies']) == 5 and {'strict', 'lax', 'none'} <= set(Q['runs']['own form, POST']['cookies'])
assert Q['script_reads'] == 'readable=1' and Q['browser'].startswith('Chromium 160.0.8195') and 'noword' in Q['runs']['foreign form, POST']['cookies'] and Q['runs']['foreign form, POST, cookies older than two minutes']['cookies'] == ['none'] and not Q['runs']['foreign script, POST']['answer_read']
assert Y['typ logout+jwt'].startswith('accepted') and Y['late and without aud'].startswith('MissingRequired') and Y['public half as HS256 secret'].startswith('InvalidKeyError')
src = lambda f: open(f'{H}/{f}').read().rstrip()
OUT = {'puzzle': cmds(P['after']), 'puzzle out': outs(P['after']), '401 cmd': W['401']['cmd'], '401': head(W['401'], 'WWW-Authenticate') + '\n\n' + body(W['401']),
       'key': cmds([K['right'], K['wrong']]), 'key out': outs([K['right'], K['wrong']]), 'prints': cmds(K['prints']), 'prints out': '\n'.join(p['out'].split()[0] for p in K['prints']),
       'log': cmds(G['asked']), 'log out': '\n'.join(l.split(' upstream')[0] for l in G['log']), 'revoke': cmds(R[1:]).replace('curl -si', 'curl -si', 1), 'revoke out': R[1]['out'].split('\n')[0] + '\n\n' + R[2]['out'],
       'login': C['login']['cmd'], 'login out': head(C['login'], 'Set-Cookie') + '\n\n' + body(C['login']), 'form': F['with_cookie']['cmd'] + '\n' + F['without']['cmd'], 'form out': outs([F['with_cookie'], F['without']]),
       'read code': src('read_token.py').replace('THE_TOKEN', T['token']), 'read out': S['read_token'].strip(), 'changed': json.loads(T['changed']['out'])['error']['message'], 'late': json.loads(T['late']['out'])['error']['message'],
       'checker code': src('checker.py'), 'checker out': S['checker'].strip(), 'handed': Z['trusting']['cmd'], 'handed out': Z['trusting']['out'], 'careful out': G2['foreign']['out'], 'decode': DE['cmd'], 'decode out': DE['out'], 'kind': src('kind.py'), 'careless code': src('careless.py'), 'careless out': S['careless'].strip()}
V = {'content': T['content'], 'set': cookie, 'name': name, 'iat': str(t['iat']), 'exp': str(t['exp']), 'hs': f"{U['HS256 check']:.0f}", 'es': f"{U['ES256 check']:.0f}", 'boxes': str(len(X['results'])), 'at': f"{P['logout_at']:.0f}"}
rows = lambda L: '\n'.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in L); yes = lambda s: 'accepted' if ok(s) else '<b>refused</b>'
what = {'new token': 'asks for a token, with the cookie', 'ask': 'asks with the token', 'ask, token over': 'asks with the same token', 'log out': 'logs out'}
def said(m): return 'gets one, good for 3 s' if '"token"' in m['out'] else 'accepted' if ok(m['out']) else 'done' if '204' in m['out'] else '<b>refused</b>: the token has run out' if 'Expired' in m['out'] else '<b>refused</b>: the login is gone'
h, p, s = T['token'].split('.')
HT = {'doors': rows([(f"<code>{esc(W[k]['cmd'].split('chat.test')[1].split(' ')[0])}</code>", 'nothing' if k == '401' else 'her key', f"<b>{status(W[k])}</b>", esc(json.loads(body(W[k])).get('error', {}).get('message') or 'title: ' + json.loads(body(W[k]))['title'])) for k in ('401', '200', '403', '404 bens', '404 none')]),
      'browser': rows([(f'<code>{n}</code>', *('comes' if n.lower() in Q['runs'][r]['cookies'] else '<b>stays away</b>' for r in ('foreign link, GET', 'foreign form, POST'))) for n in ('Strict', 'Lax', 'None')]),
      'token': f'<span class="h">{h}</span>.<span class="p">{p}</span>.<span class="s">{s}</span>',
      'copies': rows([('copy 1, where she logged in', yes(N['cookie at copy 1']), yes(N['token at copy 1'])), ('copy 2', yes(N['cookie at copy 2']), yes(N['token at copy 2'])), ('copy 1, switched off and on again', yes(N['cookie after a restart of copy 1']), yes(N['token after a restart of copy 1']))]),
      'mixture': rows([(f"{m['at']:.1f} s", what[m['what']], said(m)) for m in M])}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read(); x = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), x); x = re.sub(r'@@H ([^@]+)@@', lambda m: HT[m[1]], x); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: esc(V[m[1]]), x))
else:
    texts = sorted({r['says'] for r in X['results'].values()})
    open(H + '/../parts/40_js_l15_data.js', 'w').write('// written by src/lesson15/fill.py from the recorded runs; do not edit by hand\nwindow.L15D=' + json.dumps(dict(texts=texts, box={k: texts.index(r['says']) for k, r in X['results'].items()}, token=[h, p, s], login=name), separators=(',', ':')) + ';\n')
