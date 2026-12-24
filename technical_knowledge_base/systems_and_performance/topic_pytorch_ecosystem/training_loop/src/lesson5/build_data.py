"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ its output; @@TRAIN r@@ the output of train.py; @@GIFT@@ the refusal, shortened; @@HALF@@ the message of a half file; @@MOVED@@ the refused step after .to(float64);
@@ORDERS@@, @@IDLE@@, @@LEFT@@ table rows; @@JSON key@@ recorded data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l5.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def orders():
    names = {'batch forward backward update clear': ('batch, forward, backward, update, clear (section 1)', 'the slopes of this batch', 1), 'clear forward backward update': ('clear, batch, forward, backward, update', 'the same; every loss equal to the row above', 0),
             'forward backward clear update': ('batch, forward, backward, <b>clear, update</b>', 'nothing: <code>None</code>', 0), 'forward update backward clear': ('batch, forward, <b>update, backward</b>, clear', 'nothing: <code>None</code>', 0), 'forward backward update': ('batch, forward, backward, update, <b>never clear</b>', 'the sum of all slopes so far', 0)}
    out = ''
    for k, (n, why, on) in names.items():
        v = [f"{r['last loss']:.4f}" for r in D['orders'][k]]; lo, hi = min(v), max(v)
        out += f'<tr{" class=\"on\"" if on else ""}><td>{n}</td><td class="n">{lo if lo == hi else f"{lo} to {hi}"}</td><td>{why}</td></tr>'
    return out
def left():
    names = {'nothing': 'nothing', 'model': 'the parameters', 'optimiser': "the optimiser's memory", 'gen': "the generator's state", 'step': 'the step number'}; out = ''
    for k, n in names.items():
        r = D['left out'][k]; l = [f'{v:.4f}' for v in r['losses']]; f = r['first step that differs']
        out += f'<tr{" class=\"on\"" if k == "nothing" else ""}><td>{n}</td><td class="n">{l[0]}</td><td class="n">{l[1]}</td><td class="n">{l[3]}</td><td>' + (f'step {f}' if f else 'none, but it goes on for 500 steps more' if k == 'step' else 'none; the table is equal to the last bit') + '</td></tr>'
    return out
def idle():
    r = D['no new slope: [e after h, largest, how many moved]']; return ''.join(f'<tr><td>{n}</td><td class="n">{r[k][2]:,}{" of 4,225" if k == "zeros" else ""}</td><td class="n">{r[k][1]:.4f}</td></tr>' for k, n in (('None', '<code>None</code>'), ('zeros', 'zeros')))
def gift():
    t = [l.strip() for l in P['gift']['error']]; a = next(l for l in t if l.startswith('_pickle')).split('. ')[0]; b = next(l for l in t if l.startswith('WeightsUnpickler')).split('. ')[0]; return e(f'{a}. [...]\n{b}. [...]')
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'TRAIN': lambda n: e(D['train'][n]), 'GIFT': lambda _: gift(), 'ORDERS': lambda _: orders(), 'LEFT': lambda _: left(), 'IDLE': lambda _: idle(),
        'MOVED': lambda _: e(D['AdamW after model.to(float64), its next step'].split(': ', 1)[1]), 'HALF': lambda _: e(D['crash'][next(k for k in D['crash'] if 'cut in half' in k)].split('. ')[0].split(': ', 1)[1]), 'JSON': lambda k: json.dumps(D[k], separators=(',', ':')), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
