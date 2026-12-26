"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h12_data.js. With files: prints them with @@V name@@ (one value), @@ROWS name@@ (the rows of a table),
@@OUT name@@ (real output, as text) and @@CODE file@@ (a program of this folder) filled in."""
import collections, html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
med = statistics.median; n0 = lambda x: f'{x:,}'; W, C, Z, DL, E, F, PR, CO, PI = (D[k] for k in ('wire', 'contracts', 'sizes', 'deadline', 'errors', 'first', 'programs', 'copies', 'pieces'))
tr = lambda *c, on=False: '<tr' + (' class="on"' if on else '') + '>' + ''.join(c) + '</tr>'; n = lambda x: f'<td class="n">{x}</td>'; d = lambda x: f'<td>{x}</td>'; code = lambda s: f'<code>{html.escape(s, quote=False)}</code>'
NAMES = ('model', 'model2', 'model3'); MAIN = {'three addresses, nothing said': 'the app has three addresses, nothing said', 'three addresses, round_robin': 'the app has three addresses, round_robin', 'balancer per connection': 'balancer, chooses per connection', 'balancer per call': 'balancer, chooses per call'}
runs = lambda k: CO[k + ', together']['runs']; count = lambda r: [collections.Counter(x[1] for x in r)[m] for m in NAMES]; last = lambda k: med(max(x[2] for x in r) for r in runs(k)); ten = lambda x: n0(round(x))
crow = lambda k, name, on=False: tr(d(name), *map(n, count(runs(k)[0])), n(ten(last(k)) + ' ms'), on=on)
own = lambda L: [f for f in L if f[2] and f[3] in ('HEADERS', 'DATA')]
def say(f):
    if f[3] == 'DATA':
        b = bytes.fromhex(f[6].replace(' ', '')); k = b[6]; s = b[7:7 + k].decode(); more = b[7 + k:]; sums = f'2 + {k}'
        what = f'text "{s}"'
        if more: assert more[0] == 0x12 and len(more) == 2 + more[1]; what += f' and copy "{more[2:].decode()}"'; sums += f' + 2 + {more[1]}'
        assert b[4] == len(b) - 5; return f'{code(b[:5].hex(" "))}, then the message: {what} ({sums} = {b[4]} bytes)'
    return '<br>'.join(code(f'{a}: {b}') for a, b in f[6] if b and a not in ('grpc-accept-encoding', 'user-agent', ':scheme', 'te')) + ('<br>and four more (Advanced, 2)' if f[1] == 'client' else '')
def frame(f, who=True, t0=0): return tr(n(round(f[0] - t0)), *([d('app' if f[1] == 'client' else 'model')] if who else []), d('data' if f[3] == 'DATA' else 'headers'), *([n(f'9 + {f[5]}')] if who else []), d(say(f)), on=f[3] == 'HEADERS' and any(k == 'grpc-status' for k, v in f[6]))
ask = [f for f in own(W['two asks']['frames']) if f[2] == 1]; brk = [f for f in own(W['breaks']['frames']) if f[1] == 'server']
tail = lambda r: code(r['sent'][75:]) if r['sent'][75:] else 'nothing'
def con(k, a, m, does, on=False): return tr(d(a), d(m), d(tail(C[k])), d(does), d(f'"{C[k]["answer"]}"'), on=on)
end = lambda k: sorted(r['ms'] for r in DL[k])[2]
WHY = {'a=1': ('int32, 1', '1', 'kind 0, one byte'), 'a=127': ('int32, 1', '127', 'the largest number in one byte'), 'a=128': ('int32, 1', '128', '0 + 128, then 1: the 128 in front says that one more byte follows'), 'a=300': ('int32, 1', '300', '300 = 2 × 128 + 44: 44 + 128 = 172, then 2'),
       'a=100000': ('int32, 1', '100,000', 'three groups of 7 bits'), 'a=-1': ('int32, 1', '-1', 'a negative number always takes ten bytes'), 'b=-1': ('sint32, 2', '-1', 'counted as 1'), 'c=1': ('int32, 16', '1', '16 × 8 = 128: the first byte has become two'), 'a=0': ('int32, 1', '0', 'the default value is not written')}
ROWS = {
    'puzzle': tr(d('one copy'), n(12), n('-'), n('-'), n(ten(last('one copy only')) + ' ms')) + '\n' + tr(d('three copies'), n(12), n(0), n(0), n(ten(last('three addresses, nothing said')) + ' ms'), on=True),
    'sizes': '\n'.join(tr(d(a), n(n0(Z[k][0])), n(n0(Z[k][1])), on=k == 'text') for k, a in (('question', 'the question, 23 letters'), ('text', 'a text of 10,000 letters'), ('ids', '1,000 word pieces, as whole numbers'), ('floats', '1,000 numbers with a point, an embedding'))),
    'contracts': con('2 to 2', 'new', 'new', 'reads: at most 3') + '\n' + con('1 to 2', 'old', 'new', 'field missing, so 0: no limit') + '\n' + con('2 to 1', 'new', 'old', 'does not know field 2, skips it'),
    'wrong': con('3 to 2', '<code>priority</code>, field 2', '<code>max_pieces</code>, field 2', 'reads: at most 1', on=True),
    'call': '\n'.join(frame(f, t0=ask[0][0]) for f in ask), 'breaks': '\n'.join(frame(f, False, own(W['breaks']['frames'])[0][0]) for f in brk),
    'chain': tr(d('passes on what is left'), n(f'{end("pass_on"):.0f} ms'), d('stopped after 3 pieces')) + '\n' + tr(d('keeps it to itself'), n(f'{end("alone"):.0f} ms'), d('wrote all 5 pieces'), on=True),
    'copies': '\n'.join(crow(k, a, k == 'balancer per connection') for k, a in MAIN.items()),
    'errors': '\n'.join([tr(d('the model is not running'), n('under 1 ms'), d(f'{code("UNAVAILABLE")}: failed to connect ... Connection refused'), d('no')),
        tr(d('the model writes the answer, then its program is killed'), n(f'{E["dies"]["ms"]:.0f} ms'), d(f'{code("UNAVAILABLE")}: {E["dies"]["details"]}'), d('<b>yes, all of it</b>'), on=True),
        tr(d('limit of 270 ms'), n(f'{E["deadline"]["ms"]:.0f} ms'), d(f'{code("DEADLINE_EXCEEDED")}: {E["deadline"]["details"]}'), d('yes, two pieces')),
        tr(d('called a function that this model does not have'), n(f'{E["unknown"]["ms"]:.0f} ms'), d(f'{code("UNIMPLEMENTED")}: {E["unknown"]["details"]}'), d('no'))]),
    'numbers': '\n'.join(tr(d(WHY[k][0]), n(WHY[k][1]), d(code(b) if b else 'none'), d(WHY[k][2])) for k, b in Z['numbers'].items()),
    'connections': '\n'.join(tr(d(a), n(CO[k + ', together']['connections opened, all runs'] // 5), n('{} to {} ms'.format(*(n0(round(f(max(x[2] for x in r) for r in runs(k)))) for f in (min, max))))) for k, a in {**MAIN, 'balancer per connection, a new channel each': 'the same balancer, a new connection for each call (and one to begin with)'}.items()),
}
heads = lambda f: '\n'.join(f'{a}: {b}' for a, b in f[6]); wrap = lambda s: s.replace(' -H ', ' \\\n    -H ').replace(' --data', ' \\\n    --data')
OUT = {'ask': F['ask'].rstrip(), 'look': F['look'].rstrip(), 'pieces': F['pieces'].rstrip(), 'typo': PR['typo'].strip().splitlines()[-1], 'reserved': C['reserved']['out'].rstrip(), 'careful': PR['careful'].strip(), 'model stopped': DL['270'][0]['model'],
       'copies': f'app$ python copies.py\n{PR["copies"].strip()}\napp$ python copies.py round_robin\n{PR["copies round_robin"].strip()}', 'curl': '\n'.join(('app$ ' + wrap(c) + '\n' + o).rstrip() for c, o in D['curl']),
       'headers': '\n\n'.join(heads(f) for f in ask if f[3] == 'HEADERS'), 'nginx': re.sub(r'([;{}]) (?=\S)', r'\1\n', CO['nginx']).strip()}
def indent(s):
    k, o = 0, []
    for l in s.splitlines(): l = l.strip(); k -= l.startswith('}'); o.append('  ' * k + l); k += l.endswith('{')
    return '\n'.join(o)
OUT['nginx'] = indent('\n'.join(l for l in OUT['nginx'].splitlines() if not re.match(r'pid |error_log ', l)))
def part(f, *P):
    """lines of a program, as they stand in it: each part from the line that begins with a to the line that begins with b"""
    L = open(f'{H}/{f}').read().splitlines(); o = []
    for a, b in P: i = next(k for k, l in enumerate(L) if l.startswith(a)); j = next(k for k, l in enumerate(L) if k >= i and l.startswith(b)); o.append('\n'.join(L[i:j + 1]))
    return '\n\n'.join(o)
OUT |= {'serve part': part('serve.py', ('def write', '        yield'), ('class Model', '        return'), ('server = ', 'server = ')), 'check part': part('check.py', ('class Checker', '        left')) + '\n        return model.Ask(question, timeout=left)'}
V = {'rst': f'{next(f[0] for f in PR["frames"] if f[3] == "RST_STREAM"):.1f}'}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@ROWS ([^@]+)@@', lambda m: ROWS[m[1]], t); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t)
        t = re.sub(r'@@CODE ([^@]+)@@', lambda m: html.escape(open(f'{H}/{m[1]}').read().rstrip(), quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    mid = sorted(PI['pieces'], key=lambda r: r[-1][0])[2]
    data = dict(pieces=[[round(a), b] for a, b in mid], ask=round(med(PI['ask'])), copies={k: dict(count=count(runs(k)[0]), last=int(ten(last(k)).replace(',', ''))) for k in MAIN}, frames=[[round(f[0] - ask[0][0]), f[1], f[3], f[5]] for f in ask])
    open(H + '/../parts/40_js_h12_data.js', 'w').write('// written by src/lesson12/fill.py from the recorded runs; do not edit by hand\nwindow.H12D=' + json.dumps(data, separators=(',', ':')) + ';\n')
