"""The records of card.json as the page needs them: helpers for @@E ...@@ in the text, and the numbers of the figures. Used by build_data.py and check_numbers.py."""
import json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/card.json'))
CPU = json.load(open(H + '/cpu.json'))
E = D['each']['ms per step']; W = D['waits']; FOUR = 'update load item cpu'
PARTS = ('load', 'forward', 'backward', 'update', 'report')


def parts(i=0):
    """The i-th recorded output of parts.py: {part: [median, lowest, highest]}, and the sum it prints."""
    r = {m[1]: [float(x) for x in m.groups()[1:]] for m in re.finditer(r'(?m)^(\w+) +([\d.]+) ms, from ([\d.]+) to ([\d.]+)', D['programs']['parts'][i])}
    return r, float(re.search(r'together +([\d.]+)', D['programs']['parts'][i])[1])


def step(k, i=1):
    """The i-th recorded step of the trace of the program with the repairs k."""
    return D['table'][k]['steps'][i]


def ms(v, d=2): return f'{math.floor(v * 10 ** d + .5 + 1e-6) / 10 ** d:.{d}f}'     # halves go up, whatever the last bit of the sum is: the same text on every Python


def moves(k, name):
    w = W[k]; t = 0; out = []
    for keys, kind, label in ((('next(batches)',), 'other', 'batch'), (('.to(device)',), 'call', ''), (('forward', 'backward', 'update'), 'call', 'step'), (('loss',), 'call', ''), (('right',), 'call', '')):
        v = sum(w[q][0] for q in keys); wt = v > 1 and len(keys) == 1; a = t; t += v
        if v >= .02: out.append([round(a, 3), round(t, 3), 'wait' if wt else kind, {'.to(device)': '.to(device)', 'loss': '.item()', 'right': '.cpu()'}[keys[0]] if wt else label])
    return [name, out]


def figures():
    p = parts()[0]; h = [('1. the loader', 'none', 'load', 1), ('2. the update', 'load', 'update load', 1), ('3. no .item()', 'update load', 'update load item', 0), ('4. no .cpu()', 'update load', 'update load cpu', 0), ('5. neither .item() nor .cpu()', 'update load', FOUR, 1)]
    F = {'parts': [[k, p[k]] for k in PARTS], 'hunt': [{'t': t, 'a': E[a], 'b': E[b], 'keep': k} for t, a, b, k in h],
         'moves': [moves('update load', 'as it was'), moves('update load item', 'no .item()'), moves(FOUR, 'no .item(), no .cpu()')]}
    F['all'] = E; F.update(more_figures())
    return F


def gap():
    """The program with loader and update repaired, second recorded step and the third: from the return of .item() to the card's next lasting work. Length, ms of work in it, Python's four pieces, and what the figure draws."""
    return gap_at(1)


def gap_at(i):
    a, b = step('update load', i), step('update load', i + 1); o = a['step, ms']; m = []
    for p, q in a['card'] + [[p + o, q + o] for p, q in b['card']]:
        if m and p - m[-1][1] < .02: m[-1][1] = q
        else: m.append([p, q])
    s = a['waits'][0][1]; e = next(p for p, q in m if p > s and q - p > 1); lab = {n: (p, q) for n, p, q in b['labels']}; r = a['labels'][-1][2]
    return {'returns': s, 'again': e, 'length': e - s, 'works': sum(q - p for p, q in m if s < p < e), 'pieces': [('the rest of report: copy the scores, count', r - s), ('between two steps', o - r), ('load: fetch the next batch', lab['load'][1]), ('forward, until the card has steady work', e - o - lab['load'][1])],
            'card': m, 'labels': a['labels'] + [[n, p + o, q + o] for n, p, q in b['labels']], 'wait': a['waits'][0][0]}


def sums():
    """The second recorded step of the same program, cut from the end of one wait at .item() to the end of the next: the card's work and the time it stands still make the step; the step without the wait is Python's own work."""
    a, b = step('update load', 1), step('update load', 2); o = a['step, ms']; s, e = a['waits'][0][1], b['waits'][0][1] + o
    w = sum(max(0, min(q, e) - max(p, s)) for p, q in a['card'] + [[p + o, q + o] for p, q in b['card']]); v = b['waits'][0][1] - b['waits'][0][0]
    return {'step': e - s, 'works': w, 'idle': e - s - w, 'wait': v, 'python': e - s - v}


def gap_rows():
    g = gap(); return ''.join(f'<tr><td>{n}</td><td class="n">{ms(v)}</td></tr>\n' for n, v in g['pieces']) + f'<tr class="on"><td>together</td><td class="n">{ms(g["length"])}</td></tr>\n'


def clock_ms(k): return ms(D['recording']['ms'][k]['forward'][0])


def card_forward(): return next(r for r in D['table']['none']['rows'] if r['name'] == 'forward')['card total'] / 3


def twice():
    """The label backward of the second recorded step, and the time the second thread is busy in it: ms from the start of the label."""
    V = D['view']; o = V['main']['1']; b = [x for x in o if x[2] == 'backward'][1]; s = [x for x in V['autograd']['0'] if b[0] <= x[0] < b[1]]
    return {'label': round(b[1] - b[0], 2), 'from': round(s[0][0] - b[0], 2), 'to': round(max(x[1] for x in s) - b[0], 2)}


def recording_rows():
    r = D['recording']['ms']; a, b = r['not recorded'], r['recorded']; out = ''
    for k, n in (('load', 'load'), ('forward', 'forward'), ('backward', 'backward'), ('update', 'update'), ('.item()', 'the <code>.item()</code> in report'), ('whole step', 'the whole step')): out += f'<tr{" class=on" if k == "whole step" else ""}><td>{n}</td><td class="n">{ms(a[k][0])}</td><td class="n">{ms(b[k][0])}</td></tr>\n'
    return out


def adam():
    """The calls directly inside AdamW.step over three steps, [name, calls, CPU total]; the rest of its total time that is not its own."""
    v = D['view']['inside AdamW.step: calls, CPU total']; r = [[n, *v[n]] for n in ('aten::mul_', 'aten::add_', 'aten::div', 'aten::sqrt', 'aten::lerp_', 'aten::addcmul_', 'aten::addcdiv_', 'aten::item')]
    s = next(q for q in D['table']['none']['rows'] if q['name'].startswith('Optimizer.step')); return r, s['cpu total'] - s['self cpu']


def adam_rows():
    r, t = adam(); return ''.join(f'<tr><td><code>{n}</code></td><td class="n">{c}</td><td class="n">{ms(v)}</td></tr>\n' for n, c, v in r) + f'<tr class="on"><td>together (the last digit is rounding)</td><td class="n">{sum(c for _, c, _ in r):,}</td><td class="n">{ms(t)}</td></tr>\n'


def pair_saved(k): return ms(D['pair']['less than the program it changes, median of the rounds'][k])


def rounds_range(k): v = D['rounds']['ms per step, round after round'][k]; return f'{ms(min(v))} to {ms(max(v))}'


def rounds_won(k): return D['rounds']['rounds won against loader and update'][k]


def table_rows():
    out = ''
    for r in D['table']['none']['rows'][:7]:
        n = 'the loader: <code>enumerate(DataLoader)...__next__</code>' if r['name'].startswith('enumerate') else ('our label <code>%s</code>' if r['name'] in PARTS else '<code>%s</code>') % r['name']
        out += '<tr><td>' + n + '</td>' + ''.join(f'<td class="n">{ms(r[c])}</td>' for c in ('self cpu', 'cpu total', 'self card', 'card total')) + f'<td class="n">{r["calls"]:,}</td></tr>\n'
    return out


def left(i=2):
    """One step of the repaired program by what the card does; "by kernel" holds the 14 largest names, the rest of the work is "everything else"."""
    s = step(FOUR, i); g = {'matmuls': 0, 'attention': 0, 'the update': 0}
    for n, (_, v) in s['by kernel'].items():
        for a, b in (('gemm', 'matmuls'), ('fmha', 'attention'), ('multi_tensor', 'the update')):
            if a in n: g[b] += v; break
    g['everything else'] = s['card works, ms'] - sum(g.values()); g['nothing to do'] = s['step, ms'] - s['card works, ms']; return g, s['step, ms']


def left_rows():
    g, t = left(); return ''.join(f'<tr><td>{k}</td><td class="n">{ms(v)}</td></tr>\n' for k, v in g.items()) + f'<tr class="on"><td>the whole step</td><td class="n">{ms(t)}</td></tr>\n'


def more_figures():
    def tr(k, aria):
        s = step(k); m = []
        for a, b in s['card']:
            if m and a - m[-1][1] < .02: m[-1][1] = b
            else: m.append([a, b])
        return {'end': s['step, ms'], 'labels': s['labels'], 'waits': [w[:2] for w in s['waits']], 'card': [[round(x, 3) for x in p] for p in m], 'aria': aria}
    f = D['table']['none']['one aten::linear, us, the fifth']; nm = lambda n: n.replace('aten::', '')
    V = D['view']; g = gap(); w0, w1 = 8., 10.5
    return {'view': {'end': V['three steps, ms'], 'main': [[[a, b, n] for a, b, n in q] for q in V['main'].values()], 'second': [[[a, b, n if len(n) < 12 else ''] for a, b, n in q] for q in V['autograd'].values()], 'card': [[[a, b, n if n in ('forward', 'Optimizer.step#AdamW.step') else ''] for a, b, n in q] for q in V['stream 7'].values()]},
            'gap': {'from': w0, 'to': w1, 'ends': g['returns'], 'again': g['again'], 'card': [[max(p, w0), min(q, w1)] for p, q in g['card'] if q > w0 and p < w1], 'labels': [[n, max(p, w0), min(q, w1)] for n, p, q in g['labels'] if q > w0 and p < w1], 'wait': [w0, g['returns']]},
            'twice': twice(),
            'row': {'name': 'aten::linear', 'total': f['whole'], 'parts': [[nm(n), v, 0] for n, v in f['children']] + [['self: linear itself', f['self'], 1]]},
            'trace': {'before': tr('none', 'Slow program: the card is empty while Python loads, then works in pieces'), 'after': tr(FOUR, 'Repaired program: the card works almost without a gap, Python waits in load')},
            'left': [[k, v] for k, v in left()[0].items()]}
