"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output (the first recorded run); @@ERR limit@@ the error, from its script's lines and the last line; @@T@@ the reading time.
usage: python build_data.py <part files>, or python build_data.py js: the memory of the traced steps for the figures (parts/50_js_fm_data.js)."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/card.json'))
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def err(n):
    L = D[n][0]['err'].split('\n'); own = [i for i, l in enumerate(L) if re.search(r'File "(limit|fit|model)\.py"', l)]
    keep = ['Traceback (most recent call last):'] + [L[j] for i in own for j in (i, i + 1)] + ['  ...', L[-1].split(' If reserved but')[0] + ' ...']; return e('\n'.join(keep))
WAYS = ('small, 64 windows', 'width 1024, 64 windows', 'width 1024, 256 windows', 'width 2048, 64 windows', 'width 2048, 256 windows')
def steps(k):              # the first step against the later ones, and the limits under which eight steps ran
    S = D['steps']; rows = []; room = {}
    for w in (8, 64):
        q = S[f'steps, {w} windows']; top = [max(r['forward and backward'], r['update']) for r in q]; L = {int(n.split()[-2]): v for n, v in S.items() if n.startswith(f'{w} windows, limit')}; bad = max(l for l, v in L.items() if v != '8 steps'); good = min(l for l, v in L.items() if v == '8 steps'); room[w] = f'{100 * (good / top[1] - 1):.0f}'
        rows.append(f'<tr><td>{w}</td><td class="n">{top[0]:.1f}</td><td class="n">{top[1]:.1f}</td><td>with {bad} MB, in step {L[bad].split("step ")[1][0]}</td><td>with {good} MB</td></tr>')
    return '\n'.join(rows) if k == 'steprows' else room[int(k[4:])]
def val(k):
    m, r = D['more'], D['round1']; f = lambda v: f'{v:.1f}'; two = lambda q, a, b: f'{q[a][0]:.1f} to {q[b][0]:.1f}'; w = r['ways, in turns']; rec = r['recording, 8 windows']
    if k[:2] == 'v_': h = {'head': 'head', 'as': 'as it comes', 'ch': 'chunks'}[k[2:].replace('ms', '')]; q = D['vocab'][h]; return f(sorted(v['ms'][0] for v in q)[1]) if k.endswith('ms') else f(q[0]['peak'])
    if ':' in k:          # way:<model>:<way>:<peak or more>, blk:<model>:<which>:..., place:<model>:<size>:...
        kind, a, w, what = k.split(':'); q = D['ways, ' + WAYS[int(a)]] if kind == 'way' else D['round2'][{'blk': 'which blocks, ', 'place': 'workspace, '}[kind] + a]; full = next(iter(q.values()))
        return f"{q[w]['peak']:,.1f}" if what == 'peak' else f(full['peak'] - q[w]['peak']) if what == 'saved' else f"{100 * (q[w]['ms'][0] / full['ms'][0] - 1):.0f}"
    if k == 'placerows': a, b = (D['round2']['workspace, ' + n] for n in ('small, 64 windows', 'width 1024, 64 windows')); return '\n'.join(f'<tr><td>{n}</td>' + ''.join(f'<td class="n">{q[z]["peak"]:,.1f}</td><td class="n">{q[z]["ms"][0]:.1f}</td>' for q in (a, b)) + '</tr>' for n, z in (('32 MiB', '32 MiB'), ('8 MiB', '8 MiB'), ('none', '0')))
    if k == 'steprows' or k[:4] == 'room': return steps(k)
    if k[:2] == 'ws': n = k[2:].replace('ms', ''); q = m[f'workspace {int(n) * 2 ** 20}']; return ', '.join(f(v[0]) for v in q['ms']) if k.endswith('ms') else f(q['peak'])
    early = [100 * (q['again, all of forward'][0] / q['plain'][0] - 1) for n, q in r.items() if n.startswith('in turns')]
    return {'both_peak': lambda: f(m['8 pieces and checkpoint']['peak']), 'wide_foreach': lambda: f"{m['width 1024, 1 window, foreach, the default']['peak']:,.0f}", 'wide_fused': lambda: f"{m['width 1024, 1 window, fused']['peak']:,.0f}",
            'w512': lambda: two(r['in turns, width 512'], 'plain', 'again'), 'w1024': lambda: two(r['in turns, width 1024'], 'plain', 'again'), 'noearly': lambda: f'{min(early):.0f} to {max(early):.0f}', 'wpieces': lambda: two(r['width 1024, pieces in turns'], '1', '8'),
            't_plain': lambda: f(w['plain'][0]), 't_again': lambda: f(w['again'][0]), 't_pieces': lambda: f(w['8 pieces'][0]), 't_both': lambda: f(w['8 pieces, again'][0]),
            'rec_off': lambda: f"{rec['off'][0]:.2f}", 'rec_all': lambda: f"{rec['all'][0]:.2f}", 'rec_python': lambda: f"{rec['python'][0]:.2f}"}[k]()
def grid(k):
    import calc
    R = []
    for g in D['grid']:
        c = calc.peak(*[g[q] for q in ('batch_size', 'block_size', 'd_model', 'n_layer', 'vocab_size', 'again')]); R.append((g, c, 100 * (c / g['peak'] - 1)))
    if k == 'gridline': lo, hi = min(r[2] for r in R), max(r[2] for r in R); return f"The calculated peak was at most {max(-lo, hi):.1f}% away from the measured one.".replace('-', '−')
    row = lambda a, b: '<tr>' + ''.join(f'<td class="n">{v:,}</td>' for v in [a[0][q] for q in ('batch_size', 'block_size', 'd_model', 'n_layer', 'vocab_size')]) + ''.join(f'<td class="n">{v:,.0f}</td>' for r in (a, b) for v in (r[0]['peak'], r[1])) + '</tr>'
    return '<table class="fm-t"><thead><tr>' + ''.join(f'<th class="n">{h}</th>' for h in ('windows', 'places', 'width', 'blocks', 'vocabulary', 'measured, MB', 'calculated', 'with checkpointing, measured', 'calculated')) + '</tr></thead><tbody>' + ''.join(row(R[i], R[i + 1]) for i in range(0, len(R), 2)) + '</tbody></table>'
FILL = {'V': lambda k: grid(k) if k.startswith('grid') else val(k), 'CODE': code, 'OUT': lambda n: e(D[n][0]['out']), 'ERR': err, 'T': lambda _: open(H + '/time.txt').read().strip()}
if sys.argv[1:] == ['js']:
    T = json.load(open(H + '/traces.json')); r1 = lambda v: round(v, 1); r = lambda b: round(b / 1e6, 3); out = {}
    for k, n in (('batch 8', 'plain8'), ('batch 64', 'plain64'), ('batch 64, checkpoint', 'again64')):
        t = T[k]; out[n] = {'base': r(t['base']), 'params': r(t['parameters']), 'peak': r(t['peak']), 'ph': [next(i for i, q in enumerate(t['rows']) if q[5] == p) for p in ('forward', 'backward', 'update', 'clear')]}
        if n == 'plain8': out[n]['rows'] = [[r(v) for v in q[:5]] for q in t['rows']]
        else: out[n]['sum'] = [r(t['base'] + sum(q[:5])) for q in t['rows']]
    if '8 pieces, bytes in use' in T: out['pieces64'] = {'sum': [r(v) for v in T['8 pieces, bytes in use']]}
    out['batches'] = [[int(k.split()[1]), r1(v['stays']), r1(v['kept']), r1(v['peak'])] for k, v in D['more'].items() if k.startswith('batch ')]
    print('// written by lesson13/build_data.py js from traces.json: bytes in use after every piece of memory that is taken or given back, in MB; rows: slopes, kept, made again, workspace, other\nwindow.FM=' + json.dumps(out, separators=(',', ':')) + ';')
else:
    for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
