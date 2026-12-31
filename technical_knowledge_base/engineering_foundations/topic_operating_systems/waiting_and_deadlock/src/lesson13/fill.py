"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_wd_data.js. With files: prints them with @@V name@@ (a value or an output) and @@FILE name@@ (a program of this folder; name:first text to last text cuts a piece) filled in."""
import html, json, os, re, sys, textwrap
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); sys.dont_write_bytecode = True
L = lambda n: R(n).split('\n')
def ask(n):   # the middle start of three, by looks
    q = sorted((int(a.replace(',', '')), b) for a, b in re.findall(r'looks: ([\d,]+) +CPU time: ([\d.]+) s', R(n))); assert len(q) == 3; return f'{q[1][0]:,}', q[1][1]
A = {k: ask(n) for k, n in (('ask', 'ask'), ('nap', 'ask_nap'), ('told', 'told'))}
hang = R('job_hang').split('- 60 seconds later\n'); h1 = hang[0].split('\n')[1:]; h2, spy = hang[1].split('- py-spy\n'); h2 = h2.rstrip().split('\n'); assert h1[:5] == h2[:5], 'the program moved'
one = L('job'); assert one[:5] == ['exit 124, 39 steps, last line: saving a checkpoint ...'] * 5
def keep(t, no): return '\n'.join(l for l in t.split('\n') if not re.search(no, l))
spyj = spy.split('\n\n', 1)[1]; spyj = keep(spyj, r'<module>|threading\.py')
look = R('loader_look').split('\n- '); w = look[1].split('\n\n', 1)[1].split('\n'); wn = re.search(r'^(\d+)', look[1])[1]
err = R('if_wait').split('IndexError: pop from empty list'); assert len(err) == 6
fl = R('fork_lock').split('- '); fl = {x.split('\n')[0]: x.split('\n', 1)[1].rstrip() for x in fl if x.strip()}
ll = {x.split('\n')[0]: x.split('\n', 1)[1].rstrip() for x in R('loader_lock').split('- ') if x.strip()}; assert set(L('loader_fork10')) == {'RuntimeError: DataLoader timed out after 5 seconds'} and len(L('loader_fork10')) == 10
dl = L('dead_loader'); i = dl.index('got batch 0')
watch = keep(R('job_watch').split('\n', 1)[1], r'threading\.py|<module>'); watch = re.sub(r'/work/', '', re.sub(r'Thread 0x\w+', 'Thread 0x...', watch))
g = R('gdb'); th = re.findall(r'^(Thread \d).*?\n(.*?)(?=\n\n|\n\[Inf)', g, re.M | re.S); gdb = '\n'.join(f'{a}\n' + '\n'.join(re.sub(r'0x\w+ in ', '', l) for l in b.split('\n') if 'pthread_mutex_lock' in l or 'two.c' in l) for a, b in th)
V = {'job tail': '\n'.join(one[one.index('step 37'):]), 'ask n': A['ask'][0], 'ask c': A['ask'][1], 'ask m': str(round(int(A['ask'][0].replace(',', '')) / 1e6)), 'nap n': A['nap'][0], 'nap c': A['nap'][1], 'told n': A['told'][0], 'told c': A['told'][1],
     'lost': R('lost'), 'if err': '\n'.join(l.replace('/work/', '') for l in err[0].rstrip().split('\n')) + '\nIndexError: pop from empty list', 'prefetch': L('prefetch')[0], 'dead a': dl[0], 'dead b': dl[i - 1] + '\n' + dl[i], 'slots': R('slots'),
     'limit': R('job_limit').split('\n- whole')[0].split('\n', 1)[1], 'fl fork': fl['fork'], 'fl spawn': fl['spawn'], 'll fork': ll['fork'].split('\n')[-1], 'fwarn': re.sub(r'pid=\d+', 'pid=...', L('fork_warn')[0].replace('/usr/lib/python3.13/', '.../')),
     'ps': '\n'.join(h1[:3]), 'ss1': h1[3], 'ss2': h2[3], 'pyspy': spyj, 'wpid': wn, 'pyspy w': '\n'.join(w[:2]), 'watch': watch, 'gdb': gdb, 'gpid': re.search(r'process (\d+)', g)[1]}
for f in ('job_order', 'job_apart', 'job_one'): assert L(f) == ['exit 0, 200 steps, 3 saved'] * 5, f
assert L('while_wait') == ['exit 0'] * 5 and len(set(L('prefetch'))) == 1
def piece(a):
    n, _, cut = a.partition(':'); s = open(f'{H}/{n}').read().rstrip()
    if cut: x, y = cut.split(' to '); i = s.index(x); s = textwrap.dedent(s[s.rfind('\n', 0, i) + 1:s.index(y, i) + len(y)])
    return html.escape(s, quote=False)
if len(sys.argv) > 1:
    for f in sys.argv[1:]: t = open(f).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: piece(m[1]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: html.escape(V[m[1]], quote=False), t))
else:
    sys.path.insert(0, H + '/../../../src/world'); import small_machine as sm
    d = dict(cpu=[int(h1[3].split()[0]), int(h1[4].split()[0])], q=sm.batch_queue(), opp=sm.two_locks(), same=sm.two_locks(order2=('model', 'log')))
    open(H + '/../parts/40_js_wd_data.js', 'w').write('// written by src/lesson13/fill.py from the recorded runs; do not edit by hand\nwindow.WDD=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print('\n'.join(f'== {k}\n{v}' for k, v in V.items()))
