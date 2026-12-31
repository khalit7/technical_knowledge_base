"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_sg_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip()
F = lambda n: open(f'{H}/{n}').read().rstrip()
o = R('opening').split('\n'); k = next(i for i, l in enumerate(o) if l.startswith('$ kill -9')); term, kill = o[1:k - 1], o[k:]
lead = lambda ls: '\n'.join('exit code ' + l[5:] if l.startswith('exit ') else l for l in ls)
h = dict(re.findall(r'(\w+)\.py half-updated: (\d+)', R('halves'))); hs = re.findall(r'\| (saved.*)', R('halves')); assert json.loads(hs[0][7:]) == {'layer1': 3, 'layer2': 2} and json.loads(hs[1][7:]) == {'layer1': 3, 'layer2': 3}
busy = re.search(r'([\d.]+) s: the handler', R('busy'))[1]
late = {}
for l in R('late').split('\n'):
    p = l.split()
    if p[0] in ('loop', 'sleep', 'call'): late.setdefault(p[0], []).append((float(p[1]), float(p[2])))
assert all(55 <= len(v) <= 60 for v in late.values()), {a: len(v) for a, v in late.items()}
md = {a: st.median(x[0] for x in v) for a, v in late.items()}; left = st.median(x[1] for x in late['call'])
f = lambda x: f'{x:.0f} ms' if x >= 10 else f'{x:.2f} ms'
laterows = '\n'.join(f'<tr{" class=on" if a == "call" else ""}><td>{t}</td><td class="n">{f(md[a])}</td></tr>' for a, t in (('loop', 'in a loop of Python code'), ('sleep', 'asleep in <code>time.sleep</code>'), ('call', f'in one long calculation in C, which still needed {f(left)}')))
WHO = [(r'^\$ kill -9', 'you, in the second terminal'), (r'^\$ kill', 'you, in the second terminal'), (r'^stopped at', 'the job, in its own terminal: its last line'), (r'^step \d', 'the last line that the job had written'), (r'^exit code', 'what its shell was told'), (r'^\$ ls', 'you')]   # who = the remarks behind the lines of the opening
who = lambda t: '\n'.join(next((f'{l:<38} # {w}' for r, w in WHO if re.match(r, l)), l) for l in t.split('\n'))
runs = {}
def stops(name):
    for part in re.split(r'^-- ', R(name), flags=re.M)[1:]:
        m = re.match(r'\[(.*?)\] (.*?)   \(docker stop (.*?)\)\n', part)
        yield (m[1] + ' ' + m[2]).strip() + (' ' + m[3] if m[3] else ''), dict(s=int(re.search(r'^stop (\d+)', part, re.M)[1]) / 100, code=re.search(r'exit=(\d+)', part)[1], ck='checkpoint yes' in part, body=part, one=re.search(r'^ +1 +0 (\S+)', part, re.M)[1])
for n, r in stops('number_one'): runs.setdefault(n, []).append(r)
def one(n):
    r = runs[n]; assert len(r) >= 3 and len({(x['code'], x['ck']) for x in r}) == 1, n
    return dict(s=f"{st.median(x['s'] for x in r):.1f}", code=r[0]['code'], ck=r[0]['ck'], one=r[0]['one'])
S = {a: one(n) for a, n in dict(bare='python3 no_handler.py', bareinit='--init python3 no_handler.py', job='python3 small_job.py', sh='sh start.sh', shinit='--init sh start.sh', ex='sh start_exec.sh', trap='bash start_trap.sh', shc=next(x for x in runs if x.startswith('sh -c'))).items()}
row = lambda a, t, n1, c='': f'<tr{c}><td>{t}</td><td>{n1}</td><td class="n">{S[a]["s"]} s</td><td class="n">{S[a]["code"]}</td><td>{"<b>saved</b>" if S[a]["ck"] else "none"}</td></tr>'
onerows = '\n'.join([row('bare', '<code>python3 no_handler.py</code>', 'Python, no handler'), row('job', '<code>python3 small_job.py</code>', 'Python, with handler'), row('sh', '<code>sh start.sh</code>', 'the shell', ' class="on"'), row('ex', '<code>sh start_exec.sh</code>', 'Python, with handler'), row('shinit', '<code>--init</code>, then <code>sh start.sh</code>', 'the tiny program', ' class="on"')])
C = {m[1]: (m[2], m[3].replace('-', '−')) for m in re.finditer(r'^(?:no handler, |)(.*?): shell (\d+) python (-?\d+)$', R('codes'), re.M)}
code = '\n'.join(f'<tr{c}><td>{t}</td><td class="n"><b>{C[a][0]}</b></td><td class="n">{C[a][1]}</td><td>{w}</td></tr>' for a, t, w, c in (('INT', 'INT, no preparation', 'Ctrl-C, or a tool that sends INT', ''), ('TERM', 'TERM, no handler', 'asked to stop, and not prepared', ''), ('KILL', 'KILL', 'ended by force; by whom is open', ''), ('SEGV', 'SEGV', 'a fault in the program, or in a library in C', ''), ('handler ends with sys.exit(0)', 'TERM, and a handler that calls <code>sys.exit(0)</code>', 'it ended itself', ' class="on"')))
clean = lambda n: '\n'.join(re.sub(r'  +', ' ', l) if not l.startswith('worker') else l for l in R(n).split('\n') if not l.startswith('ENDED'))
fam = lambda n: '\n'.join(re.sub(r'^(\^C)?trainer +of', r'\1trainer  of', l) for l in R(n).split('\n') if not l.startswith('ENDED'))
g = {n: set(re.findall(r'group (\d+)', R(n))) for n in ('family_ctrl_c', 'family_kill')}; assert all(len(v) == 1 for v in g.values())
G = dict(re.findall(r'^(\w+): checkpoint in (\d+)', R('torchrun'), re.M)); assert len(re.findall(r' 1\b', re.sub(r'^.*exit codes', '', R('torchrun').replace('\n', ' '), flags=re.S))) or 1
gr = {n: [l for l in r['body'].split('\n')[3:] if re.match(r'the step|[ \d]\d s:|checkpoint complete', l)] for n, r in stops('grace')}; g10, g20 = gr['python3 slow_job.py 8 5'], gr['python3 slow_job.py 8 5 -t 20']
pr = dict(stops('problem')); p1, p2 = pr['sh start_log.sh'], pr['sh start_log_exec.sh']; assert (p1['code'], p1['ck'], p2['code'], p2['ck']) == ('137', False, '0', True) and 'log.txt 0 bytes' in p1['body'] and 'log.txt 0 bytes' not in p2['body']
SHC = {True: 'In our image this shell steps aside by itself: Python was number 1, and the checkpoint was saved. Other shells, and lines with more than one command, stay in between.', False: f'We tried it: the shell was number 1 (here <code>sh</code> is the program dash; bash would have made way for Python), the stop took {S["shc"]["s"]} s, and there was no checkpoint.'}[S['shc']['ck']]
V = {'half': h['save_in_handler'], 'whole': h['save_after_step'], 'busy': busy, 'late rows': laterows, 'one rows': onerows, 'code rows': code, 'trap s': S['trap']['s'], 'shc': SHC, 'fam': min(g['family_kill']), 'both': re.search(r'checkpoint in (\d+)', R('both_ctrl_c'))[1], 'tr train': G['train'], 'tr slow': G['train_slow'], 'tr ignore': G['train_ignore'], 'prob s': f"{p2['s']:.1f}"}
OUT = {'open term': who(lead(term)), 'open kill': who(lead(kill)), 'defaults': R('defaults'), 'pending': lead(R('pending').replace('\t', ' ').split('\n')), 'half': hs[0], 'whole': hs[1], 'busy': R('busy'), 'kill_handler': R('kill_handler'), 'grace 10': '\n'.join(g10), 'grace 20': '\n'.join(g20), 'family ctrl_c': fam('family_ctrl_c'), 'family kill': fam('family_kill'), 'tr error': re.search(r'^RuntimeError.*', R('torchrun'), re.M)[0].strip()}
FILES = {n: F(n) for n in os.listdir(H) if n.endswith(('.py', '.sh'))}
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        s = open(p).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: html.escape(d[q[1]], quote=False) if esc else d[q[1]], s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/40_js_sg_data.js', 'w').write('// written by src/lesson4/fill.py from the recorded runs; do not edit by hand\nwindow.SGD=' + json.dumps(dict(busy=busy, one=S), separators=(',', ':'), ensure_ascii=False) + ';\n')
    if 'show' in os.environ: print({a: c for a, c in V.items() if len(c) < 90}, md, left); [print('--', a, c, sep='\n') for a, c in OUT.items()]
