"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_l7_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@V name@@ (a value) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
T, C, K, E, O, S, B, X = (D[k] for k in ('toy', 'chain', 'copied', 'errors', 'off', 'stolen', 'both', 'box'))
clean = lambda s: re.sub(r' \(_ssl\.c:\d+\)', '', s)                     # the page says that this place in Python's source is left out
why = lambda s: clean(s).split('certificate verify failed: ')[-1].split('] ')[-1].rstrip('.')
steps = {'openssl genpkey': 'a new pair, on the curve P-256', 'openssl pkey': 'its public half', 'printf blue': 'the message', 'openssl dgst -sha256 -sign': 'hash it and sign', 'openssl dgst -sha256 -verify': 'check with the public half', 'printf pink': 'somebody changes the message'}
def commented(s):
    c = next(v for k, v in steps.items() if s['cmd'].startswith(k)); return f"# {c}\n{s['cmd']}"
ans = [s['out'] for s in T['steps'] if s['out']]; assert ans[0] == 'Verified OK' and ans[1].split('\n')[0] == 'Verification failure' and len(ans) == 2
log = O['verify=False']['impostor'].split('\n'); key = next(l for l in log if l.startswith('Authorization')); q = log[-1]; assert q.startswith('{"question"')
OUT = {'copied': clean(K['copied certificate, own key']['python']), 'sign steps': '\n'.join(commented(s) for s in T['steps']), 'sign answers': ans[0] + '\n' + ans[1].split('\n')[0],
       'leaf': C['leaf'], 'chain': '\n'.join(C['brief'][:4] + ['...', C['brief'][-1]]), 'byshop': C['signed by shop']['curl_line'], 'novar': clean(C['without_variable']),
       'off code': O['verify=False']['code'].rstrip(), 'off log': key + '\n' + q, 'cure code': O['own authority']['code'].rstrip()}
for k in ('expired', 'wrong_name', 'incomplete', 'unknown'): assert 'certificate verify failed: ' in E[k]['python']
assert E['incomplete']['python'] == E['unknown']['python'] and E['incomplete']['curl_line'] == E['unknown']['curl_line'] and E['incomplete']['verify'][-1].startswith('Verify return code: 21') and E['unknown']['verify'][-1].startswith('Verify return code: 20')
N, Q, R = D['names'], D['refused'], D['real']; up = R['upwards']
assert N['only CN']['curl'] == N['only CN']['httpx'] == 'hello from the service' and 'Hostname mismatch' in N['only CN']['requests'] and 'not marked critical' in N['loose root']['python'] and N['loose root']['curl'] == 'hello from the service'
assert [(u['subject'], u['issuer'], u['issuer_on_list']) for u in up] == [('YR2', 'Root YR', False), ('Root YR', 'ISRG Root X1', True)] and not R['YR2 on the list'] and len(R['incomplete-chain']['chain']) == 2 and R['untrusted-root']['verify'].endswith('(self-signed certificate in certificate chain)')
h = 'incomplete-chain.badssl.com'
two = N['on the list']; assert all(bool(v) == (n == 'ISRG Root X1') for k in two for n, v in two[k].items() if n in ('YR2', 'Root YR', 'ISRG Root X1')) and all(bool(R['looked up'][n]['out']) == bool(two['certifi'][n]) for n in R['looked up'])      # both lists agree about the three names
assert N['proof']['with the fetched ones'] == 'leaf.pem: OK' and 'unable to get local issuer' in N['proof']['alone'] and 'local issuer' in R['curl says'] and B['httpx, front.test']['out'] == 'you are front.test: come in'
conn = f"openssl s_client -connect {h}:443 -servername {h} </dev/null 2>/dev/null"; lk = R['looked up']['YR2']['cmd']
fetch = [u['cmd'].split(' | ')[0] for u in up]
OUT.update({'root': N['root'], 'real a': conn, 'real a out': '\n'.join(R['incomplete-chain']['chain']), 'look': lk + '\n' + lk.replace('/etc/ssl/certs/ca-certificates.crt', '"$(python3 -m certifi)"'), 'real place': conn + " \\\n  | openssl x509 -noout -ext authorityInfoAccess", 'real fetch': up[0]['cmd'], 'mtls code': B['httpx, front.test']['code'],
            'proof': conn + " \\\n  | openssl x509 -out leaf.pem\n" + '\n'.join(f"{c} | openssl x509 -inform DER {'>' if i == 0 else '>>'} middle.pem" for i, c in enumerate(fetch)) + "\nopenssl verify -no-CApath -no-CAstore -CAfile \"$(python3 -m certifi)\" -untrusted middle.pem leaf.pem"})
V = {'place': R['incomplete-chain']['issuer lies at'], 'real day': '26 December 2026', 'up rows': None, 'sigbytes': str(C['bytes']['signature']), 'listed': str(C['list']['authorities']), 'debian': str(C['list']['authorities'] - 1), 'boxes': str(len(X)), 'c expired': E['expired']['curl_line'],
     'in front': B['front.test'].split('\n')[0], 'in notebook': B['notebook.test'].split('\n')[0]}
for k in ('expired', 'wrong_name', 'unknown'): V['e ' + k] = why(E[k]['python'])
esc = lambda s: html.escape(s, quote=False)
assert R['read'] == '2026-12-26'; what = {'Root YR': 'a newer root of the same authority, here in the middle', 'ISRG Root X1': 'its older root'}
ROWS = {'up rows': '\n'.join(f"<tr{' class=' + chr(34) + 'on' + chr(34) if u['issuer_on_list'] else ''}><td>{u['subject']}, fetched</td><td><b>{u['issuer']}</b>: {what[u['issuer']]}</td><td>{'<b>yes</b>' if u['issuer_on_list'] else 'no'}</td></tr>" for u in up)}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: ROWS.get(m[1]) or esc(V[m[1]]), t))
else:
    texts = []; ix = lambda s: texts.index(s) if s in texts else (texts.append(s), len(texts) - 1)[1]
    box = {k: [ix(clean(a)), ix(clean(b))] for k, (a, b) in X.items()}
    open(H + '/../parts/40_js_l7_data.js', 'w').write('// written by src/lesson7/fill.py from the recorded runs; do not edit by hand\nwindow.L7D=' + json.dumps(dict(texts=texts, box=box), separators=(',', ':')) + ';\n')
