"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_pr_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'
hund = lambda n: num(int(round(n, -2)) if n > 1000 else n)
look = [x.rstrip() for x in re.split(r'(?=^Name:)', R('look'), flags=re.M) if x.strip()]; assert len(look) == 2
look = [x.replace('\t', ' ') for x in look]; look = [re.sub(r'  +', ' ', x) for x in look]
rec = [dict(pid=re.search(r'\nPid: (\d+)', x)[1], ppid=re.search(r'PPid: (\d+)', x)[1], rss=re.search(r'VmRSS: (\d+)', x)[1], state=re.search(r'State: (\w)', x)[1]) for x in look]
fk = R('fork'); w = re.search(r'gave me 0 - I am (\d+)', fk)[1]; t = re.search(r'trainer: +fork gave me (\d+) - I am (\d+)', fk); assert t[1] == w; t = t[2]; assert f'my parent is {t}' in fk
b = re.findall(r'process (\d+)', R('become')); assert b[0] == b[1]
BA = [dict(re.findall(r'(\w+)=(\S+)', re.search(rf'^{k} .*$', R('before_after'), re.M)[0])) for k in ('before', 'after')]; x, y = BA
assert x['Pid'] == y['Pid'] and x['PPid'] == y['PPid'] and x['folder'] == y['folder'] == '/tmp'
kb = lambda s: num(int(s)) + ' kB'
ba = [('process number', x['Pid'], y['Pid'], 0), ('parent', x['PPid'], y['PPid'], 0), ('folder', x['folder'], y['folder'], 0), ('program', x['Name'], y['Name'], 1), ('memory in use', kb(re.search(r'VmRSS=(\d+)', R('before_after'))[1]), kb(re.findall(r'VmRSS=(\d+)', R('before_after'))[1]), 1), ('open things', x['open'].replace(',', ', '), y['open'].replace(',', ', '), 1)]
barows = '\n'.join(f'<tr{" class=on" if c else ""}><td>{a}</td><td><code>{p}</code></td><td><code>{q}</code></td><td>{"<b>changed</b>" if c else "stays"}</td></tr>' for a, p, q, c in ba)
C = {m[3]: (m[1], m[2]) for m in re.finditer(r'^shell (\d+) python (-?\d+)  <- (.*)$', R('codes'), re.M)}; assert re.search(r'command not found\nshell 127', R('codes'))
k = lambda s: next(v for q, v in C.items() if s in q); assert k('exit(256)') == ('0', '0') and k('9)') == ('137', '-9')
rows = [('the program came to its end', *k('pass')), ('an error that nobody caught: <code>1/0</code>', *k('1/0')), ('the program chose a number: <code>sys.exit(3)</code>', *k('exit(3)')), ('there is no such program: <code>trian</code>', '127', 'an error: FileNotFoundError'), ('it was ended by <code>KILL</code>', *k(' 9)')), ('it was ended by <code>TERM</code>', *k('15)'))]
code = '\n'.join(f'<tr{" class=on" if i > 3 else ""}><td>{a}</td><td class="n"><b>{s}</b></td><td{" class=n" if len(p) < 9 else ""}>{p.replace("-", "−") if len(p) < 9 else p}</td></tr>' for i, (a, s, p) in enumerate(rows))
ew = re.findall(r'(?:shell|python): +(\d+)', R('exec_word')); assert ew[0] != ew[1] and ew[2] == ew[3]
M = R('methods_calls'); runs = {}
for part in re.split(r'\n(?=\S)', M):
    h = re.match(r'(\w+(?: preload)?) total (\d+)', part); runs.setdefault(h[1], []).append((int(h[2]), [(int(a), int(c)) for a, c in re.findall(r' no (\d+) calls (\d+)', part)]))
med = lambda name, i: int(st.median(r[1][i][1] for r in runs[name])); tot = lambda name: int(st.median(r[0] for r in runs[name]))
m = dict(fork=med('fork', 1), spawn=med('spawn', 2), fs=med('forkserver preload', 3), server=med('forkserver preload', 2), trainer=med('spawn', 0), fsbad=med('forkserver', 3), helper=med('spawn', 1))
bt = R('bash_trace').split('\n'); sh = bt[2].split()[0]; ch = re.search(r'\) = (\d+)$', next(l for l in bt if ' clone(' in l))[1]
want = [r' clone\(', r' wait4\(-1,  <unf', r'execve\("/usr/bin/uname"', r'write\(1, "Linux', r'^' + ch + r' .*exit_group', r'wait4 resumed']; tr = []
for q in want:
    l = next(l for l in bt if re.search(q, l)); l = re.sub(r', 0x\w+ /\*.*?\*/', '', l); l = re.sub(r'clone\(.*\)', 'clone(...)', l); l = re.sub(r'resumed>.*\)', 'resumed> ...)', l); l = re.sub(r'\s+= ', ' = ', l)
    tr.append(('shell ' if l.split()[0] == sh else 'child ') + ' ' + re.sub(r'^\d+ +', '', l))
mini = R('mini').split('\n'); i = mini.index('mini$ cd /tmp'); mini = '\n'.join(mini[:i + 2] + ['  ...', next(l for l in mini if l.startswith('FileNotFound'))])
nv = R('never_wait').split('\n'); assert 'started and ended: 49' in nv; nv = '\n'.join(['...'] + [l for l in nv if re.search(r': 4[89]$', l)] + ['Traceback (most recent call last):', '  ...', nv[-1]])
no = '\n'.join(l for l in R('number_one').split('\n') if not l.endswith(' ps'))
f20 = dict(l.split(None, 1)[::-1] for l in R('fork20').split('\n')); V = {'first trainer': f20['trainer'], 'first worker': f20['worker 0'], 't': t, 'w': w, 'b': b[0], 'ba rows': barows, 'code rows': code, 'e1': ew[0], 'e2': ew[1], 'e3': ew[2], 'sc': ch, **{'m ' + a: hund(c) for a, c in m.items()}, 'tot fork': num(tot('fork')), 'tot spawn': num(tot('spawn')), 'tot fs': num(tot('forkserver')), 'tot fsp': num(tot('forkserver preload'))}
OUT = {'look 1': look[0], 'look 2': look[1], 'bash': 'Linux\n0\n' + '\n'.join(tr), 'mini': mini, 'never_wait': nv, 'number_one': no, 'fork_warning': re.sub(r'^\S+ ', '', R('fork_warning')), **{n: R(n) for n in ('twice', 'fork', 'two_workers', 'start_line_file', 'become', 'zombie', 'orphan', 'wait_c', 'thread')}}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('twice.py', 'look.py', 'fork.py', 'two_workers.py', 'start_line.py', 'become.py', 'mini.py', 'zombie.py', 'never_wait.py', 'orphan.py', 'thread.py', 'workers.py', 'wait_c.c')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: html.escape(d[q[1]], quote=False) if esc else d[q[1]], s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/40_js_pr_data.js', 'w').write('// written by src/lesson2/fill.py from the recorded runs; do not edit by hand\nwindow.PRD=' + json.dumps(dict(rec=rec, t=t, w=w, ba=ba, m={a: hund(c) for a, c in m.items()}), separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print({a: c for a, c in V.items() if len(c) < 60}); [print('--', a, c, sep='\n') for a, c in OUT.items()]
