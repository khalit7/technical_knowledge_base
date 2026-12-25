"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. What was not recorded yet prints as "open" (check_numbers.py refuses a page with it).
@@CODE f@@ the program code/f.py; @@OUT p@@ what it printed, @@ERR p@@ the last line of its error, @@WARN p@@ the reasons PyTorch gave (card.json or cpu.json); @@SQUARE@@, @@KEPT@@, @@CHOICE@@, @@COST@@, @@PACKED@@, @@CPU@@ table rows; @@FIG k@@ data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); load = lambda n: json.load(open(f'{H}/{n}.json')) if os.path.exists(f'{H}/{n}.json') else {}
G, C = load('card'), load('cpu'); P = {**C.get('programs', {}), **G.get('programs', {})}; e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
row = lambda cells, on=0: f'<tr{" class=\"on\"" if on else ""}>' + ''.join(f'<td class="n">{c[1:]}</td>' if c.startswith('>') else f'<td>{c}</td>' for c in cells) + '</tr>'
c_ = lambda s: f'<code>{s}</code>'; ms = lambda v: f'{v:.2f}' if v < 10 else f'{v:.1f}'; mb = lambda b: f'{b / 1e6:,.1f}' if b < 1e8 else f'{b / 1e6:,.0f}'
ARMS = {'flash, is_causal': ['flash', c_('is_causal=True')], 'efficient, is_causal': ['efficient', c_('is_causal=True')], 'efficient, no mask': ['efficient', 'none at all'], 'efficient, bool mask': ['efficient', 'mask tensor']}
def square(): return ''.join(row([f'>{t:,}', f'>{t * 64 * 8 * 2 * 2 / 1e6:.1f} MB', f'>{t * t * 8 * 2 * 2 / 1e6:,.0f} MB']) for t in (1024, 2048, 4096, 8192))
def kept(): return ''.join(row([f'>{t:,}', f">{(C['kept'][str(t)]['by hand']['bytes'] + 2 * 8 * t * 64 * 4) / 1e6:,.1f} MB", f">{C['kept'][str(t)]['one call']['bytes'] / 1e6:,.1f} MB"]) for t in (512, 1024, 2048))
def choice():
    N = {'no mask': 'no mask', 'is_causal': c_('is_causal=True'), 'bool mask': 'mask tensor, <code>True</code> and <code>False</code>', 'bool mask, all True': 'mask tensor, every cell <code>True</code>', 'float mask': 'mask tensor of numbers: 0 may be seen, minus infinity not',
         'is_causal, 512 numbers a head': c_('is_causal=True') + ', 512 numbers a head', 'is_causal, 50 numbers a head': c_('is_causal=True') + ', 50 numbers a head', 'bool mask, 50 numbers a head': 'mask tensor, 50 numbers a head',
         'mask turned with .t()': 'mask tensor, turned with <code>.t()</code>', 'queries not in one piece, is_causal': c_('is_causal=True') + ', queries turned with ' + c_('transpose(2, 3)')}
    get = lambda d, k: G['names'][d][k] if k in G['names'][d] else G['extra']['layout'][d][k]
    return ''.join(row([f'{i}', n, *(short(get(d, k)) for d in ('bfloat16', 'float16', 'float32', 'float64'))]) for i, (k, n) in enumerate(N.items(), 1))
short = lambda n: 'error' if n.startswith('error') else '<b>math</b>' if 'math' in n else n.split('_')[0]
def cost():
    t = lambda T, a: G['times'][T]['forward and backward'][a][0]
    return ''.join(row([f'{i}', *n, *('>' + (f'{t(T, a):.3f}' if T == '256' else ms(t(T, a))) + ' ms' for T in ('256', '1024', '4096', '8192')), '>' + mb(G['times']['4096']['memory'][a]['kept after forward, result included']) + ' MB'], i == 4) for i, (a, n) in enumerate(ARMS.items(), 1))
def step():
    M = G['model']['bf16']; N = {'word': [c_('is_causal=True'), 'flash'], 'tensor': ['mask tensor, <code>True</code> and <code>False</code>', 'efficient'], 'one 16-bit table': ['one 16-bit table for all blocks', 'efficient']}
    return ''.join(row([*n, f">{M['ms a step'][w][0]:.2f} ms", f">{M['peak above what stays'][w] / 1e6:,.0f} MB"], w == 'tensor') for w, n in N.items())
def far(): return ''.join(row([f'>{int(t):,}', *(f">{1e6 * r[k][1]:.0f}" for k in ('flash', 'efficient', 'math', 'the exact answer in bfloat16'))]) for t, r in G['distance'].items())
def packed(k):
    R = G['packed ' + k]; N = {'one text (no borders), flash, is_causal': 'flash, <code>is_causal=True</code>, borders ignored', 'mask tensor': 'efficient, mask tensor', 'flex, block mask': 'FlexAttention, block mask', 'varlen': 'flash, <code>varlen_attn</code>'}
    return ''.join(row([n, '>' + ms(R['forward'][a][0]) + ' ms', '>' + ms(R['forward and backward'][a][0]) + ' ms', '>' + mb(R['memory'][a]['kept after forward, result included']) + ' MB'], a.startswith('flex')) for a, n in N.items() if a in R['forward'])
A5 = ('flash, is_causal', 'efficient, is_causal', 'efficient, no mask', 'efficient, bool mask', 'cudnn, is_causal', 'cudnn, bool mask')
def win(a, n=2): T, B, i = a.split(); return f"{G['round2']['windows'][f'{T} places, {B} windows'][A5[int(i)]][0]:.{n}f}"
def diff(k=1): w = G['round2']['windows']['1024 places, 8 windows']; return k * (w[A5[3]][0] - w[A5[0]][0])
def layout():
    r = G['round2']['layout']; N = [(c_('view') + ', then ' + c_('transpose(1, 2)') + ', as in lesson 7', 'lesson 7: view, transpose(1, 2), is_causal'), ('turned with ' + c_('transpose(2, 3)'), 'q transpose(2, 3)'), ('every second number, ' + c_('q[..., ::2]'), 'q [..., ::2]')]
    return ''.join(row([n, f'>{r[k][0]:,}', short(r[k][2])]) for n, k in N)
def mbytes(a): T, w = a.split(); v = G['blocks'][T]['first texts']['as it is' if w == 'plain' else 'compiled, call 2'][0] / 1e6; return f'{v:,.0f}' if v > 100 else f'{v:.2f}' if v < .1 else f'{v:.1f}'
last = lambda i: P['packed']['out'].split('\n')[i].split()[-1]
def flag(s): return [x for x in s.split('\n') if x.strip()]
def warn(p): return '\n'.join(re.sub(r'^.*?Warning: ', '', re.sub(r' \(Triggered internally.*?\)', '', x)) for x in flag(P[p]['err']) if 'Warning: ' in x)
TILES = load('tiles')
FIG = {'tiles': lambda: TILES, 'cost': lambda: [{'T': int(t), 'ms': [G['times'][t]['forward and backward'][a][0] for a in ARMS], 'mb': [G['times'][t]['memory'][a]['kept after forward, result included'] / 1e6 for a in ARMS if a != 'efficient, no mask']} for t in ('1024', '4096', '8192')]}
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e(flag(P[n]['err'])[-1]), 'WARN': lambda n: e(warn(n)), 'SQUARE': lambda _: square(), 'KEPT': lambda _: kept(), 'CHOICE': lambda _: choice(), 'COST': lambda _: cost(), 'STEP': lambda _: step(), 'FAR': lambda _: far(), 'PACKED': packed,
        'W': win, 'W3': lambda a: win(a, 3), 'DIFF': lambda _: f'{diff():.3f}', 'DIFF6': lambda _: f'{diff(6):.1f}', 'LAYOUT': lambda _: layout(), 'MB': mbytes, 'MAKE': lambda k: f"{G['blocks']['4096']['ms'][k][0]:.2f}", 'GAP': lambda _: f'{float(last(1)):.4f}', 'OLD': lambda _: f'{float(last(2)):.2f}', 'V': lambda k: f"{G['round2']['varlen'][k]:.{4 if k == 'gap' else 2}f}", 'FIRSTBLOCKS': lambda _: f"{G['blocks']['4096']['first texts']['compiled, call 1: bytes, ms'][1] / 1e3:.1f}",
        'FIG': lambda k: json.dumps(FIG[k](), separators=(',', ':')), 'T': lambda _: open(H + '/time.txt').read().strip()}
def fill(m):
    try: return FILL[m.group(1)](m.group(2))
    except (KeyError, IndexError, OSError) as x: sys.stderr.write(f'open: {m.group(0)} ({x!r})\n'); return '[]' if m.group(1) == 'FIG' else 'open'
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z0-9]+)(?: (.*?))?@@', fill, open(f).read()))
