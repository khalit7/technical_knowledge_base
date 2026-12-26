"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_l6_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@V name@@ (a value, or the rows of a table) filled in."""
import html, json, os, re, sys
START = 40   # the listener's recording starts when the first packet passes him, 40 ms after it left the laptop: + START gives the laptop's clock
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
L, C, F, S, Z, P, W = (D[k] for k in ('listen', 'change', 'fresh', 'second', 'sizes', 'visible', 'work')); n = lambda x: f'{x:,}'
rec = [r for r in L['records'] if r['what'] != ['ChangeCipherSpec']]; up = L['open']['up'].split('\r\n')
band = lambda t: f'<tr><td colspan="4" class="small"><i>{t}</i></td></tr>\n'
def tr(cells, right=(), cls=''): return f'<tr{cls and " class=" + chr(34) + cls + chr(34)}>' + ''.join(f'<td class="n">{c}</td>' if i in right else f'<td>{c}</td>' for i, c in enumerate(cells)) + '</tr>'
SAYS = {'ClientHello': 'with the laptop\'s public half and the name', 'ServerHello': 'with the server\'s public half', 'EncryptedExtensions': 'small settings', 'Certificate': 'whose key it is ({{lesson 7|n:4425c17b0d0d81f087b8d9032578d1e9}})', 'CertificateVerify': 'the signature', 'Finished': 'the check over all messages'}
SHORT = {'Certificate': 'the certificate', 'CertificateVerify': 'the signature'}
sent = lambda r: 160 + (r['what'] == ['data'] and r['dir'] == 'down') * 440 if r['dir'] == 'up' and r['ms'] > 100 or r['what'] == ['data'] else 80 if r['dir'] == 'up' else 120   # by the story: 80, 120, 160, and 200 + 200 + 4 x 50 for the answer
def hand(full):   # full: every record with the documents' names (closed block); else only the rows that the text explains
    out = []
    for r in L['records'] if full else rec:
        if not full and r['what'][0] in ('EncryptedExtensions', 'NewSessionTicket', 'alert'): continue
        k = r['what'][0]; name = SAYS.get(k); label = f'<b>{k}</b>, {name}' if name and (full or k in ('ClientHello', 'ServerHello', 'Finished')) else f'<b>{SHORT[k]}</b>' if k in SHORT else 'ChangeCipherSpec' if k == 'ChangeCipherSpec' else {'NewSessionTicket': '<b>NewSessionTicket</b>, something for the next visit (section 8)', 'alert': '<b>close_notify</b>, "I have finished"'}.get(k) or ('<b>the question</b>' if r['dir'] == 'up' else '<b>the answer</b>' + ('' if full else ', as it leaves the server'))
        cells = [round(r['ms'] + START), 'laptop' if r['dir'] == 'up' else 'server', label, n(r['size'])]; out.append(tr(cells if full else [sent(r)] + cells + ['closed' if r['closed'] else '<b>open</b>'], (0, 3) if full else (0, 1, 4), '' if full or r['closed'] else 'on'))
    return '\n'.join(out)
pieces = [(round(r['ms'] + START, 1), r['size'], json.loads(re.search(r'data: (\{"text".*\})', r['text'])[1])['text']) for r in P['records'] if '"text"' in r.get('text', '')]
assert [t for _, _, t in pieces] == ['The', ' sky', ' is', ' blue', '.'] and all(s - len(t) == 73 for _, s, t in pieces)
T = S['times']; hello = lambda k, w: Z[k][w] + 5
OUT = {'open': f'{up[0]}\n...\n{up[-1]}', 'pink': C['answer without TLS']['curl'], 'toy code': W['program']['code'].rstrip(), 'toy out': W['program']['out'].rstrip(), 'shared': D['shared']['out'].split('child  ')[1].strip(),
       'brief': '\n'.join(l for l in L['brief'].split('\n') if l.startswith(('Protocol', 'Negotiated')))}
OUT['brief all'] = '\n'.join(l for l in L['brief'].split('\n') if l.startswith(('Protocol', 'Ciphersuite', 'Verification', 'Negotiated')))
assert len(OUT['brief'].split('\n')) == 2 and len(OUT['brief all'].split('\n')) == 4 and L['question record'].split(' | ')[0] == '17 03 03 00 cd'
esc = lambda s: html.escape(s, quote=False)
V = {'packets': str(L['closed']['packets']), 'bytes': n(L['closed']['bytes']), 'lock': f"{W['lock_1MB_ms']:.2f}", 'agree': f"{W['agree_ms']:.2f}", 'hand rows': hand(0), 'all rows': hand(1), 'flight': n(S['replay']['flight']),
     'work rows': band('measured on our computer, the median of five runs') + '\n'.join(tr([f"{r['bits']} (p = {n(r['p'])})", r['at_most'], n(r['tries']), 'under 0.01 ms' if r['median'] < .01 else f"{r['median']:.2f} ms" if r['median'] < 10 else f"{r['median']:.0f} ms"], range(4)) for r in W['rows'] if r['bits'] != 15) + '\n' + band('calculated, for a million times a million tries in a second (ours makes about 35 million)') + tr([64, 128, '2⁶⁴', '213 days'], range(4)) + '\n' + tr([128, 256, '2¹²⁸', '10¹⁹ years'], range(4), 'on'),
     'sh1': F['visits'][0]['server'][:11], 'sh2': F['visits'][1]['server'][:11], 'credits': ''.join(f'<td>{c}</td>' for c in S['replay']['credits']),
     'visit rows': '\n'.join(tr([a, t, f"{T[k]['median']:.1f}", n(T[k]['down'])], (1, 2, 3), c) for a, k, t, c in (('the first', 'first visit', 3, ''), ('with a ticket (resumption)', 'remembered', 3, ''), ('with a ticket, question at once (0-RTT)', 'at once', 2, 'on'))),
     'size rows': tr(['the laptop\'s hello, bytes', n(hello('curve alone', 'client_hello')), n(hello('both', 'client_hello')), 'the curve\'s half 32, twice; the padlock 1,184'], (1, 2)) + '\n' + tr(['the server\'s hello, bytes', n(hello('curve alone', 'server_hello')), n(hello('both', 'server_hello')), 'the curve\'s half 32; the closed box 1,088'], (1, 2)),
     'piece rows': '\n'.join(tr([round(m), s, s - 73, f'"{t}"' + (', with the space' if t[0] == ' ' else '')], (0, 1, 2)) for m, s, t in pieces)}
for i, a in ((1, 1), (1, 2), (2, 1), (2, 2)): V[f'f{i}{a}'] = str(F[f'recording {i}, keys of visit {a}']['opened'])
for k in ('question', 'answer', 'ServerHello'): V['e ' + k] = esc(C[k]['curl'])
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    data = dict(pieces=pieces, hello={k: [hello(k, 'client_hello'), hello(k, 'server_hello')] for k in Z}, credits=S['replay']['credits'], flight=S['replay']['flight'])
    open(H + '/../parts/40_js_l6_data.js', 'w').write('// written by src/lesson6/fill.py from the recorded runs; do not edit by hand\nwindow.L6D=' + json.dumps(data, separators=(',', ':')) + ';\n')
