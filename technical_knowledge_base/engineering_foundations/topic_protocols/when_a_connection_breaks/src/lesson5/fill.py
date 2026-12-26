"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_br_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, R, S, X, F, B, W, Z, Q = (D[k] for k in ('puzzle', 'refused', 'silent', 'reset', 'forgotten', 'too_big', 'full', 'routine', 'patience'))
def cmd(o, a='laptop', c=None): return f'{a}$ {c or o["cmd"]}\n{o["out"].rstrip()}'
def of(rows, what):                                              # the connection on which this was sent, times from its first packet
    p = next(r[6] for r in rows if what in r[3] and r[6]); L = [r for r in rows if r[6] == p]; return [[round(r[0] - L[0][0], 1)] + r[1:] for r in L]
def ping(o): return '\n'.join(l for l in o['out'].split('\n') if l.strip() and not re.match(r'PING |--- |rtt ', l)) if '64 bytes' not in o['out'] else ''
tail = lambda o: o['out'].split('\n')[-1]
doors = '\n'.join(re.sub(r'^(\S+) +\S+ +\S+ +(\S+) .*$', lambda m: f'{m[1]:<8}{m[2]}', l) for l in R['ss all']['out'].split('\n')[1:])
def pingline(o):
    L = o['out'].split('\n'); return '\n'.join([l for l in L if ' bytes from ' in l][:1] + [re.sub(r', time \d+ms', '', l) for l in L if 'packets transmitted' in l])
SM = Z['small line']
OUT = {
    'puzzle A': cmd(P['refused 1']), 'puzzle B': cmd(P['silent 1']), 'puzzle C': cmd(P['reset 1']),
    'ss doors': 'server$ ss -ltn\nState   Local Address:Port\n' + doors,
    'slow model': cmd(S['slow model 5']) + '\n\n' + cmd(S['slow model 12']),
    'ask twice': 'laptop$ python ask_twice.py\n' + '\n'.join(l for l in P['forgotten']['out'].split('\n') if l.startswith(('first', 'second', 'Timeout'))),
    'ss full': cmd(W['2 2.5 0.2'][0] | {'cmd': 'ss -ltn sport = :7000', 'out': '\n'.join(re.sub(r' +Peer Address:Port| +0\.0\.0\.0:\*', '', l) for l in W['2 2.5 0.2'][0]['ss'].split('\n'))}, 'server'),
    'mystery': '\n\n'.join(cmd(dict(o, out=pingline(o) if 'ping' in o['cmd'] else o['out'])) for o in SM),
    'patient': 'laptop$ python patient.py\n' + F['httpx alive']['out'].rstrip(),
}
# ---- tables
cap = of(P['reset rows 1'], 'POST')
WORDS = ['opening message (SYN)', 'confirms it (SYN and ACK)', 'confirms that (ACK)', '<b>"buy 20 credits"</b>', '<b>confirms the bytes</b> (ACK)', '<b>reset</b> (RST)']
assert [r[3].split(' ')[0] for r in cap] == ['SYN', 'SYN+ACK', 'ACK', 'POST', 'ACK', 'RST+ACK'], cap
who = lambda n: {'front': 'server'}.get(n, n)
reset = '\n'.join(f'<tr{" class=on" if i == 5 else ""}><td class="n">{r[0]:.1f}</td><td>{who(r[1])}</td><td>{w}</td></tr>' for i, (r, w) in enumerate(zip(cap, WORDS)))
ks = [r[0] / 1000 for r in of(P['silent rows 1'], 'SYN')]; assert len(ks) == 8
callers = [[float(x) for x in c.split()[:2]] for c in W['2 2.5 0.2'][0]['callers']]
ctab = '\n'.join(f'<tr{" class=on" if a > 1 else ""}><td>{i + 1}</td><td class="n">{i * .2:.1f} s</td><td class="n">{"<b>" if a > 1 else ""}{a:.2f} s{"</b>" if a > 1 else ""}</td><td class="n">{b:.2f} s</td></tr>' for i, (a, b) in enumerate(callers))
def cells(L):
    a, b, c, d, e = [o['out'] for o in L]; f = lambda t: {'refused': 'refused', 'timed out': 'silence', 'succeeded': 'opens'}[next(k for k in ('refused', 'timed out', 'succeeded') if k in t)]
    r = ['right' if a.strip() == '203.0.113.10' else '?', 'answers' if ' 3 received' in b else 'report: unreachable' if 'Host Unreachable' in b else 'silence', f(c), 'ok' if d.strip() == 'ok' else 'report after 3 s' if re.search(r'after 3\d\d\d ms: Could not', d) else 'refused' if 'Could not connect' in d else 'reset' if 'reset' in d else 'timeout', 'passes' if ' 3 received' in e else 'report: unreachable' if 'Host Unreachable' in e else 'silence']
    good = ['right', 'answers', 'opens', 'ok', 'passes']; first = next((i for i, x in enumerate(r) if x != good[i]), 9); return ''.join(f'<td>{"<b>" + x + "</b>" if i == first else x}</td>' for i, x in enumerate(r))
NAMES = [('stopped', 'the server program was stopped'), ('firewall', 'a silent firewall for port 443'), ('full', 'the waiting room was full'), ('off', 'the server was off'), ('crash', 'the program broke off every conversation'), ('mute', 'the program took connections and never answered'), ('small line', 'a line of 1,300 bytes, reports blocked'), ('healthy', 'nothing')]
routine = '\n'.join(f'<tr{" class=on" if i % 2 else ""}><td>{n}</td>{cells(Z[k])}</tr>' for i, (k, n) in enumerate(NAMES))
hello = sum(r[5] for r in of(B['told https rows'], 'ClientHello') if r[1] == 'laptop' and r[3] in ('ClientHello', 'more of the same record'))
V = {'reset table': reset, 'knocks': ''.join(f'<td class="n">{t:.1f}</td>' if t else '<td class="n">0</td>' for t in ks), 'callers table': ctab, 'routine table': routine, 'hello': f'{hello:,}', **{k + ' seconds': f'{int(re.search(r'(\d+) ms', S[k]["out"])[1]) / 1000:.1f}' for k in ('off', 'nobody')}}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('ask_twice.py', 'patient.py')}; FILES['alive lines'] = '\n'.join(l for l in open(H + '/ask_twice_alive.py').read().split('\n') if 'setsockopt' in l)
# ---- the seven recordings of the live box: [ms, from the laptop?, kind, bytes of content]
def rec(rows, end=None):
    out = []
    for t, a, b, w, z, d, p in rows:
        if a not in ('laptop', 'front') or (end and t > end): continue
        again = 'SENT AGAIN' in w or ('SYN' == w and any(o[2] == 'open' for o in out)); k = {'SYN': 'open', 'SYN+ACK': 'yes', 'ACK': 'got', 'RST+ACK': 'reset', 'RST': 'reset', 'FIN+ACK': 'bye'}.get(w, 'data'); out.append([round(t), int(a == 'laptop'), k, d, int(again)])
    return out
full4 = sorted({r[6] for r in W['2 2.5 0.2'][0]['rows'] if r[3] == 'SYN'}, key=lambda p: next(r[0] for r in W['2 2.5 0.2'][0]['rows'] if r[6] == p))[3]
fr = [r for r in W['2 2.5 0.2'][0]['rows'] if r[6] == full4]; fr = [[r[0] - fr[0][0]] + r[1:] for r in fr]
CASES = [dict(id='refused', rows=rec(of(P['refused rows 1'], 'SYN'))), dict(id='forgotten', rows=rec(of(P['forgotten rows'], 'GET'))), dict(id='silent', rows=rec(of(S['firewall rows'], 'SYN'))), dict(id='big', rows=rec(of(B['untold long rows'], 'POST'), 5900)),
         dict(id='reset', rows=rec(cap)), dict(id='full', rows=rec(fr)), dict(id='mute', rows=rec(of(S['mute rows'], 'GET')))]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], t)
        sys.stdout.write(t)
else:
    long = [r[0] / 1000 for r in Q['rows'] if r[3] == 'SYN']; calls = []
    for p in sorted({r[6] for r in W['2 2.5 0.2'][0]['rows']}, key=lambda p: next(r[0] for r in W['2 2.5 0.2'][0]['rows'] if r[6] == p)):
        L = [r for r in W['2 2.5 0.2'][0]['rows'] if r[6] == p]; calls.append(dict(syn=[r[0] / 1000 for r in L if r[3] == 'SYN'], open=next(r[0] for r in L if r[3] == 'SYN+ACK') / 1000, answer=next(r[0] for r in L if r[1] == 'front' and r[5]) / 1000))
    data = dict(short=ks, long=long, end=float(Q['python'].split()[-1]), calls=calls, free=round(min(c['answer'] for c in calls) - .04, 2), cases=CASES, silent=[r[0] for r in of(P['silent rows 1'], 'SYN')][:3])
    open(H + '/../parts/40_js_br_data.js', 'w').write('// written by src/lesson5/fill.py from the recorded runs; do not edit by hand\nwindow.BRD=' + json.dumps(data, separators=(',', ':')) + ';\n')
