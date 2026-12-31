"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_sy_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip()
T = R('times'); med = lambda k: st.median(float(x) for x in re.findall(re.escape(k) + r' ([\d.]+)', T)); num = lambda n: f'{n:,}'
one, usual, al, loop = (med(k) for k in ('one_by_one', 'usual', 'all_at_once', 'loop_only')); fn, clock, pp, w1 = (med(k) for k in ('function', '(vDSO)', 'getppid', 'write of 1 byte'))
ratio = round(one / float(f'{al:.2g}'), -1); assert 300 < ratio < 1500, ratio
near = lambda x, d: round(x, d) if d > 0 else int(round(x, d))
plain, traced = (st.median(float(x) for x in l.split(':')[1].split()) for l in T.split('\n') if 'seconds, 5 runs' in l)
per = round((traced - plain) * 10)
tiny = [re.match(r' *([\d,]+) bytes at a time: +([\d,]+) read calls, user ([\d.]+) s, system ([\d.]+)', l) for l in T.split('\n') if 'bytes at a time' in l]
rows = []
for size, n in dict((m[1], m[2]) for m in tiny).items():
    u, s = (st.median(float(m[k]) for m in tiny if m[1] == size) for k in (3, 4)); rows.append((size, n, u, s))
alone = dict(zip(('pass', 'sum', 'print'), re.findall(r'^(\d+) calls', R('alone'), re.M)))
py = re.match(r'(\d+) calls, (\d+) of them answered with an error, (\d+) with ENOENT\nC: (\d+) calls', R('hi_py_all')).groups(); c = py[3:]
calls = [re.match(r'(\w+)\(', l)[1] for l in R('hi_c_all').split('\n') if re.match(r'^[a-z_0-9]+\(', l)]
G = [('start and end the program', 'execve exit_group'), ('find, open, look at, read and close the C library and its list', 'access openat fstat close read pread64'), ('memory', 'brk mmap mprotect munmap'), ('settings for threads and limits', 'arch_prctl set_tid_address set_robust_list rseq prlimit64'), ('<b>our line</b>', 'write')]
assert set(calls) == set(' '.join(g[1] for g in G).split()), set(calls) ^ set(' '.join(g[1] for g in G).split())
assert len(calls) == int(c[0])
groups = '\n'.join(f'<tr><td>{a}</td><td><code>{b.replace(" ", "</code>, <code>")}</code></td><td class="n">{sum(x in b.split() for x in calls)}</td></tr>' for a, b in G)
WHAT = dict(zip(('ENOENT', 'EISDIR', 'EEXIST', 'EBADF', 'EAGAIN', 'EACCES'), ('open a file that is not there', 'open a folder for writing', 'make a folder that exists already', 'write to number 9, which is not open', 'read without waiting, and nothing is there yet', 'open the file of another user')))
errs = [re.search(r' (\d+) (E\w+) +(\w+)$', l) for l in R('errors').split('\n')]
errors = '\n'.join(f'<tr><td>{WHAT[m[2]]}</td><td class="n">{m[1]}</td><td>{m[2]}</td><td><code>{m[3]}</code></td></tr>' for m in errs)
summ = [re.findall(r'^ *\S+ +\S+ +\S+ +(\d+) +write$', R('summary'), re.M)][0]; assert summ == ['100000', '1'], summ
summary = '\n\n'.join(f'$ strace -c -e trace=write python3 {f}\n    calls  syscall\n{int(n):>9}  write' for f, n in zip(('one_by_one.py', 'all_at_once.py'), summ))
W = R('waiting'); cpu = re.findall(r'CPU time ([\d.]+)', W); rsi = re.search(r'rsi +(0x\w+)', R('registers'))[1]
TP = R('times_pc'); pc = lambda k: st.median(float(x) for x in re.findall(re.escape(k) + r' ([\d.]+)', TP)); TC = R('torch_calls'); trall = int(TC.split()[0]); tr = json.loads(re.search(r'at most: \d+ (\{.*\})', TC)[1].replace("'", '"')); assert set(tr) <= {'newfstatat', 'openat', 'read', 'getdents64', 'readlink'}, tr
log = re.search(r'traps: halt\[\d+\] general protection fault', R('guest_halt'))[0]; g = re.search(r'halt\[(\d+)\]', log)[1]
V = {'ratio': str(int(ratio)), 'one': str(round(one)), 'all': f'{al:.2g}', 'usual': f'{usual:.1f}', 'one_each': f'{one / 100:.2f}', 'fn': f'{fn:.1f}', 'clock': str(round(clock)), 'getppid': str(round(pp)), 'write1': str(int(round(w1, -1))),
     'getppid_ratio': str(int(round(pp / fn, -1))), 'plain s': f'{plain:.2f}', 'traced s': f'{traced:.2f}', 'alone pass': alone['pass'], 'alone sum': alone['sum'], 'alone print': alone['print'], 'rsi short': rsi[:4] + '...' + rsi[-3:], 'pc getppid': str(round(pc('getppid'))), 'pc write': str(int(round(pc('write of 1 byte'), -1))), 'torch all': num(trall), 'torch trips': num(sum(tr.values())), 'torch stat': num(tr['newfstatat']), 'torch open': num(tr['openat']), 'torch read': num(tr['read']), 'torch list': num(tr['getdents64'] + tr.get('readlink', 0)), 'torch s': str(round(sum(tr.values()) / 1000)), 'halt log': log + ' ...',
     'hi_py calls': py[0], 'hi_py errors': py[1], 'hi_py enoent': py[2], 'hi_c calls': c[0], 'c groups': groups, 'errors': errors, 'summary': summary, 'per traced': str(per), 'per2': str(2 * per), 'worse': str(int(round((.6 + 2 * per) / .6, 0))),
     'tiny64 calls': rows[0][1], 'tiny rows': '\n'.join(f'<tr{" class=on" if i == 0 else ""}><td>{s} bytes</td><td class="n">{n}</td><td class="n">{u:.2f} s</td><td class="n">{k:.2f} s</td></tr>' for i, (s, n, u, k) in enumerate(rows)),
     'wait ask': cpu[0], 'wait circles': cpu[1], 'wait asked': num(int(re.search(r'after asking (\d+)', W)[1]))}
OUT = {'files': '$ wc -c one.bin all.bin\n' + R('files').replace('cmp: no difference', '$ cmp one.bin all.bin\n(nothing: they are equal)'), 'hi_c': R('hi_c'), 'hi_trace': R('hi_trace'), 'missing': R('missing'), 'missing_trace': R('missing_trace')}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('one_by_one.py', 'all_at_once.py', 'hi_os.py', 'hi.c', 'halt.c', 'log.py', 'ask.py')}
FILES['c trace'] = R('hi_c_all')
SHOW = {'x = sum(range(1_000_000))': 'It only computes.', 'print("hi", flush=True)': 'One write. Without flush=True it would come later, at a line end or at the end of the program.', 'f = open("data.txt")': 'openat opens the file; then fstat, ioctl and lseek: how large, a terminal, where are we?', 'text = f.read()': 'lseek, fstat, and two reads: the first brings all 11 bytes, the second brings 0, which means "the end".',
        'f.close()': 'One close.', 'time.time()': 'None: the vDSO answers inside the program.', 'time.sleep(0.1)': 'One call that waits: clock_nanosleep.', 'random.random()': 'It only computes. (The start value came from the kernel once, at the import.)', 'b = bytearray(100_000_000)': 'One mmap: a large piece of new memory.', 'import json': 'Find, open and read a few files of Python code.', 'import torch': 'More than half are newfstatat: is this file there, and how old is it?'}
L = {m[2].strip(): int(m[1]) for m in (re.match(r'^ *(\d+)  (.+?)(?:  +.*)?$', l) for l in R('lines').split('\n')) if m}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], t)
        sys.stdout.write(t)
else:
    pieces = [[int(s), int(n), round(med('\n' + s), 3)] for s, n in (l.split() for l in R('pieces').split('\n'))]
    sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True; import small_machine as sm
    m = sm.share_cpu({'notebook': [(1, 5), (1, 5), (1, 0)], 'trainer': [(13, 0)]}, 3)['runs']; key = [r['end'] for r in m if r['who'] == 'notebook'][:2]
    data = dict(wait=dict(runs=[{k: r[k] for k in ('cpu', 'who', 'start', 'end')} for r in m], asleep=[[t, t + 5] for t in key]), pieces=pieces, lines=[[k, L[k], v] for k, v in SHOW.items()], write1=int(round(w1, -1)), rsi=rsi)
    open(H + '/../parts/40_js_sy_data.js', 'w').write('// written by src/lesson1/fill.py from the recorded runs; do not edit by hand\nwindow.SYD=' + json.dumps(data, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print({k: v for k, v in V.items() if len(v) < 60}, pieces, L)
