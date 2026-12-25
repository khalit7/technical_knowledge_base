"""Called by build.sh: prints the given part files with the programs and their recorded output filled in (l20.json, from measure.py). A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ its output; @@ERR p@@ its errors; @@MOVES@@, @@ORDERS main@@ (or rest), @@MEND@@ table rows; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{H}/l20.json')); P, F = D['programs'], D['facts 2']; e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
row = lambda cells, on=0: f'<tr{" class=\"on\"" if on else ""}>' + ''.join(f'<td class="n">{c[1:]}</td>' if c.startswith('>') else f'<td>{c}</td>' for c in cells) + '</tr>'
NAME = {'all_gather_into_tensor_coalesced': 'all-gather', 'all_reduce': 'all-reduce', 'reduce_scatter_tensor_coalesced': 'reduce-scatter'}; names = lambda c: [NAME[x[0]] for x in c]
ALL = 8 * 64 * 256 * 4
def moves():   # the message from the record, the least a rank must get on two ranks by hand
    S, R, Q = ('<code>Shard(%d)</code>' % d for d in (1, 2)), '<code>Replicate()</code>', '<code>Partial()</code>'; a, b = S; dims = {a: ' (characters)', b: ' (numbers)'}; out = []
    for k, x, y, why, least in (('S1 to R', a, R, 'the other slice is missing', ALL // 2), ('P to R', Q, R, "the other rank's parts are missing", ALL), ('P to S1', Q, a, 'only the parts for its own slice are missing', ALL // 2), ('S1 to S2', a, b, 'some of its new slice is on the other rank', ALL // 4), ('R to S1', R, a, 'it has everything already', 0)):
        m = F['moves'][k]; assert m['right'] and (len(m['calls']) == (1 if least else 0)); out.append(row([x + dims.get(x, ''), y + dims.get(y, ''), 'all-to-all on cards; with gloo an all-gather' if k == 'S1 to S2' else names(m['calls'])[0] if least else 'none', why, f'>{least:,}']))
    return ''.join(out)
def orders(which): return ''.join(row([f'cut the {a}', f'cut the {b}', f'{len(o["forward"])}: ' + ', '.join(names(o['forward'])), '>' + ' + '.join(f'{c[1]:,}' for c in o['forward'])], (a, b) == ('results', 'inputs')) for a in ('results', 'inputs') for b in ('results', 'inputs') for o in [F['orders'][f'{a}, {b}']] if o['right'] and (a != b) == (which == 'main'))
def mend():
    g = lambda k, r: ', '.join(x.split('loss ')[1] for x in P[f'mend {k}']['out'].splitlines() if x.startswith(f'rank {r}, step')); new = lambda k: 'error' if P[f'mend {k}']['errors'] else P[f'mend {k}']['out'].splitlines()[-1].split('loss ')[1]
    return ''.join(row([n, g(k, 0), g(k, 1), new(k)], k == 3) for k, n in enumerate(('nothing', '1', '1 and 2', 'all three')))
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e('\n'.join(P[n]['errors']).replace(']:', ']: ', 1)), 'MOVES': lambda _: moves(), 'ORDERS': orders, 'MEND': lambda _: mend(), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z0-9]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
