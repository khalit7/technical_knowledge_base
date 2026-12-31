"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_lb_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); F = lambda n: open(f'{H}/{n}').read().rstrip()
part = lambda n, head: re.split(r'\n===? ', re.split(r'(?:^|\n)===? ' + re.escape(head) + r'[^\n]*\n', R(n), maxsplit=1)[1])[0].rstrip()
W = json.load(open(H + '/out/walls.json')); names = [l[:20].strip() for l in W[0]['out'][1:]]; assert len(W) == 32 and len(names) == 10 and all(r['out'][0] == 'average: 0.91' for r in W)
none = next(r for r in W if not r['on']); assert none['owner'] == 'user 0' and none['code'] is None
def short(r):
    o = []
    for l in r['out'][1:-1]:
        t = l[20:].strip(); u = re.search(r'used ([\d.]+)', t)
        o.append(('1' if u[1] == '1.0' else '0') + u[1] if u else '0' if t.startswith('WORKED') else '2' + re.sub(r"^stopped: (\[Errno -?\d+\] )?|: '.*", '', t))   # 0 worked, 1 capped, 2 refused or killed
    return o + [f"{'2' if r['code'] == 124 else '0'}"]
D = dict(names=names, runs={'+'.join(r['on']): short(r) for r in W})
T = R('rights').split('\n== '); lab = {'root, Docker': "<code>root</code>, Docker's default", 'root, --cap': '<code>root</code>, <code>--cap-drop ALL</code>', '--user 1000': '<code>--user 1000</code>'}
rr = ''.join('<tr><td>' + next(v for k, v in lab.items() if t.startswith(k)) + '</td>' + ''.join(f'<td>{"yes" if a == "yes" else a.replace("no: ", "no: ")}</td>' for a in re.findall(r'(?:user 1000|user 0|/etc) +(yes|no: .*)', t)) + '</tr>\n' for t in T[1:]); assert rr.count('<td>') == 12
pr = lambda t: re.findall(r'^([a-z_]+(?: \(user\))?) {2,}(.*)$', t, re.M); A, B, C = pr(part('filter', 'probe, root')), pr(part('filter', 'probe, user 1000')), pr(part('guest', 'nofilter')); assert A == B and len(A) == len(C) == 6
nice = lambda t: re.sub(r'error (\d+): (.*)', r'error \1, "\2"', t); prow = '\n'.join(f'<tr><td><code>{a.replace(" (user)", "")}</code></td><td>{nice(x)}</td><td>{nice(y)}</td></tr>' for (a, x), (_, y) in zip(B, C) if a != 'userfaultfd')
su = R('setuid').split('\n'); sid = [l for l in su if l.startswith('uid=')]; cut = lambda l: re.sub(r' (gid|groups)=\S+', '', l)
nw = part('network', 'none').split('\n'); dns = 'socket.gaierror: ' + W[4]['out'][8].split('stopped: ')[1] if 'network' in W[4]['on'] else None
net = next(r for r in W if r['on'] == ['network']); dns = net['out'][8].split('stopped: ')[1]; assert 'name resolution' in dns
V = {'rights rows': rr, 'probe rows': prow, 'setuid a': cut(sid[0]), 'setuid b': cut(sid[1]), 'nfiles': part('guest', 'files'), 'dns': html.escape(dns), 'logbytes': f"{int(R('logs').split(chr(10))[-1]):,}"}
OUT = {'first': '\n'.join(l.rstrip() for l in none['out']), 'limits': R('tail'), 'greedy': part('guest', 'byhand'), 'pevents': part('guest', 'events').split('\n')[0], 'mevents': '\n'.join(part('guest', 'events').split('\n')[1:]), 'where': part('limits', 'where'), 'cgro': R('cgro').split('\n')[0], 'tmpfs': '\n'.join(R('files').split('\n')[-2:]), 'filter': R('filter').split('\n==')[0], 'final': R('final').rsplit('\n', 1)[0]}
assert R('final').endswith('exit 124') and R('files').startswith('generated.py\nresults.csv') and part('guest', 'tree') == 'max\nKilled\nexit 137'
FILES = {n: F(n) for n in os.listdir(H) if n.endswith(('.py', '.sh'))}
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        s = open(p).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: html.escape(d[q[1]], quote=False) if esc else d[q[1]], s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/40_js_lb_data.js', 'w').write('// written by src/lesson18/fill.py from the 32 recorded runs (out/walls.json); do not edit by hand\nwindow.LBD=' + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + ';\n')
    if 'show' in os.environ: [print('--', a, c, sep='\n') for a, c in {**V, **OUT}.items()]; print(D['runs'][''], D['runs']['user+limits+files+network+time'])
