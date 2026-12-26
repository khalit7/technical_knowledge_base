"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h9_data.js. With files: prints them with @@V name@@ (one value), @@ROWS name@@ (the rows of a table),
@@OUT name@@ (real output, as text) and @@CODE file@@ (a program of this folder) filled in."""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
med = statistics.median; n0 = lambda x: f'{x:,}'; P, C, T, W, O, L, G = (D[k] for k in ('puzzle', 'crossed', 'three', 'calls', 'open', 'one_answer', 'agree'))
KIND = {'h1 six': 'HTTP/1.1, 6 connections', 'h1 twenty': 'HTTP/1.1, 20 connections', 'h2': 'HTTP/2, 1 connection', 'h3': 'HTTP/3, 1 connection'}
last = lambda k: round(med(max(r['done']) for r in P[k])); calm = lambda k: med(max(r['done']) for r in P[k + ', none'])
late = lambda k, i: round(med(sum(x > calm(k) + 40 for x in r['done']) for r in P[f'{k}, {i}'])); rest = lambda k, i: round(med(max([x for x in r['done'] if x <= calm(k) + 40] or [0]) for r in P[f'{k}, {i}']))
V = {f'last {k}': str(last(k)) for k in P} | {f'late {k} {i}': str(late(k, i)) for k in ('h1 twenty', 'h2', 'h3') for i in (1, 10)}
rounds = [med(x) for x in zip(*[sorted(r['done']) for r in P['h1 six, none']])]; V |= {f'round {i + 1}': str(round(rounds[j])) for i, j in enumerate((5, 11, 17, 19))}
V |= {f'pack {k}': str(round(med(r['packets'] for r in P[k + ', none']))) for k in KIND}
ob = [len(x.split()) for x in C['h2'][0]], [len(x.split()) for x in C['h2'][1]]; q = [len(x.split()) for x in C['h3'][0]], [len(x.split()) for x in C['h3'][1]]
V |= {'h1 bytes': str(C['h1']), 'h1 heads': str(C['h1'] - C['body']), 'h2 one': str(sum(ob[0])), 'h2 two': str(sum(ob[1])), 'h2 heads1': str(ob[0][0] - 9), 'h2 heads2': str(ob[1][0] - 9), 'h3 one': str(sum(q[0])), 'h3 heads1': str(q[0][1])}
call = lambda v, i, k: [r[i][k] for r in W[v]]; ms = lambda v, i: round(med(r[i]['said'][3] for r in W[v]))
V |= {f'call {v} {i}': str(ms(v, i)) for v in W for i in (0, 1)}
op = {k: [list(map(float, r['said'].split()[1:])) for r in v] for k, v in O.items()}; V |= {f'open {k}': str(round(med((b - a) * 1000 for a, b in v))) for k, v in op.items()}
end = {k: round(med(float(r[0].split()[2]) for r in v) * 1000) for k, v in L.items()}; V |= {f'end {k}': str(v) for k, v in end.items()}
sec = lambda L: round(med(float(re.search(r'after ([\d.]+)', x)[1]) for x in L) * 1000); V |= {'fall h3': str(sec(G['udp blocked']['--http3'])), 'fall h2': str(sec(G['udp blocked']['--http2']))}
mv = [json.loads(x) for x in D['move']['h3']['said']]; V['moved'] = str(max(x[1] for x in mv[1:]))
V |= {'tail ' + k: str(round(med(max(r['done']) for r in v))) for k, v in D['last_lost'].items()} | {f'streamed {v} {i}': str(med(r[i] for r in D['streamed'][v])) for v in '12' for i in (0, 1)}; V['free'] = str(round(med(r[0][0] for r in D['why_slower']['new, 100 packets, changed'])))
FR = D['frames'][0][1]['answers complete']; groups = [[x for x in FR if lo <= x < lo + 40] for lo in (460, 540, 620)]; V['back'] = '{}, {} and {}'.format(*map(len, groups)); V['back at'] = '{}, {} and {}'.format(*(round(med(g)) for g in groups)); assert sum(map(len, groups)) == 20
V['curl waits'] = str(round(med(t - q for _, q, t in D['curl_wait']['']), -1).__int__())
tr = lambda *c, on=False: '<tr' + (' class="on"' if on else '') + '>' + ''.join(c) + '</tr>'; n = lambda x: f'<td class="n">{x}</td>'; d = lambda x: f'<td>{x}</td>'
KN = {1: 'headers', 0: 'data'}; text = lambda s: re.search(r'"text": "([^"]*)"', s)
log = [r for r in T['h2']['log'] if r[2] in KN and (r[2] == 1 or text(r[5]))]
def say(r): return 'status 200, content type' if r[2] == 1 else f'the piece <code>"{text(r[5])[1]}"</code>'
hosts = re.split(r'== (\S+)\n', open(H + '/out/hosts.txt').read()); NAME = {'api.openai.com': 'OpenAI', 'api.anthropic.com': 'Anthropic', 'generativelanguage.googleapis.com': 'Google (Gemini)'}
V['hosts day'] = hosts[0].strip()
ROWS = {
    'loss': '\n'.join(tr(d(KIND[k]), n(last(k + ', none')), n(f'{late(k, 1)} of 20'), n(rest(k, 1) or '-'), n(last(k + ', 1')), on=k == 'h2') for k in ('h1 twenty', 'h2', 'h3')),
    'frames': '\n'.join(tr(n(int(r[0] + .5)), n(r[1]), d(KN[r[2]]), n(f'9 + {r[4]}'), d(say(r))) for r in log[:9]),
    'sizes': tr(d('HTTP/1.1'), n(V['h1 bytes']), n(V['h1 bytes'])) + '\n' + tr(d('HTTP/2'), n(V['h2 one']), n(V['h2 two']), on=True),
    'calls': '\n'.join(tr(d(a), n(ms(v, 0)), n(ms(v, 1)), n(round(med(call(v, 0, 'connections')))), n(round(med(call(v, 0, 'packets')))), n(n0(round(med(call(v, 0, 'bytes')), -3)))) for v, a in (('1', 'HTTP/1.1'), ('2', 'HTTP/2'))),
    'one': '\n'.join(tr(d(a), n(V['open ' + k]), n(end[k])) for k, a in (('--http1.1', 'HTTP/1.1'), ('--http2', 'HTTP/2'), ('--http3-only', 'HTTP/3'))),
    'hosts': '\n'.join(tr(d(NAME[hosts[i]]), d('HTTP/' + re.search(r'< HTTP/(\S+)', hosts[i + 1])[1]), d('yes, HTTP/3' if 'h3=' in hosts[i + 1] else 'no')) for i in range(1, len(hosts), 2)),
}
cmd = lambda k: 'laptop$ ' + G[k][0].replace(' | ', ' \\\n        | ') + '\n' + G[k][1]
hint = lambda k: 'laptop$ ' + G[k][0].replace(' -o ', ' \\\n        -o ') + '\n' + G[k][1]
OUT = {'headers': C['headers.py'].rstrip(), 'agree': cmd('offers'), 'which': G['which'].rstrip(), 'hint 1': hint('hint 1'), 'hint 2': hint('hint 2')}
assert set(V[f'late h2 1'] + V['late h3 1']) and V['late h2 1'] == '20' and V['late h3 1'] == V['late h1 twenty 1'] == '1'
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@ROWS ([^@]+)@@', lambda m: ROWS[m[1]], t); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t)
        t = re.sub(r'@@CODE ([^@]+)@@', lambda m: html.escape(open(f'{H}/{m[1]}').read().rstrip(), quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    data = dict(done={k: [round(x) for x in sorted(P[k][2]['done'])] for k in P}, again=[['HTTP/1.1, 20 connections', ms('1', 1)], ['HTTP/2, 1 connection', ms('2', 1)]], one=[[a, end[k]] for k, a in (('--http1.1', 'HTTP/1.1'), ('--http2', 'HTTP/2'), ('--http3-only', 'HTTP/3'))])
    open(H + '/../parts/40_js_h9_data.js', 'w').write('// written by src/lesson9/fill.py from the recorded runs; do not edit by hand\nwindow.H9D=' + json.dumps(data, separators=(',', ':')) + ';\n')
    if '-v' in os.environ.get('SHOW', ''): print(V); [print(k, v) for k, v in {**ROWS, **OUT}.items()]
