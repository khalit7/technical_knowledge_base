"""Puts the recorded runs into the page. Without arguments: writes ../parts/45_js_l20_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@V name@@ (a value or table rows) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
O, W, F, X, R, P, K, N, J, C, G, B, S = (D[k] for k in ('old', 'whole', 'first', 'changed', 'replay', 'password', 'keygen', 'denied', 'jump', 'count', 'config', 'box', 'copied'))
home = lambda s: s.replace('/root/.ssh', '~/.ssh')                        # in the world Ana's laptop works as root; the page writes ~ for her home folder
trim = lambda s: re.sub(r'\n{2,}', '\n', s).strip(); esc = lambda s: html.escape(s, quote=False)
tail = lambda s, n=6: '...' + s[-n:]; sha = lambda v: re.search(r'SHA256:\S{43}', v)[0]
warn = lambda s: s.replace(sha(s), 'F').replace('known_hosts:1', 'known_hosts:n').replace('known_hosts:2', 'known_hosts:n')
# what the text claims about the runs
assert warn(X['rebuilt']['err']) == warn(X['false']['err']) and X['switched off']['out'] == 'middle' and X['after']['out'] == 'jump' and 'updated' in X['remove']['out']
assert F['answer good']['out'].endswith('jump') and "Please type 'yes', 'no' or the fingerprint" in F["false machine, owner's fingerprint pasted"]['out'] and F['false machine, yes']['out'].endswith('middle') and F['good'] in F['owner']
assert R['fits'] == [[True, False], [False, True]] and R['genuine']['out'] == 'jump' and 'Permission denied (publickey)' in R['old signature']['err'] and any('Failed publickey for ana from 203.0.113.66' in l for l in R['jump log']) and P['notes'] == 'ana blue-sky-demo' and P['on the line'] is False and P['stranger']['out'].endswith('jump\nana')
assert S['readable'] == {'version': True, 'method': True, 'host key': True, 'user': False, 'command': False, "Ana's public half": False}
assert J['through']['out'] == J['same by hand']['out'] == 'cluster' and not J['relayed']['secret_seen'] and len(J['relayed']['readable']) == 2 and not J['admin, ProxyJump']['look']['out'] and J['admin, ssh -A']['use']['out'] == 'cluster\nana' and 'HAS CHANGED' in J['false cluster']['err'] and 'cluster' not in ' '.join(J['jump log'])
Z = D['reason']; N['wrong user'] = Z['wrong user']; causes = ['public half missing', 'wrong user', 'config names another key', 'list writable']; say = lambda k: N[k]['client']['err']; assert all(say(k).split(': ', 1)[1] == 'Permission denied (publickey).' for k in causes) and {say(k).split('@')[0] for k in causes} == {'ana', 'anna'}
bare = lambda l: re.sub(r' 198\.\S+ port \d+', ' ...', l)
assert [bare(l) for l in Z['INFO public half missing']['log']] == [bare(l) for l in Z['INFO config names another key']['log']] == ['Connection closed by authenticating user ana ... [preauth]'] and 'Invalid user anna' in Z['INFO wrong user']['log'][0] and 'bad ownership' in Z['INFO list writable']['log'][0]
assert all(Z[k]['client']['err'] == 'ana@jump.test: Permission denied (publickey).' for k in Z if 'user' not in k and 'fine' not in k) and 'directory /home/ana' in Z['home writable']['log'][1] and 'not listed in AllowUsers' in Z['AllowUsers']['log'][1]
assert say('seven other keys, without IdentitiesOnly').split('\n')[0].endswith('Too many authentication failures') and sum('Offering' in l for l in N['seven other keys, without IdentitiesOnly']['v']) == 6 and N['seven other keys, with IdentitiesOnly']['client']['out'] == 'jump' and G['first wins'] == ['user ben'] and F['script']['err'].strip() == 'Host key verification failed.'
offer = lambda k: [l for l in N[k]['v'] if re.search('Offering|accepts key', l)]
assert all(len(offer(k)) == 1 for k in causes) and len(offer('fine')) == 2
vline = lambda l: home(l).replace('debug1: ', '')
def logline(k):
    L = [l for l in N[k]['log'] if re.search('Failed publickey|Invalid user|refused', l)]; l = L[0]; return re.sub(r' port \d+.*?(: ED25519 .*)?$', lambda m: ' ...' + (m[1] or ''), l) if 'port' in l else l
names = {'public half missing': "Ana's public half is not in <code>authorized_keys</code>", 'wrong user': 'a slip in the user name: <code>anna</code>', 'config names another key': 'the config file names another key', 'list writable': 'everybody may write to <code>authorized_keys</code>'}
cutfp = lambda s: re.sub(r'(SHA256:\S{6})\S{37}', r'\1...', s)
rows = '\n'.join(f"<tr><td>{names[k]}</td><td>offers <code>{esc(vline(offer(k)[0]).split(': ')[1].split(' ')[0])}</code>, no \"accepts key\"</td><td><code>{esc(cutfp(logline(k)))}</code></td></tr>" for k in causes)
# the clock of one login: the run with the middle value
mid = next(r for r in C['runs'] if r['out'] == C['median out']); E = mid['rows']; out = mid['out']; first = lambda a, f: next(r['t'] for r in E if r['t'] >= a and f(r))
jd = lambda n: (lambda r: r['frm'] == 'jump' and r['data'] == n); t1 = first(1, lambda r: r['what'] == 'SYN+ACK'); t2 = first(t1, lambda r: r['frm'] == 'jump' and r['what'].startswith('SSH-')); t3 = next(r['t'] for r in E if r['frm'] == 'laptop' and r['data'] > 1000 and r['data'] < 1400)
t4 = first(t3, jd(1448)); s5 = next(r['t'] for r in E if r['frm'] == 'laptop' and r['t'] > t4 and r['data']); t5 = next(r['t'] for r in E if r['frm'] == 'laptop' and r['t'] > s5 and r['data']); back = [r['t'] for r in E if r['frm'] == 'jump' and r['data'] and r['t'] > t5]
g = [back[0]]; [g.append(t) for t in back if t - g[-1] > 40]; assert len(g) == 6
ST = [('open the connection', 'laptop: "may I connect?"; jump host: "yes" (TCP)', 1, 0, t1, 0), ('greet', 'each side: its program and version', 1, t1, t2, 0), ('lists of methods', 'each side: its list', 1, t2, t3, 1), ('key agreement, host key', 'laptop: its public half; jump host: its public half, host key, signature', 1, t3, t4, 0), ('switch over', 'laptop: "encrypted from here"', 1, t4, t5, 1),
      ('who are you?', '"I want to log in", "go on"; "I am ana", "show me a key"', 2, t5, g[1], 0), ('Ana’s proof', '"this key?", "yes"; the signature, "welcome"', 2, g[1], g[3], 0), ('the command', '"I have a command", "go on"; "run hostname", <code>jump</code>', 2, g[3], out, 0)]
assert sum(s[2] for s in ST) == 11 and C['runs'][0]['trips'] == 12 and 118 < t5 - s5 < 123 and C['median'] - out - 80 < 8
count = '\n'.join(f'<tr><td>{a}</td><td>{b}</td><td class="n">{n}</td><td class="n">{w or ""}</td><td class="n">{round(e)} ms</td></tr>' for a, b, n, s, e, w in ST)
sg = R['signed']; blob = tail(sg[0]['blob']); assert sg[0]['blob'] == sg[1]['blob'] and sg[0]['user'] == sg[1]['user'] == 'ana' and sg[0]['host'] == R['host keys']['false'] and sg[1]['host'] == R['host keys']['jump'] and sg[0]['bytes'] == sg[1]['bytes']
kg = home(K['keygen']['out']).split('\nThe key\'s randomart')[0]; lines = [l for l in K['ls'].split('\n') if 'id_ed25519' in l]; ls = '\n'.join(re.sub(r'1 root root +(\d+)', r'1 ana ana \1', l).replace(' id_', ' ~/.ssh/id_') for l in lines); ls = re.sub(r'ana (\d\d) ', r'ana  \1 ', ls)
un = [l for l in home(K['secret readable']['err']).split('\n') if not l.startswith('@@@')]; un[0] = un[0].strip('@ '); assert K['same'] and 'Number of key(s) added: 1' in K['copy']['out'] and K['login']['out'].endswith('jump') and 'Permission denied' in K['wrong passphrase']['out'] and K['agent']['out'].endswith('jump\njump') and K['agent']['out'].count('Enter passphrase') == 1
OUT = {'copied cmd': 'ssh -i copy ana@jump.test hostname', 'copied': S['stranger']['err'], 'whole': W['plain']['out'], 'question': '\n'.join(F['answer no']['out'].split('\n')[:4]).removesuffix(' no'), 'owner': F['owner'], 'warning': home(X['rebuilt']['err']), 'keygen': kg, 'ls': ls, 'pub': K['pub'].strip(), 'direct': J['direct']['err'], 'through': J['same by hand']['out'],
       'config': G['file'].rstrip(), 'G': '\n'.join(l for k in ('user', 'hostname', 'identityfile', 'proxyjump') for l in G['G cluster'] if l.split(' ')[0] == k), 'info log': bare(Z['INFO public half missing']['log'][0]), 'denied': say('public half missing'), 'v good': '\n'.join(home(l) for l in offer('fine')), 'unprotected': '\n'.join(un), 'v other': home(offer('config names another key')[0])}
V = {'version': S and W['readable'][0], 'signed bytes': str(sg[0]['bytes']), 's1': sg[0]['session'][:8] + '...', 's2': sg[1]['session'][:8] + '...', 'blob': blob, 'h1': tail(sg[0]['host']), 'h2': tail(sg[1]['host']), 'try ms': str(sorted(K['ms per try'])[2]), 'up': f"{J['relayed']['up']:,}", 'down': f"{J['relayed']['down']:,}", 'boxes': str(len(B)),
     'work': str(round(out) - 920), 'out': str(round(out)), 'work2': str(C['through']['median'] - 18 * 80 - 40 - 80 - (C['median'] - round(out) - 80)), 'start': str(C['median'] - round(out) - 80), 'median': f"{C['median']:,}", 'nodelay': str(C['nodelay']['median']), 'saved': str(C['median'] - C['nodelay']['median']), 'through': f"{C['through']['median']:,}"}
ROWS = {'old rows': '\n'.join(f"<tr{' class=' + chr(34) + 'on' + chr(34) if 'demo' in r['text'] else ''}><td>{'the laptop' if r['frm'] == 'router' else 'the jump host'}</td><td><code>{esc(r['text'].strip())}</code></td></tr>" for r in O['rows']), 'denied rows': rows, 'count rows': count}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f, encoding='utf8').read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: ROWS.get(m[1]) or esc(V[m[1]]), t))
else:
    box = {k: [int(v['file'] == ['cluster', 'ana']), int(v['agent'] == ['cluster', 'ana']), v['ana'][0] or v['ana'][1]] for k, v in B.items()}
    open(H + '/../parts/45_js_l20_data.js', 'w', encoding='utf8').write('// written by src/lesson20/fill.py from the recorded runs; do not edit by hand\nwindow.L20D=' + json.dumps(dict(box=box, steps=[[a, n, round(s, 1), round(e, 1), w] for a, b, n, s, e, w in ST], s1=sg[0]['session'][:4], s2=sg[1]['session'][:4]), separators=(',', ':'), ensure_ascii=False) + ';\n')
