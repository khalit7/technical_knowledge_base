"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output; @@ERR f@@ its error; @@MSG k@@ a recorded message, @@MSGM k@@ without the type; @@CARD ..@@, @@COPY pinned non_blocking@@, @@TOOEARLY@@, @@BACK@@ from card.json;
the others are single results of l6.json; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l6.json')); P = D['programs']; K = json.load(open(H + '/card.json'))
e = lambda s: html.escape(s, quote=False)
def part(s, n, k, mark): i = s.index(mark); return (s[:i] if k == '1' else s[i:]).strip('\n')
def code(n):
    n, *k = n.split(); s = open(f'{H}/code/{n}.py').read().rstrip('\n'); s = part(s, n, k[0], 'table = ') if k else s      # pad.py is shown in two parts
    return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s))
def out(n): n, *k = n.split(); s = P[n]['out']; return e(part(s, n, k[0], 'tensor([[0.9808') if k else s)
def mid(k, f): return sorted(r[f] for r in K['gain'][k])[1]
def small(a):
    r = K['width 1536']; st = r['2']['ms of a step: median, 5th, 95th of 100'][0]; return f'{st:.0f}' if a == 'step' else f'{80 / round(st):.2f}' if a == 'ratio' else str(r[a]['batches ready'])
def msg(k): m = D['messages'][k]; return m if isinstance(m, dict) else {'error': m[0]}
def card(a):
    if a == 'worker': return e(K['card in a worker'].split(': ', 1)[1]) + '.'
    w = a.split()[1]; n = K['runs'][w]['batches ready']; return {0: '0', 1: '1'}.get(n, str(n))
def spread(v): return f'between {min(v):,} and {max(v):,}'
def draws(_): return ''.join(f'<tr><td>{e}, {w}</td>' + ''.join(f'<td class="n">{", ".join(map(str, c))}</td>' for c in wk[1:]) + '</tr>\n' for e, ep in enumerate(D['draws']['plain']) for w, wk in enumerate(ep))
def pages_one(_): v = [int(re.search(r'1 workers:.*?(\d+) pages', '\n'.join(r)).group(1)) for r in D['repeats'] + [P['pages']['out'].split('\n')]]; return f'{min(v)} and {max(v)}'
def step(_): return str(round(K['runs']['0']['ms of a step: median, 5th, 95th of 100'][0]))
def seconds(_): a = [str(K['runs'][w]['seconds for the 100 steps']) for w in '012']; return f'{a[0]}, {a[1]} and {a[2]}'
def gain(p):
    r = K['a batch of 154 MB, non_blocking=True']; assert max(r['pinned=True']['ms at the line']) < .1; v = r['pinned=False']['ms at the line'] if p == '0' else r['pinned=True']['ms until the copy is done']; a, b = f'{min(v):.1f}', f'{max(v):.1f}'; return a if a == b else f'{a} to {b}'
def shared(_): return ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td class="n">{D["shared"][m][k]}</td>' for k in ('tensor', 'array', 'number')) + '</tr>' for m, n in (('fork', 'a copy of your program (fork)'), ('spawn', 'a new Python (spawn)'), ('forkserver', 'a copy of a clean Python (forkserver)')))
def wayout(k): a, b = (D['way_out'][w][k] for w in '02'); assert a == b, k; return str(a)
def drawn(_): o, p = drawn_ms(); return f'{o} and {p} ms'
def drawn_ms(): w = K['gain']['ms of the work alone']; return tuple(round(mid(k, 'ms a round') - w, 1) for k in ('ordinary', 'pinned'))      # what a round takes beyond the work: the copy
def copy(a):
    p, n = (x == '1' for x in a.split()); r = K['copies'][f'pinned={p}, non_blocking={n}']['copy ended when Python came back']; assert len(set(r)) == 1; return 'yes, 5 of 5' if r[0] else '<b>no, 0 of 5</b>'
def early(_):
    z = K['copies']['pinned=True, non_blocking=True']['zeros on the card, of 16000000, after x.zero_() at once']; o = [v for k, r in K['copies'].items() if isinstance(r, dict) and k != 'pinned=True, non_blocking=True' for v in r['zeros on the card, of 16000000, after x.zero_() at once']]
    assert z == [16_000_000] * 5 and set(o) == {0} and K['copies']['waited before changing'] == 0; return 'With pinned memory and <code>non_blocking=True</code> the card then had zeros at all 16 million places, in 5 of 5 tries. Without one of the two it had the right numbers. There was no error.'
def back(_):
    r = K['back to the CPU, wrong numbers read at once, and after waiting']; bad = sum(a > 0 for a, _ in r); assert bad and all(b == 0 for _, b in r) and K['the way back is pinned']
    return 'In most of our tries the numbers were wrong at first, and right a moment later, when the copy was done. It depends on timing.'
def order(w): return ''.join(f'<td class="n">{v}</td>' for _, v in D['order'][f'shared generator, {w}'][:3])
def mem(a):
    k, *i = a.split(); return str(D['memory'][k]['in the main process'] if not i else round(D['memory'][k]['workers'][0][int(i[0])]))


FILL = {'CODE': code, 'OUT': out, 'ROUND': lambda k: f"{mid(k, 'ms a round'):.0f}", 'LINE': lambda k: f"{mid(k, 'ms at the line, median'):.0f}", 'DRAWN': drawn, 'WAYOUT': wayout, 'SMALL': small, 'ERR': lambda n: e(P[n]['error']), 'MSG': lambda k: e(msg(k)['error']), 'MSGM': lambda k: e(msg(k)['error'].split(': ', 1)[1]), 'CARD': card, 'CARDP': lambda w: str(K['runs'][w]['pages ready']), 'COPY': copy, 'TOOEARLY': early, 'BACK': back,
        'FILL': lambda _: f"{D['fill']['loss']:.4f}", 'UNEVEN': lambda k: str(D['uneven'][k]), 'CHEAPR': lambda k: spread([round(v, -2) for v in D['cheap'][k]]), 'DRAWS': draws, 'STEP': step, 'SECONDS': seconds, 'GAIN': gain, 'SHARED': shared, 'EXACT': lambda k: str(D['exact'][k]), 'EPOCHS': lambda k: ' '.join(map(str, D['epochs'][k][1])), 'PAGESR': pages_one, 'BUSY': lambda k: str(D['busy'][k]), 'PIDS': lambda k: str(D['pids'][k]), 'MEM': mem, 'ORDER': order,
        'OWN': lambda k: ' and '.join(', '.join(map(str, w)) for w in D['own']['worker_init_fn'][int(k)]), 'PARA': lambda k: f"{D['messages']['paragraphs'][k + ' workers']:,}", 'AHEAD': lambda k: str(D['ahead_state'][k][0]), 'PINWARN': lambda _: e(msg('pin without a card')['error']),
        'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
