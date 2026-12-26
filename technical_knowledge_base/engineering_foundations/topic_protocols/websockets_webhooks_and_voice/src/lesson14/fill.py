"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h14_data.js. With files: prints them with @@V name@@ (one value), @@ROWS name@@ (the rows of a table),
@@OUT name@@ (real output, as text) and @@CODE file@@ (a program of this folder) filled in."""
import html, json, os, re, statistics, sys, textwrap
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json') and n != 'box.json'}
med = statistics.median; L, Q, O, J, C, S, P, I, R = (D[k] for k in ('live', 'quiet', 'origin', 'jobs', 'cases', 'sound', 'post', 'inside', 'order')); A = L['runs'][1]
tr = lambda *c, on=False: '<tr' + (' class="on"' if on else '') + '>' + ''.join(c) + '</tr>'; n = lambda x: f'<td class="n">{x}</td>'; d = lambda x: f'<td>{x}</td>'; code = lambda s: f'<code>{html.escape(s, quote=False)}</code>'
def frame(who, f): return tr(d(who), d(code(f['front'])), n(f['n']), d(code(f['text'])))
way = {k: [med(dict(map(tuple, r)).get(i, float('nan')) for r in S[k]) if all(i in dict(map(tuple, r)) for r in S[k]) else None for i in range(75)] for k in S}
SAYS = {'signed well': 'new', 'the same again': 'the same message once more'}
two = [dict(l.split(': ', 1) for l in x.splitlines() if l.startswith('Webhook-')) for x in P['two tries'].split('POST /hook')[1:]]; T0 = int(two[0]['Webhook-Timestamp'])
ROWS = {
    'tries': '\n'.join(tr(d(i), d(x['Webhook-Id']), d(x['Webhook-Timestamp']), d(code(x['Webhook-Signature'][:11] + '...'))) for i, x in enumerate(two, 1)),
    'origin': '\n'.join(tr(d(a), n(O['without the list'][k].split()[1]), n(O['with the list'][k].split()[1]), on=k == 'https://other.test') for k, a in (('https://chat.test', "<code>https://chat.test</code>, the service's own page"), ('https://other.test', '<code>https://other.test</code>, a foreign page'), ('None', 'none, a program such as curl'))),
    'frames': frame('Ana', A['up'][0]) + '\n' + frame('Ana', A['up'][1]) + '\n' + frame('the service', A['down'][7]),
    'quiet': tr(d('no signs of life'), d(f'cut after {re.search(r"after ([0-9.]+) s", Q["nobody"]["print"])[1]} s, without a word of farewell'), on=True) + '\n' + tr(d(f'a sign of life every 20 s'), d('after 90 s still open')),
    'cases': '\n'.join(tr(n(''), d('')) if 0 else tr(d(f'{i}. {a}'), n(s), d(t), on=i == 2) for i, (a, s, t) in enumerate(C['cases'], 1)),
    'order': '\n'.join(tr(n(f'{t:.0f} s'), d(re.search(r'says: (\S+);', s)[1]), d(s.rsplit(': ', 1)[1]), on='started' in s) for t, s in R['receiver'] if 'says' in s),
    'sound': '\n'.join(tr(d(f'{i + 1}' + (', the lost one' if i == 25 else '')), n(f'{way["tcp"][i]:.0f}'), n(f'{way["udp"][i]:.0f}' if way['udp'][i] else 'never'), on=i == 25) for i in range(24, 32)),
}
log = lambda rows: '\n'.join(f'{t:7.1f} s  {s}' for t, s in rows); wrap = lambda s: s.replace(" --json '", " \\\n    --json '").replace(', "webhook"', ',\n     "webhook"')
ask = lambda a: 'laptop$ ' if 0 else wrap("""curl -si http://chat.test/v1/jobs --json '{"question": "What colour is the sky?", "webhook": "%s"}'""" % a)
def heads(t, drop): h, _, b = t.replace('\r', '').partition('\n\n'); return '\n'.join(l for l in h.split('\n') if l.split(':')[0].lower() not in drop) + '\n\n' + b.rstrip()
NO = {'server', 'date', 'content-length', 'connection'}; key = re.search('Key: (.*)', A['request'])[1].strip()
def part(f, *P):
    """lines of a program, as they stand in it: each part from the line that begins with a to the line that begins with b"""
    L = open(f'{H}/{f}').read().splitlines(); o = []
    for a, b in P: i = next(k for k, l in enumerate(L) if l.startswith(a)); j = next(k for k, l in enumerate(L) if k >= i and l.startswith(b)); o.append('\n'.join(L[i:j + 1]))
    return textwrap.dedent('\n\n'.join(o))
at0 = lambda k: J[k]['receiver'][0][0]
OUT = {'naive': 'customer$ python hook_naive.py\n' + log([[t - at0('naive'), s] for t, s in J['naive']['receiver']]), 'sender': log(J['naive']['service']), 'request': '\n'.join(l for l in A['request'].replace('\r', '').split('\n') if not l.startswith('User-Agent')), 'answer': '\n'.join(l for l in A['answer'].replace('\r', '').split('\n') if l.split(':')[0] not in ('Server', 'Date')),
       'accept': f'laptop$ python accept.py {key}\n{A["worked_out"]}', 'stop': 'laptop$ python stop.py\n' + A['print'].rstrip(), 'again': 'laptop$ python again.py\n' + L['again'].rstrip(),
       'job': 'customer$ ' + ask('https://customer.test/hook') + '\n' + heads(P['answer'], NO), 'post': heads(P['post'], {'host', 'connection', 'content-length', 'accept-encoding', 'user-agent'}),
       'home': next(l[10:].strip() for l in P['home'].splitlines() if 'evt_1: ' in l), 'ssrf': I['log of the model'].splitlines()[0], 'ssrf checked': heads(I['checked'], NO | {'content-type'}),
       'raw program': C['program'], 'raw': C['rewritten'].rstrip(), 'naive part': part('hook_naive.py', ('        wrong = ', '        self.end_headers')), 'careful part': part('hook.py', ('        wrong = ', '        self.end_headers')),
       'worker part': part('hook.py', ('def handle', '        time.sleep(0.1)')), '426': heads(O['proxy without the two lines']['curl'], NO)}
V = {'reqbytes': str(A['bytes'][0]), 'quiet': Q['nobody']['print'], '426': html.escape(O['proxy without the two lines']['python'])}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@ROWS ([^@]+)@@', lambda m: ROWS[m[1]], t); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t)
        t = re.sub(r'@@CODE ([^@]+)@@', lambda m: html.escape(open(f'{H}/{m[1]}').read().rstrip(), quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    run = lambda k: dict(tries=[[t, next(b for b, s in J[k]['service'] if s.startswith(f'try {i} of evt_1:')), '200' in next(s for b, s in J[k]['service'] if s.startswith(f'try {i} of evt_1:'))] for i in range(1, 5) for t, s in J[k]['service'] if s == f'try {i} of evt_1'], mails=[t for t, s in J[k]['receiver'] if s.startswith('mail')])
    one = lambda k: [[i, round(i * 20 + v, 1)] for i, v in S[k][2] if 21 <= i <= 33]
    data = dict(naive=run('naive'), careful=run('careful'), late=run('careful, first answer late'), pings=[f[0] for f in Q['service']['down'] if f[1] == 'ping'], cut=float(re.search(r'after ([0-9.]+)', Q['nobody']['print'])[1]), tcp=one('tcp'), udp=one('udp'))
    open(H + '/../parts/40_js_h14_data.js', 'w').write('// written by src/lesson14/fill.py from the recorded runs; do not edit by hand\nwindow.H14D=' + json.dumps(data, separators=(',', ':')) + ';\n')
