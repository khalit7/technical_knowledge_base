"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_fc_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a part of an output, a value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); I = lambda s: int(s.replace(',', '')); num = lambda n: f'{n:,}'; E = lambda s: html.escape(s, quote=False)
row = lambda cells: '<tr>' + ''.join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(cells)) + '</tr>'; mid = lambda v: sorted(v)[len(v) // 2]
A = R('names_all'); cut = lambda s, a, b: s[s.index(a):s.index(b)].rstrip()
ep = R('epochs').split('\n')[:3]; assert len(ep) == 3 and '10,240,000' in ep[0] and all(' 0 bytes' in x for x in ep[1:])
D = R('deleted').split('\n'); f = lambda a, b: '\n'.join(D[D.index(a):D.index(b)])
dele = f('$ df -H /mnt/logs; du -sh --si /mnt/logs', '$ lsof +L1'); lsof = f('$ lsof +L1', '$ ls -l /proc/PID/fd')
P = [[(int(n), float(s), float(t), int(w)) for n, s, t, w in re.findall(r'piece +(\d+): +([\d.]+) s +at +([\d.]+) s +waiting in memory +(\d+) MB', R(f'pieces{k}'))] for k in (1, 2, 3)]; assert all(len(p) == 40 for p in P)
sync = [float(re.search(r'sync ([\d.]+)', R(f'pieces{k}'))[1]) for k in (1, 2, 3)]; L = R('pieces1').split('\n'); show = '\n'.join(L[:1] + ['...'] + L[11:19] + ['...'] + L[39:40])
rm = {}
for o, lim, s in re.findall(r'(\w+) +memory limit +([\d.]+) MB.*?file: ([\d. ]+)', R('room')): rm.setdefault(int(float(lim)), {})[o] = [float(x) for x in s.split()]
rm.pop(115)   # exactly at the edge: one of three epochs was read again in part
sz = {}
for k, n, r in re.findall(r'^ *(\w+) bytes in a call: *([\d,]+) calls, *(\d+) requests', R('sizes'), re.M): sz.setdefault(k, [n, []])[1].append(int(r))
span = lambda v: str(min(v)) if min(v) == max(v) else f'{min(v)} to {max(v)}'
def share(v): return 'nothing' if max(v[1:]) == 0 else 'everything' if min(v[1:]) == 1 else f'{100 * mid(v[1:]):.0f}%'
F = {}
for k, r, b in re.findall(r'(\w+) +shuffled.*?([\d,]+) requests, +([\d,]+) bytes from', R('files_slow')): F[k] = [I(r), I(b)]
t = [float(x) for x in re.findall(r'^([\d.]+) s, on', R('files_slow'), re.M)]; sp = dict(re.findall(r'(\d+)\t(\w+)', R('files')) and [(b, int(a)) for a, b in re.findall(r'(\d+)\t([\w.]+)', R('files'))]); c = {k: int(v) for k, v in re.findall(r'^(\w+): (\d+) calls', R('calls'), re.M)}
K = ('one_file', 'ten_shards', 'many_files'); cell = [('system calls', [num(c[k]) for k in K]), ('requests to the disk', [num(F[k][0]) for k in K]), ('space on the disk', [f'{sp[k] / 1e6:.2f} MB' for k in ('data.bin', 'shards', 'rows')]), ('time on the practice disk', [f'{x:.1f} s' for x in t])]
nine = R('calls').split('\n')[4:13]; five = [re.sub(r', \{st_mode.*?\}', ', ...', re.sub('AT_FDCWD, |\\|O_CLOEXEC', '', re.sub(r' {2,}', ' ', x))) for i, x in enumerate(nine) if i in (0, 1, 6, 7, 8)]; assert nine[0].startswith('openat') and nine[-1].startswith('close')
os_ = [float(x) for x in re.findall(r'^([\d.]+) s, on', R('order_slow'), re.M)]; O = [re.findall(r'^' + k + r': 2,500 read calls, ([\d,]+) requests', R('order'), re.M) for k in ('in order', 'shuffled')]; assert all(len(set(x)) == 1 for x in O)
fio = {}
for k, q, m, u in re.findall(r'^(.*?): (\d+) requests/s (\d+) MB/s (\d+) us', R('fio'), re.M): fio.setdefault(k, []).append((int(q), int(m), int(u)))
fio = {k: [mid([x[i] for x in v]) for i in range(3)] for k, v in fio.items()}; st = eval(re.search(r'\{.*?\}', R('state'))[0])
raw = lambda n: open(f'{H}/../../../src/debug/raw/{n}.txt').read(); pc = raw('pagecache').split('$ python /exp/pagecache.py\n')[1].split('\n\n')[0]; sl = raw('slowio'); sl = sl[sl.index('### cold'):sl.index('### host: container')].rstrip()
V = {'inode': re.search(r'(\d+) best', A)[1], 'epochs': E('\n'.join(ep)), 'again': E(R('again')), 'stat': E(A.split('\n$ ln')[0]), 'names': E('$ ln' + cut(A, '$ ln', '=== soft')[4:]), 'deleted': E(dele), 'lsof': E(lsof), 'room rows': '\n'.join(row([f'{l} MB', share(v['ordered']), share(v['shuffled'])]) for l, v in rm.items()).replace('<td>', '<td class=n>'),
     'order': E(''.join(f"$ python3 order.py {a}\n{R('order').split(chr(10))[i]}\n" for a, i in (("'in order'", 0), ('shuffled', 3))).rstrip()), 't order': f'{mid(os_[:3]):.1f} s', 't shuffled': f'{mid(os_[3:]):.1f} s', 'pieces': E(show), 'p total': f'{P[0][-1][2]:.1f} s', 'p sync': f'{sync[0]:.1f} s', 'p sum': f'{P[0][-1][2] + sync[0]:.1f} s',
     'size rows': '\n'.join(row([(num(int(k)) + ' bytes') if k != 'whole' else 'the whole file', sz[k][0], span(sz[k][1])]) for k in ('4096', '262144', '1048576', 'whole')).replace('<td>', '<td class=n>'), 'five': E('\n'.join(five)), 'ps': E('\n'.join(R('ps').split('\n')[:2])), 'pid': R('ps').split('\n')[1].split()[0], 'shard req': str(F['ten_shards'][0]),
     'file rows': '\n'.join(row([a, *b]) for a, b in cell), 'direct': E(re.sub(r'\n    [\s~^]+(?=\n)', '', R('direct'))), 'fio one': num(fio['randread 4k depth 1'][0]), 'fio deep': num(fio['randread 4k depth 32'][0]), 'fio bw': f"{fio['read 1m depth 8'][1] / 1000:.1f}",
     'state': f"{st['D']} of {sum(st.values())} looks found it in state D", 'case cache': E(pc), 'case slow': E(sl)}
OUT = {'late': R('late')}; FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('epochs.py', 'order.py', 'pieces.py', 'direct.py')}
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        x = open(p).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: E(d[m[1]]) if esc else d[m[1]], x)
        sys.stdout.write(x)
else:
    N = json.load(open(H + '/../../../src/world/numbers.json'))['by_hand (the small machine)']['lesson 15']; W = [[int(x) for x in m] for m in re.findall(r'read of page (\d+): \d request, pages (\d+) to (\d+)', R('windows'))]
    data = dict(ep=[[float(re.search(r'([\d.]+) s', x)[1]), I(re.search(r'([\d,]+) bytes', x)[1])] for x in ep], small=N, win=W, room=[[l, max(v['ordered'][1:]), mid(v['shuffled'][1:])] for l, v in rm.items()], late=float(re.search(r'after ([\d.]+)', R('late'))[1]), pieces=[[x[1], x[3]] for x in P[0]],
                files=dict(calls=[c[k] for k in K[1:]], req=[F[k][0] for k in K[1:]], space=[sp['shards'], sp['rows']], time=t[1:]), fio=fio)
    open(H + '/../parts/40_js_fc_data.js', 'w').write('// written by src/lesson15/fill.py from the recorded runs and the course\'s small machine; do not edit by hand\nwindow.FCD=' + json.dumps(data, separators=(',', ':')) + ';\n')
