"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_pf_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'; I = lambda s: int(s.replace(',', ''))
row = lambda cells, on=False: f'<tr{" class=on" if on else ""}>' + ''.join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(cells)) + '</tr>'
ten = [[I(x) for x in m] for m in re.findall(r'VmSize: +([\d,]+) MB\n.*?VmRSS: +([\d,]+) MB', R('ten_gb'))]; assert len(ten) == 4 and ten[0][0] + 10000 == ten[1][0]
tf = [re.findall(r'[\d,]+(?= (?:minor|major|bytes))', l) for l in R('torch_faults').split('\n')]; assert len(tf) == 6 and {l[1] for l in tf[::2]} == {tf[0][1]} and {l[1] for l in tf[1::2]} == {'0'}
al = sorted({int(l.split()[0]) for l in R('all_rows').split('\n')})
fk = [(I(a), float(b)) for a, b in re.findall(r'([\d,]+) faults +of its own +([\d.]+)', R('fork_copy'))]
W = {k: [[int(a), int(b), int(c)] for a, b, c in re.findall(r'(\d+) batches: worker 0 +(\d+) MB worker 1 +(\d+) MB', R('workers_' + k))] for k in ('list_fork', 'array_fork', 'list_forkserver', 'array_forkserver')}
assert all(abs(b - c) <= 3 for v in W.values() for _, b, c in v)
fs = lambda k: (lambda s: str(min(s)) if len(s) == 1 else f'{min(s)} to {max(s)}')({x for r in W[k] for x in r[1:]})
L = {h: re.findall(r'^(.+?)  +its own +(\d+) MB +pages of files +(\d+) MB', R('load_' + h), re.M) for h in ('read', 'map')}; assert [x[0] for x in L['read']] == [x[0] for x in L['map']]
Q = {}
for h, n, b in re.findall(r'(\w+) +([\d,]+) rows: +([\d,]+) bytes', R('rows')): Q.setdefault((h, I(n)), set()).add(I(b))
assert all(len(v) == 1 for v in Q.values()); Q = {k: min(v) for k, v in Q.items()}
hg = [sum(I(x) for x in re.findall(r'(?:2,499|7,500) +([\d,]+) faults', r)) for r in R('first_touch_huge').split('nothing')[1:]]; assert len(hg) == 3
calls = '\n'.join(l for l in R('one_row_calls').split('\n') if l.startswith(('openat', 'mmap', 'read')))
V = {'refused': re.sub(r'^.*?(\w+Error)', r'\1', html.escape(R('promise_too_much'))).replace('ArrayMemoryError', 'ArrayMemoryError').replace(' for an array', '\nfor an array'),
     'torch rows': '\n'.join(row([n, *t], i == 0) for i, (n, t) in enumerate((('files only on the disk', tf[0]), ('again, at once', tf[1])))),
     'one row calls': html.escape(calls), 'all rows': ' or '.join(map(str, al)), 'fork read': str(fk[1][0]), 'fork write': num(fk[2][0]),
     'worker rows': '\n'.join(row([num(a[0]), f'{a[1]} MB', f'{b[1]} MB']) for a, b in zip(W['list_fork'], W['array_fork'])).replace('<td>', '<td class=n>'),
     'fs list': fs('list_forkserver'), 'fs array': fs('array_forkserver'),
     'load rows': '\n'.join(row([a[0], a[1], a[2], f'<b>{b[1]}</b>', b[2]]) for a, b in zip(L['read'], L['map'])),
     'rows rows': '\n'.join(row([n, num(Q[k, 1]), num(Q[k, 1000])], k == 'map') for k, n in (('map', 'mapped'), ('told', 'mapped, with <code>MADV_RANDOM</code>'), ('read', '<code>os.pread</code>, 1,024 bytes at a time'))),
     'cut': 'Bus error (core dumped)'.join(['1\n', '\n$ echo $?\n135']), 'huge range': f'{hg[0]}, {hg[1]} and {hg[2]}'}
def case(k, t):
    s = open(f'{H}/../../../src/debug/raw/cow_{k}.txt').read(); m = re.search(t + r'.*\n(?:.*\n){2}  worker 0 +(\d+) +(\d+) +(\d+)', s); return list(m.groups())
V['case rows'] = '\n'.join('<tr><td>' + n + '</td>' + ''.join(f'<td class="num">{x}</td>' for x in case(k, t)) + '</tr>' for n, k, t in (('list, first batch', 'list', 'after the first batch'), ('list, after one epoch', 'list', 'after one epoch'), ('NumPy, after one epoch', 'numpy', 'after one epoch'), ('Arrow, after one epoch', 'arrow', 'after one epoch')))
assert R('cut').split('\n')[:2] == ['1', 'exit 135']
OUT = {n: R(n) for n in ('ten_gb', 'first_touch', 'one_row', 'shared', 'fork_copy', 'counter', 'read_a_list')}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('ten_gb.py', 'first_touch.py', 'one_row.py', 'shared.py', 'fork_copy.py', 'counter.py', 'read_a_list.py', 'workers.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], x)
        sys.stdout.write(x)
else:
    N = json.load(open(H + '/../../../src/world/numbers.json'))['by_hand (the small machine)']; ft = N['lesson 9 and 10, frames'] if 'lesson 9 and 10, frames' in N else None
    fork = next(v for k, v in N.items() if k == 'lesson 9, fork')
    data = dict(ten=ten, fork=fork, grow=dict(list=W['list_fork'], array=W['array_fork']), load=[[int(x[1]), int(x[2])] for x in L['map']], read=[[int(x[1]), int(x[2])] for x in L['read']], rows={k: Q[k, 1000] for k in ('map', 'told', 'read')})
    open(H + '/../parts/40_js_pf_data.js', 'w').write('// written by src/lesson9/fill.py from the recorded runs and the course\'s small machine; do not edit by hand\nwindow.PFD=' + json.dumps(data, separators=(',', ':')) + ';\n')
