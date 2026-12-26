"""Puts the recorded runs into the page. Without arguments: writes ../parts/46_js_cn_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@CODE file@@ (a program of this folder) and @@V name@@ (one value) filled in."""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
ms = lambda r: int(r['printed'].split(' ms')[0])
def middle(L): m = statistics.median(ms(r) for r in L); return next(r for r in L if ms(r) == m)
good, lost = middle(D['puzzle']['good']), middle(D['puzzle']['lost'])
data = lambda r: [x for x in r['laptop'] if x['frm'] == 'laptop' and x['data']]
again = D['small_answers']['again and again']['sent']; gaps = [round(b - a) for a, b in zip(again, again[1:])]
conf = middle(D['small_answers']['confirmation']); L = lost; often = D['often']['read_big.py']; F = D['five']
resent = lambda c: round(statistics.median(next(r['t'] for i, r in enumerate([r for r in x['rows'] if r['frm'] == 'laptop' and r['data']]) if i == 5) for x in F[c]))
cols = lambda s: re.sub(r'(?m)^(State|ESTAB|LISTEN|TIME-WAIT)(\s+)(\S+)(\s+)(\S+)(\s+)', lambda m: f'{m[1]:<11}', s).rstrip()          # Recv-Q and Send-Q are cut
def ss(s): R = [re.sub(r' (Address|Port)', r'_\1', l).split()[:3] for l in cols(s).split('\n')]; return '\n'.join(f'{a:<10} {b:<20} {c}'.replace('_', ' ').rstrip() for a, b, c in R)
def dump(s):
    out = []
    for l in s.strip().split('\n'):
        l = l.strip(); l = re.sub(r'^00:00:0', '', l); l = re.sub(r', win \d+', '', l); l = re.sub(r', options \[.*?\]', '', l); out.append(re.sub(r': HTTP: .*', '', l).replace(' IP ', '  '))
    return out
T = dump(L['tcpdump']); real = [int(re.search(r'seq (\d+)', l)[1]) for l in L['real numbers'].strip().split('\n')[:2]]
info = lambda k: re.search(rf'\b{k}:(\S+)', L['ss -tin'])[1]
P = re.findall(r'192\.168\.1\.20:(\d+)', D['two_tabs']['laptop']); assert all('198.51.100.7:' + p in D['two_tabs']['server'] for p in P) and len(P) == 2
once = D['reading']['read_once.py long'].strip().split('\n')
OUT = {
    'good': good['printed'], 'lost': lost['printed'],
    'listen': 'server$ ss -tln\n' + ss(D['two_tabs']['listening']), 'two laptop': 'laptop$ ss -tn\n' + ss(D['two_tabs']['laptop']), 'two server': 'server$ ss -tn sport = :443\n' + ss(D['two_tabs']['server']),
    'once short': 'laptop$ python read_once.py short\n' + D['reading']['read_once.py short'].strip(), 'once long': 'laptop$ python read_once.py long\n' + once[0] + '\n...\n' + once[-1],
    'all long': 'laptop$ python read_all.py long\n' + D['reading']['read_all.py long'].strip(), 'two sends': '\n'.join(('read at once:         ' if l.startswith('0 ') else 'read 0.3 s later:     ') + l.split(' ', 1)[1] for l in D['reading']['two sends'].strip().split('\n')[1:4:2]),
    'wait': 'laptop$ ss -tan\n' + ss(D['closing']['laptop']), 'udp send': 'laptop$ python udp_send.py\n' + D['udp']['send'].strip(), 'udp take': 'server$ python udp_take.py\n' + D['udp']['take'].strip(),
    'ss': 'laptop$ ss -tn\n' + ss(L['ss']), 'ss -tin': 'laptop$ ss -tin\n... rto:' + info('rto') + ' rtt:' + info('rtt') + ' ... bytes_sent:' + info('bytes_sent') + ' bytes_retrans:' + info('bytes_retrans') + ' ... retrans:' + info('retrans') + ' ...',
    'tcpdump': '\n'.join(f'{i:>2}  {l}' for i, l in enumerate(T[:8], 1)),
}
broken = [sum('JSONDecodeError' in o for o in x) for x in often]; mid = lambda L: f'{statistics.median(L):.0f}'
V = {'good': str(ms(good)), 'lost': str(ms(lost)), 'cost': str(ms(lost) - ms(good)), 'sent': f"{data(lost)[0]['t']:.0f}", 'again': f"{data(lost)[1]['t']:.0f}", 'waited': f"{data(lost)[1]['t'] - data(lost)[0]['t']:.0f}",
     'confirmed': f"{lost['laptop'][5]['t']:.0f}", 'answered': f"{lost['laptop'][6]['t']:.0f}", 'port a': P[0], 'port b': P[1], 'conf': str(ms(conf)), 'conf again': f"{data(conf)[1]['t']:.0f}",
     'answer lost': str(ms(middle(D['small_answers']['answer']))), 'hello lost': f"{ms(middle(D['small_answers']['hello'])):,}", 'sends': ', '.join(f'{x:,.0f}' for x in again), 'gaps': ', '.join(f'{x:,}' for x in gaps),
     'least': str(min(broken)), 'most': str(max(broken)), 'isn a': f'{real[0]:,}', 'isn b': f'{real[1]:,}', 'rto': info('rto'), 'gone': f"{D['closing']['gone after s']:.0f}"}
V.update({k: mid(x) for k, x in D['longer'].items()})
V['token 2'] = f"{statistics.median(x['waited'] for x in D['tokens']['packet 3 lost']):.1f}"
V['tail'] = mid([x['sent'][1] - max(r['t'] for r in x['rows'] if r['frm'] != 'front' and r['t'] < x['sent'][1]) for x in D['tokens']['packet 7 lost']])
V['syn'] = ', '.join(f'{x:.2f}' for x in D['older_page']['SYN at s'][1:])
V.update({f'g{i}': f"{r['t']:.1f}" for i, r in enumerate(good['laptop'], 1)})
V.update({'five ' + c: str(resent(c)) for c in F if c.startswith('data') or c == 'confirmation 5'})
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t); t = re.sub(r'@@CODE ([^@]+)@@', lambda m: html.escape(open(f'{H}/{m[1]}').read().rstrip(), quote=False), t)
        sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    q = lambda r: [[x['t'], x['frm'] == 'laptop', '+'.join(x['flags']), x['seq'], x['data'], x['ack']] for x in r['laptop']]
    d = dict(good=q(good), lost=q(lost), ports=P, five={c: [r['t'] for r in F[c][0]['rows'] if r['frm'] == 'laptop' and r['data']][5:] for c in F})
    open(H + '/../parts/46_js_cn_data.js', 'w').write('// written by src/lesson2/fill.py from the recorded runs; do not edit by hand\nwindow.CND=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if '-v' in os.environ.get('SHOW', ''): print(json.dumps(V, indent=1)); [print(k, '\n' + v, '\n') for k, v in OUT.items()]
