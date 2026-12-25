"""Called by build.sh: prints the given part files with the programs, their recorded output and the measured tables filled in; --figures prints the numbers for the figures.
Counts come from cpu.json (on_cpu.py), times from card.json (on_card.py). @@CODE f@@ code/f.py; @@OUT f@@ its output on the CPU; the other names are the functions below. A record that is missing stops the build."""
import html, json, os, re, statistics as S, sys
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(H + '/cpu.json')); K = json.load(open(os.environ.get('CARD', H + '/card.json'))); F = C['facts']
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
runs = lambda p: [K[f'{p}{i}'] for i in (1, 2, 3) if f'{p}{i}' in K]; MANY = min(len(runs(p)) for p in ('puzzle', 'first', 'short', 'turns'))
if MANY < 3: print('NOTE: only', MANY, 'of 3 card runs recorded; the captions say three', file=sys.stderr)
def rng(v, d=2): v = list(v); a, b = f'{min(v):.{d}f}', f'{max(v):.{d}f}'; return a if a == b else f'{a} to {b}'
def mid(v, d=2): v = list(v); return f'{S.median(v):.{d}f} ({rng(v, d)})'
# the puzzle: eager step 1, step 2, later; compiled step 1, step 2, later (ms)
def pz(out): return [float(x) for t in re.findall(r'2: (\d+) and (\d+) ms, steps 101 to 300: ([\d.]+)', out) for x in t]
P = {n: [pz(r[n]['out']) for r in runs('puzzle')] for n in ('both causes', 'alarm taken out', 'number as a tensor', 'both repaired')}
assert all(len(x) == 6 for v in P.values() for x in v); med = lambda n, k: S.median(x[k] for x in P[n])
shown = sorted((r['both causes']['out'] for r in runs('puzzle')), key=lambda o: pz(o)[2])[1]       # of three runs the one with the middle eager step
# the eight versions in one program (causes.py): differences round by round; the median of a run, then the middle of six runs, which are all used (fewer if not all six are recorded; the text gives the number)
CA = [K[f'causes{i}']['rounds'] for i in range(1, 7) if f'causes{i}' in K]; NCA = ['three', 'four', 'five', 'six'][len(CA) - 3]; q = lambda r, a, b: S.median(x - y for x, y in zip(r[a], r[b]))
cost_of = {how: [q(r, f'alarm, {n}, {how}', f'no alarm, {n}, {how}') for r in CA for n in ('float', 'tensor')] for how in ('eager', 'compiled')}; diff = round(S.median(cost_of['compiled']), 1); number = S.median(x[4] for x in P['alarm taken out']) / 1000; even = round(1000 * round(number, 1) / diff, -3)
SEC = [pz(K[f'second{i}'][1]['out'])[4] / 1000 for i in (1, 2, 3)]; st2 = [x[4] for x in P['alarm taken out']]; lo, hi = round(min(st2) / max(cost_of['compiled']), -3), round(max(st2) / min(cost_of['compiled']), -3); even2 = round(1000 * S.median(SEC) / diff, -2)
T = runs('turns'); FI = runs('first'); CN = K['counter']
step = lambda k, d=2: mid((S.median(r[k]) for r in CA), d)
def big(_):
    n = pz(shown); return f'<div class="cb-big"><div><div class="k">as usual</div><div class="v">{n[2]:.2f} ms</div></div><div><div class="k">compiled</div><div class="v">{n[5]:.2f} ms</div></div></div><p class="cb-cap">One training step, median. The first two compiled steps took {n[3]:,.0f} and {n[4]:,.0f} ms.</p>'
def places(_):
    out = []
    for k, name, rest in (('nowhere', 'nowhere', 'nothing'), ('after the loop', 'after the loop over the blocks', 'the alarm'), ('in the block', 'in the block', 'the alarm four times, and everything outside the blocks')):
        g, r, _x = F['places'][k]['calls'][0]; out.append(f'<tr{" class=on" if k == "in the block" else ""}><td>{name}</td><td class="n">{len(g)} ({" and ".join(map(str, g))} operations)</td><td class="n">{r}</td><td>{rest}</td></tr>')
    return '\n'.join(out)
def repairs(_):
    R = F['repairs']; c = lambda k: f'{len(R[k]["calls"][0][0])}, {R[k]["calls"][0][1]}'
    rows = [('print("largest", x.max())', 'self.largest = x.max().detach()', 'print', 'print, kept as a tensor', ', and print it in the training loop'), ('if x.abs().max().item() > 100:\n    x = x / 100', 'x = torch.where(\n    x.abs().max() > 100, x / 100, x)', 'item and if', 'where', ''),
            ('self.size = float(\n    np.linalg.norm(x.detach().numpy()))', 'self.size = torch.linalg.vector_norm(x)', 'numpy', 'numpy, in torch', ''), ('log.warning("block done")', '', 'logging', 'logging, taken out', 'taken out; log in the training loop')]
    pre = lambda s: '<br>'.join(f'<code>{e(l).replace("    ", "&nbsp;&nbsp;")}</code>' for l in s.split('\n')) if s else ''
    return '\n'.join(f'<tr><td>{pre(a)}</td><td class="n">{c(k)}</td><td>{pre(b)}{x}</td><td class="n">{c(q)}</td></tr>' for a, b, k, q, x in rows)
def recompiles(_):
    L = [l.split('__recompiles] ', 1)[1] for l in C['recompiles'].split('\n') if '__recompiles]' in l]; i = next(i for i, l in enumerate(L) if 'cooler' in l)
    t = lambda l: re.sub(r' {3,}#.*', '', l.strip()); return e('\n'.join([L[0], '    ' + t(L[2]), L[i], '    ' + t(L[i + 2])]))
def walk(_):
    w = C['walk']['steps']; assert w.count('Recompiling function') == 1 and 'STEPS tensor' in w and 'Recompiling' not in w[w.index('STEPS tensor'):]; assert C['walk']['out'] == 'EXPLAIN as it is (2, 1)\nEXPLAIN alarm out (1, 0)'
    L = [l.split('__recompiles] ', 1)[1] for l in w.split('\n') if '__recompiles]' in l]; return e(L[0] + '\n    ' + re.sub(r' +#.*', '', L[2].strip()))
def limit(_):
    L = [l.split('] ', 2)[-1] for l in C['calls, stderr'].split('\n')]; L = [re.sub(r' +#.*', '', l).rstrip() for l in L if l.strip()]; i = next(i for i, l in enumerate(L) if 'recompile_limit' in l and "forward" in L[i + 1]); return e('\n'.join([L[i], *L[i + 1:i + 3]]))
def alarmtext(_):
    a = C['alarm']; i, j = a.index('from user code:'), a.index('Set TORCHDYNAMO_VERBOSE'); head = re.search(r'[\w.]*Unsupported: [^\n]*', a)[0].split('.')[-1]; return e(head + '\n...\n' + a[i:j].strip())
def counter(_): return '\n'.join(f'<tr{" class=on" if "counter" in k else ""}><td>{n}</td><td class="n">{CN[k]["steady"][0]:.2f} ({CN[k]["steady"][1]:.2f} to {CN[k]["steady"][2]:.2f})</td></tr>' for k, n in (('eager', 'eager'), ('compiled', 'compiled'), ('compiled, counter', 'compiled, with the counter')))
def cost(_): return '\n'.join(f'<tr><td>{n}</td><td class="n">{S.median(t[0][k]["steady"][0] for t in T):.2f} ({min(t[0][k]["steady"][1] for t in T):.2f} to {max(t[0][k]["steady"][2] for t in T):.2f})</td></tr>' for k, n in (('whole', 'written for 8 windows only'), ('open', 'number of windows left open')))
def turns(_):
    q = lambda k, i: f'{S.median(t[i][k]["steady"][0] for t in T):.2f} ({min(t[i][k]["steady"][1] for t in T):.2f} to {max(t[i][k]["steady"][2] for t in T):.2f})'
    return '\n'.join(f'<tr><td>{n}</td><td class="n">{q(k, 0)}</td><td class="n">{q(k, 1)}</td></tr>' for k, n in (('eager', 'eager'), ('whole', 'whole model compiled'), ('blocks', 'block by block')))
fs = lambda v, L: [r[f'{v} {L}'][v]['first steps'][0] / 1000 for r in FI]
def first(_): return '\n'.join(f'<tr><td>{n}</td><td class="n">{mid(fs(k, 4), 1)}</td><td class="n">{mid(fs(k, 8), 1)}</td></tr>' for k, n in (('whole', 'whole model compiled'), ('blocks', 'block by block')))
def vers(_):
    out = []
    for k, n, c, st in (('both causes', 'alarm, <code>fade</code> a float', 'alarm, float', 2), ('number as a tensor', 'alarm, <code>fade</code> a tensor', 'alarm, tensor', 1), ('alarm taken out', 'no alarm, <code>fade</code> a float', 'no alarm, float', 2), ('both repaired', 'no alarm, <code>fade</code> a tensor', 'no alarm, tensor', 1)):
        w = C['counts'][k]; assert [i + 1 for i, (a, b) in enumerate(w) if a] == list(range(1, st + 1)), k
        out.append(f'<tr{" class=on" if k == "both repaired" else ""}><td>{n}</td><td class="n">{w[3][1]}</td><td class="n">{med(k, 4) / 1000:{".1f" if med(k, 4) > 100 else ".3f"}}</td><td class="n">{step(c + ", eager")}</td><td class="n">{step(c + ", compiled")}</td></tr>')
    return '\n'.join(out)
txt = json.load(open(H + '/texts.json'))
sh = [r[3][1] for r in runs('short')]
FILL = {'CODE': code, 'OUT': lambda n: e('\n'.join(l.rstrip() for l in C[n].split('\n'))), 'T': lambda _: open(H + '/time.txt').read().strip(), 'PUZZLE': lambda _: e(shown), 'BIG': big, 'PLACES': places, 'REPAIRS': repairs, 'WHERE': lambda _: e(txt['where']), 'ALARM': alarmtext,
        'RECOMPILES': recompiles, 'LIMIT': limit, 'WALK': walk, 'CNTFIRST': lambda _: rng(CN["compiled, counter"]["first 12, s"][1:8]), 'COUNTER': counter, 'SHORT': lambda _: rng(sh, 1), 'OPENCOST': cost, 'FIRST': first, 'FIRSTTEXT': lambda _: txt['first'],
        'TURNS': turns, 'OPENTEXT': lambda _: txt['open'], 'TURNSTEXT': lambda _: txt['turns'], 'AGAIN': lambda _: f'{K["again"][1]["whole"]["first steps"][0] / 1000:.1f}', 'VERSIONS': vers, 'EAGERCLEAN': lambda _: step('no alarm, tensor, eager'), 'COMPCLEAN': lambda _: step('no alarm, tensor, compiled'), 'NCA': lambda _: NCA, 'TENSORMORE': lambda _: rng(q(r, 'alarm, tensor, eager', 'alarm, tensor, compiled') - q(r, 'alarm, float, eager', 'alarm, float, compiled') for r in CA), 'DIFFRANGE': lambda _: rng(cost_of['compiled']), 'EAGERALARM': lambda _: f"{S.median(cost_of['eager']):.2f}",
        'DIFF': lambda _: f'{diff:.1f}', 'NUMBERS': lambda _: f'{number:.1f}', 'NUMBERMS': lambda _: f'{1000 * round(number, 1):,.0f}', 'EVEN': lambda _: f'{even:,.0f}', 'EVENLO': lambda _: f'{lo:,.0f}', 'EVENHI': lambda _: f'{hi:,.0f}', 'EVENSECOND': lambda _: f'{even2:,.0f}', 'SECOND': lambda _: rng(SEC, 1), 'BOTHTWO': lambda _: f'{med("both causes", 4) / 1000:.1f}',
        'CPUE': lambda _: rng([pz(o[0])[2] for o in C['puzzle']], 1), 'CPUC': lambda _: rng([pz(o[0])[5] for o in C['puzzle']], 1)}
if sys.argv[1:] == ['--figures']:
    m = {'rep': [F['repairs'][k]['calls'][0][1] for k in ('item and if', 'where')], 'calls': [l.split(':')[1].split() for l in C['calls'].split('\n')], 'first': {k: [round(S.median(fs(k, L)), 1) for L in (4, 8)] for k in ('whole', 'blocks')}, 'number': round(number, 1), 'diff': diff, 'even': even, 'band': [lo, hi],
         'sizes': {k: ['R' if c[0] else '=' for c in F['windows'][k]['calls']] for k in ('as it is', 'dynamic=True', 'dynamic=False')}, 'ops': {k: v['calls'][0][:2] for k, v in F['places'].items()}}
    print('// written by lesson17/build_data.py --figures: do not edit\nwindow.CBD=' + json.dumps(m) + ';'); sys.exit()
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
