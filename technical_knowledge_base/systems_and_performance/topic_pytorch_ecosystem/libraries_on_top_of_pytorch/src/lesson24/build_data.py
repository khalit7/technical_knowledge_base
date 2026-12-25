"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@PART f a b@@ its lines a to b, moved to the left edge; @@OUT p@@ what it printed; @@OLINES p a b@@ lines a to b of that; @@VIEW f@@ the program with the number of each line's duty in the margin (its "# 5" comments);
@@JSON key@@ recorded data for a figure; @@CHANGED@@ the rows of the table of changed settings (defaults.json); @@CPU@@; @@T@@ the reading time."""
import html, json, os, re, sys, textwrap
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l24.json')); P = D['programs']; X = json.load(open(H + '/defaults.json'))
e = lambda s: html.escape(s, quote=False)
src = lambda n: open(f'{H}/code/{n}.py').read().rstrip('\n')
paint = lambda s: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s))
def part(k): n, a, b = k.split(); return paint(textwrap.dedent('\n'.join(src(n).split('\n')[int(a) - 1:int(b)])))
def olines(k): n, a, b = k.rsplit(' ', 2); return e('\n'.join(P[n].split('\n')[int(a):int(b)]))
def view(n):
    out = []
    for l in src(n).split('\n'):
        m = re.search(r'\s+# ([\d, ]+)$', l); d = m.group(1).replace(' ', '').split(',') if m else []; t = l[:m.start()] if m else l
        out.append(f'<div class="ln" data-d="{" ".join(d)}"><i>{" ".join(d)}</i><code>{e(t) or "&nbsp;"}</code></div>')
    return ''.join(out)
ROWS = [('step size 5e-5', 'step size 0.00005, not 0.0006'), ('linear to 0', 'step size falls to 0 in a straight line'), ('warmup 15', 'warmup over 15 steps'), ('clip 1.0', 'clip at 1.0'), ('betas .999', 'second memory of AdamW 0.999, not 0.95'), ('shuffled', 'windows in another order'), ('bfloat16', 'forward pass in bfloat16'), ('no decay', 'no weight decay'), ('decay on all', 'weight decay on the 1-D tensors too')]
def changed():
    m = X['mine']; out = []
    for k, n in ROWS:
        d = [a - b for a, b in zip(X[k]['loss after'], m['loss after'])]; f = [round(v, 4) for v in X[k]['first']]; f0 = [round(v, 4) for v in m['first']]
        s = next((i for i in range(3) if f[i] != f0[i]), 'after 2'); q = lambda v, p=3: f'{v:+.{p}f}'.replace('-', '\u2212'); p = 3
        out.append(f'<tr><td>{n}</td><td class="n">{s}</td><td class="n">{q(sum(d) / 5, p)}</td></tr>')
    return '\n'.join(out)
def dots(_): m = X['mine']['loss after']; return json.dumps([[n, [round(a - b, 4) for a, b in zip(X[k]['loss after'], m)]] for k, n in ROWS], ensure_ascii=False)
def puzzle(_):
    a, b = ([re.search(r'step +(\d+)  loss (\S+)', l).groups() for l in P[k].split('\n')] for k in ('mine', 'with_trainer'))
    return '\n'.join(f'<tr><td>{s}</td><td class="n">{x}</td><td class="n{" d" if x != y else ""}">{y}</td></tr>' for (s, x), (_, y) in zip(a, b))
FILL = {'AWAY': lambda k: f'{D["averages"][k][0]:.1%}', 'PUZZLE': puzzle, 'CODE': lambda n: paint(src(n)), 'PART': part, 'OUT': lambda n: e(P[n]), 'OLINES': olines, 'VIEW': view, 'CHANGED': lambda _: changed(), 'DOTS': dots, 'CPU': lambda _: D['versions']['cpu'],
        'LAST': lambda n: P[n].split()[-1], 'OWN': lambda _: re.findall(r'Counts.*?(\S+%)', P['count_trainer, each process its own count'])[0], 'JSON': lambda k: json.dumps([round(v, 3) for v in D['exact'][k]]), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
