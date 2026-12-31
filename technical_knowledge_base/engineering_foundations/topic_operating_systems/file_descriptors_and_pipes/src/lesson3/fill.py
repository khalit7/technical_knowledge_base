"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_fp_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'
rows = [(int(a), int(b.replace(',', ''))) for a, b in re.findall(r'(\d) workers: ([\d,]+) of', R('rows'))]; by = {w: [b for a, b in rows if a == w] for w in (0, 1, 2)}
assert by[0] == by[1] == [0] * 10 and min(by[2]) > 100 and re.findall(r': ([\d,]+) of', R('rows_right')) == ['0'] * 3
rows_table = ''.join(f'<tr{" class=on" if w == 2 else ""}><td>{w}</td><td class="n">{f'between {num(min(by[w]))} and {num(max(by[w]))}' if w == 2 else 'none'}</td></tr>' for w in by)
pipe = [l for l in R('no_end').split('\n') if re.search(r'x-* [34] ->', l) or re.match(r'l\S+ [34] ->', l)]; assert len(pipe) == 2 and pipe[0].split(' -> ')[1] == pipe[1].split(' -> ')[1] and pipe[1].startswith('l-w') and 'pipe_read' in R('no_end')
name = re.search(r'\d+', pipe[0].split('->')[1])[0]
w = R('watch').split('\n'); count = [int(x) for x in w[:3]]; good = [int(x) for x in R('watch_with').split('\n')[:3]]; assert good == [3, 3, 3]
pace = (count[2] - count[0]) / 4; reach = round((1024 - count[0]) / pace) + 1
watch = ''.join(f'<tr{c}><td>{n}</td>' + ''.join(f'<td class="n">{x}</td>' for x in v) + '</tr>' for n, v, c in (('keeps every file', count, ' class=on'), ('with <code>with</code>', good, '')))
size = [int(x.replace(',', '')) for x in re.findall(r'^([\d,]+) bytes', R('batch_trace'), re.M)][::3]; msg = re.findall(r'or more: (.+)', R('batch_trace')); assert size[1] == 784 * size[0] and msg == ['152 359'] * 3 + ['152 365'] * 3, msg
msg = ['359', '365']
message = ''.join(f'<tr><td>64 pictures of 3 × {p} × {p}</td><td class="n">{num(s)}</td><td class="n">{m}</td></tr>' for p, s, m in zip((8, 224), size, msg))
S = {}
for k, v in re.findall(r'shm_(\d+)m_\d+\n.*\n +(.+)', R('shm')): S.setdefault(int(k), []).append(v)
good_runs = {k: sum('all batches' in x for x in v) for k, v in S.items()}
assert all(len(v) == 10 for v in S.values()) and all('all batches' in x or 'No space left' in x for v in S.values() for x in v) and good_runs[128] == good_runs[180] == 0 < good_runs[192] and good_runs[256] == 10, good_runs
shm = ''.join(f'<tr><td>{k}m</td><td class="n">{num(k * 2 ** 20)}</td><td>{f"{good_runs[k]} of 10 worked"}</td></tr>' for k in S)
err = S[128][0]; we = open(H + '/with_end.py').read(); assert R('with_end').endswith('exit code 0')
trace = '\n'.join(R('redirect_trace').split('\n')[:5]); trace = re.sub(r' +=', ' =', trace.replace('AT_FDCWD, ', '').replace(', 0666', '').replace('O_WRONLY|O_CREAT|O_TRUNC', '...')); trace = re.sub(r', 0x\w+ /\*.*?\*/', '', trace).replace('/opt/v/bin/python3', '.../python3')
V = {'pipe': name, 'rows table': rows_table, 'pipe lines': '\n'.join(pipe), 'with end part': we.rstrip(), 'with end out': '$ python3 with_end.py\n' + R('with_end').rsplit('\n', 1)[0], 'yes': '\n'.join(R('broken').split('\n')[:2]), 'broken': R('broken').split('\n')[-1],
     'watch table': watch, 'watch top': w[3], 'reach': str(reach), 'message table': message, 'pass out': '\n'.join(R('pass_on').split('\n')[:3]), 'shm error': html.escape(err), 'shm table': shm}
OUT = {k: R(k) for k in ('open_two', 'bad', 'position', 'batch', 'how_full', 'slow_reader', 'one_read', 'shared')}; OUT['leak'] = '$ python3 leak.py\n' + R('leak').split('\n')[0]; OUT['open_two'] = '$ python3 open_two.py\n' + OUT['open_two'].replace('/tmp/rows.txt', '/work/rows.txt')
OUT['open_two'] = OUT['open_two'].replace('/work/', '/tmp/'); OUT['redirect_trace'] = trace; OUT['rows_forkserver'] = R('rows_forkserver')
for k in ('position', 'how_full', 'slow_reader', 'shared'): OUT[k] = f'$ python3 {k}.py\n' + OUT[k]
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in os.listdir(H) if n.endswith('.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], t)
        sys.stdout.write(t)
else:
    open(H + '/../parts/40_js_fp_data.js', 'w').write('// written by src/lesson3/fill.py from the recorded runs; do not edit by hand\nwindow.FPD=' + json.dumps(dict(count=count, good=good, reach=reach, pipe=name), separators=(',', ':')) + ';\n')
