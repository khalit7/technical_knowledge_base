"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ its output (card.json or cpu.json); @@LOST@@, @@TYPES@@, @@SKIP@@, @@GAIN@@, @@INNER@@, @@FORGET@@, @@FORGET2@@, @@SIZES@@ table rows (the last three from why.json); @@F10@@ the course's f10;
@@RANGE width;mode@@ lowest to highest loss of four starts; @@ONLY@@, @@BIGLR r@@, @@AT1@@ single numbers of section 3; @@PURE@@ the wide model stored in bfloat16; @@SAYS m@@ an error message; @@FIG k@@ data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); G, C, Y = (json.load(open(f'{H}/{n}.json')) for n in ('card', 'cpu', 'why')); P = {**C['programs'], **G['programs'], 'compare': G['compare']}
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
row = lambda cells, on=0: f'<tr{" class=\"on\"" if on else ""}>' + ''.join(f'<td class="n">{c[1:]}</td>' if c.startswith('>') else f'<td>{c}</td>' for c in cells) + '</tr>'
def rng(w, m, d=2):
    v = G[f'seeds {w}'][m]; return f'{min(v):.{d}f} to {max(v):.{d}f}'
def lost():
    out = ''
    for s, r in G['lost'].items(): n = r['slopes not 0 in float32']; out += row([f'>{s}', f">{r['float16']:,}", f">{100 * r['float16'] / n:.{2 if s == '0' else 0}f}%", f">{r['bfloat16']}"])
    return out
def types():
    N = {'matmul': 'matmul, linear layer', 'scaled_dot_product_attention': "attention, PyTorch's own", 'softmax': 'softmax', 'layer_norm': 'layer norm', 'sum': '<code>x.sum()</code>', 'cross_entropy': '<code>F.cross_entropy</code> (its softmax: 16 on CUDA)', 'mean': '<code>x.mean()</code>', 'x * x': '<code>x * x</code>', 'x + float32': '<code>x + y</code>, <code>y</code> in 32 bits'}
    short = lambda t: t.replace('bfloat', '').replace('float', ''); return ''.join(row([n, short(G['types'][k]['given bfloat16']), short(C['types'][k]['given bfloat16'])]) for k, n in N.items())
def gain():
    out = ''
    for w, n in ((256, 'small GPT: 256 numbers a place, 8'), (512, '512 numbers a place, 64'), (1024, '1,024 numbers a place, 64')):
        S = G[f'speed {w}']
        for i, (m, t) in enumerate({'float32': '<code>float32</code>', 'float32, TF32': '<code>float32</code>, TF32', 'bfloat16': '<code>bfloat16</code>', 'float16 and scaler': '<code>float16</code>, scaler'}.items()):
            out += row([n if i == 0 else '', t, f">{S['ms a step: median, lowest, highest of 5 rounds'][m][0]:.2f}", f">{S['peak bytes'][m] / 1e6:,.0f}", '>' + rng(w, m)], m == 'bfloat16')
    return out
def forget(names):
    T = next(v for k, v in Y.items() if k.startswith('from step 100')); return ''.join(row([n, f'>{T[k][0][-1]:.2f} and {T[k][1][-1]:.2f}'], on) for k, n, on in names)
FORGET = (('sim nothing', 'the exact slopes', 0), ('surviving slopes exact, lost ones 0', 'the exact slopes, but <b>lost slopes</b>: those that <code>float16</code> loses set to 0', 0), ('sim zero only, all', '<b>wrong slopes</b>: every number below 30 billionths set to 0 on the way back', 1))
FORGET2 = (('sim round only, all', 'numbers above 30 billionths rounded as in <code>float16</code>, the small ones kept', 0), ('sim full, all', 'both: rounded, and the small ones set to 0', 0), ('sim zero only, head', 'small numbers set to 0 only at the output layer', 0), ('sim zero only, blocks', 'small numbers set to 0 only inside the blocks', 0), ('surviving slopes as in float16, lost ones exact', "<code>float16</code>'s slopes, with the lost ones replaced by the exact ones", 0))
def sizes():
    T = Y['last 50 of 300 by step size, seeds 0 and 1']; U = Y['round 2: stored in bfloat16, what is dropped']; dr = lambda n: (lambda q: f'>{100 * min(q):.0f} to {100 * max(q):.0f}%')([U[n]['stored, by step'][s]['lost_part_of_sum_abs'] for s in ('100', '200', '299')]); f = lambda k: '>' + ' and '.join(f'{v:.3f}' for v in T[k]); return ''.join(row(['>' + n, f(k + ' float32'), f(k + ' stored b16'), dr(n)], n == '0.00006') for k, n in (('0.0006', '0.0006'), ('0.0002', '0.0002'), ('6e-05', '0.00006')))
def inner():
    I = G['inner']['bfloat16']; return ''.join(row([n, f'>{v:.6f}']) for n, v in (('<code>F.cross_entropy(scores, y)</code>, inside', I['F.cross_entropy(scores, y)']['loss']), ('<code>F.cross_entropy(scores.float(), y)</code>, inside', I['F.cross_entropy(scores.float(), y)']['loss']), ('<code>F.cross_entropy(scores, y)</code>, outside', I['outside autocast']['loss']), ('the same scores, calculated in 64 bits', I['float64'])))
S3 = C['stored, seeds 0 to 2']
FIG = {'curves': lambda: G['curves'], 'share': lambda: [[int(s), r['float16'] / r['slopes not 0 in float32'], r['float16, loss x 1024'] / r['slopes not 0 in float32']] for s, r in G['lost'].items()],
       'stuck': lambda: [[round(q[1], 3) for q in S3[k][0]['largest by step']] for k in ('32, 32', '16, 16')], 'gain': lambda: {w: [v[0] for v in list(G[f'speed {w}']['ms a step: median, lowest, highest of 5 rounds'].values())[:4]] for w in (256, 512, 1024)}}
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]), 'LOST': lambda _: lost(), 'TYPES': lambda _: types(), 'GAIN': lambda _: gain(), 'INNER': lambda _: inner(), 'F10': lambda _: e(P['f10']),
        'LAST': lambda n: f"{float(P[n].split()[-1]):.2f}", 'FORGET': lambda _: forget(FORGET), 'FORGET2': lambda _: forget(FORGET2), 'SIZES': lambda _: sizes(),
        'SKIP': lambda _: ''.join(row([f">{r['step']}", f">{r['scale']:,.0f}", f">{r['slopes inf or nan']}", f">{r['parameters that changed']:,}", f">{r['next scale']:,.0f}"], r['step'] == 1) for r in G['skip']),
        'RANGE': lambda a: rng(*a.split(';')), 'ONLY': lambda _: f"{C['only the table in bfloat16'][0]['loss']:.4f}", 'BIGLR': lambda k: f"{C['step size 0.03'][k][0]:.4f}", 'PURE': lambda _: (lambda v: f'{min(v):.2f} to {max(v):.2f}')(G['stored in bfloat16, 1024']), 'SAYS': lambda k: e(C['messages'][k].split(': ', 1)[1]), 'AT1': lambda _: str(S3['16, 16'][0]['first step with largest 1']), 'FIG': lambda k: json.dumps(FIG[k](), separators=(',', ':')), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z0-9]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
