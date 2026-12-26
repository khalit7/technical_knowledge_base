"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_dn_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@ROWS name@@ (rows of a table) and @@V name@@ (one value) filled in."""
import collections, html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, W, N, M, K, C, KE, R, L, V6 = (D[k] for k in ('puzzle', 'walk', 'no', 'moves', 'kinds', 'computer', 'kept', 'routine', 'live', 'ipv6'))
med = lambda x: f'{statistics.median(x):,.0f}'
def out(s): return re.sub(r'\n?\[exit code \d+\]', '', re.sub(r'\t+', '  ', s)).replace('/opt/venv/bin/python -c', 'python3 -c').strip()
def run(c, s): return f'laptop$ {c}\n{out(s)}'
def keep(s, *what): return '\n'.join(l for l in s.split('\n') if any(re.search(w, l) for w in what))
def dig(c, s, *what): t = keep(s, *what); t = re.sub(r', id: \d+', '', t).replace(';; ->>HEADER<<- opcode: QUERY, ', ''); return f'laptop$ {c}\n{out(t)}'
tr = lambda cells, on=False: f'<tr{" class=on" if on else ""}>'.replace('class=on', 'class="on"') + ''.join(f'<td class="n">{c[1:]}</td>' if str(c).startswith('#') else f'<td>{c}</td>' for c in cells) + '</tr>'
code = lambda s: f'<code>{s}</code>'
OLD, NEW = '203.0.113.10', '203.0.113.77'
assert [a['address'] for a in P['asks']] == [OLD] * 3 + [NEW] and P['short'] == dict(ana=OLD, ben=NEW, source=NEW) and 'exit' not in P['ben']
assert {a['questions'] for a in N['typo'][::2]} == {1} and {a['questions'] for a in N['typo'][1::2]} == {0} and set(W['cold questions']) == {3} and set(W['warm questions']) == {0} and [len(x[2]) for x in W['other name']] == [2] * 5
assert C['hosts']['python questions'] == [] and C['hosts']['getent'].split()[:3] == ['203.0.113.99', 'STREAM', 'chat.test'] and {l.split()[0] for l in C['hosts']['getent'].split('\n')} == {'203.0.113.99'}
first = collections.Counter(o[0] for o in K['order']); assert all(sorted(o) == sorted(K['order'][0]) for o in K['order']); names = sorted(first)
OUT = {
    'ana fails': run('curl -sS https://chat.test/v1/messages \\\n    --json \'{"question":"What colour is the sky?"}\'', P['ana']),
    'several': run('dig +short models.chat.test', '\n'.join(K['order'][0])),
    'dig': dig('dig chat.test', W['dig'], 'status:', r'^chat\.test', 'Query time', 'SERVER'),
    'dig no': dig('dig chatt.test', re.sub(r'(\tSOA)\t.*', r'\1 ...', N['typo dig']), 'status:', r'SOA'),
    'no errors': run('curl -sS https://chatt.test/', N['curl']) + '\n\n' + run('python3 -c \'import socket; socket.getaddrinfo("chatt.test", 443)\'', N['python']),
    'kinds': '\n\n'.join(run(c, K[k]) for k, c in (('CNAME', 'dig +noall +answer www.chat.test'), ('MX', 'dig +noall +answer chat.test MX'))),
    'kinds rest': '\n\n'.join(run(c, K[k]) for k, c in (('TXT', 'dig +noall +answer chat.test TXT'), ('NS', 'dig +noall +answer chat.test NS'))),
    'hosts': run('getent ahostsv4 chat.test', C['hosts']['getent'].split('\n')[0]) + '\n\n' + run('dig +short chat.test', C['hosts']['dig']),
    'resolv': run('cat /etc/resolv.conf', C['resolv.conf']),
    'source': run('dig +short NS chat.test', R['NS']) + '\n' + run('dig +short @ns1.chat.test chat.test', R['at ns1']),
}
assert all([x[1] for x in V6[k]] == [q] * 5 for k, q in (('later', ['question: chat.test. AAAA']), ('at once', [])))
V = {'v6 later': med([x[0] for x in V6['later']]), 'v6 once': med([x[0] for x in V6['at once']]), 'ana': P['short']['ana'], 'ben': P['short']['ben'], 'cold': med(W['cold']), 'warm': med(W['warm']), 'other': med([x[1] for x in W['other name']]), 'no first': med([a['ms'] for a in N['typo'][::2]]), 'no second': med([a['ms'] for a in N['typo'][1::2]]), 'httpx': KE['httpx'], 'no left': re.search(r'(\d+)\s+IN\s+SOA', N['typo dig'])[1],
     'first counts': ', '.join(f'{first[a]} times {a}' for a in names[:2]) + f' and {first[names[2]]} times {names[2]} stood first', 'live answers': str(sum(len(s['answers']) for s in L))}
say = {None: ('first', 'nothing lowered'), 41: ('second', 'time lowered to 5 s at second 41'), 2: ('third', 'time lowered to 5 s at second 2')}
# when the resolver asked the source: at 0, and wherever the seconds left go up again, with the time it was given
asked = {n: [(a[0], a[2]) for j, a in enumerate(M[n]['answers']) if not j or a[2] > M[n]['answers'][j - 1][2]] for n in M}
yes = lambda n: next(a[0] for a in M[n]['answers'] if a[1] == NEW)
def three(k):
    a = [x.split()[0] if x else '' for x in R[k]]; return ['nothing' if not x else 'new' if x in (NEW, '203.0.113.88') else 'old' for x in a]
rout = [('resolver still old', 'the resolver remembers the old answer', 'wait until its time has run out'), ('hosts file', "a line in your computer's hosts file, or your computer's own memory", 'remove the line, or empty the memory (section 8)'),
        ('forgotten at the source', 'the change was never made, or made in the wrong place', 'change the entry'), ('asked too early', 'somebody looked the name up before it existed', 'wait until the no has run out')]
assert [three(r[0]) for r in rout] == [['new', 'old', 'old'], ['new', 'new', 'old'], ['old'] * 3, ['new', 'nothing', 'nothing']]
E_ = N['early']; assert [e['address'] for e in E_] == [None] * 3 + ['203.0.113.88']
early = [['#0', 'somebody looks the name up', '"no such name"', f'"no such name", {E_[0]["left"]} s left'], ['#5', 'the team makes the entry', '203.0.113.88', ''], ['#10', 'you look it up', '203.0.113.88', f'"no such name", {E_[1]["left"]} s left'],
         ['#20', 'you look it up again', '203.0.113.88', f'"no such name", {E_[2]["left"]} s left'], ['#31', 'and again', '203.0.113.88', '203.0.113.88']]
c = lambda k: [med(C[k]['ms']), C[k]['says']]
ROWS = {
    'laptop': [['#' + (f'{r["t"]:.0f}' if r['t'] else '0'), "Ana's laptop" if r['frm'] == 'laptop' else 'her resolver', 'her resolver' if r['frm'] == 'laptop' else "Ana's laptop", f'#{r["bytes"]}', 'question: the address of chat.test?' if 'question' in r['what'] else f'answer: {OLD}, good for 60 s'] for r in W['laptop']],
    'moves': [[*say[M[n]['lowered']], ', '.join(str(a[0]) for a in asked[n] if a[0] <= yes(n)), f'#{yes(n) - 42} s'] for n in M],
    'early': early,
    'list': [['one resolver, which works', c('one, fine')[1], f'#{c("one, fine")[0]} ms'], ['the first reports an error, the second works', c('first reports an error')[1], f'#{c("first reports an error")[0]} ms'],
             ['the first is silent, the second works', c('first is silent')[1], f'#{c("first is silent")[0]} ms'], ['only one resolver, and it is silent', 'Temporary failure in name resolution', f'#{c("only one, silent")[0]} ms']],
    'kept': [[n, f'#{KE[k]["pairs"]}'] + [f'{sum(x[1] == a for x in KE[k]["places"])}' + w for a, w in ((OLD, ''), (NEW, ''))] for k, n in (('kept', 'keeps its connection'), ('new', 'opens a new one for each request'))],
    'routine': [three(k) + [w, d] for k, w, d in rout],
}
assert [yes(n) for n in M] == [60, 60, 45] and all(len({x[1] for x in KE[k]['places']}) == q for k, q in (('kept', 1), ('new', 2)))
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t)
        t = re.sub(r'@@ROWS ([^@]+)@@', lambda m: '\n'.join(tr(r, m[1] == 'moves' and i == 2 or m[1] == 'list' and i == 2) for i, r in enumerate(ROWS[m[1]])), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    mv = [dict(name=n, lowered=M[n]['lowered'], answers=[[a[0], int(a[1] == NEW), a[2]] for a in M[n]['answers']]) for n in M]
    data = dict(live=[{k: s[k] for k in ('name', 'ttl', 'move', 'asks')} for s in L], moves=mv, cold=int(med(W['cold'])), laptop=[[r['t'], r['bytes']] for r in W['laptop']])
    open(H + '/../parts/40_js_dn_data.js', 'w').write('// written by src/lesson4/fill.py from the recorded runs; do not edit by hand\nwindow.DND=' + json.dumps(data, separators=(',', ':')) + ';\n')
