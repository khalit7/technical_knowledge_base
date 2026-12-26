"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_fl_data.js. With files: prints them with @@V name@@ (one value), @@ROWS name@@ (the rows of a table),
@@OUT name@@ (real output, as text) and @@CODE file@@ (a program of this folder) filled in."""
import html, json, os, re, statistics, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
med = statistics.median; sec = lambda s: float(re.search(r'([\d.]+) s$', s)[1]); mid = lambda L: med(map(sec, L)); f2 = lambda x: f'{x:.2f}'; n0 = lambda x: f'{x:,}'
P, S, Z, G, B, R, A = D['puzzle'], D['two_speeds'], D['small_start'], D['small_pieces'], D['big_file'], D['routine'], D['shared']; U, Q, B['loss, one'], B['loss, eight'] = D['used_again'], D['word_pieces'], D['loss_twelve']['one'], D['loss_twelve']['eight']
hold = {(r['trip'], r['line']): med(r['seconds']) for r in D['sizes'] if r['box'] == 65535}
speed = lambda k, a, b: (lambda q: (q[-1][1] - q[0][1]) / (q[-1][0] - q[0][0]) / 1e6)([x for x in A[k]['got'] if a <= x[0] <= b])
turn = lambda k, i: med(int(re.findall(r': (\d+) ms', t)[i]) for t in U[k]['times']) / 1000
late = lambda k, a, b: ', '.join(map(str, U[k]['groups'][a:b])); lo = lambda L: f'{min(map(sec, L)):.1f}'; hi = lambda L: f'{max(map(sec, L)):.1f}'
W = A['first']['notes']; peak = max(x[1] for x in W if 3 < x[0] < 4.5); cut = min(x[1] for x in W if 3.9 < x[0] < 4.5)
V = {'small': f2(mid(P['small'])), 'linux': f2(mid(P['linux'])), 'room small': n0(P['small capture']['room']), 'room linux': n0(P['linux capture']['room']), 'bursts': str(P['small capture']['groups']),
     'first100': f2(turn('100000 at once', 0)), 'turn1': f2(turn('50000 at once', 0)), 'turn2': f2(turn('50000 at once', 1)), 'turn3': f2(turn('50000 after 3 s', 1)), 'turnmem': f2(turn('100000 more memory', 1)), 'first50': late('50000 at once', 0, 3), 'again': late('50000 at once', 3, 9), 'paused': late('50000 after 3 s', 3, 9),
     'loss8 min': lo(B['loss, eight']), 'loss8 max': hi(B['loss, eight']), 'steady': n0(round(sum(D['loss_long']) / 8, -3)).replace('.0', ''), 'mem32': f2(mid(D['fast_memory']['32 MB']['times'])), 'memown': f2(mid(D['fast_memory']['own']['times'])),
     'peak': str(peak), 'cut': str(cut), 'big linux': f2(mid(B['linux, one'])), 'big loss1': f2(mid(B['loss, one'])), 'loss1 min': f'{min(map(sec, B["loss, one"])):.1f}', 'loss1 max': f'{max(map(sec, B["loss, one"])):.1f}',
     'line one': f2(mid(R['line']['one'])), 'line four': f2(mid(R['line']['four'])), 'fast one': f2(mid(D['fast_line']['1'])), 'fast eight': f2(mid(D['fast_line']['8'])), 'queue rtt': str(round(float(R['line']['ss']['rtt'].split('/')[0])))}
for (t, l), s in hold.items(): V[f'hold {t} {l}'] = f2(s)
tr = lambda *c, on=False: '<tr' + (' class="on"' if on else '') + '>' + ''.join(c) + '</tr>'; n = lambda x: f'<td class="n">{x}</td>'; d = lambda x: f'<td>{x}</td>'
first = lambda L: f2(med(float(re.search(r'after ([\d.]+) s,', s)[1]) for s in L)); C = P['small capture']; line = 6_250_000
allow = {10: '6,553,600 bytes/s', 80: '819,200 bytes/s', 200: '327,680 bytes/s'}; where = {10: '10 ms, a city nearby', 80: '80 ms, our line', 200: '200 ms, another continent'}
said = {'trip': '(over too soon to look)', 'window': '<code>rwnd_limited</code> ' + re.search(r'[(]([\d.]+)%', R['window']['ss']['rwnd_limited'])[1] + '%, no <code>retrans</code>', 'loss': f"<code>retrans</code> {R['loss']['ss']['retrans'].split('/')[1]}, no <code>rwnd_limited</code>", 'line': 'neither, but the trip has grown'}
srv = Q['held']['server']; out_ = [x for x in srv if x[1] == 'front' and x[2]]; back = [min(x[0] for x in srv if x[1] == 'router' and not x[2] and x[0] > o[0] + 1) for o in out_]; assert [o[2] for o in out_] == [3, 4, 8, 1]
held = [(w, out_[k][0], Q['held']['arrives'][2][k][0], back[k]) for w, k in (('"The"', 0), ('" sky"', 1), ('" is"', 2), ('" blue"', 2), ('"."', 3))]
ROWS = {
    'speeds': '\n'.join(tr(n(a), n(first(S[k]) + ' s'), n(f2(mid(S[k])) + ' s'), n(b), on=k == '5000000') for k, a, b in (('1000', '1,000 bytes', '0.0002 s'), ('100000', '100,000 bytes', '0.016 s'), ('5000000', '5 MB', '0.8 s'), ('50000000', '50 MB', '8 s'))),
    'bursts': '\n'.join(tr(n(i + 1), n(f'{(g[0] - C["asked"]) / 1000:.2f} s'), n(g[1]), n(n0(g[2]))) for i, g in enumerate(C['first'][:7])) + '\n' + tr(n('...'), n('...'), n('...'), n('...')),
    'trips': '\n'.join(tr(d(where[t]), n(n0(line * t // 1000) + ' bytes'), n(allow[t]), n(f2(hold[t, 50]) + ' s'), on=t == 80) for t in (10, 80, 200)),
    'shares': '\n'.join(tr(d(name), n(f'{a:.1f} MB/s'), n(b if isinstance(b, str) else f'{b:.1f} MB/s'), n(f'{a + (0 if isinstance(b, str) else b):.1f} MB/s')) for name, a, b in (('2 to 8 s, alone', speed('first', 2, 7.95), '-'), ('9 to 15 s', speed('first', 9, 15), speed('second', 9, 15)), ('21 to 27 s', speed('first', 21, 27), speed('second', 21, 27)))),
    'nagle': '\n'.join(tr(d(name), *[n(x + ' ms') for x in re.findall(r'([\d.]+) ms', G[k])], on=k == 'inside') for name, k in (('sent in two parts', 'inside'), ('the same, with the cure below', 'inside nodelay'))),
    'held': '\n'.join(tr(d(w), n(40 + 50 * i), n(round(o)), n(round(a)), n(round(c))) for i, (w, o, a, c) in enumerate(held)),
    'big': '\n'.join(tr(d(a), d(b), n(f2(mid(B[k]))), on=o) for a, b, k, o in (('window of 64 KB', 'one connection', 'small room, one', True), ('', 'a larger window (Linux chooses)', 'linux, one', False), ('', 'eight connections, 64 KB each', 'small room, eight', False), ('', 'a copy nearby, trip 10 ms', 'small room, near', False), ('1 packet in 1,000 lost', 'one connection (Linux chooses the window)', 'loss, one', True), ('', 'eight connections', 'loss, eight', False))),
    'routine': '\n'.join(tr(d(a), n(z), n(q), n(f2(mid(R[k]['one'])) + ' s'), n(f2(mid(R[k]['four'])) + ' s'), d(said[k]), d(f'<b>{w}</b>')) for k, a, z, q, w in (('trip', 'a small file', '10,000 bytes', '0.002 s', 'the trips'), ('window', 'a window of 64 KB', '10 MB', '1.6 s', 'the window'), ('loss', '1 packet in 100 lost', '10 MB', '1.6 s', 'losses'), ('line', 'nothing', '10 MB', '1.6 s', 'the line'))),
}
ROWS['rooms'] = '\n'.join(tr(n(n0(r['asked']) if r['asked'] else 'none'), n(n0(r['first'])), n(n0(r['most'])), n(f2(r['seconds']))) for r in D['rooms'] if 'asked' in r)
ROWS['setby'] = '\n'.join(tr(d(k), d('on' if v else 'off')) for k, v in D['who_sets_it'].items())
more = mid(D['fast_longer']['400000000']) - mid(D['fast_longer']['200000000']); V['fast more'] = f2(more); V['fast rate'] = str(round(200 / more)); V['loss one'] = f2(mid(R['loss']['one']))
SS = R['window']['ss']['line']; field = lambda p: re.search(p, SS)[0]
assert [q[1] for q in Q['held']['arrives'][2]] == ['The', ' sky', ' is blue', '.'] and P['small capture']['sent_again'] == P['linux capture']['sent_again'] == 0
four = lambda k: 'laptop$ sh four.sh' + (' http://203.0.113.10:8081/weights.bin' if k == 'limited' else '') + '\n' + re.sub(r'\d+\.\d+(?= s)', lambda m: f2(float(m[0])), sorted(D['four_parts'][k])[2])
one = lambda k, *p: '  '.join(re.search(x, R[k]['ss']['line'])[0] for x in p)
OUT = {'three': 'window of 64 KB:       ' + one('window', r'rtt:\S+', r'rwnd_limited:\S+') + '\n1 packet in 100 lost:  ' + one('loss', r'rtt:\S+', r'(?<= )retrans:\S+') + '\nnothing set:           ' + one('line', r'rtt:\S+'),
       'ss': ' '.join(field(p) for p in (r'cubic', r'wscale:\S+', r'rtt:\S+', r'cwnd:\S+', r'snd_wnd:\S+', r'rwnd_limited:\S+')),
       'rule': subprocess.run([sys.executable, H + '/rule.py'], capture_output=True, text=True, check=True).stdout.rstrip(),
       'four good': four('good'), 'four limited': four('limited')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@ROWS ([^@]+)@@', lambda m: ROWS[m[1]], t); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t)
        t = re.sub(r'@@CODE ([^@]+)@@', lambda m: html.escape(open(f'{H}/{m[1]}').read().rstrip(), quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    data = dict(small=mid(P['small']), linux=mid(P['linux']), speeds=[[k, float(first(S[k])), mid(S[k])] for k in ('1000', '100000', '5000000', '50000000')], bursts=dict(small=[g[1] for g in C['first'][:7]], linux=[g[1] for g in P['linux capture']['first'][:5]]),
                first=[[x[0], x[1]] for x in W[::5]], second=[[x[0], x[1]] for x in A['second']['notes'][::5] if x[0] <= 28], pieces=[[q[1], q[0]] for q in Q['held']['arrives'][2]], nodelay=[[q[1], q[0]] for q in Q['nodelay']['arrives'][2]], big=[[k, mid(v)] for k, v in B.items()], hold={f'{t} {l}': s for (t, l), s in hold.items()})
    open(H + '/../parts/40_js_fl_data.js', 'w').write('// written by src/lesson3/fill.py from the recorded runs; do not edit by hand\nwindow.FLD=' + json.dumps(data, separators=(',', ':')) + ';\n')
