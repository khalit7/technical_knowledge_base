"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_cn_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); F = lambda n: open(f'{H}/{n}').read().rstrip()
names = ['trainer', 'worker 0', 'worker 1']; ids = [re.findall(r'\d+', l) for l in R('both').split('\n')]; outn, inn = [i[0] for i in ids], [i[1] for i in ids]
assert inn == ['1', '7', '8'] and [l.split()[0] for l in R('outside').split('\n')] == outn
order = lambda n: '\n'.join(sorted((l.replace('trainer :', 'trainer:') for l in R(n).split('\n') if 'I am process' in l)))
view = lambda n: {l[:14].strip(): l[14:].strip() for l in R(n).split('\n')}
A, B = view('inside'), view('pc'); assert A['kernel'] == B['kernel'] and A['CPUs'] == B['CPUs'] and A['memory'] == B['memory']
short = {'folder /': (B['folder /'].replace(' boot cdrom', ' ...').split(' dev')[0] + ' home ... swapfile ... var', A['folder /'].split(' boot')[0] + ' ... var work')}
note = {'my number': 'own list', 'processes': 'own list', 'host name': 'own name', 'network': 'own cards', 'folder /': 'own files', 'system files': 'own files', 'user number': 'see below', 'kernel': '<b>the same</b>', 'CPUs': '<b>the same</b>', 'memory': '<b>the same</b>'}
viewrows = '\n'.join(f'<tr{" class=on" if "same" in note[k] else ""}><td><code>{k}</code></td><td>{html.escape(short.get(k, (B[k],))[0])}</td><td>{html.escape(short.get(k, (0, A[k]))[1])}</td><td>{note[k]}</td></tr>' for k in note)
numrows = '\n'.join(f'<tr><td>{n}</td><td class="n">{o}</td><td class="n">{i}</td></tr>' for n, o, i in zip(names, outn, inn))
bh = [l.split() for l in R('steps').split('\n') if l.endswith('/job.py')]; bn = [x[0] for x in bh]; assert R('steps').split('NSpid:\t')[1].split('\n')[0].split() == [bn[0], '1']
st = [[c.strip() for c in l.split('|')] for l in R('steps').split('\n') if l.count('|') == 5]
L = R('layers').split('\n--\n'); assert L[0].endswith('\ntraining') and L[1].endswith('training\nsaving') and 'c---------' in L[3]
steps = lambda n: [[re.sub(r'^Step \d+/\d+ : ', '', b.split('\n')[0]), 'Using cache' in b] for b in re.split(r'\n(?=Step)', R(n))]
G, Bd = steps('build_good'), steps('build_bad')
big = R('big').split('\n'); assert '483381976' in big[0] and big[2].split()[3] == '483MB' == big[3].split()[4]
fat = re.findall(r'^([\d.]+k?M?B) \|', R('fat'), re.M); assert fat[:3] == ['4.1kB', '100MB', '0B']
rl = [l.split()[0] for l in R('runc').split('\n') if 'unshare(' in l]; assert rl[0] != rl[1]
V = {'parent': st[0][1], 'r1': rl[0], 'r2': rl[1], 'nlay': re.search(r'layers of our image: (\d+)', R('history'))[1], 't out': outn[0], 'w1 out': outn[2], 'num rows': numrows, 'view rows': viewrows, 'pcproc': B['processes'], 'others': str(int(B['processes']) - 3), 'ns in': R('ns').split('\n')[0], 'ns pc': R('ns').split('\n')[1], 'bh': bn[0], 'kern': re.match(r'\d+\.\d+', A['kernel'])[0]}
lay = lambda s: re.sub(r'\bDec\b ', '', s)
OUT = {'rights': R('rights'), 'logs': order('logs'), 'outside': R('outside'), 'nspid': R('both').split('\n')[0].replace('\t', '  '), 'kill': R('kill'), 'byhand in': order('steps'), 'byhand out': '\n'.join(' '.join(x) for x in bh), 'l1': L[0].split('\n')[0], 'l1b': '\n'.join(L[0].split('\n')[1:]), 'l2': L[1].split('\n')[0], 'l2b': '\n'.join(L[1].split('\n')[1:]), 'l3': L[2].split('\n')[0], 'l3b': L[2].split('\n')[1], 'l4': lay(L[3]), 'diff': '\n'.join(sorted(R('diff').split('\n'), key=lambda l: 'ADC'.index(l[0]))), 'gone': R('gone').split('\n')[0], 'volume': R('volume'), 'owner': '\n'.join(R('owner').split('\n')[:2]), 'owner2': R('owner').split('\n')[2], 'limit': R('nolimit').split('\n')[0], 'parent': R('parent').split('\n')[0].replace('1 ', '', 1), 'history': '\n'.join(re.sub(r'/bin/sh -c (#\(nop\) +)?', '', l) for l in R('history').split('\n')[:5]), 'fat': '\n'.join(re.sub(r'/bin/sh -c ', '', l) for l in R('fat').split('\n')[1:3]), 'rootless': '\n'.join(R('rootless').split('\n')[2:])}
FILES = {n: F(n) for n in os.listdir(H) if n.endswith(('.py', '.sh'))}; FILES.update({a + '/Dockerfile': F(a + '/Dockerfile') for a in ('app_good', 'app_bad', 'app_fat')})
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        s = open(p).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: html.escape(d[q[1]], quote=False) if esc else d[q[1]], s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/40_js_cn_data.js', 'w').write('// written by src/lesson17/fill.py from the recorded runs; do not edit by hand\nwindow.CND=' + json.dumps(dict(out=outn, inn=inn, pc=int(B['processes']), steps=st, good=G, bad=Bd), separators=(',', ':'), ensure_ascii=False) + ';\n')
    if 'show' in os.environ: print(V); [print('--', a, c, sep='\n') for a, c in OUT.items()]
