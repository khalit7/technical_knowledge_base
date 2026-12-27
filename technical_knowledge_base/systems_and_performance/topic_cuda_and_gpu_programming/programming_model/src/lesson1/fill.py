"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_fk_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder, or a piece of it) and @@LINES name@@ (a program with one <span> per line, the kernel's marked) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
S = {m[1]: m[2].rstrip() for m in re.finditer(r'== (.+)\n([\s\S]*?)exit code \d+\n?', read('out/small.txt') + '\n')}
CODE = {m[1]: int(m[2]) for m in re.finditer(r'== (.+)\n[\s\S]*?exit code (\d+)', read('out/small.txt'))}
assert 'words of nvcc without -arch: 0' in read('out/tools.txt') and CODE['./square_no_arch'] == 0 and CODE['./checked_no_arch'] == 1
A = [l.split() for l in read('out/addresses.txt').split('\n')]                       # p + i address number; cx address; cx + 5 address
sq, ch = read('square.cu'), read('square_checked.cu')
err = lambda k: dict(re.split(r': +', l, maxsplit=1) for l in S[k].split('\n'))
OUT = {
    'puzzle': '$ nvcc square.cu -o square\n$ ./square\n' + S['./square_no_arch'],
    'addresses': '\n'.join(read('out/addresses.txt').split('\n')[:6]), 'two addresses': 'x    ' + A[0][3] + '\ncx   ' + A[6][1],
    'open card': S['./open_card'], 'three': '$ nvcc -arch=sm_120 square.cu -o square     (with <<<3, 256>>>)\n$ ./square\n' + S['./three'],
    'checked puzzle': '$ nvcc square_checked.cu -o square_checked\n$ ./square_checked\n' + S['./checked_no_arch'],
    'cure': '$ nvcc -arch=sm_120 square_checked.cu -o square_checked\n$ ./square_checked\n' + S['./square_checked'],
    'wrong x': '$ nvcc -arch=sm_120 square_checked.cu -o square_checked   (x, not cx)\n$ ./square_checked\n' + S['./wrong_x'], 'errors 2': S['./errors 2'], 'pointer.py': read('out/pointer.txt'),
}
E2, E1, E3, EN = (err(k) for k in ('./errors 2', './errors 1', './errors 3', './errors_no_arch 3'))
ask, back = 'asked after the launch', 'copy back'
assert E2[ask] == E2.get(ask) == 'no error' and 'illegal memory' in E2[back] and E1[ask] == 'invalid argument' and E1[back] == 'no error' == EN[back] == E3[ask] == E3[back] and 'PTX' in EN[ask]
assert A[0][3].endswith('3d0') and A[3][3].endswith('3dc') and A[5][3].endswith('3e4')   # section 2 explains these
assert (int(A[5][3], 16) - int(A[0][3], 16), int(A[7][3], 16) - int(A[6][1], 16)) == (20, 20)
LATE = read('out/late.txt').split('== '); OUT['late'] = LATE[1].split('\n', 1)[1].rstrip()
assert LATE[1] == LATE[2] == LATE[3] and 'correct launch: an illegal' in LATE[1] and 'out of memory' in LATE[4] and 'the launch failed' in LATE[6] and 'failed' not in LATE[5]
W3, W4, W5 = (LATE[i] for i in (7, 10, 11))   # the kernel after the failed one does not run; without a pause only the call that waits tells
assert LATE[7] == LATE[8] == LATE[9] and LATE[11].rstrip() == LATE[12].rstrip() == LATE[13].rstrip() and 'kernel:        -1 ' in W3 and 'correct launch: an illegal' in W3 and 'kernel:        6.25 ' in W4 and 'correct launch: no error' in W5 and 'Synchronize:                an illegal' in W5 and 'kernel:        -1 ' in W5
FILES = {n: read(n) for n in ('square.cu', 'square_checked.cu')}
FILES['pointer.py'] = '\n'.join(read('pointer.py').split('\n')[1:]).strip()
FILES['kernel'] = '\n'.join(sq.split('\n')[3:7]); FILES['check'] = re.search(r'#define CHECK[\s\S]*?\n  \}', ch)[0]
FILES['checked lines'] = '\n'.join(l for l in ch.split('\n') if ('CHECK(' in l and '#define' not in l and 'Free' not in l) or '<<<' in l)
# ---- times: the middle of the three program starts
T = read('out/times.txt'); mid = lambda what: sorted(float(x) for x in re.findall(re.escape(what) + r' \| median ([\d.]+)', T))
Q = {'back': mid('the launch has returned'), 'done': mid('the kernel is done'), 'card': mid('numbers: address on the card'), 'copy': mid('cudaMemcpy, then the kernel'), 'proc': mid('address of the processor, first launch'), 'again': mid('the same array, second launch')}
assert all(len(v) == 3 for v in Q.values()) and 'wrong results with the address of the processor: 0' in T and T.count('pageableMemoryAccess: 1') == 3
m = {k: v[1] for k, v in Q.items()}; n0 = lambda x: f'{round(x):,}'
V = {'t back': f"{m['back']:.1f}", 't done': n0(m['done']), 'w card': n0(m['card']), 'w copy': n0(m['copy']), 'w proc': n0(m['proc']), 'w spread': f"{n0(Q['proc'][0])} to {n0(Q['proc'][2])}", 'high': A[0][3][:-3], 'date': '27 December 2026'}
assert read('out/tools.txt').endswith('2026-12-27')
def lines(t): return ''.join(f'<span{" class=card-l" if 4 <= i <= 7 else ""}>{html.escape(l, quote=False) or " "}\n</span>' for i, l in enumerate(t.split('\n'), 1))
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda k: html.escape(d[k[1]], quote=False) if esc else d[k[1]], t)
        t = re.sub(r'@@LINES ([^@]+)@@', lambda k: lines(read(k[1] + '.cu')), t)
        sys.stdout.write(t)
else:
    rows = [l.split() for l in read('out/blocks.txt').split('\n')[1:]]
    P = read('out/pointer.txt').split('\n')
    data = dict(addr=[a[3] for a in A[:6]], vals=[float(a[4]) for a in A[:6]], cx=A[6][1], t={k: round(v, 2) for k, v in m.items()}, ptx=EN[ask], tensor=P[1], slice=P[2])
    assert len(rows) == 63
    open(H + '/../parts/50_js_fk_data.js', 'w').write('// written by src/lesson1/fill.py from the recorded runs; do not edit by hand\nwindow.FKD=' + json.dumps(data, separators=(',', ':')) + ';\n')
