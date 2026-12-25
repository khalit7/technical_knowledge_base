"""Called by build.sh: prints the given part files with the programs, their recorded output and the measured tables filled in; --figures prints the numbers for the figures.
What only a card can give comes from card.json (on_card.py); a part that was not run yet stands on the page as "open" (class tc-open).
@@CODE f@@ code/f.py; @@OUT f@@ its output on the CPU; the other names are the functions below."""
import html, json, os, re, statistics as S, sys
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(H + '/cpu.json')); K = json.load(open(H + '/card.json')) if os.path.exists(H + '/card.json') else {}
e = lambda s: html.escape(s, quote=False); fl = lambda s: [float(x) for x in re.findall(r'\d+\.\d+', s)]
OPEN = lambda w: f'<p class="tc-open"><b>Open:</b> {w} The graphics card was not free when this was written.</p>'
def code(n): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def pz(out):
    n = [float(x) for x in re.findall(r'step 1: (\d+) ms, step 2: ([\d.]+) ms, steps 101 to 300: ([\d.]+)', out)[0] + re.findall(r'step 1: (\d+) ms, step 2: ([\d.]+) ms, steps 101 to 300: ([\d.]+)', out)[1]]; return n   # eager first, second, later; compiled first, second, later
P = [K[f'puzzle{i}']['cold']['out'] for i in (1, 2, 3) if f'puzzle{i}' in K]; W = [K[f'puzzle{i}']['again']['out'] for i in (1, 2, 3) if f'puzzle{i}' in K]
shown = sorted(P or C['puzzle'], key=lambda o: pz(o)[2] - pz(o)[5])[1]      # of three runs the one with the middle gain
def fused():
    T = [[fl(l.split(':')[1]) for l in r.split('\n')] for r in C['fused']]; out = []      # five runs, six lines, (median, lowest, highest)
    for i, n in enumerate(('4', '1,000,000', '100,000,000')):
        a, b = ([t[2 * i + k][0] for t in T] for k in (0, 1)); q = lambda v: f'{v:.3f}' if v < 1 else f'{v:.0f}'
        r = [x / y for x, y in zip(a, b)]; out.append((n, q(S.median(a)), q(min(a)), q(max(a)), q(S.median(b)), q(min(b)), q(max(b)), min(r), max(r)))
    return out
def ftable(_): return '\n'.join(f'<tr><td>{n}</td><td class="n">{a} ({b} to {c})</td><td class="n">{d} ({f} to {g})</td><td class="n">{"no difference" if hi < 1.5 else f"{lo:.1f} to {hi:.1f}" if hi < 9 else f"{lo:.1f} to {hi:.0f}"}</td></tr>' for n, a, b, c, d, f, g, lo, hi in fused() if n != '1,000,000')
def loop():                    # the recorded C++ of the loop, with the type names and casts cut and the constants' lines left out
    out = []
    for l in C['generated'].split('\n'):
        if not re.search(r'for\(int64_t|auto tmp[0369] =|store', l): continue
        l = re.sub(r'static_cast<int64_t>\((\w+)\)', r'\1', l.strip()).replace('at::vec::Vectorized<float>::', '').replace('int64_t ', '').replace('auto ', ''); l = re.sub(r'\b(\d+)L\b', r'\1', l); l = e(re.sub(r'(<|\+=|=)(?=x0|\d)', r' \1 ', l) if l.startswith('for') else l)
        out.append(l + ' {' if l.startswith('for') else '    ' + (f'<b>{l}</b>' if re.match(r'tmp[369] =', l) else l))
    return '\n'.join(out + ['}'])
GEN = loop()
for w in ('tmp3 = tmp0 * tmp2', 'tmp6 = tmp3 + tmp5', 'tmp9 = tmp6 / tmp8', 'tmp9.store', '1000000L', '16L'): assert w in C['generated'], w
assert len(C['launches in the wrapper']) == 1
G = C['gpt']; nodes = G['nodes']['call_function'] + G['nodes']['call_method']
kn = {}
for l in (K.get('programs', {}).get('kernels', {}).get('out', '')).split('\n'):
    m = re.match(r'(.*): (\d+) kernels forward, (\d+) backward', l)
    if m: kn['eager' if m[1] == 'as usual' else 'compiled'] = [int(m[2]), int(m[3])]
def rng(v, d=1): a, b = f'{min(v):.{d}f}', f'{max(v):.{d}f}'; return a if a == b else f'{a} to {b}'
Q = C['seconds']['cold']; A = C['seconds']['again']
def seconds(_):
    R = [('reading the model, writing the list and the guards', 'reading'), ('working out the way back, and making code for the way forward', 'forward'), ('making code for the way back, at the first <code>backward()</code>', 'back')]
    return '\n'.join(f'<tr><td>{n}</td><td class="n">{rng([q[k] for q in Q])}</td></tr>' for n, k in R)
def sectext(_): return f'''<p>So reading is quick. Nearly all the time goes into making code. And one share comes later than you would think: the code for the way back is made when <code>backward()</code> first runs.</p>
<p><b>And the next time you start the program?</b> PyTorch keeps the finished code in a folder on the disk, its <b>cache</b>. At the next start it must read the model again, but it finds the code there. The first forward pass then took {rng([q['first forward'] for q in A])} s instead of {rng([q['first forward'] for q in Q])}, the first <code>backward()</code> {rng([q['first backward'] for q in A], 2)} s instead of {rng([q['first backward'] for q in Q])}.</p>
<details class="tc-why"><summary>Can the cache be out of date?</summary><p>In one case that we know of: you corrected the slope rule of an operator of your own ({{{{lesson 21, Your own operator|n:3f85c17b0d0d8158a7addcd3d601d72a}}}}). One start with the cache switched off does not repair that; emptying the folder does.</p></details>'''
def big(_):
    n = pz(shown); return f'<div class="tc-big"><div><div class="k">as usual, first step</div><div class="v">{n[0]:.0f} ms</div></div><div><div class="k">compiled, first step</div><div class="v">{n[3]:,.0f} ms</div></div></div>' + f'<p class="tc-cap">Steps 101 to 300: {n[2]:.2f} ms as usual, {n[5]:.2f} ms compiled (medians).</p>'
texts = json.load(open(H + '/texts.json')) if os.path.exists(H + '/texts.json') else {}
def t(name, what): return lambda _: texts.get(name) or OPEN(what)
RULE = 'Each dimension costs one compilation at its first change; after that every size from 2 on is free. A size of 1 (or 0), another number of dimensions, another dtype and usually another Python value need a version of their own.'
def price(_):
    R = C['fixed price']; row = lambda t, i: f'<tr{" class=on" if i else ""}><td>{t}</td>' + ''.join(f'<td class="n">{S.median(r[k][i] for r in R):.1f} µs</td>' for k in ('1', '3', '6', '18')) + '</tr>'
    return row('eager', 0) + '\n' + row('compiled', 1)
FILL = {'RULE': lambda _: RULE, 'PRICE': price, 'CODE': code, 'OUT': lambda n: e(C[n]), 'T': lambda _: open(H + '/time.txt').read().strip(), 'PUZZLE': lambda _: e(shown), 'BIG': big, 'NODES': lambda _: str(nodes), 'GUARD': lambda _: e(C['guard on x']), 'GUARDUS': lambda _: f"{C['guards of the small GPT, us']:.0f}",
        'LOOP': lambda _: GEN, 'FUSEDCPU': ftable, 'FUSEDTEXT': t('fused', 'the same function on the card.'), 'KERNTEXT': t('kernels', 'how many kernels the card gets in one step, eager and compiled.'), 'GAINTEXT': t('gain', 'the small GPT on the card at three sizes, and the number of steps to break-even.'),
        'PAYCAP': t('paycap', 'the figure needs the measurement in section 6.'), 'DSCORES': lambda _: '0.000001', 'DSLOPES': lambda _: '0.0000003',
        'MODEHEAD': lambda _: texts.get('modehead', ''), 'MODES': t('modes', 'the modes on the card.'), 'MODETEXT': t('modetext', 'what the modes give on the card.'), 'SECONDS': seconds, 'SECTEXT': sectext, 'WORTH': t('worth', 'the answer in numbers.'), 'SRC': t('src', 'sources.'), 'SHORT': lambda _: e(texts.get('short', '')), 'SHORTTEXT': t('shorttext', 'the short batch on the card.'), 'KEPT': lambda _: e(texts.get('kept', 'open: not run yet')), 'KEPTTEXT': t('kepttext', 'what is kept.'), 'MOVEDTEXT': lambda _: texts.get('movedtext', '<span class="tc-open">Open: not counted yet.</span>'), 'STEPONE': lambda _: f'{pz(shown)[0]:.0f}',
        'FRESH': lambda _: rng([q['ms'] for q in C['fresh']['always fresh']]), 'KEPTMEM': lambda _: rng([q['ms'] for q in C['fresh']['given back never']], 2)}
if sys.argv[1:] == ['--figures']:
    fig = {}
    if 'pay' in texts: fig['pay'] = texts['pay']
    print('// written by lesson16/build_data.py --figures: do not edit\nwindow.TCD=' + json.dumps(fig) + ';'); sys.exit()
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
