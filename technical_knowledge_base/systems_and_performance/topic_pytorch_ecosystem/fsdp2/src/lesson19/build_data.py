"""Called by build.sh: prints the given part files with the programs and their recorded output filled in (l19.json, from measure.py). A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ its output; @@ERR p@@ the errors, one line for each rank; @@MEM units|wide@@, @@RULE@@, @@EARLY@@, @@FILES@@, @@WAY@@, @@UPDATE@@, @@CARD@@, @@SPEED@@ (speed.json) table rows; @@FIG k@@ data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{H}/l19.json')); P = D['programs']; e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
row = lambda cells, on=0: f'<tr{" class=\"on\"" if on else ""}>' + ''.join(f'<td class="n">{c[1:]}</td>' if c.startswith('>') else f'<td>{c}</td>' for c in cells) + '</tr>'
mb = lambda b: f'{b / 1e6:.1f}'
def mem(how, n, width, layers): return next(m for m in D['memory'] if (m['how'], m['ranks'], m['width'], m['layers']) == (how, n, width, layers))
def rule(m):   # with the rounded MB that the text shows, so that a reader gets the same
    r = lambda b: round(b / 1e6, 1); size, block, kept = r(4 * m['numbers']), r(4 * m['numbers in a block']), round(mem('ddp', 4, m['width'], m['layers'])['kept after forward'] / 1e6)
    return 5 * size + kept if m['how'] == 'ddp' else 4 * size / m['ranks'] + 4 * block + kept
def table(kind):
    L = [('DDP', 'ddp', 4), ('FSDP2, one piece: only <code>fully_shard(model)</code>', 'root', 4), ('FSDP2, a piece for each block', 'blocks', 4)] if kind == 'units' else [('DDP, any number of ranks', 'ddp', 4), ('FSDP2, two ranks', 'blocks', 2), ('FSDP2, four ranks', 'blocks', 4)]
    size = (256, 4) if kind == 'units' else (512, 8); return ''.join(row([n, f">{mb(mem(h, r, *size)['between steps'])} MB", f">{mb(mem(h, r, *size)['highest'])} MB"], n.endswith('each block')) for n, h, r in L)
losses = lambda k: ['>' + x.split('loss ')[1] for x in P[k]['out'].splitlines()]
NOTE = {'.metadata': 'which rows of which tensor are in which file', 'whole.pt': 'the one file made below'}
def files(): return ''.join(row([f'<code>{f}</code>', f'>{b:,}', NOTE.get(f, f"rank {f[2]}'s parts")]) for f, b in sorted(D['files'].items(), key=lambda q: q[0] == '.metadata') if f != 'whole.pt')
def rules(): return ''.join(row([n, f'>{rule(m):.1f} MB', f">{mb(m['highest'])} MB"]) for n, m in (('DDP', mem('ddp', 4, 512, 8)), ('FSDP2, two ranks', mem('blocks', 2, 512, 8)), ('FSDP2, four ranks', mem('blocks', 4, 512, 8))))
def way():   # section 3: what is borrowed on the way back, and everything in memory
    b = D['moments']['blocks']; L = []; m2 = lambda v: f'>{v / 1e6:.2f}' if v else '>0'; full = {f'{e}': b['way back, most borrowed'][f'block {i}'] for i, e in ((3, 3), (2, 2), (1, 1), (0, 0))}
    for i, when, d in [(3, 'begins', b['highest']['backward'])] + [(i, 'ends', full[str(i)]) for i in (3, 2, 1, 0)]:
        k = d['kinds']; whole, sl, arr, out = k[f'whole block {i}'], k.get(f'slopes block {i}', 0), k.get(f'arriving block {i - 1}', 0), k.get('leaving', 0)
        assert abs(whole + sl + arr + out + 112640 - d['borrowed']) < 5000, (i, when, d)
        c = [f'block {i} {when}', m2(whole), m2(sl), m2(arr), m2(out), f">{mb(whole + sl + arr + out + 112640)}", f">{mb(b_all(d, when))}"]; L.append(row([f'<b>{x}</b>' if x == c[0] and when == 'ends' and i in (2, 1) else x for x in c], i == 2))
    return ''.join(L)
def on_card(how, n, width=512, adam='foreach', low=False): return next(m for m in D['card']['rank0.py'] if (m['how'], m['ranks'], m['width'], m['adam'], m['16 bits']) == (how, n, width, adam, low))
def card():
    out = []
    for n, how, r in (('DDP, one rank alone', 'ddp', 1), ('FSDP2, rank 0 of 2', 'blocks', 2), ('FSDP2, rank 0 of 4', 'blocks', 4)):
        m = on_card(how, r); back, up = (5 * 101.1 + 68, 6 * 101.1) if how == 'ddp' else (4 * 101.1 / r + 4 * 12.6 + 68, 5 * 101.1 / r); out.append(row([n, f'>{back:.1f}', f">{m['way back']:.1f}", f'>{up + 1e-9:.1f}', f">{m['update']:.1f}"]))
    return ''.join(out)
def speed(m):   # section 5: speed.json, one run on two cards
    C = json.load(open(f'{H}/speed.json'))['cases']; out = []
    NAME = {'DDP': 'DDP, 32-bit', 'FSDP2': 'FSDP2, 32-bit', 'FSDP2, one piece': 'FSDP2, 32-bit, one piece', 'FSDP2, bfloat16': 'FSDP2, <b>16-bit</b>'}
    d = int(m == 'small GPT')
    for how, name in NAME.items(): c = next(c for c in C if (c['model'], c['how']) == (m, how)); out.append(row([name, f">{c['ms']:.{d + 1}f}", f">{c['between steps'] / 1e6:,.{d}f}", f">{c['highest'] / 1e6:,.{d}f}"], how == 'FSDP2'))
    return ''.join(out)
def b_all(d, when): return mem('blocks', 4, 256, 4)['highest'] if when == 'begins' else d['all']   # the highest moment as in section 4 (profiler); the other rows from moments.py
def update():
    g = lambda how, a: next(m for m in D['update'] if (m['how'], m['adam']) == (how, a))['highest']; return ''.join(row([n] + [f">{mb(v)} MB" for v in (g(h, 'fused')['backward']['all'], g(h, 'foreach')['update']['all'], g(h, 'fused')['update']['all'])]) for n, h in (('DDP', 'ddp'), ('FSDP2, a piece for each block', 'blocks')))
FIG = {'bill': lambda: [[m['between steps'], m['highest']] for m in (mem('ddp', 4, 512, 8), mem('blocks', 2, 512, 8), mem('blocks', 4, 512, 8))]}
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e('\n'.join(P[n]['errors']).replace(']:', ']: ')), 'MEM': table, 'RULE': lambda _: rules(), 'FILES': lambda _: files(), 'CARD': lambda _: card(), 'WAY': lambda _: way(), 'UPDATE': lambda _: update(), 'SPEED': speed,
        'EARLY': lambda _: row(['optimiser made before the split'] + losses('early early')) + row(['optimiser made after the split'] + losses('early late'), 1),
        'FIG': lambda k: json.dumps(FIG[k](), separators=(',', ':')), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z0-9]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
